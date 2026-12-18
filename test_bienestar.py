#!/usr/bin/env python3
"""El cuestionario de bienestar semanal del Excel.  `./venv/bin/python test_bienestar.py`

Es la única medida subjetiva que el usuario escribe sin que se la pida esta app (RM-24),
y por eso sobrevive a que abandone los formularios. Los dos fallos que se vigilan aquí no
dan error, dan datos: tragarse la plantilla que se copia al duplicar una pestaña, y colgar
un día del lunes equivocado.
"""
import pandas as pd
import entreno_pipeline as ep
import status_pipeline as sp


def pestana(titulo, dolor=(), estres=(), motiv=(), sueno=()):
    """Una pestaña con su cuadro: etiqueta en la G (índice 6), lunes-domingo en H-N."""
    def fila(etq, vals):
        return [""] * 6 + [etq] + [("" if v is None else str(v)) for v in vals]
    return (titulo, [
        fila("Día", ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]),
        fila("DOLOR", dolor), [],
        fila("NIVEL DE ESTRÉS", estres), [],
        fila("HORAS DE SUEÑO   ", sueno), [],
        fila("MOTIVACIÓN", motiv),
    ])


# --- lee las tres filas, y SOLO esas tres -------------------------------------
# `HORAS DE SUEÑO` se ignora a propósito: la mide el reloj y mucho mejor. Si entrara,
# habría dos columnas de sueño con nombres parecidos y se acabaría graficando la mala.
out = ep.extract_bienestar([pestana("Build II S1", dolor=[4], estres=[3], motiv=[7], sueno=[8])])
assert out == [(2, 3, "1", 0, {"dolor_pico": 4.0, "estres_previo": 3.0, "motivacion": 7.0})], out

# --- cada columna es un día de la semana, empezando en el lunes ---------------
out = ep.extract_bienestar([pestana("Build II S1", dolor=[None, None, 5])])
assert out == [(2, 3, "1", 2, {"dolor_pico": 5.0})], out

# --- medios puntos y coma decimal, que es como los escribe --------------------
out = ep.extract_bienestar([pestana("Build II S1", motiv=["7,5"])])
assert out[0][4] == {"motivacion": 7.5}

# --- lo que no es una respuesta no entra --------------------------------------
for basura in ("", "  ", "-", "#N/A", "Sedentario", "70", "-2"):
    assert ep.extract_bienestar([pestana("Build II S1", dolor=[basura])]) == [], basura

# --- un comentario que EMPIEZA por "Dolor" no es la fila del dolor ------------
# `Offseason S4` tiene en la misma columna G, mucho más abajo, el comentario
# `Dolor abdomen, agujetas XXL`, y al lado los números de unas series. Casando por el
# principio de la etiqueta, ese comentario entraba como cuatro días de dolor de valores
# 4, 0, 4 y 0: cuatro datos de salud inventados, sin ningún error.
comentario = ("Build II S1", [
    [""] * 6 + ["DOLOR"] + ["4"],
    ["Sesión 1"],
    [""] * 6 + ["Dolor abdomen, agujetas XXL"] + ["", "-", "4", "0", "-", "4", "0"],
])
out = ep.extract_bienestar([comentario])
assert out == [(2, 3, "1", 0, {"dolor_pico": 4.0})], out

# Y aunque la etiqueta fuera exacta, por debajo de la primera sesión no se mira: ahí ya no
# está el cuadro, están las series.
bajo_sesion = ("Build II S1", [
    ["Sesión 1"],
    [""] * 6 + ["DOLOR"] + ["9"],
])
assert ep.extract_bienestar([bajo_sesion]) == []

# --- una pestaña que no es del plan no aporta ---------------------------------
assert ep.extract_bienestar([pestana("Nutrición", dolor=[4], estres=[3])]) == []


# --- EL GUARDARRAÍL: la plantilla copiada -------------------------------------
# Al duplicar la pestaña para la semana siguiente, el cuadro se copia con las respuestas
# de la anterior dentro. Pasó de verdad: cinco pestañas seguidas de Build II con `estrés 1`
# y `motivación 8` en el mismo martes. Son cinco días de estrés 1 que nunca escribió, y
# colarlos no daría error: daría cinco días falsos.
copiadas = [pestana(f"Build II S{n}", estres=[None, 1], motiv=[None, 8]) for n in range(1, 6)]
assert ep.extract_bienestar(copiadas) == [], "se ha tragado la plantilla"

# Dos semanas iguales todavía NO son plantilla: puede pasar de verdad.
assert len(ep.extract_bienestar(copiadas[:2])) == 2

# Y una respuesta que VARÍA se queda, por repetida que esté la pestaña: lo que delata a la
# plantilla es que no cambia nunca, no sus valores concretos.
variadas = [pestana(f"Build II S{n}", estres=[None, n], motiv=[None, 8]) for n in range(1, 6)]
assert len(ep.extract_bienestar(variadas)) == 5, ep.extract_bienestar(variadas)


# --- EL FECHADO: la fecha sale del keep, no del Excel -------------------------
def sesiones(filas):
    """filas: (fecha, plani, bloque, semana)."""
    return pd.DataFrame(filas, columns=["fecha", "plani", "bloque", "semana"])


# El 2026-12-17 es JUEVES, así que el lunes de su semana es el 14. El cuadro va de lunes
# (columna H) a domingo (N), de modo que la columna 0 es el 14 y la 4 el viernes 18.
ses = sesiones([("2026-12-17", 2, 3, "1")])
out = sp.fechar_bienestar([(2, 3, "1", 0, {"dolor_pico": 4.0}),
                           (2, 3, "1", 4, {"motivacion": 7.0})], ses)
assert list(out["fecha"]) == ["2026-12-14", "2026-12-18"], list(out["fecha"])
assert out.set_index("fecha").loc["2026-12-14", "dolor_pico"] == 4.0

# Un día del cuestionario que NO es día de entreno también tiene que llegar: son 2 de los
# 44 reales, y se escribieron igual.
assert "2026-12-18" in list(out["fecha"])

# --- una semana de plan a caballo de dos naturales NO se adivina --------------
# Nunca ha pasado (0 de 26 semanas medidas), pero si pasara, sus días se colgarían del
# lunes equivocado SIN dar error. Mejor perder esa semana que mentir sobre ella.
ses = sesiones([("2026-12-17", 2, 3, "1"), ("2026-12-22", 2, 3, "1")])  # jueves y martes siguiente
assert sp.fechar_bienestar([(2, 3, "1", 0, {"dolor_pico": 4.0})], ses).empty

# --- una semana sin ninguna sesión fechada tampoco se adivina -----------------
ses = sesiones([("2026-12-17", 2, 3, "1")])
assert sp.fechar_bienestar([(2, 4, "9", 0, {"dolor_pico": 4.0})], ses).empty

print("OK")
