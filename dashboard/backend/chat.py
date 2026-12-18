"""Orquestación del chat — monta el contexto, habla con el modelo y ejecuta herramientas.

Hay DOS familias de herramientas y la diferencia es estructural:

  - **De lectura** (`dia`, `ejercicio`, `recordar`, `estado_formularios`): las ejecuta
    este backend y el resultado vuelve al modelo, que sigue razonando con él.
  - **De escritura** (`guardar_am`, `guardar_pm`, `guardar_peso`): también las ejecuta el
    backend, pero MODIFICAN la hoja del usuario. Van en su propia lista para que se vea de un
    vistazo qué puede tocar sus datos.
  - **De actuación** (`abrir_panel`, `cerrar_panel`, `resaltar`, `grafico`): el
    servidor NO puede ejecutarlas — pasan al navegador como una lista de acciones.

Por eso una respuesta es `{texto, acciones}`. Un tour guiado no necesita motor
propio: es una respuesta con varias acciones seguidas.

**Sobre los resultados de herramienta:** se inyectan en el hilo como texto plano
("[resultado de dia(...)]: ..."), no con los bloques formales de tool_result.
Ollama y Anthropic los formatean distinto y esa divergencia sería la parte más
frágil de `proveedor.py`; en texto plano funciona igual en ambos y los modelos
pequeños lo siguen sin problema. Si algún día estorba, se cambia ahí dentro.
"""
import json
import logging
import os
from datetime import date

import briefing
import formularios
import huecos
import memoria
import panorama
import personalidad
import plan_pestanas
import proveedor
import vocabulario
import sheets
from sheets import fetch_all

log = logging.getLogger(__name__)

MAX_VUELTAS = 4  # tope de idas y venidas con herramientas, por si el modelo se atasca


class Cancelado(Exception):
    """El usuario ha cortado a Jarvis a media respuesta.

    No es un error: es la vía por la que se aborta el turno. Lanzada desde `al_texto`
    sale del `with` del stream de Anthropic (cerrándolo, así que además se deja de pagar
    lo que quedara por escribir) y se lleva por delante las vueltas de herramienta y el
    guardado, que es lo que de verdad importa: sin esto, cortarle no impedía que
    escribiera en su hoja de cálculo."""

PANELES = ["readiness", "hrv", "sueno", "carga", "fuerza", "peso", "correlaciones",
           "formularios"]

# El vocabulario sale del ESQUEMA para que no pueda divergir de lo que acepta la hoja.
ZONAS_DESC = ("Zonas separadas por coma, del vocabulario del formulario: "
              + ", ".join(formularios.ZONAS)
              + ". Si {usuario} lo dice con sus palabras ('me duele el cuello'), mándalo tal "
                "cual: el backend lo traduce al vocabulario.")

HERRAMIENTAS_LECTURA = [
    {
        "nombre": "dia",
        "descripcion": "Consulta los datos de un día concreto: readiness, HRV, sueño, "
                       "ánimo y qué entrenó. Úsala cuando {usuario} pregunte por una fecha.",
        "params": {"fecha": {"type": "string", "description": "Fecha en formato AAAA-MM-DD"}},
        "requeridos": ["fecha"],
    },
    {
        "nombre": "ejercicio",
        "descripcion": (
            "Histórico de UN ejercicio: mejor marca y series recientes. Úsala cuando "
            "pregunte por cómo va en un movimiento concreto. Pásale lo que haya dicho "
            "él, tal cual —'squat', 'la bp', 'sumo'—: la herramienta lo traduce al "
            "nombre de la hoja y aguanta las faltas. Te devuelve `ejercicio` (el que ha "
            "elegido), `resuelto_como` y `otras_variantes`. **Los números son SOLO del "
            "elegido**: banca de competición y banca 3ct son ejercicios distintos y no "
            "se suman nunca. Si `resuelto_como` no es 'exacto', di de cuál le estás "
            "hablando antes de soltar el número."
        ),
        "params": {"nombre": {"type": "string", "description": "Como lo haya dicho él: "
                                                               "'banca', 'squat', 'sumo'"}},
        "requeridos": ["nombre"],
    },
    {
        "nombre": "recordar",
        "descripcion": "Guarda algo de la vida de {usuario} para acordarte en futuras "
                       "conversaciones (lo que lee, viajes, gente, cómo se siente, metas). "
                       "NO la uses para números del dashboard: esos ya te llegan solos.",
        "params": {
            "tema": {"type": "string", "description": "Etiqueta corta, p.ej. 'lectura'. "
                                                      "Para una persona, un sitio o algo "
                                                      "recurrente usa 'persona:<nombre en "
                                                      "minúsculas>' (p.ej. 'persona:marta'): "
                                                      "esos los tendrás siempre delante en "
                                                      "vez de ir rotando."},
            "texto": {"type": "string", "description": "El hecho, en una frase"},
        },
        "requeridos": ["tema", "texto"],
    },
    {
        "nombre": "refrescar",
        "descripcion": (
            "Vuelve a leer la hoja AHORA MISMO y te devuelve DOS cosas: el parte de "
            "estado recién hecho y TODO lo que enseñan los paneles —fuerza, la serie de "
            "carga, el detalle del sueño y las correlaciones—, que no cabe en el parte de "
            "cada mensaje. El parte normal puede tener hasta cinco minutos, y además "
            "{usuario} puede haber rellenado algo o haber pasado el pipeline mientras "
            "habláis. ÚSALA cuando te diga que acaba de apuntar algo, cuando te lleve la "
            "contraria con un número que está viendo en pantalla, o cuando te pida que te "
            "actualices: ahí es cuando necesitas verlo todo. No la llames en cada "
            "mensaje, que cuesta una lectura entera de la hoja."
        ),
        "params": {},
        "requeridos": [],
    },
    {
        "nombre": "estado_formularios",
        "descripcion": "Qué formularios ha rellenado {usuario} y cuáles le faltan, con lo que "
                       "ya tiene puesto. Úsala cuando pregunte qué le falta, cuando "
                       "quieras recordárselo, y SIEMPRE antes de corregir algo.",
        "params": {"dias": {"type": "integer", "description": "Días atrás a mirar. Por defecto 14."}},
        "requeridos": [],
    },
]

HERRAMIENTAS_ESCRITURA = [
    {
        "nombre": "guardar_am",
        "descripcion": (
            "Guarda o CORRIGE el formulario de la MAÑANA. Manda SOLO los campos que {usuario} "
            "haya dicho: lo que no mandes se queda como está, así que sirve igual para "
            "rellenarlo entero que para cambiar un solo número. "
            "ESCALAS: sueno_calidad, sensacion_am y animo van de 1 a 9 (5 = normal, "
            "9 = lo mejor); estres y molestias_nivel de 0 a 9 (0 = nada). Si te da una "
            "nota sobre 10, NO la conviertas tú: pregúntale sobre 9."
        ),
        "params": {
            "fecha": {"type": "string", "description": "AAAA-MM-DD. Por defecto hoy."},
            "hora_acostarse": {"type": "string", "description": "HH:MM, cuándo se metió en la cama"},
            "hora_despertar": {"type": "string", "description": "HH:MM, cuándo se levantó"},
            "sueno_calidad": {"type": "integer", "description": "1-9, qué tal durmió"},
            "sensacion_am": {"type": "integer", "description": "1-9, cómo se siente al levantarse"},
            "animo": {"type": "integer", "description": "1-9, de ánimo"},
            "estres": {"type": "integer", "description": "0-9, 0 = nada de estrés"},
            "molestias_nivel": {"type": "integer", "description": "0-9, 0 = sin molestias"},
            "molestias_zona": {"type": "string", "description": ZONAS_DESC},
            "alcohol_ayer": {"type": "integer", "description": "Lo que bebió AYER, no hoy "
                                                               "(el AM pregunta por el día "
                                                               "anterior). 0-27, su escala "
                                                               "personal"},
            "notas_am": {"type": "string", "description": "Texto libre, con SUS palabras, no las tuyas"},
            "borrar": {"type": "array", "items": {"type": "string"},
                       "description": "Campos que hay que VACIAR, por su nombre. Solo si "
                                      "{usuario} te dice que ese dato no debería estar (metió "
                                      "el RPE de un día que no entrenó). Vaciar NO es "
                                      "corregir: para cambiar un número, mándalo. Y nunca "
                                      "vacíes nada que no te haya pedido él."},
        },
        "requeridos": [],
    },
    {
        "nombre": "guardar_pm",
        "descripcion": (
            "Guarda o CORRIGE el formulario de la TARDE. Manda solo lo que diga. "
            "ESCALAS: energia y sensacion_global van de 1 a 9 (5 = normal, 9 = lo mejor). "
            "OJO: rpd_sesion es el RPE del entreno y va de 0 a 10, escala DISTINTA. "
            "Sin rpd_sesion la sesión no cuenta para la carga, así que es el importante."
        ),
        "params": {
            "fecha": {"type": "string", "description": "AAAA-MM-DD. Por defecto hoy."},
            "energia": {"type": "integer", "description": "1-9, energía del día"},
            "sensacion_global": {"type": "integer", "description": "1-9, sensación al cerrar el día"},
            "cafeina_hoy_mg": {"type": "integer", "description": "mg de cafeína del DÍA de esa "
                                                                 "fecha. La cafeína se apunta el "
                                                                 "día que se la toma, aquí y en "
                                                                 "ningún otro sitio"},
            "cafeina_hoy_hora": {"type": "string", "description": "HH:MM de la última cafeína de "
                                                                 "ese día. Pregúntasela si te da "
                                                                 "los mg: lo tarde que fue explica "
                                                                 "esa noche mejor que la cantidad"},
            "rpd_sesion": {"type": "number", "description": "0-10, esfuerzo global del entreno"},
            "dolor_sesion_zona": {"type": "string", "description": ZONAS_DESC},
            "dolor_sesion_nota": {"type": "string", "description": "El dolor del entreno, con SUS palabras"},
            "notas_pm": {"type": "string", "description": "Texto libre, con SUS palabras"},
            "borrar": {"type": "array", "items": {"type": "string"},
                       "description": "Campos que hay que VACIAR, por su nombre. Solo si "
                                      "{usuario} te dice que ese dato no debería estar (metió "
                                      "el RPE de un día que no entrenó). Vaciar NO es "
                                      "corregir: para cambiar un número, mándalo. Y nunca "
                                      "vacíes nada que no te haya pedido él."},
        },
        "requeridos": [],
    },
    {
        "nombre": "guardar_peso",
        "descripcion": "Apunta una pesada. {Usuario} se pesa en ayunas, más o menos una vez "
                       "por semana, así que no se lo persigas a diario.",
        "params": {
            "fecha": {"type": "string", "description": "AAAA-MM-DD. Por defecto hoy."},
            "peso_kg": {"type": "number", "description": "En kilos, p.ej. 81.8"},
            "borrar": {"type": "array", "items": {"type": "string"},
                       "description": "Campos que hay que VACIAR, por su nombre. Solo si "
                                      "{usuario} te dice que ese dato no debería estar (metió "
                                      "el RPE de un día que no entrenó). Vaciar NO es "
                                      "corregir: para cambiar un número, mándalo. Y nunca "
                                      "vacíes nada que no te haya pedido él."},
        },
        "requeridos": ["peso_kg"],
    },
    {
        "nombre": "enrutar_pestana",
        "descripcion": (
            "Dice a qué semana del plan corresponde una pestaña del Excel del entrenador "
            "que el pipeline no supo colocar. ÚSALA SOLO cuando el parte de estado diga "
            "que hay una pestaña sin enrutar y {usuario} te haya contestado qué semana es. "
            "NUNCA te inventes los números ni los deduzcas del nombre: si no te los ha "
            "dicho él, pregúntaselos. Un número mal puesto le cuelga los ejercicios de "
            "una sesión a otra y eso no da ningún error."
        ),
        "params": {
            "pestana": {"type": "string", "description": "El nombre EXACTO de la pestaña, "
                                                         "tal cual lo dice el parte"},
            "plani": {"type": "integer", "description": "Número de plan (el PLANI de su keep)"},
            "bloque": {"type": "integer", "description": "Número de bloque dentro de ese plan"},
            "semana": {"type": "integer", "description": "Número de semana dentro del bloque"},
        },
        "requeridos": ["pestana", "plani", "bloque", "semana"],
    },
]

HERRAMIENTAS_UI = [
    {
        "nombre": "abrir_panel",
        "descripcion": f"Abre un panel del dashboard para enseñárselo. Paneles: {', '.join(PANELES)}.",
        "params": {"panel": {"type": "string", "enum": PANELES}},
        "requeridos": ["panel"],
    },
    {
        "nombre": "cerrar_panel",
        "descripcion": "Cierra el panel que esté abierto.",
        "params": {},
        "requeridos": [],
    },
    {
        "nombre": "resaltar",
        "descripcion": "Ilumina una zona concreta del panel abierto para señalarla.",
        "params": {"ancla": {"type": "string", "description": "Identificador de la zona"}},
        "requeridos": ["ancla"],
    },
]

HERRAMIENTAS_BACKEND = HERRAMIENTAS_LECTURA + HERRAMIENTAS_ESCRITURA
HERRAMIENTAS = HERRAMIENTAS_BACKEND + HERRAMIENTAS_UI


def _con_nombre(h: dict) -> dict:
    """Rellena el hueco del nombre del usuario en lo que lee el modelo.

    Estas descripciones son prompt tanto como `personalidad.PERSONAJE`, así que llevan
    el mismo `{usuario}` y sale del mismo sitio (el `.env`). Si se quedara el nombre a
    fuego aquí, el prompt sería configurable y las herramientas no, que es peor que no
    serlo: diría dos cosas distintas en el mismo turno.
    """
    h = dict(h)
    if "descripcion" in h:
        h["descripcion"] = personalidad.con_usuario(h["descripcion"])
    h["params"] = {
        k: ({**v, "description": personalidad.con_usuario(v["description"])}
            if "description" in v else v)
        for k, v in h.get("params", {}).items()
    }
    return h


HERRAMIENTAS = [_con_nombre(h) for h in HERRAMIENTAS]
NOMBRES_UI = {h["nombre"] for h in HERRAMIENTAS_UI}


# --- herramientas de lectura -------------------------------------------------

def _ultima_fila(data: dict, pestana: str, fecha: str) -> dict:
    """La ÚLTIMA fila de esa fecha. Hay fechas duplicadas de cuando el usuario corregía a mano,
    y la que vale es la última: es la que gana también al consolidar."""
    filas = [r for r in data.get(pestana, []) if str(r.get("fecha")) == fecha]
    return filas[-1] if filas else {}


def _hhmm(ts) -> str:
    """'2026-11-11T07:12:30' -> '07:12'. Cadena vacía si no hay hora que sacar."""
    t = str(ts or "")
    return t[11:16] if len(t) >= 16 and t[10] == "T" else ""


def _tool_dia(fecha: str) -> dict:
    data = fetch_all()
    fila = next((r for r in data.get("derived_diario", []) if str(r.get("fecha")) == fecha), None)

    # `derived_diario` SOLO lo regenera el pipeline, así que cualquier día posterior a la
    # última pasada sale vacío aunque el usuario tenga el formulario relleno. Pasó el 2026-09-06:
    # `dia` juraba "no hay datos del 5" mientras el PM del 5 estaba guardado, y Jarvis se
    # contradijo a sí mismo delante de él. Por eso se leen también las pestañas ORIGEN,
    # que es donde escriben los formularios — la misma regla que ya seguía `huecos.py`.
    am = _ultima_fila(data, "wellness_am", fecha)
    pm = _ultima_fila(data, "wellness_pm", fecha)
    peso = _ultima_fila(data, "peso", fecha)

    if fila is None and not am and not pm and not peso:
        return {"error": f"no hay datos del {fecha}"}

    fila = fila or {}
    # `cafeina_ayer_mg` es DERIVADA (la del PM del día anterior, ver `cafeina_de_ayer`):
    # es la que explica cómo durmió ESA noche, así que viaja junto al sueño.
    # `dolor_pico`, `estres_previo` y `motivacion` salen del cuestionario del Excel, no de
    # los formularios (RM-24): es lo subjetivo que sigue escribiendo aunque no rellene nada
    # aquí. Van en la escala del entrenador, 0-10, no en las de `ESQUEMA`.
    interesa = ["descanso", "recuperacion", "readiness", "hrv_rmssd", "sueno_horas",
                "sueno_calidad", "cafeina_ayer_mg", "energia", "molestias_nivel",
                "rpd_sesion", "volumen_total", "n_series_total",
                "dolor_pico", "estres_previo", "motivacion"]
    resumen = {k: fila[k] for k in interesa if fila.get(k) not in ("", None)}

    # El origen manda sobre lo derivado: es lo que el usuario acaba de escribir. Y manda
    # TAMBIÉN CUANDO ESTÁ VACÍO, que es lo que faltaba: pisando solo cuando trae valor, un
    # campo que el usuario acaba de borrar conservaba el valor viejo del derivado, porque
    # `derived_diario` solo lo regenera el pipeline (cada hora). Pasó el 2026-11-11: borró
    # el RPE del día 10 y `dia` seguía contestando 7, así que Jarvis le discutía al panel
    # un dato que él mismo acababa de quitar — y encima daba el borrado por no hecho.
    # De qué formulario es cada campo lo dice el ESQUEMA: si de ese día solo hay fila de
    # AM, el PM no afirma nada y no se toca.
    del_origen = ["sueno_calidad", "sensacion_am", "animo", "estres", "molestias_nivel",
                  "molestias_zona", "alcohol_ayer", "notas_am",
                  "energia", "sensacion_global", "cafeina_hoy_mg", "cafeina_hoy_hora", "rpd_sesion",
                  "dolor_sesion_zona", "dolor_sesion_nota", "notas_pm"]
    for tipo, origen in (("am", am), ("pm", pm)):
        if not origen:
            continue        # sin fila de ese formulario no hay nada que afirmar
        for k in del_origen:
            if formularios.ESQUEMA[tipo].campo(k) is None:
                continue    # ese campo es del otro formulario
            if origen.get(k) not in ("", None):
                resumen[k] = origen[k]
            elif k == "rpd_sesion" and fila.get("rpd_sesion_excel") not in ("", None):
                # El RPE de sesión tiene DOS fuentes desde el 2026-12-18, y el formulario ya
                # no es la que manda: el Excel del entrenador gana siempre. Así que un PM
                # relleno pero con este campo en blanco NO significa "no hay RPE" — solo
                # significa que no lo contestó ahí. Sin esta rama, un día con el PM a medias
                # borraba el valor del Excel y Jarvis decía que no había carga mientras el
                # panel la pintaba: justo la contradicción que la regla de arriba evita en
                # el otro sentido. El vacío de un formulario solo borra lo que ese
                # formulario es dueño de decir.
                resumen[k] = fila["rpd_sesion_excel"]
            else:
                resumen.pop(k, None)
    if peso.get("peso_kg") not in ("", None):
        resumen["peso_kg"] = peso["peso_kg"]
    # `dolor_sesion_keep` NO se incluye nunca: es el borrador que el usuario escribe en el keep y
    # luego copia al formulario. Dárselos los dos le haría leer el mismo dolor como dos
    # episodios distintos.
    resumen["formularios"] = {"am": bool(am), "pm": bool(pm)}
    # `flag` y `nota` van dentro a propósito: son lo que distingue una serie normal de
    # un ejercicio que no hizo (`no_hecho`), una repe fallada (`fallo`) o un esfuerzo que
    # no pudo valorar (`sin_intensidad`), y lo único que dice que la plancha fue de 30"+30".
    # Sin esto, un día en el que se dejó medio entreno le llegaba a Jarvis idéntico a uno
    # entero, solo que con menos filas.
    sets = [
        {"ejercicio": s.get("ejercicio"), "kg": s.get("kg"), "reps": s.get("reps"),
         "n_series": s.get("n_series"), "rpe": s.get("rpe"),
         **({"nota": s["nota"]} if str(s.get("nota", "")).strip() else {}),
         **({"marca": s["flag"]} if str(s.get("flag", "")).strip() else {})}
        for s in data.get("entreno_sets", [])
        if str(s.get("fecha")) == fecha and s.get("ejercicio")
    ]
    return {"fecha": fecha, "datos": resumen, "series": sets}


def _tool_ejercicio(nombre: str) -> dict:
    data = fetch_all()
    sets = data.get("entreno_sets", [])
    nombres = sorted({str(s.get("ejercicio")) for s in sets if s.get("ejercicio")})
    # Lo que se dice en voz alta ("mi squat", "la bp", "sumo deadlight") no es lo que pone
    # en la hoja. `vocabulario` lo traduce y aguanta la falta de ortografía; ver su
    # cabecera para por qué eso se tolera aquí y no en `ALIAS`.
    candidatos, como = vocabulario.resolver(nombre, nombres)
    if not candidatos:
        return {"error": f"no encuentro ningún ejercicio que se parezca a '{nombre}'"}

    # SOLO el primero. Antes se buscaba por subcadena y se juntaban todas las coincidencias
    # en un único montón: preguntar por "banca" mezclaba la de competición, la larssen y el
    # complex, y devolvía un "mejor e1RM" de 106 kg que no es de ningún ejercicio. Las
    # otras se nombran aparte para que Jarvis pueda ofrecerlas, nunca sumarlas.
    elegido = candidatos[0]
    filas = [s for s in sets if str(s.get("ejercicio")) == elegido]
    variantes = candidatos[1:]

    def _f(v):
        try:
            return float(v)
        except (TypeError, ValueError):
            return None
    e1rms = [(_f(s.get("e1rm")), str(s.get("fecha"))) for s in filas]
    e1rms = [(v, f) for v, f in e1rms if v is not None]
    mejor = max(e1rms, default=None)

    # La serie más pesada que SÍ completó, además del e1RM. Son cosas distintas y
    # confundirlas es un error de bulto: el e1RM del usuario en banca sale 101,8 kg (estimado
    # desde 80x4 @RPE6) cuando lo más que ha levantado son 90x1, y un 92,5 que falló.
    # El modelo de RPE sobreestima al extrapolar desde repes altas con esfuerzo bajo, así
    # que decirle "tu mejor banca son 101,8" es contarle algo que nunca ha hecho.
    # Las series falladas (0 repes) no cuentan: sin repetición completada no hay marca.
    completas = [s for s in filas
                 if _f(s.get("kg")) is not None and (_f(s.get("reps")) or 0) >= 1]
    pesada = max(completas, key=lambda s: _f(s["kg"]), default=None)

    recientes = [
        {"fecha": str(s.get("fecha")), "ejercicio": s.get("ejercicio"),
         "kg": s.get("kg"), "reps": s.get("reps"), "rpe": s.get("rpe")}
        for s in filas[-8:]
    ]
    return {
        "buscado": nombre,
        "ejercicio": elegido,
        # Cómo se ha llegado a ese ejercicio. Si fue por parecido o por vocabulario, DILO
        # ("entiendo que me hablas de la banca de competición"): quien pregunta corrige en
        # dos palabras, y callárselo es como se contesta con seguridad sobre otra cosa.
        "resuelto_como": como,
        # Las variantes NO se fusionan: banca competición y banca 3ct son ejercicios
        # distintos. Van aparte, y los números de arriba son SOLO del elegido.
        "otras_variantes": variantes,
        "mejor_e1rm_estimado": {"valor": mejor[0], "fecha": mejor[1],
                                "aviso": "1RM ESTIMADO a partir de peso/repes/RPE, "
                                         "NO un peso que haya levantado"} if mejor else None,
        "serie_mas_pesada_real": {
            "kg": pesada.get("kg"), "reps": pesada.get("reps"),
            "rpe": pesada.get("rpe"), "fecha": str(pesada.get("fecha"))[:10],
        } if pesada is not None else None,
        "series_recientes": recientes,
    }


def _hoy() -> str:
    return date.today().isoformat()


# Envoltorios con los que el modelo anida los campos de vez en cuando, en vez de
# mandarlos sueltos como pide el esquema.
_ENVOLTORIOS = ("valores", "campos", "datos", "formulario")


def _aplanar(args: dict) -> dict:
    """Sube los campos si el modelo los ha metido dentro de un objeto.

    Pasó el 2026-09-06 rellenando el PM por voz: mandó `guardar_pm({valores: {...}})` y
    el guardado moría con "'valores' no es un campo del formulario PM". El usuario lo había
    dictado bien y lo perdió tres veces seguidas.

    Se corrige en vez de rechazarse porque el coste es asimétrico: aceptar la forma
    anidada no puede estropear nada (los nombres de campo se validan igual justo
    después), y rechazarla le cuesta al usuario repetir el parte entero de viva voz.
    """
    if not isinstance(args, dict):
        return {}
    plano = {k: v for k, v in args.items() if k not in _ENVOLTORIOS}
    for k in _ENVOLTORIOS:
        dentro = args.get(k)
        if isinstance(dentro, dict):
            # Lo de fuera manda: si mandó la fecha suelta y otra dentro, gana la suelta.
            for sub_k, sub_v in dentro.items():
                plano.setdefault(sub_k, sub_v)
    return plano


def _tool_guardar(tipo: str, args: dict) -> dict:
    """Guarda o corrige un formulario. Devuelve también QUÉ FALTA todavía.

    Que la propia escritura diga lo que queda vacío es lo que hace que el relleno por voz
    quepa en un turno: Jarvis guarda lo que ha oído y ya sabe qué preguntar, sin gastar
    otra vuelta de MAX_VUELTAS.
    """
    args = _aplanar(args)
    fecha = str(args.get("fecha") or "").strip() or _hoy()
    borrar = args.get("borrar") or []
    if isinstance(borrar, str):           # a veces llega "rpd_sesion" en vez de la lista
        borrar = [borrar]
    valores = {k: v for k, v in args.items() if k not in ("fecha", "borrar")}
    if not valores and not borrar:
        return {"error": "no me has pasado ningún campo con valor"}
    try:
        res = formularios.guardar(tipo, fecha, valores, borrar)
    except ValueError as e:
        # El mensaje va en español y es el que Jarvis le repetirá al usuario para re-preguntar.
        return {"error": str(e), "fecha": fecha}

    # A PARTIR DE AQUÍ LA HOJA YA ESTÁ ESCRITA. Pase lo que pase montando el resumen, no
    # se puede devolver un error: Jarvis lo leería como que el guardado ha fallado y le
    # haría dictarlo todo otra vez encima de un dato que ya está bien.
    # Pasó el 2026-09-06: `res["valores"]` no existe (la clave es `guardado`), saltó un
    # KeyError DESPUÉS de escribir, y Jarvis le dijo al usuario que no sabía si se había
    # guardado. Estaba guardado, y correcto.
    try:
        etiquetas = {c.nombre: c.etiqueta for c in formularios.ESQUEMA[tipo].campos}
        return {
            "guardado": True,
            "creada": res["creada"],   # fila nueva, o corrección de una que ya estaba
            "fecha": res["fecha"],
            "asi_queda": res["guardado"],
            "faltan": [etiquetas.get(n, n) for n in res["faltan"]],
            "avisos": res["avisos"],
        }
    except Exception as e:
        log.warning("guardar_%s escribió bien pero falló al montar el resumen (%s: %s)",
                    tipo, type(e).__name__, e)
        return {"guardado": True, "fecha": fecha,
                "avisos": ["Se ha guardado, pero no he podido leer cómo queda."]}


def _ejecutar_backend(llamada, sesion: str | None = None) -> str:
    """Ejecuta una herramienta de backend y devuelve su resultado como texto."""
    try:
        if llamada.nombre == "dia":
            res = _tool_dia(str(llamada.args.get("fecha", "")))
        elif llamada.nombre == "ejercicio":
            res = _tool_ejercicio(str(llamada.args.get("nombre", "")))
        elif llamada.nombre == "refrescar":
            # Tira la caché de 5 min y relee. Es lo que hace que "oye, actualízate" o
            # "pues yo veo 622" tengan arreglo sin esperar a la conversación siguiente.
            sheets.invalidar()
            res = {"parte_actualizado": briefing.generar(sesion),
                   "paneles": panorama.completo()}
        elif llamada.nombre == "estado_formularios":
            res = huecos.estado(dias=int(llamada.args.get("dias") or 14))
        elif llamada.nombre in ("guardar_am", "guardar_pm", "guardar_peso"):
            res = _tool_guardar(llamada.nombre.removeprefix("guardar_"), llamada.args)
        elif llamada.nombre == "enrutar_pestana":
            res = {"ok": plan_pestanas.resolver(
                str(llamada.args.get("pestana", "")),
                int(llamada.args["plani"]), int(llamada.args["bloque"]),
                int(llamada.args["semana"]))}
        elif llamada.nombre == "recordar":
            tema = str(llamada.args.get("tema", "general"))
            texto = str(llamada.args.get("texto", "")).strip()
            if not texto:
                res = {"error": "hace falta el texto del hecho"}
            else:
                memoria.recordar(tema, texto)
                res = {"guardado": True, "tema": tema, "texto": texto}
        else:
            res = {"error": f"herramienta desconocida: {llamada.nombre}"}
    except Exception as e:  # que un fallo de herramienta no tumbe la conversación
        res = {"error": f"{type(e).__name__}: {e}"}
    # El error solo viajaba al modelo, así que desde fuera esto era invisible: Jarvis
    # decía "ha petado el guardado" y no quedaba ni rastro de por qué. Con los argumentos,
    # que es lo que hace falta para reproducirlo.
    if isinstance(res, dict) and res.get("error"):
        log.warning("herramienta %s falló: %s · argumentos=%s",
                    llamada.nombre, res["error"],
                    json.dumps(llamada.args, ensure_ascii=False, default=str)[:400])
    return json.dumps(res, ensure_ascii=False, default=str)


# --- muletilla ----------------------------------------------------------------

# Qué muletilla ("déjame que lo mire…") pega con lo que el usuario acaba de decir. Lo decide
# Haiku, no una regex: las palabras sueltas se equivocaban feo —"hoy me encuentro
# jodido" caía en 'consulta' por el "hoy" y le soltaba un "voy a mirar tus datos" a
# alguien que dice que está mal—. Haiku tarda ~1 s, corre EN PARALELO con la respuesta
# de verdad (no la retrasa) y cuesta ~0,00005 $ por mensaje.
_CLASIFICADOR = "claude-haiku-4-5-20251001"
# Corto a propósito: cada token de entrada y de salida se paga en latencia, y esto tiene
# que estar listo en ~1 s o no sirve para tapar nada.
_SIS_RUTA = """\
Eres Jarvis, su colega: sarcástico y cercano. Castellano de España (nada de "qué
onda", "ahorita" ni voseo). {Usuario} acaba de escribirte. Devuelve UNA línea:

- Si es un saludo, despedida, agradecimiento o reacción corta que NO necesita mirar sus
  datos de salud ni de entreno, contéstale tú, con gracia, en una frase:
      RESPUESTA: <lo que le dices>
  Si la frase va con retintín, márcala poniendo [sarcastic] delante (o [mischievously],
  [laughs], [curious]): es lo que hace que la voz lo diga con guasa y no en plano.
- Si pregunta por sus datos de salud o entreno (sueño, fuerza, peso, carga, un panel,
  una marca), pide abrir algo del dashboard, o pregunta por EL TIEMPO (si llueve, si
  hace frío, si coge chaqueta, si va a salir):
      CONSULTA
- Para cualquier otra cosa (charla, algo personal, cómo se siente):
      NEUTRA

Ej: "hola" -> RESPUESTA: [mischievously] Hombre, mira quién aparece.
Ej: "gracias tío" -> RESPUESTA: A mandar. Para eso estoy.
Ej: "¿qué tal he dormido?" -> CONSULTA
Ej: "ábreme el panel de fuerza" -> CONSULTA
Ej: "voy a salir, ¿cojo chaqueta?" -> CONSULTA
Ej: "me duele el hombro" -> NEUTRA
Ej: "ayer estuve con mi hermano" -> NEUTRA
"""

# Un solo cliente para todo el proceso: crear uno por mensaje añadía el handshake TLS
# (~0,5 s) a algo que compite contra el reloj.
_cliente_rapido = None


def _cliente():
    global _cliente_rapido
    if _cliente_rapido is None:
        import anthropic

        _cliente_rapido = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
    return _cliente_rapido


def enrutar(mensaje: str) -> dict:
    """Decide por dónde va el mensaje, ANTES de molestar a Sonnet. Devuelve
    `{"respuesta": str, "muletilla": str}`: o la contestación corta ya escrita, o qué
    pool de muletillas pega ('consulta' / 'neutra').

    La coletilla NO se escribe a medida aunque quedara más pegada al contexto: habría
    que sintetizarla en el momento y, en Flash (lo único rápido), sale plana y desentona
    con la ironía del resto. Pregrabadas se generan con v3 y suenan con retintín.

    Dos motivos para hacerlo primero y no en paralelo:
      1. Un "hola" no necesita a Sonnet ni el parte de estado entero: Haiku lo despacha
         en ~0,7 s en vez de los ~6 s que tardaba el camino largo.
      2. Lanzada a la vez que Sonnet, esta llamada pasaba de 0,7 s a 2,9 s (se pisan en
         el mismo proceso), y entonces la muletilla llegaba tarde para lo que sirve.

    Todo vacío = seguir por el camino normal sin coletilla. Es el fallo seguro."""
    try:
        r = _cliente().messages.create(
            model=_CLASIFICADOR, max_tokens=40, system=personalidad.con_usuario(_SIS_RUTA),
            messages=[{"role": "user", "content": mensaje}],
        )
        t = r.content[0].text.strip()
        if t.upper().startswith("RESPUESTA:"):
            return {"respuesta": t.split(":", 1)[1].strip().strip('"'), "muletilla": ""}
        clase = t.strip().upper()
        if clase.startswith("CONSULTA"):
            return {"respuesta": "", "muletilla": "consulta"}
        if clase.startswith("NEUTRA"):
            return {"respuesta": "", "muletilla": "neutra"}
    except Exception:
        pass
    return {"respuesta": "", "muletilla": ""}


def responder_rapido(sesion: str, mensaje: str, respuesta: str) -> dict:
    """Cierra el turno corto: guarda el intercambio en el hilo para que la conversación
    siga siendo coherente aunque no haya pasado por Sonnet."""
    memoria.init()
    memoria.guardar_mensaje(sesion, "usuario", mensaje)
    memoria.guardar_mensaje(sesion, "jarvis", respuesta)
    return {"texto": respuesta, "acciones": [], "uso": {}}


# --- el ciclo de conversación ------------------------------------------------

def responder(sesion: str, mensaje: str, forzar_proveedor: str | None = None,
              al_texto=None, cancelado=None) -> dict:
    """Un turno completo: guarda, pregunta al modelo, ejecuta herramientas, devuelve.

    Si se pasa `al_texto`, se le van entregando los trozos según el modelo escribe, para
    que el navegador pueda empezar a leer en alto la primera frase sin esperar al final
    (lo que se tarda en contestar lo marca la longitud de la respuesta).

    `cancelado()` dice si el usuario ha cortado a Jarvis. Se mira antes de EJECUTAR nada y
    antes de guardar: sin esto, cortarle a media frase mientras te dicta el formulario
    escribía igualmente en la hoja los valores que había entendido mal, y dejaba en la
    memoria una respuesta que el usuario nunca llegó a oír. El corte fino (dejar de generar) lo
    hace `al_texto` lanzando `Cancelado` desde dentro del stream."""
    memoria.init()
    memoria.guardar_mensaje(sesion, "usuario", mensaje)

    sistema = personalidad.sistema(briefing.generar(sesion), memoria.hechos_relevantes())
    prov = proveedor.obtener(forzar_proveedor)

    # El hilo ya incluye el mensaje recién guardado. Cada cosa que dijo él va con la hora
    # delante: sin eso el modelo ve una lista plana y no puede ordenar los planes que le
    # cuenta ("ahora curro y luego alemán"). Solo en los suyos, no en los de Jarvis: si
    # se los marcáramos también, acabaría copiando el formato en lo que responde.
    mensajes = [
        {"role": "user" if m["rol"] == "usuario" else "assistant",
         "content": f"[{_hhmm(m.get('ts'))}] {m['texto']}" if m["rol"] == "usuario"
                    and _hhmm(m.get("ts")) else m["texto"]}
        for m in memoria.hilo_reciente(sesion)
    ]

    acciones, texto = [], ""
    uso = {"in": 0, "out": 0, "cache_read": 0, "cache_write": 0}

    # Copia de lo que de verdad ha SALIDO hacia el usuario, trozo a trozo. Si le corta, es lo
    # único que se sabe con certeza que llegó a oír, y es lo que se guarda en la memoria
    # (ver el final de la función).
    emitido: list[str] = []
    guardado_parcial = False

    def _guardar_interrumpido():
        """Guarda lo que el usuario alcanzó a oír antes de cortar.

        Antes no se guardaba NADA, con el argumento de que media respuesta es peor que
        ninguna porque el modelo la leería como dicha. Ese argumento da por hecho que si
        el usuario corta es porque la respuesta iba mal, y el caso normal resultó ser el
        contrario: **le contesta a media frase**, que es justo lo que busca el modo
        conversación. Al borrarla, la pregunta de Jarvis desaparecía del hilo y el turno
        siguiente se quedaba sin pie. Pasó el 2026-09-12: le preguntó a qué valor le
        cambiaba la energía, el usuario dijo "a 7", y contestó "7 qué, tío".

        Se guarda lo emitido CON la marca de que se cortó ahí. Es más cierto que las dos
        alternativas: ni se pierde el contexto, ni el modelo cree que lo dijo entero.
        """
        nonlocal guardado_parcial
        if guardado_parcial:
            return
        guardado_parcial = True
        parcial = "".join(emitido).strip()
        if parcial:
            memoria.guardar_mensaje(sesion, "jarvis", f"{parcial} […te cortó aquí]")

    def _emitir(trozo: str):
        emitido.append(trozo)
        if al_texto:
            # La cancelación entra por aquí: `al_texto` lanza `Cancelado` desde dentro del
            # stream. Es el único sitio donde se sabe qué se llegó a emitir, así que el
            # guardado va aquí y no en el manejador de arriba.
            try:
                al_texto(trozo)
            except Cancelado:
                _guardar_interrumpido()
                raise

    for _ in range(MAX_VUELTAS):
        # Ollama y el proveedor falso no tienen streaming: se emite su texto de una vez,
        # así el frontend funciona igual con cualquiera de los tres.
        if al_texto and hasattr(prov, "responder_stream"):
            r = prov.responder_stream(sistema, mensajes, HERRAMIENTAS, _emitir)
        else:
            r = prov.responder(sistema, mensajes, HERRAMIENTAS)
            if al_texto and r.texto:
                _emitir(r.texto)
        for k in uso:
            uso[k] += r.uso.get(k, 0)
        if r.texto:
            texto = (texto + "\n" + r.texto).strip() if texto else r.texto

        if not r.llamadas:
            break

        # Las de UI se acumulan para el navegador; las de lectura se ejecutan aquí.
        lecturas = []
        for ll in r.llamadas:
            if ll.nombre in NOMBRES_UI:
                acciones.append({"tipo": ll.nombre, **ll.args})
            else:
                lecturas.append(ll)

        # Acción de UI y ni una palabra: el modelo suele emitir `abrir_panel` a secas.
        # Si cortáramos aquí, el usuario vería abrirse el panel y a Jarvis mudo (ni burbuja ni
        # voz). Se le confirma que ya está hecho para que dé UNA vuelta más y lo comente.
        if not lecturas and not texto:
            mensajes.append({"role": "assistant", "content": r.texto or ""})
            hechas = ", ".join(a["tipo"] for a in acciones) or "ninguna"
            mensajes.append({
                "role": "user",
                "content": f"[hecho: {hechas}. El panel ya está abierto en su pantalla. "
                           f"Comenta ahora lo que ve, en una o dos frases. No vuelvas a "
                           f"llamar a la herramienta.]",
            })
            continue

        if not lecturas:
            break

        # Última puerta antes de tocar nada del usuario. Si ya le ha cortado, no hay a quién
        # contestar y aquí dentro hay escrituras en su hoja (`guardar_pm`…).
        if cancelado and cancelado():
            _guardar_interrumpido()
            raise Cancelado()

        mensajes.append({"role": "assistant", "content": r.texto or ""})
        for ll in lecturas:
            args = json.dumps(ll.args, ensure_ascii=False)
            mensajes.append({
                "role": "user",
                "content": f"[resultado de {ll.nombre}({args})]: {_ejecutar_backend(ll, sesion)}",
            })

    # Al pedirle que comente una acción de UI, a veces vuelve a llamar a la herramienta
    # en esa vuelta extra y el panel se abriría dos veces. Se quitan las repetidas,
    # conservando el orden (un tour guiado sí puede abrir varios paneles distintos).
    vistas, unicas = set(), []
    for a in acciones:
        clave = json.dumps(a, sort_keys=True, ensure_ascii=False)
        if clave not in vistas:
            vistas.add(clave)
            unicas.append(a)

    # Si le cortó por el camino, se guarda LO QUE LLEGÓ A OÍR, marcado (ver
    # `_guardar_interrumpido`). No guardar nada dejaba el hilo cojo justo cuando el usuario le
    # responde a media frase, que es el uso normal del modo conversación.
    if cancelado and cancelado():
        _guardar_interrumpido()
        raise Cancelado()

    if texto:
        memoria.guardar_mensaje(sesion, "jarvis", texto)
    return {"texto": texto, "acciones": unicas, "uso": uso}
