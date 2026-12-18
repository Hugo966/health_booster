---
artifact: review
feature: F001
kind: task
target: T-03 — `test_entorno.py` y su evidencia, en el árbol de trabajo de `feature/001-env-example-completo` sin commitear (contra `443672a`)
sources: [plan.md@4 (T-03), design.md@4 (C-02, IF-02, D-01, D-02, §5.1, §5.4), requirements.md@2 (REQ-07, REQ-08, NFR-01..NFR-04), .sdd/constitution.md (PR-001, PR-007, PR-008, PR-009, EP-003), .sdd/stack.yaml]
round: 1
verdict: approve
---

# Review: T-03 (`test_entorno.py`), round 1

> Records one independent review round: the findings about the target, judged against the sources it was built from, and the verdict.
> The review judges the work, never its author's explanation of it, and never edits what it reviews.
> A review file is never changed once written. The answers to its findings go in a separate answers file, and the next round is a new review file.

---

## 1. Earlier Findings

No aplica: es la ronda 1.

---

## 2. Findings

Antes de las observaciones, lo que se comprobó **ejecutando**, que es lo que pide el riesgo
de esta tarea (el verde falso). Todo lo de abajo se corrió de verdad contra el árbol de
trabajo, y el `git status` quedó como estaba.

| Criterio | Cómo se comprobó | Resultado |
|---|---|---|
| AC-07.1 | `./venv/bin/python test_entorno.py` | `OK`, salida 0 |
| AC-07.2 | `os.getenv("ZZZ_PRUEBA")` añadido temporalmente a `test_cafeina.py` (un `.py` trackeado que NO es el script), ejecutar, `git checkout --` | `AssertionError: … no declara: ZZZ_PRUEBA`, salida 1. Fichero restaurado byte a byte (`diff` contra copia previa) y `test_cafeina.py` vuelve a dar `OK` |
| AC-07.3 | `git show 665e2fb:.env.example` a un temporal **fuera del repositorio** y las funciones del script contra ese texto | 19 declaradas, **19 faltan**, y el conjunto coincide exactamente con los 19 nombres de `requirements.md@2` AC-01.2. Reproduce la evidencia guardada |
| AC-07.4 / NFR-01 | Inspección de los `import` (`re`, `subprocess`, `pathlib`) y de las rutas abiertas (los `.py` que da `git ls-files`, y `.env.example`) | Ni red, ni `.env`, ni `jarvis.db`, ni `keep.txt`, ni `health-boost-*.json`. No escribe nada |
| AC-07.5 | Lectura de las líneas 2-44 | Están los seis puntos que pide `plan.md@4` T-03 punto 1 |
| AC-08.2 | Conjunto de nombres leídos | 38 nombres, **ninguna `VITE_*`** |
| AC-05.3 | El script y el fichero de evidencia | El script no abre ninguno de los prohibidos; la evidencia contiene solo NOMBRES de variable, ningún valor (importa: el repositorio es público) |
| Invariante `L ⊆ D` (`design.md` §5.1) | 38 leídas, 38 declaradas, `faltan` vacío | Los dos conjuntos son iguales hoy: el patrón no produce ni un falso positivo contra el repositorio real |
| Anclaje de rutas (C-02 punto 2) | Ejecutado desde `dashboard/` y desde `dashboard/frontend/` | `OK` las dos veces, con los 32 ficheros de la raíz. El verde falso que el diseño quería cerrar, cerrado |
| `check=True` (C-02, PR-001) | Script copiado a una carpeta **fuera de todo repositorio** y ejecutado | `CalledProcessError … exit status 128`, salida 1. No hay verde falso por `git` roto (ver R1-01) |
| NFR-02 | `git diff requirements.txt` | Vacío. Un solo fichero, `assert` sin framework, corre con `./venv/bin/python` |
| NFR-03 | `git status` y la suite de `stack.yaml` `commands.test` | Ningún `.py` ni `.ts` del producto cambiado. Los siete `test_*.py` y `node test_vad.cjs` siguen en verde |
| NFR-04 | Inspección | Cabecera, comentarios, nombres (`YO`, `RAIZ`, `LECTURA`, `CLAVE`, `nombres_leidos`, `declaradas`, `ficheros_py`, `mentira`, `faltan`) y mensajes de `assert`, todo en español |
| D-01 (formas de lectura cubiertas) | `git grep` de `from os import`, `environ` sin `os.`, `getenv` sin `os.`, `environ.setdefault/pop` y lecturas con comilla simple | **Cero** apariciones de cualquier forma que el patrón no cubra. La medición que sostiene D-01 sigue siendo cierta hoy |

Las desviaciones del plan que la implementación se tomó (el orden de los `assert` de
texto de mentira, la exclusión por ruta resuelta en vez de por nombre, el `assert` extra de
la línea sangrada, sin `main()`) están **registradas** en `decisions.md`, no improvisadas, y
ninguna cambia lo que la tarea entrega. La del sangrado, además, aprieta la definición de
«declarada» de `requirements.md@2` / IF-01, no la afloja.

### R1-01: `capture_output=True` se traga el mensaje de error de `git`

- **Severity:** Minor
- **Where:** `test_entorno.py:71-72`
- **What is wrong:** `design.md@4` C-02 dice, al describir el fallo: «*si `git` no está o el
  directorio no es un repositorio, el `subprocess` falla con su propio error: se ve, no se
  traga (PR-001)*». Con `capture_output=True`, el `stderr` de `git` queda dentro del objeto
  de la excepción y **no se imprime**: lo que el usuario ve es un `CalledProcessError … exit
  status 128` sin el motivo. El fallo sí se ve —hay excepción y salida distinta de 0, así
  que **no hay verde falso** y PR-001 se respeta en lo esencial—, pero el diagnóstico que el
  diseño prometía mostrar no llega.
- **Evidence:** copiado el script y `.env.example` a una carpeta fuera de todo repositorio y
  ejecutado, la salida completa es
  `subprocess.CalledProcessError: Command '['git', 'ls-files', '*.py']' returned non-zero
  exit status 128.` — en ningún sitio aparece el `fatal: not a git repository` que `git`
  escribió.
- **Recommended fix:** dejar que el `stderr` de `git` salga por la consola (capturar solo el
  `stdout`), o incluir `e.stderr` en lo que se muestra. Es una palabra, y no toca nada más.

### R1-02: el `assert` de cordura no cubre el escenario que su propia cabecera cita

- **Severity:** Minor
- **Where:** `test_entorno.py:83` (`assert len(ficheros) > 10`), y la cabecera, líneas 38-43
- **What is wrong:** `design.md@4` C-02 punto 3 define ese `assert` como «**la red de lo
  anterior**», o sea la red del anclaje de rutas, y la cabecera del script explica el umbral
  con el caso concreto de lanzarlo desde `dashboard/`. Pero si mañana alguien quitara el
  `cwd=RAIZ`, desde `dashboard/` saldrían **22** ficheros, que pasan el `> 10` sin
  inmutarse: la red no atraparía justo el caso con el que se justifica. Lo que de verdad
  cierra ese verde falso es el anclaje, que está puesto y verificado. Añadido: la cabecera
  afirma en presente que lanzado desde `dashboard/` el script «*lista 22 ficheros […] e
  imprime OK*», y eso **no** es lo que ocurre con el código tal como está —se verificó: da
  `OK` habiendo mirado los 32—, así que quien lo compruebe leerá una descripción que no
  corresponde con lo que ve.
- **Evidence:** `git ls-files "*.py"` desde `dashboard/` → **22**; desde la raíz → **32**.
  22 > 10. Y ejecutado desde `dashboard/` y desde `dashboard/frontend/`, el script imprime
  `OK` tras mirar los 32 ficheros de la raíz.
- **Recommended fix:** o subir el umbral a un número que distinga «ha mirado el repositorio
  entero» de «ha mirado una subcarpeta», o —más barato— redactar esas líneas de la cabecera
  en condicional («*si estas rutas no estuvieran ancladas…*»), dejando claro que el `assert`
  es la red de «ha mirado algo» y el anclaje es la defensa. No se toca la lógica.

### R1-03: la evidencia de AC-07.3 nombra una función que no existe

- **Severity:** Minor
- **Where:** `specs/001-env-example-completo/evidence/ac-07.3-plantilla-anterior.txt`, línea
  «*sus funciones puras `leidas` y `declaradas`*»
- **What is wrong:** en `test_entorno.py` las funciones puras son `nombres_leidos` y
  `declaradas`; `leidas` es el **conjunto** que se construye a nivel de módulo (línea 84).
  Quien dentro de seis meses intente reproducir la demostración siguiendo la evidencia
  llamará a una función que no existe. La evidencia es, por AC-07.3, lo único que queda de
  una demostración que a propósito no se convirtió en `assert` permanente (IF-02), así que
  tiene que poder reproducirse a partir de lo que dice.
- **Evidence:** `test_entorno.py:59` define `def nombres_leidos(texto)`; `test_entorno.py:84`
  define `leidas = set()`. El resto de la evidencia sí reproduce exacto: se repitió el
  procedimiento (`git show 665e2fb:.env.example` a un temporal fuera del repositorio) y
  salen las mismas 19 declaradas y los mismos 19 nombres que faltan, idénticos al conjunto
  de AC-01.2.
- **Recommended fix:** corregir el nombre en el fichero de evidencia. Nada más: los números
  y los nombres son correctos.

---

## 3. Verdict

- **Verdict:** Approve
- **Blocking findings:** 0
- **Minor findings:** 3 (R1-01, R1-02, R1-03)
- **Converging:** no aplica (ronda 1)
- **Limits of this review:**
  - **Lo que esta revisión NO abre, por indicación expresa de quien la encarga y porque ya
    está escalado al usuario:** el comentario de Ollama que nombra el modelo del portátil
    (NC-002, R1-02 de T-01) y el comentario caducado de `escucha.py:57-59` (R1-02 de T-02,
    que NFR-03 prohíbe arreglar aquí).
  - **`.env.example` no es el objeto de esta revisión** (va integrado y revisado en T-01 y
    T-02). Solo se usó como entrada del script: se comprobó que declara 38 claves y que
    `leidas − declaradas` es vacío, no si cada comentario suyo es correcto.
  - **No se abrió `.env`, ni `.env.bak.20261112`, ni ningún `health-boost-*.json`** en ningún
    momento (CON-01, AC-05.3). La verificación de que el script no los toca es por
    inspección de sus rutas, no abriéndolos.
  - **No se comprobó qué variables leen los ficheros que no son `.py`** (`run.sh`,
    `desplegar.sh`, unidades de systemd, `.ts`). Queda fuera a propósito: `design.md@4` D-02
    fija la frontera en `git ls-files '*.py'`, y AC-08.2 dice explícitamente que las `VITE_*`
    no se exigen porque no las lee ningún `.py`.
  - **No se verificó el comportamiento en Windows ni con ficheros no UTF-8.** El `encoding`
    explícito está puesto; el repositorio de hoy no tiene ningún `.py` que no sea UTF-8.
  - **La revisión es independiente:** no se escribió ni se vio escribir este código, y no se
    recibió ni el informe ni el razonamiento de quien lo implementó. Las desviaciones se
    leyeron de `decisions.md`, que es el registro del que la metodología permite partir, y
    cada una se comprobó contra el código.

### 3.1 What Should Be Kept

- **El anclaje a `Path(__file__).resolve().parent`, y haberlo verificado ejecutando desde
  dos subcarpetas.** Es lo único que cierra el verde falso que no lanza excepción, y ahora
  está demostrado, no supuesto.
- **Los dos `assert` sobre textos de mentira, y ponerlos los primeros.** Hacen que el script
  no pueda pasar por vacío, y validan las dos funciones puras antes de que nadie dependa de
  ellas.
- **La cabecera entera.** Cumple AC-07.5 con holgura y, sobre todo, deja escrito *dónde se va
  a volver a buscar* (PR-009) lo que más caro sale redescubrir: que el `os.getenv("ZZZ_PRUEBA")`
  de prueba va en OTRO fichero, qué hacer con un rojo falso, y por qué el `assert` de cordura
  no se quita.
- **`check=True` sin `try/except`, y la exclusión del propio fichero.** Las dos líneas que
  separan esta comprobación de una que mienta.
- **Que el script no tenga `main()`:** permite verificar los criterios importándolo, que es
  como se reprodujo AC-07.3 sin tocar nada.
