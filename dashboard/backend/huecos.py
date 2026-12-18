"""Qué falta por rellenar — el semáforo de la sección Formularios.

Hay que construirlo contra un CALENDARIO, no contra las filas de la hoja: `derived_diario`
solo tiene fila para los días con algún dato (`status_pipeline.consolidate`), así que un
día totalmente vacío —justo el que hay que detectar— no existe como fila.

Se lee de las pestañas ORIGEN (`wellness_am`, `wellness_pm`, `peso`), no de
`derived_diario`: así el semáforo dice la verdad aunque el pipeline lleve días sin correr,
y refleja al instante lo que se acaba de guardar desde la app.

Tres estados y no dos: `pendiente` es lo que evita que esto esté en rojo todas las mañanas
antes de que al usuario le dé tiempo a rellenar nada.
"""
import os
import re
from datetime import date, datetime, timedelta
from pathlib import Path

import requests

import entreno_pipeline
import formularios
import sheets

ROOT = Path(__file__).resolve().parents[2]

# Antes de esta hora, el formulario AM del día está "pendiente", no "falta": se rellena
# al levantarse, y marcarlo en rojo a las 8 de la mañana sería ruido.
HORA_LIMITE_AM = 12

# Un día que lleva más de una semana sin rellenar se da por PERDIDO y se deja de pedir.
# Decisión del usuario: a esas alturas ya no se acuerda de cómo durmió ni de qué RPE fue, así
# que reclamarlo solo sirve para tener el panel en rojo para siempre por algo que no tiene
# arreglo. Se sigue sin ese día y punto.
VENTANA_RECUPERABLE_D = 7

# El peso es SEMANAL (martes, en ayunas). Con la tolerancia de 2 días del resto estaría
# siempre en rojo. Mismo criterio que DIAS_OBSOLETO en briefing.py.
DIAS_PESO = 10
# El keep se vuelca a mano cada pocos días; no es un diario.
DIAS_KEEP = 4
VENTANA_RPE_D = 7

# Una serie marcada `sin_excel` es una serie cuyo ejercicio no se sabe cómo se llama:
# el plan de Drive no tenía nada para ese (semana, día). La causa casi siempre es que la
# pestaña de esa etapa no está enrutada en `entreno_pipeline.PLAN_TAB_RULES`, y como el
# entrenador la bautiza distinta cada vez, pasa cada vez que empieza una etapa nueva.
# Es el único hueco que el usuario NO puede tapar rellenando algo —hay que tocar el código—,
# así que el semáforo lo pone en ámbar para que se entere y lo diga, no para pedirle nada.
DIAS_PLAN = 21

# Un formulario cuenta como puesto si tiene SUS campos núcleo. Hay filas reales con la
# fecha y las notas rellenas pero sin ningún número, así que "hay fila" no basta.
NUCLEO = {
    "am": ["sueno_calidad", "sensacion_am", "animo", "estres", "molestias_nivel"],
    "pm": ["energia", "sensacion_global"],
}

_CABECERA_KEEP = re.compile(r"^\s*SEM\s*\d+\s*-\s*D[IÍ]A\s*\d+.*?(\d{4}-\d{2}-\d{2})", re.I)


def _sesiones_sin_plan(sets, hoy: date, dias: int = DIAS_PLAN) -> dict:
    """{fecha: (plani, bloque, semana)} de las sesiones que entraron sin nombres.

    Las series SIN fecha son del keep antiguo, de antes de que el usuario fechara las
    cabeceras: se dejan fuera porque ya no tienen arreglo y tendrían el panel en ámbar
    para siempre por algo que no se puede hacer.
    """
    limite = (hoy - timedelta(days=dias)).isoformat()
    out: dict[str, tuple] = {}
    for r in sets:
        if "sin_excel" not in str(r.get("flag", "")):
            continue
        f = str(r.get("fecha", ""))[:10]
        if f and f >= limite:
            out.setdefault(f, (r.get("plani"), r.get("bloque"), r.get("semana")))
    return out


def _dm(iso: str | None) -> str:
    """'2026-08-18' -> '18/08'. Saber CUÁNDO fue el último dato dice más que 'hace 6 días'."""
    return f"{iso[8:10]}/{iso[5:7]}" if iso else "—"


def _hoy() -> date:
    return date.today()


def _por_fecha(pestana: str) -> dict[str, dict]:
    """{fecha: fila} de una pestaña. La última gana, igual que en consolidate()."""
    fuera = {}
    for fila in sheets.fetch_all().get(pestana, []):
        f = str(fila.get("fecha", ""))[:10]
        if f:
            fuera[f] = fila
    return fuera


def _relleno(fila: dict | None, campos: list[str]) -> bool:
    return bool(fila) and all(str(fila.get(c, "")).strip() != "" for c in campos)


def _ultima_sesion_keep() -> str | None:
    """Fecha de la última sesión escrita en keep.txt, o None si no se puede leer.

    Sale de Drive si hay KEEP_DOC_ID y si no del fichero local; donde no haya ninguno de
    los dos, esta señal no existe y la luz sale en gris, no en rojo.
    """
    try:
        texto = entreno_pipeline.leer_keep()
    except (OSError, RuntimeError, requests.RequestException) as e:
        # Drive caído, doc sin compartir o fichero ilegible: la luz sale en gris. Se
        # acotan los tipos a propósito: un `except Exception` aquí ya tapó un NameError
        # y la señal desapareció sin que nadie se enterase.
        print(f"  (aviso) no pude leer el keep: {e}")
        return None
    if not texto.strip():
        return None
    fechas = []
    for linea in texto.splitlines():
        m = _CABECERA_KEEP.match(linea)
        if m:
            fechas.append(m.group(1))
    return max(fechas) if fechas else None


def _color(estados: list[str]) -> str:
    if "falta" in estados:
        return "rojo"
    if "pendiente" in estados or "aviso" in estados:
        return "ambar"
    return "verde"


def estado(dias: int = 14, ahora: datetime | None = None) -> dict:
    """El semáforo: qué falta por fuente en los últimos `dias`."""
    ahora = ahora or datetime.now()
    hoy = ahora.date()
    calendario = [(hoy - timedelta(days=i)).isoformat() for i in range(dias - 1, -1, -1)]

    am, pm = _por_fecha("wellness_am"), _por_fecha("wellness_pm")
    pesos = _por_fecha("peso")
    sesiones = {str(s.get("fecha", ""))[:10]: s
                for s in sheets.fetch_all().get("entreno_sesion", [])}

    fuentes: dict[str, dict] = {}
    dias_detalle = []

    # --- formularios AM y PM, día a día -------------------------------------
    limite_recuperable = (hoy - timedelta(days=VENTANA_RECUPERABLE_D)).isoformat()
    for tipo, tabla in (("am", am), ("pm", pm)):
        faltan = []
        for f in calendario:
            if _relleno(tabla.get(f), NUCLEO[tipo]):
                continue
            # El PM se rellena al CERRAR el día, así que el de hoy no se juzga hasta
            # mañana: tenerlo en ámbar desde por la mañana es ruido, no información.
            if f == hoy.isoformat() and (tipo == "pm" or ahora.hour < HORA_LIMITE_AM):
                continue
            if f < limite_recuperable:
                continue  # perdido: ya no se pide (ver VENTANA_RECUPERABLE_D)
            faltan.append(f)
        # Último día que SÍ está relleno: es lo que hay que enseñar cuando falta algo.
        ultimo = max((f for f in tabla if _relleno(tabla[f], NUCLEO[tipo])), default=None)
        # LOS FORMULARIOS SON OPCIONALES desde el 2026-12-18 (RM-22), así que un día sin
        # rellenar ya NO es un hueco: es un extra que no se hizo. El estado `opcional` existe
        # para eso — se sigue viendo cuánto hace del último, pero no tiñe el semáforo ni
        # entra en el resumen, porque `_color` y `flojas` solo miran falta/pendiente/aviso.
        # Lo que se apaga es lo que ya no es un fallo, NO lo que molesta: el keep, el plan y
        # el RPE siguen avisando, que ahí sí hay datos rotos detrás.
        # Se quitó también el `pendiente` del AM de hoy ("todavía no es la hora"): existía
        # solo para pedirlo, y pedirlo es justo lo que se deja de hacer.
        dias_sin = (hoy - date.fromisoformat(ultimo)).days if ultimo else None
        al_dia = not faltan
        fuentes[tipo] = {
            "etiqueta": formularios.ESQUEMA[tipo].titulo,
            "estado": "ok" if al_dia else "opcional",
            "faltan": faltan,
            "ultima": ultimo,
            "detalle": (f"Al día · último {_dm(ultimo)}" if al_dia and ultimo else
                        "Sin datos · opcional" if not ultimo else
                        f"Último hace {dias_sin} días · opcional"),
        }

    # Un día cuenta como ENTRENADO si tiene `rpd_sesion` puesto en el PM: el usuario lo rellena
    # cuando ha entrenado y lo deja vacío cuando no. Esa señal es más fiable que el keep,
    # porque no depende de que haya volcado sus notas (ni de en qué máquina estén).
    entrenados = {f for f, r in pm.items() if str(r.get("rpd_sesion", "")).strip() != ""}
    entrenados |= set(sesiones)
    for f in calendario:
        dias_detalle.append({
            "fecha": f,
            "am": _relleno(am.get(f), NUCLEO["am"]),
            "pm": _relleno(pm.get(f), NUCLEO["pm"]),
            "entreno": f in entrenados,
            # Pasada la ventana, un hueco deja de ser un aviso: se pinta apagado, no rojo.
            "cerrado": f < limite_recuperable,
            # entrenó pero no está volcado: el aviso de "mete este día en el keep"
            "sin_keep": f in entrenados and f not in sesiones,
        })

    # --- peso: por antigüedad, no por día ------------------------------------
    ultimo_peso = max(pesos, default=None)
    dias_peso = (hoy - date.fromisoformat(ultimo_peso)).days if ultimo_peso else 999
    fuentes["peso"] = {
        "etiqueta": "Peso",
        "estado": "falta" if dias_peso > DIAS_PESO else "ok",
        "ultima": ultimo_peso,
        "detalle": (f"Última pesada hace {dias_peso} días · {_dm(ultimo_peso)}"
                    if ultimo_peso else "Sin ninguna pesada"),
    }

    # --- RPE de sesión: hubo entreno y NINGUNA de las dos fuentes lo trae -----
    # Sin él no hay sRPE_series y la sesión entera se cae de la carga. Es el hueco que
    # más rompe los datos, y por eso va aparte de "falta el PM".
    # Desde el 2026-12-18 el RPE viene también del Excel del entrenador, y ahí es donde se
    # rellena de verdad, así que el formulario en blanco ya NO significa que falte el dato.
    # Mirando solo el formulario, este semáforo reclamaba días que ya tenían carga y decía
    # de ellos "no cuentan para la carga" teniéndola: el aviso contradecía al panel.
    sin_rpe = [f for f in sesiones
               if (hoy - date.fromisoformat(f)).days <= VENTANA_RPE_D
               and str(pm.get(f, {}).get("rpd_sesion", "")).strip() == ""
               and str(sesiones[f].get("rpd_sesion_excel", "")).strip() == ""]
    ultimo_entreno = max(sesiones, default=None)
    fuentes["rpe"] = {
        "etiqueta": "RPE de sesión",
        "estado": "falta" if sin_rpe else "ok",
        "faltan": sorted(sin_rpe),
        "ultima": ultimo_entreno,
        "detalle": (", ".join(_dm(f) for f in sorted(sin_rpe)) + " sin RPE: no cuentan "
                    "para la carga" if sin_rpe else
                    f"Al día · último entreno {_dm(ultimo_entreno)}" if ultimo_entreno
                    else "Sin entrenos"),
    }

    # --- entreno sin volcar al keep ------------------------------------------
    # La señal buena es el RPE del PM: si está puesto, entrenó. Comparándolo con
    # `entreno_sesion` (que sale del keep) salen los días que le falta escribir.
    # Antes esto solo miraba la frescura del fichero local, que además no va por git:
    # si el keep está en la otra máquina, "hace 7 días sin entrenar" es falso.
    sin_volcar = sorted(f for f in calendario
                        if f in entrenados and f not in sesiones
                        and f >= limite_recuperable)
    ultimo_keep = _ultima_sesion_keep()
    ultimo_hoja = max(sesiones, default=None)
    if sin_volcar:
        fuentes["keep"] = {
            "etiqueta": "Entreno (keep)",
            "estado": "falta",
            "faltan": sin_volcar,
            "ultima": ultimo_hoja,
            "detalle": f"Entrenaste {', '.join(_dm(f) for f in sin_volcar)} y no está en "
                       "el keep: vuelca esas sesiones",
        }
    elif ultimo_keep and ultimo_hoja and ultimo_keep < ultimo_hoja:
        fuentes["keep"] = {
            "etiqueta": "Entreno (keep)",
            "estado": "aviso",
            "ultima": ultimo_hoja,
            # El consejo depende de DÓNDE se lea el keep. Con `KEEP_DOC_ID` es un
            # documento de Drive, el mismo para las dos máquinas y para la VM, así que
            # "tráetelo del otro equipo" es imposible de cumplir y manda a buscar un
            # fichero que ya no manda nada. Sin esa variable se cae al fichero local, y
            # entonces sí: ese es el caso que el mensaje describía.
            "detalle": (f"El keep ({_dm(ultimo_keep)}) va por detrás de la hoja "
                        f"({_dm(ultimo_hoja)}): "
                        + ("alguien borró sesiones del documento después de pasar el "
                           "pipeline, o el pipeline escribió desde otro keep"
                           if os.getenv("KEEP_DOC_ID", "").strip() else
                           "esta máquina lee el keep LOCAL (le falta KEEP_DOC_ID en su "
                           ".env), así que va por su cuenta")),
        }
    else:
        ultima = ultimo_hoja or ultimo_keep
        if ultima is None:
            fuentes["keep"] = {"etiqueta": "Entreno (keep)", "estado": "no_disponible",
                               "detalle": "Sin sesiones registradas"}
        else:
            dias_keep = (hoy - date.fromisoformat(ultima)).days
            fuentes["keep"] = {
                "etiqueta": "Entreno (keep)",
                "estado": "ok",
                "ultima": ultima,
                "detalle": f"Al día · última sesión {_dm(ultima)} (hace {dias_keep} días)",
            }

    # --- el plan: sesiones que entraron sin nombre de ejercicio --------------
    sin_plan = _sesiones_sin_plan(sheets.fetch_all().get("entreno_sets", []), hoy)
    try:
        import plan_pestanas
        sin_enrutar = plan_pestanas.pendientes()
    except Exception:
        sin_enrutar = []
    if sin_enrutar:
        # Esta va primero: es la causa, y además tiene arreglo HOY (contestándole a
        # Jarvis). Las series sin nombre de abajo suelen ser su consecuencia.
        fuentes["plan"] = {
            "etiqueta": "Plan (nombres de ejercicio)",
            "estado": "aviso",
            # Los nombres van en `faltan` porque el panel pinta un campo por pestaña
            # para contestarlo ahí mismo, sin pasar por el chat.
            "faltan": sin_enrutar,
            "detalle": (f"{', '.join(sin_enrutar)}: el entrenador la ha llamado de una "
                        "forma nueva y no se sabe qué semana es"),
        }
    elif sin_plan:
        ult = max(sin_plan)
        plani, bloque, semana = sin_plan[ult]
        fuentes["plan"] = {
            "etiqueta": "Plan (nombres de ejercicio)",
            "estado": "aviso",
            "faltan": sorted(sin_plan),
            "ultima": ult,
            "detalle": (f"{', '.join(_dm(f) for f in sorted(sin_plan))} sin nombre de "
                        f"ejercicio (plan {plani}, bloque {bloque}, semana {semana}): "
                        "falta enrutar su pestaña del Drive en PLAN_TAB_RULES"),
        }
    else:
        fuentes["plan"] = {
            "etiqueta": "Plan (nombres de ejercicio)",
            "estado": "ok",
            "detalle": "Las sesiones recientes traen su ejercicio del plan",
        }

    estados = [v["estado"] for v in fuentes.values() if v["estado"] != "no_disponible"]
    color = _color(estados)
    # El resumen dice QUÉ falla, no cuántas cosas: "1 cosa pendiente" obliga a abrir el
    # panel para enterarte de nada.
    flojas = [v["etiqueta"] for v in fuentes.values()
              if v["estado"] in ("falta", "pendiente", "aviso")]
    return {
        "hoy": hoy.isoformat(),
        "color": color,
        "resumen": "Todo en orden" if color == "verde" else ", ".join(flojas),
        "fuentes": fuentes,
        "dias": dias_detalle,
    }
