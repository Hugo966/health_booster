#!/usr/bin/env python3
"""
status_pipeline.py — Consolidador del dashboard de estado personal.

Une las 5 fuentes y las escribe en la hoja hub (Health_booster_data):
  1. Intervals.icu  -> pestaña `objetivo` (HRV rMSSD, FC reposo, sueño, pasos)
                       + duraciones de sesión (para sRPE)
  2. Keep + Excel    -> `entreno_sets` (vía entreno_pipeline) + `entreno_sesion`
  3. Hub (gspread)   -> lee `wellness_am`, `wellness_pm`, `peso`
  4. entreno_sesion  -> `rm1` (mejor e1RM por semana, derivado)
  5. Consolidación   -> `derived_diario` (readiness, sRPE, lags, ACWR, delta_am_pm)

Solo ESCRIBE en: objetivo, entreno_sets, entreno_sesion, rm1, derived_diario.
NUNCA toca wellness_am / wellness_pm / peso (esas las llenan los Forms / tú).

Credenciales: se leen de un .env (ver .env.example). No hay secretos en el código.
Uso:
    pip install -r requirements.txt
    python3 status_pipeline.py            # últimos 120 días
    python3 status_pipeline.py --since 2026-06-01
"""
import os, re, sys, time, argparse, datetime as dt
import requests
import pandas as pd
import numpy as np
from dotenv import load_dotenv
from google.oauth2.service_account import Credentials
import gspread

import entreno_pipeline as ep   # el parser que ya validamos

# La consola de Windows va en cp1252 y los símbolos de los mensajes (✓, …) la revientan
# con UnicodeEncodeError. No es cosmético: petaba en el print del PRIMER write_tab, así
# que las 4 pestañas siguientes —derived_diario incluida— no llegaban a escribirse y los
# datos se quedaban congelados sin más aviso que un traceback al final.
try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

load_dotenv()
API_KEY  = os.getenv("INTERVALS_API_KEY")
ATHLETE  = os.getenv("INTERVALS_ATHLETE_ID")
SA_JSON  = os.getenv("GOOGLE_SA_JSON")
SHEET_ID = os.getenv("SHEET_ID")
KEEP_TXT = os.getenv("KEEP_TXT")
DRIVE_EXCEL_ID = os.getenv("DRIVE_EXCEL_ID")   # Hoja de Google "el usuario the GOAT" (plan de entreno)
INTERVALS = "https://intervals.icu/api/v1"

# ----------------------------------------------------------------------------
# 1. INTERVALS
# ----------------------------------------------------------------------------
def intervals_get(path, params=None):
    r = requests.get(f"{INTERVALS}{path}", params=params, auth=("API_KEY", API_KEY), timeout=30)
    r.raise_for_status()
    return r.json()

# POR QUÉ HAY QUE ESPERAR TANTO (y por qué antes "había que ejecutarlo dos veces"):
# Intervals no guarda el HRV al momento — lo va a buscar al proveedor (Zepp) de forma
# PEREZOSA, cuando alguien refresca su web. Una petición a la API dispara esa
# sincronización pero devuelve lo que había: los datos aparecen minutos después. Está
# reportado en su foro (t/hrv-not-available-from-the-api-without-ui-refresh/128220) y
# NO hay endpoint público para forzarla, así que la única vía es esperar y reintentar.
#
# De ahí el presupuesto de ~5 minutos con esperas crecientes: con los 3 intentos de 8 s
# de antes (24 s en total) casi nunca llegaba, y hacía falta una segunda ejecución.
# El refetch es siempre igual o mejor: Intervals solo añade datos, no los borra.
#
# OJO: el HRV del propio día NO llega nunca (va con un día de retraso, es normal). Por
# eso lo que se espera es el de AYER; ver _falta_hrv_de_ayer.
# La primera espera es de UN MINUTO, no de unos segundos: la sincronización de Intervals
# nunca aterriza en 20 s, así que reintentar antes solo gasta peticiones y da un falso
# "sigue sin datos". Mejor esperar de verdad la primera vez y crecer desde ahí.
INTERVALS_REINTENTOS = int(os.getenv("INTERVALS_REINTENTOS", "6"))
INTERVALS_ESPERA_S = int(os.getenv("INTERVALS_ESPERA_S", "60"))        # primera espera
INTERVALS_ESPERA_MAX_S = int(os.getenv("INTERVALS_ESPERA_MAX_S", "300"))  # tope total

def _wellness_once(oldest, newest):
    data = intervals_get(f"/athlete/{ATHLETE}/wellness",
                         {"oldest": oldest, "newest": newest})
    rows = []
    for d in data:
        secs = d.get("sleepSecs")
        rows.append(dict(
            fecha       = d.get("id"),
            hrv_rmssd   = d.get("hrv"),
            fc_reposo   = d.get("restingHR"),
            sueno_horas = round(secs/3600, 2) if secs else None,
            sueno_score = d.get("sleepScore"),
            pasos       = d.get("steps"),
            # Cuándo dice Intervals que tocó esa fila. Es el único dato que distingue
            # "el reloj aún no ha subido la noche" de "nos ha servido una respuesta
            # cacheada": si `updated` es viejo, el dato no existe; si es reciente pero
            # no lo vemos, es que nos han dado caché. Ver _diag() y el aviso de abajo.
            _updated    = d.get("updated"),
        ))
    df = pd.DataFrame(rows)
    if df.empty:
        return df
    return df[df["fecha"].notna()].sort_values("fecha").reset_index(drop=True)

def _falta_hrv_de_ayer(df):
    """True si el día más reciente ANTERIOR a hoy no tiene HRV (debería tenerlo)."""
    if df.empty:
        return False
    prev = df[df["fecha"] < str(dt.date.today())]
    return not prev.empty and pd.isna(prev.iloc[-1]["hrv_rmssd"])

def _diag(df):
    """Resumen de una respuesta de Intervals: hasta dónde llega el HRV y cuándo dice la
    propia API que se tocaron esas filas."""
    if df.empty:
        return "sin filas"
    con = df[df["hrv_rmssd"].notna()]
    ult = con.iloc[-1]["fecha"] if not con.empty else "(ninguna)"
    upd = str(df["_updated"].dropna().max())[:19] if "_updated" in df else "?"
    return f"HRV hasta {ult} | updated más reciente {upd}"


def fetch_objetivo(oldest, newest):
    """Wellness diario: HRV rMSSD, FC reposo, sueño, pasos. Reintenta si Intervals
    aún no ha rellenado el HRV de ayer (ver INTERVALS_REINTENTOS).

    El usuario tiene la sensación de que "siempre hay que ejecutarlo dos veces". Por eso cada
    intento imprime hasta dónde llega el HRV y el `updated` más reciente: si en el primer
    intento el `updated` ya es de hace horas pero el HRV no aparece, es que la API nos
    está sirviendo caché (y entonces habría que atacar eso). Si el `updated` va cambiando
    entre intentos, es el reloj subiendo tarde y no hay nada que arreglar."""
    df = _wellness_once(oldest, newest)
    print(f"   [intervals] intento 1: {_diag(df)}")

    # Esta primera petición es la que dispara la sincronización de Intervals con el
    # proveedor. A partir de aquí solo cabe esperar a que aterrice, con esperas cada vez
    # más largas para no machacar la API (su límite es 2500 peticiones/15 min).
    espera, gastado = INTERVALS_ESPERA_S, 0
    for intento in range(2, INTERVALS_REINTENTOS + 2):
        if not _falta_hrv_de_ayer(df):
            break
        if gastado + espera > INTERVALS_ESPERA_MAX_S:
            break
        ultimo = df[df["fecha"] < str(dt.date.today())].iloc[-1]["fecha"]
        print(f"   (HRV de {ultimo} aún vacío. Su sincronización es perezosa y la "
              f"acabamos de disparar: esperando {espera}s…)")
        time.sleep(espera)
        gastado += espera
        df = _wellness_once(oldest, newest)
        print(f"   [intervals] intento {intento} (t+{gastado}s): {_diag(df)}")
        espera = min(int(espera * 1.6), 120)

    if _falta_hrv_de_ayer(df):
        print(f"   (Tras {gastado}s sigue sin HRV de ayer. Aquí ya no es la caché: el "
              f"reloj no ha subido la noche todavía. Reejecuta más tarde.)")
    return df.drop(columns=["_updated"], errors="ignore")

# Una actividad de Intervals con tiempo 0 = el usuario olvidó registrarla en Zepp: la sesión
# ocurrió, pero llegó sin duración. Asumimos una sesión media (2 h) en vez de un 0, que
# se colaría como carga nula y reventaría el sRPE de ese día (y sus correlaciones). El
# gimnasio no lleva GPS, así que estos ceros son habituales; 2 h es una media razonable.
DURACION_DEFECTO_MIN = 120.0

def fetch_duraciones(oldest, newest):
    """Minutos de entreno por fecha (para sRPE), sumando actividades del día. Las
    actividades con tiempo 0 (registro olvidado) se asumen de DURACION_DEFECTO_MIN,
    pero solo si ese día no hay ninguna otra con duración real (no se suma encima)."""
    try:
        acts = intervals_get(f"/athlete/{ATHLETE}/activities",
                            {"oldest": oldest, "newest": newest})
    except Exception as e:
        print(f"  (aviso) no pude leer actividades: {e}")
        return pd.DataFrame(columns=["fecha", "duracion_min"])
    reales = {}         # fecha -> minutos reales sumados
    solo_cero = set()   # fechas con actividad, pero de tiempo 0
    for a in acts:
        start = (a.get("start_date_local") or "")[:10]
        if not start:
            continue
        secs = a.get("moving_time") or a.get("elapsed_time") or 0
        if secs:
            reales[start] = reales.get(start, 0.0) + secs / 60.0
        else:
            solo_cero.add(start)
    for f in solo_cero:
        reales.setdefault(f, DURACION_DEFECTO_MIN)   # solo si ese día no hubo duración real
    if not reales:
        return pd.DataFrame(columns=["fecha", "duracion_min"])
    return pd.DataFrame(sorted(reales.items()), columns=["fecha", "duracion_min"]).round(1)

# ----------------------------------------------------------------------------
# 2. ENTRENO  (Keep + Excel -> sets -> sesión)
# ----------------------------------------------------------------------------
# El plan de todos los bloques vive en un único archivo de Drive (Hoja de Google
# "el usuario the GOAT"). Se lee la columna A de cada pestaña vía gspread (la exportación
# a .xlsx falla por el límite de 10 MB de la API de Drive, y no hace falta el resto).
# El reparto pestaña -> (bloque, semana) está en ep.TAB_ROUTE.

# Pestaña del hub donde viven las pestañas del plan que no se pudieron enrutar solas.
# Es una ENTRADA, no una salida: el pipeline solo añade filas a medias (el nombre, sin
# números) y quien las completa es el usuario contestándole a Jarvis. Por eso se escribe con
# `append_row` y nunca con `write_tab`, que borra la pestaña entera antes de escribir.
TAB_RUTAS = "plan_pestanas"


def rutas_manuales(sh_hub):
    """{clave_de_pestaña: (plani, bloque, semana)} con lo que el usuario ya contestó."""
    df = read_tab(sh_hub, TAB_RUTAS)
    out = {}
    for r in (df.to_dict("records") if not df.empty else []):
        titulo = str(r.get("pestana", "")).strip()
        if not titulo:
            continue
        try:
            out[ep._key(titulo)] = (int(r["plani"]), int(r["bloque"]), str(int(r["semana"])))
        except (KeyError, TypeError, ValueError):
            continue   # fila a medias: es justo la que está esperando respuesta
    return out


def anotar_pendientes(sh_hub, pendientes):
    """Deja apuntada la pestaña que no se puede enrutar, para que Jarvis pregunte."""
    if not pendientes:
        return
    try:
        ws = sh_hub.worksheet(TAB_RUTAS)
    except gspread.WorksheetNotFound:
        ws = sh_hub.add_worksheet(title=TAB_RUTAS, rows=200, cols=4)
        ws.update([["pestana", "plani", "bloque", "semana"]], value_input_option="USER_ENTERED")
    ya = {str(v).strip() for v in ws.col_values(1)[1:]}
    for titulo in pendientes:
        if titulo not in ya:
            ws.append_row([titulo, "", "", ""], value_input_option="USER_ENTERED")
            print(f"  [Plan] pestaña sin enrutar anotada para preguntar: '{titulo}'")


def drive_lookups():
    """Lee el plan de entreno desde Drive.

    Devuelve `(lookups, rpe, bienestar)`: los nombres de ejercicio por (plani, bloque), el
    RPE de sesión por (plani, bloque, semana, dia), y el cuestionario semanal por
    (plani, bloque, semana, día de la semana).

    Se leen las columnas **A a N en UNA sola petición**, no la columna A pestaña por
    pestaña. Las dos cosas van juntas a propósito: el RPE vive en la D, y pedir una columna
    más con `col_values` habría duplicado las ~40 peticiones de hoy, que ya costaban 58,5 s
    medidos. Con `values_batch_get` el plan entero cabe en una.
    """
    if not DRIVE_EXCEL_ID:
        return {}, {}, []
    scopes = ["https://www.googleapis.com/auth/spreadsheets",
              "https://www.googleapis.com/auth/drive"]
    creds = Credentials.from_service_account_file(SA_JSON, scopes=scopes)
    gc = gspread.authorize(creds)
    sh = gc.open_by_key(DRIVE_EXCEL_ID)

    # Solo las pestañas de REJILLA: una de gráfico no tiene celdas y hace que la petición
    # entera falle con "Unable to parse range", llevándose por delante el plan completo.
    hojas = [w for w in sh.worksheets()
             if w._properties.get("sheetType", "GRID") == "GRID"]
    # Hasta la N y no hasta la D: el cuestionario de bienestar semanal (RM-24) vive en las
    # columnas G a N, arriba de cada pestaña. Sigue siendo UNA petición, así que ensancharla
    # no cuesta nada; pedir esas columnas aparte habría doblado las peticiones otra vez.
    rangos = [f"'{w.title}'!A:N" for w in hojas]

    # La API de Google devuelve errores transitorios (429 y compañía) cada dos por tres, y
    # perder una pestaña de plan en silencio escribe sesiones SIN nombre de ejercicio, sin
    # `tipo` y fuera de vol_basicos/vol_accesorios y de rm1 (medido: 2 de cada 7 lecturas
    # devolvían el plan incompleto cuando esto se tragaba los fallos). Ahora es UNA petición,
    # así que o están todas o no está ninguna: no hay pérdida parcial que detectar después.
    # Espera creciente (3, 6, 12, 24 s) porque lo que falla suele ser la cuota, y esa no se
    # pasa en dos segundos. El camino bueno no espera nada.
    respuesta = None
    for intento in range(5):
        try:
            respuesta = sh.values_batch_get(rangos)
            break
        except Exception as e:
            ultimo = e
            if intento < 4:
                time.sleep(3 * 2 ** intento)
    if respuesta is None:
        raise RuntimeError(
            f"Drive no ha devuelto el plan tras 5 intentos ({ultimo}). Sus sesiones se "
            "escribirían sin nombre de ejercicio, así que se aborta. Reintenta en un rato."
        )

    # El orden de `valueRanges` es el de los rangos pedidos; una pestaña vacía viene sin
    # clave `values`, que no es un fallo sino una pestaña sin nada.
    tramos = respuesta.get("valueRanges", [])
    if len(tramos) != len(hojas):
        raise RuntimeError(
            f"Drive ha devuelto {len(tramos)} rangos para {len(hojas)} pestañas. Sin "
            "saber cuál falta, el plan se escribiría a medias; se aborta."
        )
    sheets = [(w.title, t.get("values", [])) for w, t in zip(hojas, tramos)]
    col_a = [(t, [(f[0] if f else "") for f in filas]) for t, filas in sheets]

    # Lo que el usuario haya contestado sobre pestañas raras manda sobre la deducción; lo que
    # sigue sin poder resolverse se apunta para que Jarvis se lo pregunte.
    hub = open_sheet()
    manual = rutas_manuales(hub)
    _, pendientes = ep.rutas_automaticas(col_a, manual)
    anotar_pendientes(hub, pendientes)
    return (ep.extract_exercises(col_a, verbose=True, manual=manual),
            ep.extract_rpe(sheets, manual=manual, verbose=True),
            ep.extract_bienestar(sheets, manual=manual, verbose=True))

def build_entreno():
    # El keep sale de Drive si hay KEEP_DOC_ID, y si no del disco. En la VM no hay
    # fichero local, y entre las dos máquinas del usuario el fichero se desincronizaba.
    keep = ep.leer_keep()
    if not keep.strip():
        print("  (aviso) keep vacío o no encontrado (ni KEEP_DOC_ID ni KEEP_TXT); salto entreno.")
        return pd.DataFrame(), pd.DataFrame()
    if not DRIVE_EXCEL_ID:
        print("  (aviso) DRIVE_EXCEL_ID no definido en .env; los sets saldrán sin nombres.")
    lookups_crudo, rpe_excel, bienestar_crudo = drive_lookups()
    lookups = ep.apply_basic_swaps(lookups_crudo)
    sets = ep.parse_keep(keep, lookups)
    # sesión: solo sesiones con fecha (las que pueden cruzarse con el resto)
    dated = sets[sets["fecha"].astype(str).str.len() == 10].copy()
    if dated.empty:
        return sets, pd.DataFrame()
    def agg(g):
        vb = g.loc[g["tipo"] == "básico", "volumen"].sum(min_count=1)
        va = g.loc[g["tipo"] == "accesorio", "volumen"].sum(min_count=1)
        # Series falladas (0 reps) de la sesión. El frontend las pondera aparte en la
        # carga (un fallo es esfuerzo máximo y fatiga mucho más que una serie normal).
        nfallos = g.loc[g["flag"].astype(str).str.contains("fallo", na=False), "n_series"].sum(min_count=1)
        # Series con `@?`/`RIR?`: el usuario levantó el peso pero no pudo valorar el esfuerzo
        # (dolor, lesión, ir contra el reloj). Se cuentan aparte de los fallos y de la
        # basura de tecleo (`int_no_parseable`) porque son la señal de que la sesión se
        # torció; sin agregarlas aquí, el flag no sale nunca de `entreno_sets`.
        nsinint = g.loc[g["flag"].astype(str).str.contains("sin_intensidad", na=False),
                        "n_series"].sum(min_count=1)
        # Qué ejercicios NO hizo, por su nombre. Vienen de dos sitios y significan lo
        # mismo: un `0x0` escrito a mano y los que se dejó sin apuntar al final de la
        # sesión. El número solo no sirve de nada —Jarvis necesita decir "no hiciste
        # plancha", no "te faltó un ejercicio"—, y es la señal de que la sesión se torció.
        nh = g.loc[g["flag"].astype(str).str.contains("no_hecho", na=False), "ejercicio"]
        no_hechos = ", ".join(dict.fromkeys(
            x for x in nh.astype(str) if x and x.lower() not in ("none", "nan")))
        # El RPE de la sesión, del EXCEL del entrenador. Es la fuente que de verdad se
        # rellena: el formulario PM bajó al 14 % de los días mientras este número sigue
        # puesto en el 93 % de las sesiones de la última etapa. El Excel no trae fecha —va
        # indexado por (plan, bloque, semana, sesión)— y la fecha se la pone el keep, que
        # es de donde sale este `g`.
        # La clave se normaliza a número: el keep escribe `SEM07` sin quitar el cero y el
        # Excel lo quita, así que comparar los textos tal cual dejaría fuera esas semanas
        # sin dar ningún error.
        rpe_x = rpe_excel.get(ep.clave_rpe(g["plani"].iloc[0], g["bloque"].iloc[0],
                                        g["semana"].iloc[0], g["dia"].iloc[0]))
        dolor = ""
        if "dolor_sesion" in g:
            vals = g["dolor_sesion"].dropna().astype(str)
            vals = vals[vals != ""]
            if not vals.empty: dolor = vals.iloc[0]
        return pd.Series(dict(
            # `plani` se quedó fuera cuando se agregó por sesión, y sin él "bloque 2" es
            # ambiguo: el usuario reinicia la numeración con cada plan. Hace falta para poder
            # traducir (plan, bloque) al nombre de la etapa — Build, Peaking… — en el
            # parte de estado de Jarvis.
            plani=g["plani"].iloc[0],
            semana=g["semana"].iloc[0], dia=g["dia"].iloc[0], bloque=g["bloque"].iloc[0],
            volumen_total=g["volumen"].sum(min_count=1),
            n_series_total=g["n_series"].sum(min_count=1),
            n_fallos_total=nfallos,
            n_sin_intensidad_total=nsinint,
            no_hechos=no_hechos,
            mejor_e1rm=g["e1rm"].max(),
            vol_basicos=vb, vol_accesorios=va,
            dolor_sesion_keep=dolor,
            rpd_sesion_excel=rpe_x,
        ))
    sesion = dated.groupby("fecha", as_index=False).apply(agg, include_groups=False)
    return sets, sesion, fechar_bienestar(bienestar_crudo, sesion)


def fechar_bienestar(crudo, sesion):
    """El cuestionario semanal, con fecha -> DataFrame(fecha, dolor_pico, estres_previo, motivacion).

    El Excel no trae fechas: el cuadro va por día de la semana (lunes a domingo) dentro de
    su pestaña, y la pestaña solo sabe su (plan, bloque, semana). La fecha sale del KEEP,
    igual que la del RPE: de las sesiones de esa semana se deduce su LUNES, y de ahí cada
    columna.

    Eso solo vale si una semana de plan cabe en una semana natural, y **está comprobado, no
    supuesto**: 0 de las 26 semanas de su histórico se salen (medido el 2026-12-18). Si
    alguna se saliera, sus días se colgarían del lunes equivocado sin dar ningún error, que
    es justo el tipo de fallo que este proyecto persigue — por eso se mira al deducirlo y la
    semana que no cuadre se deja fuera en vez de adivinar.

    Va en una tabla propia y NO en `entreno_sesion` porque **hay días del cuestionario que
    no son días de entreno**: 2 de 44 medidos. Colgándolo de las sesiones se perderían, y
    son datos que él escribió.
    """
    if not crudo or sesion.empty:
        return pd.DataFrame(columns=["fecha"])
    f = pd.to_datetime(sesion["fecha"], errors="coerce")
    tmp = sesion.assign(_f=f, _lunes=f - pd.to_timedelta(f.dt.weekday, unit="D"))
    lunes, descartadas = {}, 0
    for k, g in tmp.dropna(subset=["_f"]).groupby(["plani", "bloque", "semana"]):
        if g["_lunes"].nunique() != 1:
            descartadas += 1          # esa semana cruza dos semanas naturales: no se adivina
            continue
        lunes[ep.clave_rpe(k[0], k[1], k[2], 0)[:3]] = g["_lunes"].iloc[0]
    if descartadas:
        print(f"  (aviso) {descartadas} semana(s) de plan cruzan dos semanas naturales; "
              f"su cuestionario de bienestar se deja fuera (no se puede fechar sin adivinar).")

    filas = []
    for plani, bloque, wk, dia_sem, vals in crudo:
        base = lunes.get(ep.clave_rpe(plani, bloque, wk, 0)[:3])
        if base is None:
            continue              # esa semana no tiene ninguna sesión fechada en el keep
        filas.append(dict(fecha=(base + pd.Timedelta(days=dia_sem)).date().isoformat(), **vals))
    if not filas:
        return pd.DataFrame(columns=["fecha"])
    # Un mismo día no puede venir dos veces, pero si viniera gana el último, como en el
    # resto del pipeline.
    return (pd.DataFrame(filas).sort_values("fecha")
            .drop_duplicates(subset="fecha", keep="last").reset_index(drop=True))

# ----------------------------------------------------------------------------
# 3/4. RM1 (derivado de entreno: mejor e1RM por semana y por ejercicio básico)
# ----------------------------------------------------------------------------
def build_rm1(sets):
    if sets.empty: return pd.DataFrame()
    b = sets[(sets["tipo"] == "básico") & sets["e1rm"].notna()]
    if b.empty: return pd.DataFrame()
    # `plani` va en la clave: el usuario REINICIA la numeración de bloques con cada plan, así que
    # sin él el bloque 2 de PLANI 2 (Build) se fusionaría con el bloque 2 de PLANI 1 y los
    # e1RM de dos etapas distintas saldrían mezclados. Ya se solapan de verdad desde que
    # entró Build (P1 usa 1/2/3/4, P2 usa 1/2), así que esto dejó de ser hipotético.
    # El panel de Fuerza ya etiqueta P{plani}B{bloque}S{semana}.
    piv = (b.groupby(["plani", "bloque", "semana", "ejercicio"])["e1rm"].max()
             .reset_index().rename(columns={"e1rm": "mejor_e1rm"}))
    return piv

# ----------------------------------------------------------------------------
# 5. CONSOLIDACIÓN -> derived_diario
# ----------------------------------------------------------------------------
def to_num(df, cols):
    for c in cols:
        if c in df: df[c] = pd.to_numeric(df[c], errors="coerce")
    return df

_HHMM = re.compile(r'^\s*(\d{1,2})[:.](\d{2})(?::\d{2})?\s*$')

def _hhmm(v):
    m = _HHMM.match(str(v)) if v is not None else None
    return int(m.group(1)) * 60 + int(m.group(2)) if m else None

def tiempo_en_cama(acostarse, despertar):
    """Horas ENTRE acostarse y levantarse. Cruza medianoche.

    Ojo: esto NO son horas dormidas. El formulario AM pregunta a qué hora te
    metiste en la cama y a qué hora te levantaste, así que incluye lo que tardas
    en dormirte y los despertares. Las horas dormidas de verdad las mide el reloj
    (Intervals). La diferencia entre ambas es la eficiencia del sueño.
    """
    a, d = _hhmm(acostarse), _hhmm(despertar)
    if a is None or d is None:
        return None
    if d <= a:
        d += 24 * 60          # se acostó antes de medianoche, despertó después
    h = (d - a) / 60.0
    return round(h, 2) if 0 < h <= 16 else None   # fuera de rango = dato mal metido

def de_ayer(df, columna):
    """El valor que esa columna tenía el día natural ANTERIOR, alineado con `df`.

    Por FECHA y no con `shift(1)`, que desplaza por FILAS: `derived_diario` solo tiene los
    días CON datos, así que sobre filas un hueco de dos días le cuelga el dato del martes a
    la noche del jueves. No da error —da una correlación falsa—, que es exactamente el
    fallo característico de este proyecto.
    """
    f = pd.to_datetime(df["fecha"], errors="coerce")
    # Una fecha ilegible no rompe el map: lo deja sin casar, así que esos días saldrían
    # VACÍOS sin que nadie proteste y el panel lo leería como falta de datos. Desplazar por
    # fecha vale justo porque la fecha se entiende, así que cuando no se entiende hay que
    # decirlo. `consolidate` normaliza `fecha` a texto AAAA-MM-DD antes de llegar aquí, así
    # que esto no debería saltar nunca; el día que salte, cambió algo aguas arriba.
    #
    # OJO con lo que este aviso NO caza: un serial de hoja de cálculo sin normalizar (46258)
    # no es ilegible — pandas lo lee como nanosegundos y lo manda a 1970, con lo que casa
    # con nada y la columna sale vacía EN SILENCIO. Por eso la normalización de
    # `consolidate` no es cosmética: es lo que hace fiable este desplazamiento.
    if f.isna().any():
        print(f"  (aviso) {int(f.isna().sum())} fechas ilegibles al calcular "
              f"'{columna}' de ayer: esos días saldrán vacíos.")
    valores = pd.Series(df[columna].values, index=f)
    # Las repetidas sí romperían el map. En `consolidate` no las hay —se deduplica por
    # fecha antes—, pero estas funciones se usan sueltas desde los tests. Gana la ÚLTIMA
    # fila que llega, que allí es la más reciente porque el dedup va tras el orden.
    valores = valores[~valores.index.isna()]
    valores = valores[~valores.index.duplicated(keep="last")]
    return pd.Series((f - pd.Timedelta(days=1)).map(valores).values, index=df.index)


def cafeina_de_ayer(df):
    """La cafeína que explica el sueño de una noche es la del día ANTERIOR.

    Desde el 2026-11-11 solo se apunta el día que se la toma (formulario PM), así que la
    columna que el panel de Correlaciones cruza con el sueño se calcula aquí en vez de
    preguntarse. Donde no hay PM del día anterior manda el histórico del formulario AM, que
    es donde se preguntaba hasta esa fecha.
    """
    if "cafeina_hoy_mg" not in df:
        return df["cafeina_ayer_mg"] if "cafeina_ayer_mg" in df else None
    ayer = de_ayer(df, "cafeina_hoy_mg")
    return ayer.fillna(df["cafeina_ayer_mg"]) if "cafeina_ayer_mg" in df else ayer


# --- Readiness objetivo: las dos puntuaciones de la pulsera (RM-26) ---------
# La escala NO es la del formulario (que divide entre 9, NC-005): aquí 50 es SU propia
# normalidad y lo que se puntúa es cuánto se aparta de ella. Por eso cada señal se compara
# contra su línea base móvil y no contra un valor absoluto: "HRV de 62" no significa nada
# sin saber que el suyo ronda 62.
VENTANA_BASE = "60D"      # la línea base de cada señal
MIN_BASE = 14             # menos de dos semanas no es una línea base, es una anécdota
HRV_PLAUSIBLE = (15, 150) # fuera de aquí es un artefacto del reloj, no una medición


def z_robusto(valores, fechas, ventana=VENTANA_BASE, minimo=MIN_BASE):
    """Cuánto se aparta cada día de SU línea base, en desviaciones robustas.

    Mediana y MAD en vez de media y desviación típica porque un solo artefacto —el HRV
    marcó 255 el 2026-09-14— torcería la línea base durante los dos meses siguientes.
    La ventana va en DÍAS naturales, no en filas: `derived_diario` solo tiene los días con
    datos, así que `rolling(60)` sobre filas haría una "ventana de 60 días" que se come
    cuatro meses. Es el mismo defecto que RM-03 quitó de los lags y RM-05 del ACWR.
    """
    # Una señal que no está en la hoja NO es un error: Intervals puede no haber mandado
    # nunca esa columna. Se trata como ausente —toda la serie vacía— y la puntuación que
    # dependa de ella sale vacía también, que es la regla (PR-001).
    if valores is None:
        return pd.Series([np.nan] * len(fechas)).values
    s = pd.Series(pd.to_numeric(valores, errors="coerce").values, index=fechas)
    s = s[~s.index.isna()]
    # Mediana y MAD se calculan SIN mínimo y el mínimo se aplica al final, sobre el número
    # de días que de verdad hay en la ventana. Poniéndoselo a las dos, la serie de
    # desviaciones heredaba el calentamiento de la mediana y `minimo=14` acababa exigiendo
    # 27 días: la puntuación tardaba el doble en aparecer de lo que dice el parámetro.
    med = s.rolling(ventana, min_periods=1).median()
    mad = (s - med).abs().rolling(ventana, min_periods=1).median()
    # MAD cero = la señal no se mueve en esa ventana; dividir daría infinito.
    z = (s - med) / (1.4826 * mad.replace(0, np.nan))
    z = z.where(s.rolling(ventana, min_periods=1).count() >= minimo)
    return z.reindex(fechas).values


def a_cien(z):
    """De desviaciones a 0-100, con 50 = su normalidad.

    `tanh` y no un recorte lineal porque comprime las colas: un día extremo se nota, pero
    no empuja la puntuación a 0 ni a 100 y de ahí ya no se mueve.
    """
    return (50 + 50 * np.tanh(pd.Series(z) / 2)).round(1).values


def consolidate(am, pm, peso, objetivo, sesion, duraciones, bienestar=None):
    # normaliza claves de fecha
    bienestar = bienestar if bienestar is not None else pd.DataFrame(columns=["fecha"])
    for d in (am, pm, peso, objetivo, sesion, duraciones, bienestar):
        if not d.empty and "fecha" in d:
            d["fecha"] = d["fecha"].astype(str).str[:10]

    am = to_num(am, ["sueno_calidad","sensacion_am","animo","estres","molestias_nivel",
                     "cafeina_ayer_mg","alcohol_ayer","latencia_min"])
    pm = to_num(pm, ["energia","sensacion_global","cafeina_hoy_mg","rpd_sesion"])
    peso = to_num(peso, ["peso_kg"])

    # Varias pesadas el mismo día -> una sola fila (media). Si no, el merge duplica
    # filas en derived_diario y rompe los lags y las ventanas móviles de abajo.
    if not peso.empty and "fecha" in peso:
        peso = peso.groupby("fecha", as_index=False)["peso_kg"].mean().round(2)

    # `bienestar` entra en la base y no solo en el merge: 2 de sus 44 días no son días de
    # entreno ni tienen formulario, así que sin esto no tendrían fila donde aterrizar y se
    # perderían en silencio.
    _fuentes = (am, pm, objetivo, sesion, bienestar)
    base = pd.DataFrame({"fecha": pd.unique(pd.concat(
        [x["fecha"] for x in _fuentes if not x.empty and "fecha" in x],
        ignore_index=True))}) if any(not x.empty for x in _fuentes) else pd.DataFrame(columns=["fecha"])
    if base.empty: return base

    # `latencia_min` (cuánto tardas en dormirte) aún no existe en el formulario AM.
    # Se arrastra si algún día aparece; hasta entonces, la mezcla de latencia y
    # despertares se ve como el hueco entre tiempo en cama y horas dormidas.
    am_cols = ["fecha","sueno_calidad","sensacion_am","animo","estres","molestias_nivel",
               "cafeina_ayer_mg","alcohol_ayer","hora_acostarse","hora_despertar","latencia_min",
               "notas_am"]
    pm_cols = ["fecha","energia","sensacion_global","cafeina_hoy_mg","cafeina_hoy_hora","rpd_sesion",
               "dolor_sesion_zona","dolor_sesion_nota","notas_pm"]
    df = base.merge(am[[c for c in am_cols if c in am]], on="fecha", how="left") \
             .merge(pm[[c for c in pm_cols if c in pm]], on="fecha", how="left") \
             .merge(objetivo, on="fecha", how="left") \
             .merge(sesion, on="fecha", how="left") \
             .merge(duraciones, on="fecha", how="left") \
             .merge(peso[["fecha","peso_kg"]] if not peso.empty else peso, on="fecha", how="left") \
             .merge(bienestar, on="fecha", how="left")

    df = df.sort_values("fecha").drop_duplicates(subset="fecha", keep="last").reset_index(drop=True)

    # RPE DE SESIÓN: GANA SIEMPRE EL EXCEL. Hay dos fuentes del mismo número —el formulario
    # PM y el Excel del entrenador— y la regla no se arbitra por día: donde el Excel tenga
    # valor, ese es el bueno, y el formulario solo cubre lo que el Excel no diga (que es casi
    # todo el histórico anterior, cuando el formulario sí se rellenaba).
    #
    # Esto se APARTA del criterio de los dolores de sesión, donde manda el formulario y el
    # keep solo cubre la ventana intermedia. Y se aparta por una razón concreta: allí el
    # formulario es la versión repasada de un borrador, y aquí el formulario es justamente el
    # que se dejó de rellenar (14 % de los días) mientras el Excel se rellena de verdad (93 %
    # de las sesiones de la última etapa). La regla no es "manda el formulario": es **manda
    # la fuente que de verdad se rellena**, y eso da resultados distintos en los dos sitios.
    #
    # Las dos columnas se conservan en `derived_diario` para poder ver de dónde salió cada
    # número; la que usan el sRPE y todo lo demás es `rpd_sesion`.
    if "rpd_sesion_excel" in df:
        df["rpd_sesion_excel"] = pd.to_numeric(df["rpd_sesion_excel"], errors="coerce")
        if "rpd_sesion" in df:
            df["rpd_sesion_form"] = pd.to_numeric(df["rpd_sesion"], errors="coerce")
            df["rpd_sesion"] = df["rpd_sesion_excel"].combine_first(df["rpd_sesion_form"])
        else:
            df["rpd_sesion"] = df["rpd_sesion_excel"]

    # Sueño. Dos magnitudes distintas que NO se mezclan:
    #   sueno_horas       -> horas realmente dormidas, las mide el reloj (Intervals).
    #   tiempo_en_cama_h  -> horas entre acostarse y levantarse, del formulario AM.
    # La segunda incluye lo que tardas en dormirte y los despertares, así que
    # rellenar la primera con la segunda inflaría tu sueño. Su cociente es la
    # eficiencia: cuánto de lo que pasas en cama duermes de verdad.
    if "sueno_horas" not in df:
        df["sueno_horas"] = None
    df["sueno_horas"] = pd.to_numeric(df["sueno_horas"], errors="coerce")
    df["tiempo_en_cama_h"] = df.apply(
        lambda r: tiempo_en_cama(r.get("hora_acostarse"), r.get("hora_despertar")), axis=1)
    ef = df["sueno_horas"] / df["tiempo_en_cama_h"]
    df["eficiencia_sueno"] = (ef * 100).round(1).where(ef.between(0, 1))

    # --- Las DOS puntuaciones de la pulsera (RM-26, 2026-12-18) ----------------
    # Son dos y no una porque el sueño y lo autonómico NO están correlacionados en su
    # histórico (r = +0,15): promediarlos los cancela, y eso se midió — la media de las
    # cuatro señales daba r = 0,27 con cómo se sentía, PEOR que el sueño solo (0,44).
    #   `descanso`     (sueño)      -> predice cómo se va a encontrar HOY: r = +0,50 con
    #                                  `sensacion_am`.
    #   `recuperacion` (HRV + FC)   -> su estado autonómico: r = -0,38 con el alcohol, y
    #                                  -0,06 con cómo se siente. NO es que falle: es que
    #                                  detecta cosas que él no nota.
    # Los campos de FORMULARIO no entran aquí: el subjetivo vive en `readiness`, aparte.
    _fechas = pd.to_datetime(df["fecha"], errors="coerce")
    df["descanso"] = a_cien(z_robusto(df.get("sueno_horas"), _fechas))

    _hrv = (pd.to_numeric(df["hrv_rmssd"], errors="coerce")
            if "hrv_rmssd" in df else None)
    _z_hrv = z_robusto(_hrv.where(_hrv.between(*HRV_PLAUSIBLE)) if _hrv is not None else None,
                       _fechas)
    _z_fc = -z_robusto(df.get("fc_reposo"), _fechas)      # menos pulso en reposo = mejor
    # La media de las dos SIN `skipna`: si falta una señal no hay puntuación, no se rellena
    # con la otra (PR-001). Exigir las dos no cuesta ni un día: 173 de 173 medidos.
    df["recuperacion"] = a_cien((pd.Series(_z_hrv) + pd.Series(_z_fc)) / 2)

    # readiness SUBJETIVO 0-100 (bipolares directas, unipolares invertidas). Se CONSERVA:
    # son los formularios, que siguen rellenándose a ratos, y es la serie con la que se
    # comparan las de arriba. No se mezcla con ellas.
    def readiness(r):
        bip = [r.get(k) for k in ("sueno_calidad","sensacion_am","animo","energia")]
        uni = [9 - r.get(k) if pd.notna(r.get(k)) else None for k in ("estres","molestias_nivel")]
        vals = [v for v in bip + uni if pd.notna(v)]
        return round(sum(vals)/len(vals)/9*100, 1) if vals else None
    df["readiness"] = df.apply(readiness, axis=1)

    # delta AM->PM
    df["delta_am_pm"] = df["sensacion_global"] - df["sensacion_am"]

    # sRPE por SERIES — la métrica de carga PRINCIPAL (ver CLAUDE.md). Se calcula aquí y en
    # ningún otro sitio: hasta ahora el panel de Carga la recalculaba en TypeScript mientras
    # la hoja guardaba otra fórmula con el mismo nombre (`sRPE` = rpd × duración), así que
    # Jarvis —que lee la hoja— podía contradecir lo que el usuario veía en pantalla.
    # Un fallo (0 repes) es esfuerzo máximo y fatiga mucho más que una serie normal, así que
    # cuenta como una serie a RPE 10 por este factor. Si algún día dispara demasiado la
    # carga, bajarlo a 2 — y solo aquí.
    FACTOR_FALLO = 3
    if "rpd_sesion" in df and "n_series_total" in df:
        fallos = df["n_fallos_total"].fillna(0) if "n_fallos_total" in df else 0
        completas = (df["n_series_total"] - fallos).clip(lower=0)
        df["sRPE_series"] = (df["rpd_sesion"] * completas + fallos * 10 * FACTOR_FALLO).round(0)
        # Ventana de 7 DÍAS NATURALES, no de 7 filas: `derived_diario` solo tiene los días
        # con datos, así que contar filas metería en la ventana sesiones de hace semanas.
        _idx = pd.to_datetime(df["fecha"], errors="coerce")
        _por_fecha = df.set_index(_idx)["sRPE_series"]
        df["sRPE_series_7d"] = _por_fecha.rolling("7D", min_periods=1).sum().values
        df["sRPE_series_28d"] = _por_fecha.rolling("28D", min_periods=1).sum().values

    # sRPE por DURACIÓN: la fórmula VIEJA, conservada en su propia columna. Ya no la usa
    # nadie para decidir nada —el ACWR y el panel de Correlaciones pasaron al sRPE por
    # series el 2026-12-18 (RM-04/RM-05)—, pero se sigue escribiendo para poder comparar el
    # histórico con lo que se vio en pantalla hasta esa fecha. Se llamaba `sRPE` a secas, y
    # ese nombre era justo el problema: había dos cargas distintas con el mismo nombre, una
    # en la hoja y otra en el panel, así que Jarvis podía contradecir la pantalla.
    # Depende de la duración de Intervals, que para powerlifting casi nunca llega.
    if "rpd_sesion" in df and "duracion_min" in df:
        df["sRPE_duracion"] = (df["rpd_sesion"] * df["duracion_min"]).round(0)

    # lags y carga
    df["cafeina_ayer_mg"] = cafeina_de_ayer(df)
    # Las dos por FECHA, igual que la cafeína: con `shift(1)` arrastraban el mismo defecto
    # —un hueco de días colgaba el dato al día equivocado— y nadie se enteraba.
    df["hrv_ayer"] = de_ayer(df, "hrv_rmssd") if "hrv_rmssd" in df else None
    # `sueno_horas` la crea siempre consolidate más arriba; `hrv_rmssd` puede no venir.
    df["sueno_horas_ayer"] = de_ayer(df, "sueno_horas")
    # ACWR: carga aguda (7 días) contra crónica (28). Desde el 2026-12-18 sale del sRPE por
    # SERIES, que es el que pinta el panel de Carga y el que lee Jarvis; antes salía del de
    # duración y por eso se pegaba a su techo (sin duración de Intervals, la carga crónica
    # se quedaba en nada). Las ventanas van en DÍAS NATURALES, no en filas: `derived_diario`
    # solo tiene los días con datos, así que `rolling(28)` sobre filas metía en la ventana
    # "de 28 días" sesiones de hace dos meses. Mismo defecto que el `shift(1)` de los lags.
    if "sRPE_series_7d" in df and "sRPE_series_28d" in df:
        df["ACWR"] = ((df["sRPE_series_7d"]/7) / (df["sRPE_series_28d"]/28)).round(2)
    # La ventana vieja, conservada junto a su sRPE para poder comparar el histórico.
    if "sRPE_duracion" in df:
        _idx_d = pd.to_datetime(df["fecha"], errors="coerce")
        df["sRPE_duracion_7d"] = (df.set_index(_idx_d)["sRPE_duracion"]
                                    .rolling("7D", min_periods=1).sum().values)
    return df

# ----------------------------------------------------------------------------
# gspread helpers — escribir SOLO en pestañas de salida
# ----------------------------------------------------------------------------
def open_sheet():
    scopes = ["https://www.googleapis.com/auth/spreadsheets",
              "https://www.googleapis.com/auth/drive"]
    creds = Credentials.from_service_account_file(SA_JSON, scopes=scopes)
    return gspread.authorize(creds).open_by_key(SHEET_ID)

def read_tab(sh, name):
    try:
        return pd.DataFrame(sh.worksheet(name).get_all_records())
    except Exception as e:
        print(f"  (aviso) no pude leer '{name}': {e}")
        return pd.DataFrame()

def write_tab(sh, name, df):
    if df is None or df.empty:
        print(f"  (aviso) '{name}' vacío, no escribo."); return
    try:
        ws = sh.worksheet(name)
    except gspread.WorksheetNotFound:
        ws = sh.add_worksheet(title=name, rows=1000, cols=max(10, len(df.columns)))
    ws.clear()
    values = [df.columns.tolist()] + df.where(pd.notna(df), "").astype(object).values.tolist()
    ws.update(values, value_input_option="USER_ENTERED")
    print(f"  ✓ {name}: {len(df)} filas")

def informe_frescura(df, hoy):
    """Hasta qué día llega cada fuente.

    Sin esto, que el reloj lleve una semana sin sincronizar con Intervals es
    indistinguible de que el pipeline no se haya ejecutado: la hoja se reescribe
    igual y el resumen dice "121 días" en ambos casos.
    """
    print("\n· Frescura de los datos (último día con valor):")
    fuentes = [("hrv_rmssd", "HRV (reloj)"), ("sueno_horas", "sueño (reloj)"),
               ("pasos", "pasos (reloj)"), ("sueno_calidad", "formulario AM"),
               ("rpd_sesion", "formulario PM"), ("volumen_total", "entreno (keep)"),
               ("peso_kg", "peso")]
    for col, etiqueta in fuentes:
        if col not in df:
            print(f"    {etiqueta:<18} —  (columna ausente)"); continue
        con_dato = df.loc[df[col].notna(), "fecha"]
        if con_dato.empty:
            print(f"    {etiqueta:<18} —  (sin datos)"); continue
        ultimo = con_dato.iloc[-1]
        atraso = (dt.date.fromisoformat(hoy) - dt.date.fromisoformat(ultimo)).days
        aviso = "" if atraso <= 1 else f"   ← {atraso} días de retraso"
        print(f"    {etiqueta:<18} {ultimo}{aviso}")

# ----------------------------------------------------------------------------
# Cuántos días de Intervals se piden por defecto. **No es solo una ventana de consulta: es
# el ARCHIVO.** `write_tab` limpia la pestaña antes de escribir, así que lo que quede fuera
# de este plazo desaparece de `objetivo` —y por tanto de `derived_diario`— en la siguiente
# pasada. Con 120 días, la hoja no tenía HRV ni sueño anteriores al 2026-08-20 aunque
# Intervals sí los sirviera, y eso dejaba al readiness de la pulsera (RM-26/RM-27) sin
# línea base en todo el histórico viejo: salía 108 días de 188 por esto, no por la fórmula.
# Medido el 2026-12-18: pedir dos años en vez de 120 días cuesta **0,1 s** —es una sola
# petición por rango, no una por día— y pasa de 119 días con HRV a 344.
DIAS_INTERVALS = 730


def main():
    ap = argparse.ArgumentParser()
    today = dt.date.today()
    ap.add_argument("--since", default=str(today - dt.timedelta(days=DIAS_INTERVALS)))
    ap.add_argument("--until", default=str(today))
    args = ap.parse_args()

    missing = [k for k,v in dict(INTERVALS_API_KEY=API_KEY, INTERVALS_ATHLETE_ID=ATHLETE,
                                 GOOGLE_SA_JSON=SA_JSON, SHEET_ID=SHEET_ID).items() if not v]
    if missing:
        sys.exit(f"Faltan variables en .env: {', '.join(missing)}")

    print(f"Rango: {args.since} -> {args.until}")
    print("1) Intervals…")
    objetivo   = fetch_objetivo(args.since, args.until)
    duraciones = fetch_duraciones(args.since, args.until)
    print(f"   objetivo: {len(objetivo)} días | actividades con duración: {len(duraciones)}")

    print("2) Entreno (Keep + Excel)…")
    sets, sesion, bienestar = build_entreno()
    rm1 = build_rm1(sets)
    print(f"   sets: {len(sets)} | sesiones: {len(sesion)} | rm1: {len(rm1)}")

    print("3) Hub (lectura)…")
    sh = open_sheet()
    am   = read_tab(sh, "wellness_am")
    pm   = read_tab(sh, "wellness_pm")
    peso = read_tab(sh, "peso")
    print(f"   wellness_am: {len(am)} | wellness_pm: {len(pm)} | peso: {len(peso)}")

    print("4) Consolidando derived_diario…")
    derived = consolidate(am, pm, peso, objetivo, sesion, duraciones, bienestar)
    print(f"   derived_diario: {len(derived)} días")

    print("5) Escribiendo en el hub…")
    write_tab(sh, "objetivo", objetivo)
    write_tab(sh, "entreno_sets", sets)
    write_tab(sh, "entreno_sesion", sesion)
    write_tab(sh, "rm1", rm1)
    write_tab(sh, "derived_diario", derived)

    if not derived.empty:
        informe_frescura(derived, args.until)
    print("\nHecho ✅")

if __name__ == "__main__":
    main()
