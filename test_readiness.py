#!/usr/bin/env python3
"""Las dos puntuaciones de la pulsera.  `./venv/bin/python test_readiness.py`

`descanso` y `recuperacion` (RM-26). Salen de comparar cada señal con SU línea base, así
que los fallos que importan son los que devuelven un número en vez de un error: una
ventana que se come cuatro meses, un artefacto del reloj que entra como si fuera una
medición, o una puntuación que se inventa la mitad que le falta.
"""
import numpy as np
import pandas as pd
import status_pipeline as sp


def fechas(*dias):
    return pd.to_datetime(pd.Series(list(dias)))


# --- 50 es SU normalidad, no un aprobado --------------------------------------
assert list(sp.a_cien([0])) == [50.0]
assert sp.a_cien([2])[0] > 70 and sp.a_cien([-2])[0] < 30
# Las colas se comprimen: un día muy malo (z = -4, de los peores que verá) baja mucho
# pero no clava la aguja en 0, de donde ya no se movería por mal que fuera el siguiente.
assert 1 < sp.a_cien([-4])[0] < 15 and 85 < sp.a_cien([4])[0] < 99
# Y nunca se sale de la escala, por disparatado que venga el día.
assert 0 <= sp.a_cien([-99])[0] and sp.a_cien([99])[0] <= 100

# --- sin línea base suficiente NO se puntúa -----------------------------------
# Trece días no son una línea base. Puntuar ahí sería comparar contra nada.
f = fechas(*[f"2026-01-{d:02d}" for d in range(1, 14)])
z = sp.z_robusto(pd.Series([7.0] * 13), f)
assert pd.isna(pd.Series(z)).all(), "con 13 días no debería haber puntuación"

# --- LA VENTANA VA EN DÍAS, NO EN FILAS ---------------------------------------
# Veinte días seguidos y luego un salto de medio año. Con `rolling(60)` sobre FILAS, esos
# veinte días viejos seguirían dentro de la "ventana de 60 días" y el día nuevo saldría
# puntuado contra datos de hace seis meses. Es el mismo fallo que RM-03 quitó de los lags
# y RM-05 del ACWR, y aquí no daría error: daría un readiness plausible y falso.
dias = [f"2026-01-{d:02d}" for d in range(1, 21)] + ["2026-08-01"]
val = [7.0 + (i % 3) * 0.5 for i in range(20)] + [4.0]
z = pd.Series(sp.z_robusto(pd.Series(val), fechas(*dias)))
assert pd.notna(z.iloc[19]), "con 20 días seguidos sí debe puntuar"
assert pd.isna(z.iloc[20]), ("el día de agosto se puntuó con los datos de enero: "
                             "la ventana está contando filas, no días")

# --- una señal plana no se puntúa (MAD = 0) -----------------------------------
# Dividir por una dispersión de cero daría infinito, y un infinito pintado en el panel es
# peor que un hueco.
f = fechas(*[f"2026-03-{d:02d}" for d in range(1, 21)])
z = pd.Series(sp.z_robusto(pd.Series([7.0] * 20), f))
assert not np.isinf(z.dropna()).any() and pd.isna(z.iloc[-1])


# --- `recuperacion` EXIGE las dos señales -------------------------------------
def consolidar(filas):
    """filas: (fecha, hrv, fc_reposo, sueno_horas) -> derived_diario."""
    obj = pd.DataFrame(filas, columns=["fecha", "hrv_rmssd", "fc_reposo", "sueno_horas"])
    vacio = pd.DataFrame(columns=["fecha"])
    am = pd.DataFrame([{"fecha": f[0], "sensacion_am": 6} for f in filas])
    pm = pd.DataFrame([{"fecha": f[0], "sensacion_global": 6} for f in filas])
    return sp.consolidate(am, pm, vacio, obj, vacio, vacio)


# 40 días de base para que haya línea base de sobra, con ruido para que el MAD no sea 0.
base = [(f"2026-05-{d:02d}" if d <= 31 else f"2026-06-{d-31:02d}",
         60 + (d % 5), 55 + (d % 3), 7 + (d % 4) * 0.4) for d in range(1, 41)]

out = consolidar(base).set_index("fecha")
assert pd.notna(out.loc["2026-06-09", "recuperacion"]), "con las dos señales debe puntuar"
assert pd.notna(out.loc["2026-06-09", "descanso"])

# Sin HRV ese día: no hay recuperación. NO se rellena con la FC sola.
sin_hrv = base[:-1] + [(base[-1][0], None, base[-1][2], base[-1][3])]
out = consolidar(sin_hrv).set_index("fecha")
assert pd.isna(out.loc["2026-06-09", "recuperacion"]), \
    "faltando el HRV se ha puntuado igual: se está rellenando con la otra señal"
# Pero el descanso sí sale: es otra puntuación y no depende del HRV.
assert pd.notna(out.loc["2026-06-09", "descanso"])

# --- un HRV imposible es un artefacto, no una medición ------------------------
# El reloj marcó 255 el 2026-09-14. Sin recortarlo entra como un día buenísimo y además
# tuerce la línea base los dos meses siguientes.
con_255 = base[:-1] + [(base[-1][0], 255, base[-1][2], base[-1][3])]
out = consolidar(con_255).set_index("fecha")
assert pd.isna(out.loc["2026-06-09", "recuperacion"]), \
    "un HRV de 255 ha entrado como dato bueno"

# --- una señal que la hoja NO tiene no revienta el pipeline -------------------
# Intervals puede no haber mandado nunca una columna. Eso no es un error: es una señal
# ausente, y lo que depende de ella sale vacío. Antes petaba el consolidado ENTERO, o sea
# que un campo que no viene tiraba `derived_diario` al completo.
sin_col = pd.DataFrame([{"fecha": f, "sueno_horas": h} for f, _, _, h in base])
vacio = pd.DataFrame(columns=["fecha"])
am = pd.DataFrame([{"fecha": f[0], "sensacion_am": 6} for f in base])
pm = pd.DataFrame([{"fecha": f[0], "sensacion_global": 6} for f in base])
out = sp.consolidate(am, pm, vacio, sin_col, vacio, vacio).set_index("fecha")
assert out["recuperacion"].isna().all(), "sin HRV ni FC no puede haber recuperación"
assert pd.notna(out.loc["2026-06-09", "descanso"]), "pero el descanso sí sale"

# --- el subjetivo sigue aparte y no se mezcla ---------------------------------
out = consolidar(base)
assert "readiness" in out and out["readiness"].notna().any(), \
    "el readiness de formularios tiene que conservarse, es la serie de comparación"

print("OK")
