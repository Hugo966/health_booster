"""Parte de estado — convierte la hoja en un párrafo que el modelo entiende.

Dos criterios de diseño que no son negociables:

  1. **Cada métrica va con su antigüedad.** Intervals rellena HRV/sueño/FC horas
     (a veces días) después que los formularios, así que la última fila del hub
     suele estar medio vacía. Si el briefing cogiera la última fila sin más,
     Jarvis diría "no sé nada de tu HRV" cada mañana; y si cogiera el último
     valor sin decir de cuándo es, opinaría sobre un dato de hace una semana
     como si fuera de hoy. Ambas cosas destruyen la confianza, así que se
     reporta valor + fecha + días, y se marca lo viejo como OBSOLETO.

  2. **Los umbrales replican los del frontend.** Si el briefing y el panel no
     coinciden, Jarvis contradice lo que el usuario ve en pantalla. Los de readiness
     salen de `readinessBand` en lib/theme.ts (<40 COOKED, 40-65 CAUTION,
     >65 READY) y las bandas de carga son percentiles del histórico propio,
     igual que en LoadPanel.
"""
import sys
from datetime import date, datetime
from pathlib import Path

import memoria
from sheets import fetch_all

# La raíz del proyecto en el path: el backend arranca con cwd en dashboard/backend, así
# que `entreno_pipeline` (que vive en la raíz) no se encuentra solo. Se hace aquí de forma
# explícita y no confiando en que otro módulo lo haya hecho antes.
_RAIZ = str(Path(__file__).resolve().parents[2])
if _RAIZ not in sys.path:
    sys.path.insert(0, _RAIZ)
import entreno_pipeline  # noqa: E402
import personalidad  # noqa: E402

OBJETIVO_SUENO_H = 7.5
# Días de la ventana de carga. Es el mismo 7 que usan `sRPE_series_7d` en el pipeline y
# `VENTANA` en LoadPanel.tsx: si se cambia, hay que cambiarlo en los tres.
VENTANA_CARGA_D = 7
# A partir de cuántos días un dato deja de valer como "ahora mismo". Es por
# métrica porque no todas envejecen igual: el HRV es diario y a los 3 días ya no
# dice nada del presente, pero el usuario se pesa ~una vez por semana, así que un peso
# de hace 4 días es perfectamente normal y marcarlo sería un falso positivo.
DIAS_OBSOLETO = {"peso": 10, "_defecto": 2}


def _num(v):
    """La hoja devuelve '' en los huecos, nunca null. Equivale a num() del front."""
    if v is None or v == "":
        return None
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def _serie(dd, col):
    """[(fecha, valor)] con solo las filas que tienen dato, en orden."""
    out = []
    for r in dd:
        v = _num(r.get(col))
        if v is not None:
            out.append((str(r.get("fecha", "")), v))
    return out


def _dias_desde(fecha_iso: str) -> int:
    try:
        return (date.today() - datetime.fromisoformat(fecha_iso).date()).days
    except ValueError:
        return 999


def _ultimo(dd, col):
    """(valor, fecha, dias) del dato más reciente, o None si nunca hubo."""
    s = _serie(dd, col)
    if not s:
        return None
    f, v = s[-1]
    return v, f, _dias_desde(f)


def _media(vals):
    return sum(vals) / len(vals) if vals else None


def _tendencia(dd, col, ventana=7):
    """Media de la última ventana menos la de la anterior. None si no hay datos."""
    s = [v for _, v in _serie(dd, col)]
    if len(s) < ventana + 2:
        return None
    act, prev = s[-ventana:], s[-2 * ventana : -ventana]
    if not prev:
        return None
    return _media(act) - _media(prev)


def _flecha(delta, umbral=0.0):
    if delta is None:
        return ""
    if delta > umbral:
        return f" (↗ +{delta:.1f} vs semana anterior)"
    if delta < -umbral:
        return f" (↘ {delta:.1f} vs semana anterior)"
    return " (estable)"


def _percentil(vals, p):
    if not vals:
        return None
    s = sorted(vals)
    if len(s) == 1:
        return s[0]
    i = p * (len(s) - 1)
    lo, hi = int(i), min(int(i) + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (i - lo)


def _banda_readiness(v):
    if v < 40:
        return "COOKED"
    if v <= 65:
        return "CAUTION"
    return "READY"


def _banda_pulsera(v):
    """Los cortes de las puntuaciones de la PULSERA, que no son los del readiness viejo.

    Espejo de `bandaPulsera` en lib/theme.ts: 50 es SU normalidad, no un aprobado raspado,
    porque la fórmula las centra ahí (RM-26). Con los cortes del viejo (40/65), la mitad de
    sus días saldrían en ámbar siendo días corrientes — y entonces Jarvis diría que está
    tocado un día normal, contradiciendo al panel. EP-004: si se mueven allí, se mueven aquí.
    """
    if v < 30:
        return "BAJO"
    if v <= 70:
        return "NORMAL"
    return "ALTO"


def _pendiente(pts):
    """kg/semana por mínimos cuadrados sobre (días, kg). `None` si no se puede."""
    if len(pts) < 3:
        return None
    n = len(pts)
    mx = sum(p[0] for p in pts) / n
    my = sum(p[1] for p in pts) / n
    num = sum((x - mx) * (y - my) for x, y in pts)
    den = sum((x - mx) ** 2 for x, _ in pts)
    if den == 0:
        return None
    return num / den * 7  # kg/día -> kg/semana


def _pesadas(peso_rows):
    """(días desde hoy en negativo, kg), en orden, descartando lo ilegible."""
    pts = []
    for r in peso_rows:
        v = _num(r.get("peso_kg"))
        f = str(r.get("fecha", ""))
        if v is not None and f:
            pts.append((-_dias_desde(f), v))
    return sorted(pts)


def _ritmos_peso(peso_rows) -> dict:
    """El ritmo en las MISMAS ventanas que enseña el panel: últimas 4, 6 y 12 pesadas, e
    histórico.

    Por PESADAS y no por días, que es como lo hace `WeightTrend`: se pesa una vez por
    semana, así que "últimas 12 pesadas" es una ventana estable y "últimos 84 días" se
    queda en nada si estuvo un mes sin pesarse. El parte daba un solo número sobre 42
    días, o sea ni el mismo valor ni la misma pregunta que la pantalla.
    """
    pts = _pesadas(peso_rows)
    salida = {}
    for etiqueta, n in (("4", 4), ("6", 6), ("12", 12), ("histórico", None)):
        r = _pendiente(pts if n is None else pts[-n:])
        if r is not None:
            salida[etiqueta] = r
    return salida


def _ritmo_peso(peso_rows, dias=42):
    """kg/semana de las últimas `dias`. Se mantiene para la línea corta del parte."""
    return _pendiente([p for p in _pesadas(peso_rows) if -p[0] <= dias])


def _obsoleto(dato, clave="_defecto") -> bool:
    return dato is not None and dato[2] > DIAS_OBSOLETO.get(clave, DIAS_OBSOLETO["_defecto"])


def _linea(nombre, dato, unidad="", extra="", clave="_defecto"):
    """Formatea una métrica marcando la antigüedad si el dato ya no es de ahora."""
    if dato is None:
        return f"- {nombre}: sin datos"
    v, f, d = dato
    val = f"{v:g}{unidad}"
    if d == 0:
        cuando = "hoy"
    elif d == 1:
        cuando = "ayer"
    else:
        cuando = f"{f}, hace {d} días"
    marca = "  [OBSOLETO]" if _obsoleto(dato, clave) else ""
    return f"- {nombre}: {val} ({cuando}){extra}{marca}"


def _linea_ultima_visita(sesion: str | None) -> str | None:
    """Cuánto hace que no habla con Jarvis. `None` si es hoy mismo o es la primera vez.

    Va en el parte y no en el prompt porque caduca cada día, que es la regla de la casa.
    Sin esto, desde dentro no hay diferencia entre volver después de comer y volver
    después de una semana: el hilo es diario, así que al día siguiente está vacío igual.
    """
    if not sesion:
        return None
    v = memoria.ultima_visita(sesion)
    if not v or v["dias"] < 1:
        return None
    cuando = personalidad.fecha_larga(v["fecha"])
    cuanto = "ayer" if v["dias"] == 1 else f"hace {v['dias']} días"
    return f"- Última vez que hablasteis: {cuando} ({cuanto})."


def generar(sesion: str | None = None) -> str:
    """El parte que se inyecta en cada conversación.

    `sesion` es la de AHORA: hace falta para saber cuándo fue la vez anterior.
    """
    data = fetch_all()
    dd = data.get("derived_diario", [])
    if not dd:
        return "No hay datos disponibles ahora mismo."

    # Esto lo LEE el modelo, así que lleva el nombre de verdad (ver personalidad.USUARIO)
    # y no "el usuario": es la cabecera de todo lo que sabe de él hoy.
    partes = [f"Parte de estado — {personalidad.USUARIO}, {date.today().isoformat()}", ""]

    # Las DOS puntuaciones de la pulsera, y el readiness viejo al lado (RM-26/RM-27).
    # Van las dos y por separado a propósito: NO están correlacionadas (r = +0,15 en su
    # histórico), así que una no sustituye a la otra ni se pueden promediar. Y van con lo
    # que significan, porque "recuperación 30" un día que se encuentra bien no es un fallo:
    # sin decirlo, Jarvis concluiría que está hecho polvo cuando él dirá que está perfecto.
    d = _ultimo(dd, "descanso")
    if d:
        partes.append(_linea(
            "Descanso (sueño)", d, "",
            f" — {_banda_pulsera(d[0])}{_flecha(_tendencia(dd, 'descanso'), 1.0)}"
            " · de su sueño frente a su línea base; es lo que mejor predice cómo se"
            " encontrará HOY"))
    rec = _ultimo(dd, "recuperacion")
    if rec:
        partes.append(_linea(
            "Recuperación (HRV+FC)", rec, "",
            f" — {_banda_pulsera(rec[0])}{_flecha(_tendencia(dd, 'recuperacion'), 1.0)}"
            " · su estado autonómico. Detecta el alcohol y la carga acumulada, cosas que él"
            " NO nota: que esté baja un día que dice encontrarse bien no es una"
            " contradicción, no le lleves la contraria con esto"))
    r = _ultimo(dd, "readiness")
    extra = ""
    if r:
        extra = (f" — {_banda_readiness(r[0])}{_flecha(_tendencia(dd, 'readiness'), 1.0)}"
                 " · el de los formularios, que son opcionales: si falta, no pasa nada")
    partes.append(_linea("Readiness subjetivo", r, "", extra))

    # Lo primero que hay que saber de una conversación es cuánto hace de la anterior.
    visita = _linea_ultima_visita(sesion)
    if visita:
        partes.insert(2, visita)

    # HRV, con su rango habitual para que "68" signifique algo
    hrv = _ultimo(dd, "hrv_rmssd")
    extra = ""
    hist = [v for _, v in _serie(dd, "hrv_rmssd")][-60:]
    if hrv and len(hist) >= 10:
        m = _media(hist)
        sd = (sum((x - m) ** 2 for x in hist) / len(hist)) ** 0.5
        dentro = "dentro de" if abs(hrv[0] - m) <= sd else "fuera de"
        extra = f" — {dentro} su rango normal ({m - sd:.0f}-{m + sd:.0f} ms)"
    partes.append(_linea("HRV", hrv, " ms", extra))

    # FC en reposo: se ingiere desde el principio pero no se pintaba en ningún panel ni
    # se le pasaba a Jarvis. Va justo detrás del HRV porque son pareja: cuando las dos se
    # mueven el mismo día en direcciones opuestas (HRV abajo, pulso arriba) la señal es
    # mucho más fiable que cualquiera de las dos por separado.
    fc = _ultimo(dd, "fc_reposo")
    extra = ""
    histfc = [v for _, v in _serie(dd, "fc_reposo")][-60:]
    if fc and len(histfc) >= 10:
        m = _media(histfc)
        d = fc[0] - m
        comp = ("por encima de" if d > 1 else "por debajo de" if d < -1 else "en")
        extra = f" — {comp} su media de {m:.0f} ppm"
        # Pulso alto + HRV bajo el mismo día es la combinación que de verdad importa.
        if hrv and histfc and len(hist) >= 10 and d > 2 and hrv[0] < _media(hist):
            extra += ". OJO: pulso por encima de su media Y HRV por debajo el mismo día"
    partes.append(_linea("FC en reposo", fc, " ppm", extra))

    # Sueño: lo que importa es la media reciente contra el objetivo
    sue = _ultimo(dd, "sueno_horas")
    ult7 = [v for _, v in _serie(dd, "sueno_horas")][-7:]
    extra = ""
    if ult7:
        m = _media(ult7)
        comp = "por debajo de" if m < OBJETIVO_SUENO_H else "por encima de"
        extra = f" — media 7d {m:.1f} h, {comp} su objetivo de {OBJETIVO_SUENO_H} h"
    partes.append(_linea("Sueño", sue, " h", extra))

    # Score de sueño del reloj (0-100). Estaba ingerido y sin usar en ningún sitio. Es la
    # otra mitad del sueño: las horas dicen CUÁNTO durmió y esto QUÉ TAL, así que sin él
    # no se distingue una noche corta buena de una corta y mala.
    sc = _ultimo(dd, "sueno_score")
    extra = ""
    histsc = [v for _, v in _serie(dd, "sueno_score")][-30:]
    if sc and len(histsc) >= 10:
        extra = f" — su media de 30 días es {_media(histsc):.0f}"
    partes.append(_linea("Score de sueño (reloj, 0-100)", sc, "", extra))

    cal = _ultimo(dd, "sueno_calidad")
    partes.append(_linea("Calidad de sueño (percibida, 1-9: 5 normal, 9 mejor)", cal))

    # Cafeína: va pegada al sueño a propósito. Se apunta el día que se la toma (PM), así
    # que el sello de fecha de `_linea` —"(ayer)"— es lo que deja ver sin explicar nada
    # que la cafeína de ayer es la que le tocó la noche. Y la HORA pesa más que los mg: 300
    # a las nueve de la mañana no es lo mismo que 300 a las siete de la tarde. Si no hay
    # número apuntado no se pinta la línea, para no ensuciar el parte con un "sin datos"
    # de algo que él no persigue.
    caf = _ultimo(dd, "cafeina_hoy_mg")
    if caf:
        hora = next((str(r.get("cafeina_hoy_hora") or "")
                     for r in dd if str(r.get("fecha", "")) == caf[1]), "")
        extra = f" — la última, a las {hora}" if ":" in hora else ""
        partes.append(_linea("Cafeína", caf, " mg", extra))

    # Peso: se coge el MÁS RECIENTE de las dos fuentes, no el de derived_diario a secas.
    # La tabla `peso` se alimenta aparte y suele ir por delante: si el pipeline lleva días
    # sin correr, derived_diario tiene un peso viejo —no vacío— y antes ganaba igual, así
    # que Jarvis daba por última una pesada de hace semanas que el panel ya mostraba.
    peso = _ultimo(dd, "peso_kg")
    pr = [r for r in data.get("peso", []) if _num(r.get("peso_kg")) is not None]
    if pr:
        f = str(pr[-1].get("fecha", ""))
        suelto = (_num(pr[-1]["peso_kg"]), f, _dias_desde(f))
        if peso is None or f > peso[1]:  # fechas ISO: comparar como texto vale
            peso = suelto
    ritmo = _ritmo_peso(data.get("peso", []))
    extra = f" — {ritmo:+.2f} kg/semana (últimas 6 sem)" if ritmo is not None else ""
    partes.append(_linea("Peso", peso, " kg", extra, clave="peso"))

    # Las mismas cuatro ventanas que los tiles del panel de Peso. Antes el parte daba una
    # sola y sobre otra base, así que si el usuario comentaba "llevo doce semanas
    # subiendo" Jarvis no tenía con qué responder: veía MENOS que la pantalla.
    ritmos = _ritmos_peso(data.get("peso", []))
    if ritmos:
        detalle = " · ".join(
            (f"{k} pesadas: {v:+.2f}" if k.isdigit() else f"{k}: {v:+.2f}")
            for k, v in ritmos.items())
        partes.append(f"  Ritmo por ventana, como en el panel (kg/semana) — {detalle}")

    # Carga: sRPE de 7 días contra los percentiles de su propio histórico.
    # `sRPE_series_7d` (RPE de sesión × series) sale de la MISMA columna que pinta el panel
    # de Carga. `sRPE_duracion_7d` (rpd × duración) queda de respaldo para el histórico anterior a
    # que existiera la columna.
    # OJO con comparar este número con el del panel: la fórmula es la misma, pero la fecha
    # de referencia no. Aquí se ancla a HOY (la carga aguda decae con el descanso, que es lo
    # correcto), mientras que el panel ancla a la última sesión. Tras unos días de descanso
    # los dos números difieren mucho y AMBOS son ciertos. No se "arregla" igualándolos: lo
    # que engaña de verdad son las sesiones que aún no cuentan, y de eso avisa el bloque de
    # abajo.
    col = "sRPE_series_7d" if _ultimo(dd, "sRPE_series_7d") else "sRPE_duracion_7d"
    srpe = _ultimo(dd, col)
    hist_srpe = [v for _, v in _serie(dd, col)]
    extra = ""
    if srpe and len(hist_srpe) >= 5:
        p33, p67 = _percentil(hist_srpe, 0.33), _percentil(hist_srpe, 0.67)
        nivel = "baja" if srpe[0] < p33 else ("alta" if srpe[0] > p67 else "normal")
        extra = f" — carga {nivel} para él"
    partes.append(_linea("Carga sRPE 7 días", srpe, "", extra))

    # El MISMO número que pinta el panel de Carga, cuando no coincide con el de arriba.
    # Los dos son ciertos —uno ancla a hoy y el otro al último entreno—, pero Jarvis solo
    # veía el suyo: cuando el usuario le decía "pues yo veo 622", contestaba "puede ser" y
    # se quedaba tan ancho. Teniendo los dos puede explicar la diferencia, que es lo que
    # se le pide.
    ult_sesion = max((str(x.get("fecha", ""))[:10]
                      for x in data.get("entreno_sesion", []) if x.get("fecha")), default=None)
    if ult_sesion and srpe:
        en_panel = next((_num(r.get(col)) for r in dd
                         if str(r.get("fecha", ""))[:10] == ult_sesion), None)
        if en_panel is not None and round(en_panel) != round(srpe[0]):
            partes.append(
                f"  (El panel de Carga enseña {en_panel:g}: es la misma cuenta pero cerrada "
                f"en su último entreno, el {ult_sesion}, no hoy. La de arriba va bajando "
                "con cada día de descanso. Si te dice que ve otro número, es ESTE, y los dos "
                "son correctos: explícaselo en vez de darle la razón sin más.)")

    # Sesiones recientes que NO están contadas en esa cifra. El sRPE necesita el RPE de
    # sesión del formulario PM, y ese formulario puede tardar días en llegar: mientras tanto
    # una sesión dura y reciente no entra en la ventana, y el parte dice "carga baja" justo
    # el día después de ella. Sin este aviso Jarvis concluye lo contrario de lo que pasa.
    # Entrenos sin RPE de sesión. Se pregunta a `huecos`, que lee la pestaña ORIGEN
    # (`wellness_pm`), y NO a derived_diario: esa columna solo se rellena cuando corre el
    # pipeline, así que un RPE puesto después de la última pasada se veía como ausente y
    # Jarvis reclamaba un formulario que el usuario ya había rellenado.
    try:
        import huecos
        sin_rpe = huecos.estado(dias=VENTANA_CARGA_D)["fuentes"]["rpe"]["faltan"]
    except Exception:
        sin_rpe = []
    if sin_rpe:
        partes.append(
            f"  AVISO: esa carga NO incluye {len(sin_rpe)} entreno(s) de los últimos "
            f"{VENTANA_CARGA_D} días ({', '.join(sin_rpe)}): no tienen RPE de sesión "
            "en NINGUNA de sus dos fuentes, ni el Excel del entrenador ni el formulario PM. "
            "La carga real es MAYOR que ese número, así que no concluyas que va descargado. "
            "Puedes rellenárselo tú con `guardar_pm` si te dice qué tal fue la sesión."
        )

    # Formularios pendientes. Se calcula contra las pestañas ORIGEN (huecos.estado), no
    # contra derived_diario: un día sin ningún dato no tiene fila ahí, así que los huecos
    # de verdad serían invisibles.
    try:
        import huecos
        est = huecos.estado(dias=7)
        # Los formularios AM y PM ya NO salen aquí (RM-22, 2026-12-18): son un extra, y
        # este bloque iba en el parte de CADA mensaje, así que lo primero que hacía la app
        # al abrirse era enumerarle lo que no había hecho. Jarvis los sigue sabiendo
        # rellenar si se los cuenta (`guardar_am` / `guardar_pm`); lo que se quita es que
        # los saque él. La carga ya no depende de ellos: viene del Excel (RM-21).
        # LA PESADA SÍ se sigue pidiendo, y no es una excepción caprichosa: es el único dato
        # que no mide ningún aparato, así que sin ella el panel de peso se queda sin sus
        # cuatro ventanas de ritmo y no hay de dónde sacarla después.
        if est["fuentes"]["peso"]["estado"] == "falta":
            partes.append("")
            partes.append(f"PESADA PENDIENTE: {est['fuentes']['peso']['detalle'].lower()}. "
                          "Puedes apuntársela tú con `guardar_peso` si te la dice. Una vez "
                          "y sin dar la brasa.")
    except Exception:
        pass  # que un fallo leyendo huecos no deje a Jarvis sin parte de estado

    # Una pestaña del plan que no se pudo enrutar. No es un hueco del usuario —él no tiene
    # nada que rellenar—, es una pregunta que hay que hacerle: sin la semana, los
    # ejercicios de esas sesiones se quedan sin nombre. Va en el parte y no en el panel
    # porque lo que hace falta es que ALGUIEN se lo pregunte, y ese es Jarvis.
    try:
        import plan_pestanas
        sin_enrutar = plan_pestanas.pendientes()
    except Exception:
        sin_enrutar = []   # que esto no deje a Jarvis sin parte
    if sin_enrutar:
        partes.append("")
        partes.append("HAY QUE PREGUNTARLE POR EL PLAN:")
        for t in sin_enrutar:
            partes.append(f"- La pestaña '{t}' del Excel del entrenador no dice de qué "
                          "semana es, así que sus sesiones entran sin nombre de ejercicio.")
        partes.append("  Pregúntale de qué PLAN, BLOQUE y SEMANA es (los números que "
                      "escribe él en su keep) y guárdalo con `enrutar_pestana`. Una vez, "
                      "cuando venga a cuento. No te inventes los números.")

    # El tiempo. Va con los datos del día y no al final porque es contexto de AHORA, no
    # una métrica suya: sirve para que no le diga de salir a andar con la que está
    # cayendo. Si falla el servicio o no hay ubicación puesta, no se pinta la línea.
    try:
        import meteo
        linea_tiempo = meteo.frase()
    except Exception:
        linea_tiempo = None
    if linea_tiempo:
        partes.append(linea_tiempo)

    mol = _ultimo(dd, "molestias_nivel")
    partes.append(_linea("Molestias (0-9: 0 nada, 9 máximo)", mol))
    ene = _ultimo(dd, "energia")
    partes.append(_linea("Energía (1-9: 5 normal, 9 mejor)", ene))

    # Momento del plan: de dónde viene y dónde está
    ses = [r for r in data.get("entreno_sesion", []) if r.get("bloque") not in ("", None)]
    if ses:
        u = ses[-1]
        # El nombre de la etapa sale del enrutado del plan, no de aquí: "bloque 2" no
        # significa nada para el usuario, que la llama Build. Antes esto estaba escrito a mano
        # en el prompt y se quedaba viejo — en septiembre Jarvis seguía diciendo que
        # estaba en offseason.
        etapa = entreno_pipeline.nombre_etapa(u.get("plani"), u.get("bloque"))
        # Cuántas semanas lleva ya en esta etapa: sitúa el "semana 2" sin inventarse
        # cuántas tiene en total, que eso solo lo sabe el plan del entrenador.
        mismas = {str(r.get("semana")) for r in ses
                  if str(r.get("bloque")) == str(u.get("bloque"))
                  and str(r.get("plani")) == str(u.get("plani"))}
        como = f"{etapa}" if etapa else f"bloque {u.get('bloque')}"
        linea = (
            f"- Momento del plan: {como} (plan {u.get('plani')}, bloque "
            f"{u.get('bloque')}), semana {u.get('semana')} — lleva {len(mismas)} "
            f"semana(s) en esta etapa"
            f"\n- Último entreno registrado: {u.get('fecha')}"
        )
        # Cómo FUE la sesión, no solo cuándo. Los agregados (volumen, series) bajan cuando
        # algo se tuerce, pero no dicen por qué, así que Jarvis daba por normal una sesión
        # en la que el usuario falló series o no pudo ni valorar el esfuerzo. Estas dos marcas
        # vienen del keep: `peso x0` -> falló la repe, `0x0` o ejercicio sin apuntar ->
        # no lo hizo, `@?`/`RIR?` -> no pudo valorar (dolor, lesión, prisa). Son lo único
        # que distingue una sesión mala de una sesión corta.
        marcas = []
        nf, nsi = _num(u.get("n_fallos_total")), _num(u.get("n_sin_intensidad_total"))
        if nf:
            marcas.append(f"{nf:g} series falladas (0 repes)")
        if nsi:
            marcas.append(f"{nsi:g} series sin poder valorar el esfuerzo (@?)")
        if marcas:
            linea += " — " + ", ".join(marcas)
        # Los ejercicios que no hizo, por su nombre. Si el motivo no está ya en las notas
        # de ese día (las tienes más abajo), ESO es lo que hay que preguntarle.
        nohech = str(u.get("no_hechos", "") or "").strip()
        if nohech:
            linea += f"\n- Ejercicios que NO hizo ese día: {nohech}"
        partes.append(linea)

    # Notas de los formularios AM/PM: texto libre del usuario (cómo se sintió, lesiones,
    # vida, contexto…). Dan mucha información que los números no capturan, así que se le
    # pasan a Jarvis. Solo las que tienen algo escrito, las más recientes.
    notas = []
    for row in dd:
        f = str(row.get("fecha", ""))
        # El dolor de la sesión está DUPLICADO a propósito: el usuario lo escribe en el keep al
        # acabar de entrenar (`dolor_sesion_keep`) y más tarde copia el mismo texto al campo
        # "dolor de entreno" del formulario PM (`dolor_sesion_nota`). Pasarle los dos haría
        # que Jarvis leyera un único episodio como dos, así que el del keep entra solo
        # mientras el del formulario siga vacío: cubre la ventana entre entrenar y
        # rellenarlo, y desaparece en cuanto llega el bueno.
        campos = [("notas_am", "AM"), ("notas_pm", "PM"), ("dolor_sesion_nota", "dolor")]
        if not str(row.get("dolor_sesion_nota", "") or "").strip():
            campos.append(("dolor_sesion_keep", "dolor (del keep, aún sin pasar al form)"))
        trozos = [
            f"{etq}: {v.strip()}"
            for campo, etq in campos
            for v in [str(row.get(campo, "") or "")]
            if v.strip()
        ]
        if trozos:
            notas.append(f"- {f} · " + " · ".join(trozos))
    if notas:
        partes += ["", "Sus notas recientes (texto libre de sus formularios):"] + notas[-8:]

    # Aviso de frescura, para que no opine sobre datos viejos como si fueran de hoy
    viejos = [
        n
        for n, d, k in [
            ("HRV", hrv, "_defecto"),
            ("sueño", sue, "_defecto"),
            ("peso", peso, "peso"),
            ("readiness", r, "_defecto"),
        ]
        if _obsoleto(d, k)
    ]
    if viejos:
        partes += [
            "",
            f"AVISO: {', '.join(viejos)} llevan días sin actualizarse. No hables de "
            "esos valores como si fueran de hoy; si vienen a cuento, comenta que "
            "están desactualizados (el reloj puede llevar días sin sincronizar).",
        ]

    return "\n".join(partes)


if __name__ == "__main__":
    print(generar())
