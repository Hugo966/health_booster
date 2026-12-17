#!/usr/bin/env python3
"""La plantilla declara todo lo que el código lee.  `./venv/bin/python test_entorno.py`

QUÉ SE ROMPE SI ESTO FALLA. Que `.env.example` sirva para montar el proyecto en otra
máquina: si el código lee una variable que la plantilla no nombra, quien copie la
plantilla a su `.env` se queda sin ella. Y eso NO se ve. Una máquina sin `KEEP_DOC_ID`
lee el keep de su disco en vez del de Drive, se desincroniza de la otra y no da ningún
error — es el fallo que abrió este hueco y la excepción viva de `constitution.md` §5.2.
Lo mismo con `JARVIS_USUARIO`: sin ella el asistente llama "el usuario" al dueño y
funciona igual de bien.

QUÉ NO COMPRUEBA: el camino inverso, una clave declarada que ya no lee nadie. Decidido
en `requirements.md` §4: no sobra ninguna hoy, y exigirlo rompería el bloque de las
piezas sin mantener el día que se borre ese código muerto.

Tampoco mira VALORES, solo nombres: que una clave esté declarada no dice que su valor de
ejemplo sea el bueno ni que se pueda dejar vacía (eso lo gobierna `design.md` §5.4).

UN ROJO FALSO: si señala un nombre que nadie lee de verdad, casi seguro es un
`os.getenv("X")` escrito dentro de un comentario o de un docstring — el patrón es una
expresión regular, no el analizador de Python. O se documenta la clave, o se reescribe
el comentario para que no tenga forma de lectura.

DÓNDE MIRA, Y POR QUÉ AHÍ: los `.py` que lista `git ls-files`, nada más. Git es el único
canal entre las dos máquinas del proyecto, así que lo que git no lleva no puede
desincronizar nada: la frontera del problema ES git. (Recorrer el árbol a mano metería
los 4.852 `.py` del `venv/`.) El hueco que queda —un `.py` nuevo todavía sin `git add`—
se cierra solo en cuanto se commitea, que es justo lo que tiene que pasar para que el
problema exista.

ESTE SCRIPT SE SALTA A SÍ MISMO. Lleva dentro, a propósito, textos de mentira con forma
de lectura (`os.getenv("A")`) para comprobar su propio patrón, así que sin esa exclusión
se señalaría a sí mismo y nacería en rojo contra un repositorio sano. No se pierde nada:
él no lee ninguna variable de entorno. Consecuencia que hay que recordar: para probar
que esto falla de verdad, el `os.getenv("ZZZ_PRUEBA")` de prueba va en OTRO `.py`
trackeado; metido aquí dentro no lo vería y la comprobación pasaría en verde.

LAS RUTAS VAN ANCLADAS A ESTA CARPETA (`Path(__file__).resolve().parent`), y ESO es la
defensa, porque `git ls-files` devuelve lo que cuelga del directorio ACTUAL: si no
estuvieran ancladas, lanzarlo desde `dashboard/` listaría 22 ficheros, dejaría fuera el
pipeline entero, no encontraría ninguna variable sin declarar e imprimiría OK. Ese verde
falso llegaría sin lanzar ninguna excepción, así que no bastaría con dejar que reviente.
Con el anclaje puesto, lanzado desde donde sea mira los mismos ficheros de la raíz.

EL `assert` DE CORDURA cubre el escalón de debajo, no ese: que la lista no venga vacía y
que se haya leído alguna variable. No atraparía el caso anterior —22 ficheros pasarían su
umbral de sobra—, pero una comprobación que no ha mirado NADA tampoco puede decir OK, y
ese es un verde falso que tampoco lanza excepción. Por eso no es redundante y no se quita.
"""
import re
import subprocess
from pathlib import Path

YO = Path(__file__).resolve()
RAIZ = YO.parent

# Las tres formas de leer entorno que usa el código. El nombre se captura como
# identificador cualquiera, no solo en mayúsculas: acotarlo a `[A-Z_]` dejaría pasar en
# silencio un os.getenv("mi_var"), y el verde falso es el error que no se perdona.
LECTURA = re.compile(r"""os\.(?:getenv\(|environ\.get\(|environ\[)\s*["']([A-Za-z_][A-Za-z0-9_]*)["']""")
CLAVE = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*)=", re.MULTILINE)


def nombres_leidos(texto):
    """Los nombres de variable de entorno que lee este texto."""
    return set(LECTURA.findall(texto))


def declaradas(texto):
    """Las claves declaradas: `NOMBRE=` al principio de línea. Un comentario no cuenta."""
    return set(CLAVE.findall(texto))


def ficheros_py():
    """Los `.py` que git lleva. Sin `check=True`, un git que falla daría cero ficheros.

    Se captura SOLO el `stdout`: el `stderr` de git sale por la consola, o el motivo del
    fallo (`fatal: not a git repository`) se quedaría dentro de la excepción y quien lo
    ejecute vería un `exit status 128` a secas.
    """
    salida = subprocess.run(["git", "ls-files", "*.py"], cwd=RAIZ, check=True,
                            stdout=subprocess.PIPE, text=True).stdout
    return [RAIZ / linea for linea in salida.splitlines() if linea]


# --- el patrón de lectura saca las tres formas, y la declaración solo lo que está al principio de línea
mentira = 'os.getenv("A")  os.environ.get("B")  os.environ["C"]'
assert nombres_leidos(mentira) == {"A", "B", "C"}, nombres_leidos(mentira)
assert declaradas("UNA=1\n# OTRA=2\n  SANGRADA=3\n") == {"UNA"}, "una clave comentada no está declarada"

# --- cordura: una comprobación que no ha mirado nada no puede decir OK
ficheros = ficheros_py()
assert len(ficheros) > 10, f"git ls-files devolvió {len(ficheros)} ficheros: ¿se lanzó desde otro sitio?"
leidas = set()
for f in ficheros:
    if f != YO:
        leidas |= nombres_leidos(f.read_text(encoding="utf-8"))
assert leidas, "cero variables leídas en todo el repositorio: el patrón no está mirando nada"

# --- lo de verdad: todo lo que el código lee tiene que estar en la plantilla
faltan = leidas - declaradas((RAIZ / ".env.example").read_text(encoding="utf-8"))
assert not faltan, "el código lee variables que `.env.example` no declara: " + ", ".join(sorted(faltan))

print("OK")
