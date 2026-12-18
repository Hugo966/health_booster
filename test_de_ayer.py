#!/usr/bin/env python3
"""Comprobaciones del "dato de ayer".  `./venv/bin/python test_de_ayer.py`

`hrv_ayer` y `sueno_horas_ayer` salían de un `shift(1)`, que desplaza por FILAS.
`derived_diario` solo tiene los días CON datos, así que un hueco de dos días le colgaba el
HRV del martes a la noche del jueves. No daba error: daba una correlación falsa, que es el
fallo característico de este proyecto. La cafeína ya se había arreglado así (ver
`test_cafeina.py`); estas dos arrastraban el defecto sin arreglar.
"""
import pandas as pd
import status_pipeline as sp


def df(filas, columna):
    return pd.DataFrame(filas, columns=["fecha", columna])


def ayer(filas, columna="hrv_rmssd"):
    return list(sp.de_ayer(df(filas, columna), columna))


def vacio(v):
    return v is None or pd.isna(v)


# --- días seguidos: cada día carga con el dato del anterior -------------------
d = ayer([("2026-11-01", 60), ("2026-11-02", 65), ("2026-11-03", 70)])
assert vacio(d[0]), "del 31/10 no hay nada"
assert d[1] == 60 and d[2] == 65

# --- EL FALLO QUE SE ARREGLA: un hueco no se rellena con el día equivocado ----
# Con `shift(1)` esto devolvía 60 en la segunda fila, colgándole el HRV del día 1 a la
# noche del día 4. Es el caso que motiva todo el fichero.
d = ayer([("2026-11-01", 60), ("2026-11-04", 70)])
assert vacio(d[1]), f"el hueco de dos días se rellenó con {d[1]}"

# --- un día sin dato no contagia al siguiente ---------------------------------
d = ayer([("2026-11-01", 60), ("2026-11-02", None), ("2026-11-03", 70)])
assert d[1] == 60 and vacio(d[2])

# --- da igual el orden de las filas: manda la fecha, no la posición -----------
# `shift(1)` dependía de que el DataFrame llegara ordenado; esto no.
d = ayer([("2026-11-03", 70), ("2026-11-01", 60), ("2026-11-02", 65)])
assert d[0] == 65 and vacio(d[1]) and d[2] == 60

# --- las horas de sueño van por el mismo camino -------------------------------
d = ayer([("2026-11-01", 7.5), ("2026-11-02", 8.0)], "sueno_horas")
assert vacio(d[0]) and d[1] == 7.5
d = ayer([("2026-11-01", 7.5), ("2026-11-05", 8.0)], "sueno_horas")
assert vacio(d[1]), "el hueco de cuatro días se rellenó"

# --- una fecha ilegible no revienta, solo no aporta ---------------------------
d = ayer([("2026-11-01", 60), ("no es una fecha", 65), ("2026-11-02", 70)])
assert d[2] == 60

# --- fechas repetidas: no revientan, y gana la ÚLTIMA fila --------------------
# Es la mitad de para lo que existen las guardas de `de_ayer`, y sin esta prueba quitar el
# `~index.duplicated(...)` dejaría la suite en verde y reventaría con `InvalidIndexError`
# el primer día duplicado de la hoja. Que gane la última cuadra con `consolidate`, donde
# el dedup va DESPUÉS de ordenar por fecha, así que la última es la más reciente.
d = ayer([("2026-11-01", 60), ("2026-11-01", 61), ("2026-11-02", 70)])
assert d[2] == 61, f"con fecha repetida debería ganar la última fila, salió {d[2]}"

print("OK")
