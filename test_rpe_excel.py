#!/usr/bin/env python3
"""El RPE de sesión que viene del Excel del entrenador.  `./venv/bin/python test_rpe_excel.py`

Es la fuente que de verdad se rellena: el formulario PM bajó al 14 % de los días mientras
este mismo número sigue puesto en el 93 % de las sesiones de la última etapa. De él sale el
sRPE, o sea la carga entera, así que los dos fallos que se vigilan aquí son los que NO dan
error: leer la columna equivocada (devuelve otro número) y que la clave no case (devuelve
nada, y la carga desaparece en silencio).
"""
import sys
from pathlib import Path

import pandas as pd
import entreno_pipeline as ep
import status_pipeline as sp


def pestana(filas):
    """Una pestaña de plan de verdad: 'Build II S7' enruta a (plani 2, bloque 3, semana 7)."""
    return [("Build II S7", filas)]


# --- el valor está en la columna D, y las A-C van combinadas ------------------
# Verificado contra la hoja el 2026-12-18. Si se leyera la B o la C saldría vacío, y si se
# leyera "la primera celda con algo" saldría el propio título de la fila.
rpe = ep.extract_rpe(pestana([
    ["Sesión 1"],
    ["Sentadilla low bar", "", "", "100x5@8"],
    ["RPE EN LA SESIÓN (0-10)", "", "", "7"],
]))
assert rpe == {("2", "3", "7", "1"): 7.0}, rpe

# --- varias sesiones en la misma pestaña, cada RPE con la suya ----------------
# La fila va DESPUÉS de su cabecera, así que se le atribuye a la sesión abierta.
rpe = ep.extract_rpe(pestana([
    ["Sesión 1"], ["RPE EN LA SESIÓN (0-10)", "", "", "7"],
    ["Sesión 2"], ["RPE EN LA SESIÓN (0-10)", "", "", "6"],
    ["Sesión 3"], ["RPE EN LA SESIÓN (0-10)", "", "", "9"],
]))
assert rpe == {("2", "3", "7", "1"): 7.0,
               ("2", "3", "7", "2"): 6.0,
               ("2", "3", "7", "3"): 9.0}, rpe

# --- la coma decimal es como se escribe aquí ---------------------------------
assert ep.extract_rpe(pestana([["Sesión 1"], ["RPE EN LA SESIÓN (0-10)", "", "", "7,5"]])) \
    == {("2", "3", "7", "1"): 7.5}

# --- lo que no es un esfuerzo NO entra -----------------------------------------
# Vacío, texto y fuera de rango: mejor no tener el dato que inventárselo. Un 70 colado
# multiplicaría la carga de esa sesión por diez sin que nada avisara.
for celda in ("", "   ", "-", "#N/A", "70", "-3"):
    assert ep.extract_rpe(pestana([["Sesión 1"],
                                   ["RPE EN LA SESIÓN (0-10)", "", "", celda]])) == {}, celda

# --- un RPE sin su cabecera `Sesión N` encima se ignora -----------------------
# Sin saber de qué sesión es, el número no vale para nada, y colgárselo a la sesión
# equivocada es peor que no tenerlo.
assert ep.extract_rpe(pestana([["RPE EN LA SESIÓN (0-10)", "", "", "7"]])) == {}

# --- la errata del entrenador también cuenta ----------------------------------
# `RPE_ROW_RE` ya aceptaba "RPD EN LA SESIÓN", que es como está escrito en algunas semanas.
assert ep.extract_rpe(pestana([["Sesión 1"], ["RPD EN LA SESIÓN (0-10)", "", "", "8"]])) \
    == {("2", "3", "7", "1"): 8.0}

# --- una pestaña que no es plan no aporta nada --------------------------------
assert ep.extract_rpe([("Nutrición", [["Sesión 1"],
                                      ["RPE EN LA SESIÓN (0-10)", "", "", "7"]])]) == {}

# --- la clave casa aunque los ceros se escriban distinto ----------------------
# El keep escribe `SEM07` sin quitar el cero y el Excel lo quita. Comparando los textos tal
# cual, esas semanas se quedarían fuera SIN dar ningún error: la sesión existiría, tendría
# sus series, y su carga saldría vacía.
assert ep.clave_rpe(2, 3, "07", "1") == ep.clave_rpe("2", "3", "7", "01")
# Lo que no es un número se deja como está: mejor no casar que casar con otra sesión.
assert ep.clave_rpe(2, 3, "7b", "1") != ep.clave_rpe(2, 3, "7", "1")


# --- la precedencia: GANA SIEMPRE EL EXCEL ------------------------------------
def consolidar(pm_rpe, excel_rpe):
    """Un día con el RPE puesto en el formulario, en el Excel, en los dos o en ninguno."""
    f = "2026-12-15"
    # `consolidate` da por hecho que el AM y el PM traen sus columnas (calcula el
    # delta AM/PM con ellas), así que van las mínimas para que corra. Lo que se mira aquí
    # es solo de dónde sale `rpd_sesion`.
    am = pd.DataFrame([{"fecha": f, "sensacion_am": 6}])
    pm = pd.DataFrame([{"fecha": f, "sensacion_global": 6, "rpd_sesion": pm_rpe}])
    sesion = pd.DataFrame([{"fecha": f, "n_series_total": 20,
                            "rpd_sesion_excel": excel_rpe}])
    vacio = pd.DataFrame(columns=["fecha"])   # consolidate mergea por `fecha` siempre
    out = sp.consolidate(am, pm, vacio, vacio, sesion, vacio)
    return out.iloc[0]


# Con los dos puestos y distintos, el del Excel es el que queda.
fila = consolidar(5, 8)
assert fila["rpd_sesion"] == 8, fila["rpd_sesion"]
# Y el del formulario no se pierde: queda al lado para poder ver de dónde salió cada uno.
assert fila["rpd_sesion_form"] == 5
assert fila["rpd_sesion_excel"] == 8

# Sin Excel manda el formulario: es casi todo el histórico, cuando sí se rellenaba.
assert consolidar(5, None)["rpd_sesion"] == 5

# Y lo que de verdad arregla esto: con el formulario SIN rellenar, la sesión tiene carga.
fila = consolidar(None, 8)
assert fila["rpd_sesion"] == 8
assert fila["sRPE_series"] == 8 * 20, fila["sRPE_series"]

# Sin ninguno de los dos no se inventa nada.
assert pd.isna(consolidar(None, None)["rpd_sesion"])

# --- y Jarvis dice LO MISMO que el panel ---------------------------------------
# `_tool_dia` deja que el formulario mande sobre lo derivado incluso cuando está VACÍO, para
# que un campo recién borrado no conserve el valor viejo. Pero el RPE de sesión ya no es
# del formulario: con el Excel ganando, un PM relleno a medias borraba la carga y Jarvis
# contestaba que no había mientras el panel la pintaba.
sys.path.insert(0, str(Path(__file__).parent / "dashboard" / "backend"))
import chat


def dia(derivado, fila_pm):
    datos = {"derived_diario": [dict(fecha="2026-12-15", **derivado)],
             "wellness_pm": [dict(fecha="2026-12-15", **fila_pm)],
             "wellness_am": [], "peso": []}
    original = chat.fetch_all
    chat.fetch_all = lambda: datos
    try:
        return chat._tool_dia("2026-12-15").get("datos", {})
    finally:
        chat.fetch_all = original


# PM relleno pero SIN el RPE: el del Excel se queda, porque el formulario no manda sobre él.
r = dia({"rpd_sesion": 7, "rpd_sesion_excel": 7}, {"energia": 6, "rpd_sesion": ""})
assert r.get("rpd_sesion") == 7, r

# Y sin Excel, el formulario sigue mandando también en el vacío: un RPE recién borrado se va.
r = dia({"rpd_sesion": 7, "rpd_sesion_excel": ""}, {"energia": 6, "rpd_sesion": ""})
assert "rpd_sesion" not in r, r

# Si el formulario SÍ trae valor y el Excel no dice nada, gana el formulario (lo acaba de
# escribir, y el derivado puede llevar una hora de retraso).
r = dia({"rpd_sesion": 3, "rpd_sesion_excel": ""}, {"rpd_sesion": 9})
assert r.get("rpd_sesion") == 9, r

print("OK")
