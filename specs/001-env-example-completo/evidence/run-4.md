---
artifact: evidence
feature: F001
run: 4
checked: 6e5b80729bfd01d479149dc9f52a6fb9a784996b   # rama feature/001-env-example-completo, árbol limpio
date: 2026-12-18
result: fail
upstream: [requirements.md@5, design.md@6, plan.md@5]
---

# Evidencia: Completar `.env.example`

> Qué enseñó la comprobación completa de la feature: los chequeos que corrieron y su
> resultado, qué prueba cada criterio de aceptación, cómo se verificó cada cualidad y qué
> falló. Dice lo que se OBSERVÓ, nunca lo que se esperaba.

**Esta ejecución es la ÚLTIMA por decisión del dueño** (H-09, `decisions.md`): pase o no
pase, la feature se cierra después y lo que quede sin arreglar va al roadmap, no reabre
F001. El informe no abre otra ronda: informa la decisión de cierre.

**Qué cambió desde la ejecución 3** (commits `d722553` y `6e5b807`): los dos defectos de
plantilla de la ronda 3 corregidos (`JARVIS_MULETILLAS` y `ELEVENLABS_SPEED`), la fila de
`ANTHROPIC_API_KEY` de `design.md` §5.2 y la línea equivalente de `plan.md` puestas al día,
la justificación de REQ-08 de `requirements.md` corregida, y `JARVIS_PROVEEDOR` ampliada con
el valor `falso` y la forma `proveedor:modelo`. **Nada de eso se ha heredado: todo lo que
sigue se volvió a medir en esta ejecución.**

---

## 1. Chequeos

Todos lanzados sobre el espacio de trabajo de la feature en `6e5b807`, con el árbol limpio
(`git status --short` vacío antes y después).

| Chequeo | Comando | Resultado | Notas |
|---|---|---|---|
| Pruebas: cafeína | `./venv/bin/python test_cafeina.py` | Pass | `rc=0`, imprime `OK` |
| Pruebas: entorno | `./venv/bin/python test_entorno.py` | Pass | `rc=0`, imprime `OK` (es la comprobación de REQ-07) |
| Pruebas: entreno | `./venv/bin/python test_entreno.py` | Pass | `rc=0` |
| Pruebas: formularios | `./venv/bin/python test_formularios.py` | Pass | `rc=0`, `OK` + `OK precarga` |
| Pruebas: memoria | `./venv/bin/python test_memoria.py` | Pass | `rc=0` |
| Pruebas: meteo | `./venv/bin/python test_meteo.py` | Pass | `rc=0`, `ok — 6 casos` |
| Pruebas: panorama | `./venv/bin/python test_panorama.py` | Pass | `rc=0` |
| Pruebas: vocabulario | `./venv/bin/python test_vocabulario.py` | Pass | `rc=0` |
| VAD (Node) | `node test_vad.cjs` | Pass | `rc=0`, `OK` |
| Comprobación estática + build | `cd dashboard/frontend && npm run build` | Pass | `rc=0`, `tsc -b && vite build`, 857 módulos, `built in 3.18s`. El aviso de chunk >500 kB es anterior a la feature |

**10 de 10 en verde.** `stack.yaml` §commands lista 7 `test_*.py`; hay 8 porque esta feature
añade `test_entorno.py`. El `stack.yaml` **no se ha puesto al día con el octavo** (ver §4,
Fallo 4).

### 1.1 Fallos conocidos

`state.yaml` → `known-failures: []`. La línea base del 2026-12-17 dejó cero fallos conocidos,
así que **cualquier rojo sería de esta feature**. No hubo ninguno.

---

## 2. Trazabilidad

24 criterios de aceptación, repartidos en 8 requisitos. Contados uno a uno: REQ-01 → 3,
REQ-02 → 4, REQ-03 → 3, REQ-04 → 2, REQ-05 → 3, REQ-06 → 2, REQ-07 → 5, REQ-08 → 2.
3+4+3+2+3+2+5+2 = **24**.

`requirements.md` §4 decide a propósito que la comprobación de REQ-07 **no** verifique el
contenido de los comentarios, así que los criterios de REQ-02, REQ-03 y REQ-04 se demuestran
por inspección (§2.1). De los 24: **7 por ejecución o experimento, 9 por un script de
recuento escrito y lanzado en esta ejecución, 8 por inspección pura** (7+9+8 = 24; los tres
criterios que usan las dos vías —AC-03.3, AC-05.2 y AC-06.2— se cuentan con el script).

| Requisito | Criterio | Componentes | Tareas | Prueba | Resultado |
|---|---|---|---|---|---|
| REQ-01 | AC-01.1 | C-01, C-02 | T-01..T-03 | `test_entorno.py` (línea 101-102) + recuento R-1 | Pass |
| REQ-01 | AC-01.2 | C-01 | T-01, T-02 | Recuento R-1 | Pass |
| REQ-01 | AC-01.3 | C-01 | T-01, T-02 | Recuento R-1 contra `665e2fb` | Pass |
| REQ-02 | AC-02.1 | C-01 | T-01, T-02 | Recuento R-2 + barrido §2.3 | Pass a la letra (salvedad: Fallos 2 y 6) |
| REQ-02 | AC-02.2 | C-01 | T-01 | Inspección I-1 (contrastada contra el código) | Pass |
| REQ-02 | AC-02.3 | C-01 | T-01 | Inspección I-2 | Pass a la letra (salvedad: Fallo 3) |
| REQ-02 | AC-02.4 | C-01 | T-01 | Recuento R-3 | Pass |
| REQ-03 | AC-03.1 | C-01 | T-02 | Inspección I-3 | Pass |
| REQ-03 | AC-03.2 | C-01 | T-01 | Inspección I-4 | Pass |
| REQ-03 | AC-03.3 | C-01 | T-01, T-02 | Inspección I-5 + recuento R-4 | Pass |
| REQ-04 | AC-04.1 | C-01 | T-02 | Inspección I-6 | Pass |
| REQ-04 | AC-04.2 | C-01 | T-01, T-02 | Inspección I-7 | Pass |
| REQ-05 | AC-05.1 | C-01 | T-01, T-02 | Recuento R-5 | Pass |
| REQ-05 | AC-05.2 | C-01 | T-01, T-02 | Recuento R-6 + inspección I-8 | Pass |
| REQ-05 | AC-05.3 | — | — | Inspección I-9 (registro de esta ejecución) | Pass |
| REQ-06 | AC-06.1 | C-01 | T-01 | Recuento R-6 | Pass |
| REQ-06 | AC-06.2 | C-01 | T-01, T-02 | Recuento R-6 + inspección I-8 | Pass |
| REQ-07 | AC-07.1 | C-02 | T-03 | Ejecución (`rc=0`, `OK`) | Pass |
| REQ-07 | AC-07.2 | C-02 | T-03 | Experimento E-01 | Pass |
| REQ-07 | AC-07.3 | C-02 | T-03 | Experimento E-02 | Pass |
| REQ-07 | AC-07.4 | C-02 | T-03 | Experimento E-03 | Pass |
| REQ-07 | AC-07.5 | C-02 | T-03 | Inspección I-10 | Pass |
| REQ-08 | AC-08.1 | C-01 | T-01 | Recuento R-7 + experimento E-04 | Pass |
| REQ-08 | AC-08.2 | C-02 | T-03 | Ejecución de `test_entorno.py` + recuento R-7 | Pass |

**24 de 24 con prueba. Ninguno sin evidencia. Ninguno falla a la letra.**

### 2.1 Inspecciones, recuentos y experimentos

**Recuentos (script lanzado en esta ejecución; lee `.env.example`, `git ls-files '*.py'` y
`git show 665e2fb:.env.example`):**

- **R-1** — Claves declaradas hoy: **38**. Antes (`665e2fb`): **19**. Nombres leídos por el
  código: **38**. `leídas − declaradas` = **∅**; `declaradas − leídas` = **∅**;
  `antes − ahora` = **∅** (ninguna desapareció). Las 19 nuevas son **exactamente** la lista
  de AC-01.2 (comparación de conjuntos: `True`). → AC-01.1, AC-01.2, AC-01.3.
- **R-2** — Las **38** claves llevan marca de carácter en su comentario. Sin marca: **0**.
  Reparto: **24 `[=]`, 8 `[~]`, 6 `[!]`** (24+8+6 = 38). `[=]` dejadas vacías: **1**
  (`JARVIS_SESION`), que es justo lo que la leyenda del bloque 0 declara («Hay UNA que va
  vacía a propósito»). → AC-02.1.
- **R-3** — Comentario de los ocho bloques que AC-02.4 protege (los cinco `GROQ_*`, los dos
  `OLLAMA_*` y `JARVIS_USUARIO`), medido en caracteres antes y después: **ninguno encogió**
  (571→575, 645→723, 142→146, 137→362, 106→162, 73→145, 465→581, 248→252). → AC-02.4.
- **R-4** — `load_dotenv` aparece en **exactamente 5** ficheros `.py` trackeados
  (`proveedor.py`, `sheets.py`, `servidor_voz.py`, `respaldar_memoria.py`,
  `status_pipeline.py`), que es lo que afirma la justificación de REQ-03. → AC-03.3.
- **R-5** — Las **10** claves de AC-05.1 con valor no vacío: **0**. En total, 11 vacías y 27
  con valor. → AC-05.1.
- **R-6** — Cada valor de ejemplo contra el default del código, extraído del código con una
  expresión regular sobre los 32 `.py` trackeados: **26 coinciden o no aplican, 12 difieren**,
  y las 12 están explicadas en la propia plantilla: 6 claves vacías sin default en el código
  (`INTERVALS_API_KEY`, `INTERVALS_ATHLETE_ID`, `SHEET_ID`, `ANTHROPIC_API_KEY`,
  `DRIVE_EXCEL_ID`, `GOOGLE_SA_JSON` con su marcador falso), `GROQ_MODELO` y `GROQ_ESFUERZO`
  (el comentario dice que el código no trae default y por qué el ejemplo es ese),
  `JARVIS_SESION` (el comentario dice que el default NO se reproduce a propósito),
  `JARVIS_USUARIO` (`[~]`, el comentario dice que vacía da «el usuario»), `KEEP_TXT` (el
  comentario dice literalmente que el código **no** tiene default y que `./keep.txt` es un
  ejemplo) y `OLLAMA_MODELO` (7b vs 3b, con la medida de VRAM, que es el caso que AC-06.2 pone
  como modelo). `INTERVALS_REINTENTOS`, `INTERVALS_ESPERA_S` e `INTERVALS_ESPERA_MAX_S`
  **coinciden** con `6`, `60` y `300`. → AC-05.2, AC-06.1, AC-06.2.
- **R-7** — `VITE_*` declaradas como clave al principio de línea: **0**. Menciones de `VITE_`
  en comentarios: **3** (`VITE_API_BASE`, `VITE_TTS_URL`, `VITE_JARVIS_PROVEEDOR`, líneas
  22-27). `dashboard/frontend/.env.production` está trackeado y declara **DOS** claves
  (`VITE_API_BASE`, `VITE_TTS_URL`); la tercera solo aparece en `chat.ts:29`. → AC-08.1,
  AC-08.2.

**Inspecciones:**

- **I-1** (AC-02.2) — `GOOGLE_SA_JSON`: dice que el pipeline sale nombrándola
  (`status_pipeline.py:573-576`, verificado), que el backend revienta con `KeyError`
  (`sheets.py:48`, `os.environ[...]`) y que el respaldo de la memoria revienta igual aunque
  `JARVIS_BUCKET` esté puesta (`respaldar_memoria.py:44`, detrás del `if not BUCKET` de
  `:52`). `SHEET_ID`: igual (`sheets.py:71,117`). `ANTHROPIC_API_KEY`: dice que hace falta
  **siempre**, también con `ollama`; verificado en **sus dos lecturas** —`chat.py:592` dentro
  de `_cliente()`, que usa `enrutar()` en cada mensaje sin mirar `JARVIS_PROVEEDOR` y cuyo
  `except Exception: pass` (`chat.py:625-626`) se traga el `KeyError` devolviendo
  `{"respuesta": "", "muletilla": ""}`; y `proveedor.py:178`, en el `__init__` de
  `ProveedorAnthropic`, que no está protegido—. Que una muletilla vacía deje al usuario sin
  **ninguna** (ni a medida ni pregrabada) se comprobó en `main.py:331` (`if ruta["muletilla"]:`
  envuelve las dos vías). Pass.
- **I-2** (AC-02.3) — `KEEP_DOC_ID` dice las tres cosas que el criterio exige: que se lee el
  fichero local `KEEP_TXT`, que **no hay error**, y que esa máquina trabaja con un keep que
  puede estar atrasado. Las tres son ciertas (`entreno_pipeline.leer_keep:362-391`). Pass a la
  letra; ver Fallo 3 por la cuarta frase, que el criterio no pide.
- **I-3** (AC-03.1) — las siete del bloque 6 están bajo una cabecera que dice «ESOS TRES
  PROCESOS NO CARGAN EL `.env`: escribir un valor aquí NO SURTE EFECTO. … hay que EXPORTARLA
  en el entorno del proceso» (líneas 238-240). Comprobado además que **nada del repositorio
  arranca** `escucha.py`, `servidor.py` ni `servidor_xtts.py` (`git grep` sobre `*.sh`,
  `*.service`, `*.json`) y que `run.sh` no exporta el `.env`. Pass.
- **I-4** (AC-03.2) — líneas 208-210: «Las dos siguientes las lee también
  `dashboard/tts/servidor_xtts.py`, que NO carga el `.env`; pero el que está vivo es el
  servicio de voz, y PARA ÉL ESTE `.env` SÍ VALE». `servidor_voz.py:47` carga el `.env`;
  `servidor_xtts.py` no. Pass.
- **I-5** (AC-03.3) — fuera del bloque 6 y de esas tres líneas, **ninguna** variable lleva
  advertencia de exportación. Las de los bloques 1-5 las leen el pipeline, el backend, el
  servicio de voz o el respaldo de la memoria, los cuatro con `.env` cargado. Verificado
  además el **orden de carga** del backend, que es donde podría haber un falso cumplimiento:
  `main.py:15 import chat` → `chat.py:27 import briefing` → `briefing.py:24 from sheets import
  fetch_all` → `sheets.py:18 load_dotenv(...)`, **antes** de `briefing.py:33 import
  personalidad`, que es quien lee `JARVIS_USUARIO` a nivel de módulo (`personalidad.py:21`).
  Pass.
- **I-6** (AC-04.1) — cabecera del bloque 6: «PIEZAS QUE HOY NO SE USAN — NO HACE FALTA
  RELLENAR NADA DE AQUÍ» y «El sistema entero funciona sin tocar nada de este bloque: ninguno
  de estos valores hay que conseguirlo». Pass.
- **I-7** (AC-04.2) — el bloque 1 se titula «SIN ESTO NO ARRANCA EL PIPELINE» y su cabecera
  nombra las cuatro que `status_pipeline.py` comprueba antes de hacer nada; para el backend,
  los comentarios de `GOOGLE_SA_JSON` y `SHEET_ID` dicen que revienta con `KeyError`. La
  leyenda de arriba dice que los bloques van «primero lo mínimo para arrancar y al final lo
  que no hace falta tocar», y así están. Pass.
- **I-8** (AC-05.2, AC-06.2) — los 12 casos de R-6, uno a uno, contra su comentario. Ninguno
  es un valor real: el único con pinta de dato es `ELEVENLABS_VOICE_ID`, que es literalmente
  el default público de `servidor_voz.py:50`. Pass.
- **I-9** (AC-05.3) — **en esta ejecución no se abrió `.env`, ni `.env.bak.*`, ni ningún
  `health-boost-*.json`.** Los únicos ficheros de configuración leídos fueron `.env.example`,
  `git show 665e2fb:.env.example` y `dashboard/frontend/.env.production`, los tres trackeados
  y públicos. El experimento E-03 lo confirma también para el script. Pass.
- **I-10** (AC-07.5) — `test_entorno.py:4-10`, bajo el rótulo «QUÉ SE ROMPE SI ESTO FALLA»,
  dice qué deja de ser cierto (que la plantilla sirva para montar el proyecto en otra máquina)
  y por qué no se vería (el caso de `KEEP_DOC_ID`, que no da ningún error). Pass.

**Experimentos (los tres que tocaron ficheros se revirtieron; `git status --short` quedó
vacío):**

- **E-01** (AC-07.2) — se añadió `_z = os.getenv("ZZZ_PRUEBA")` al final de
  `dashboard/backend/huecos.py` (otro `.py` trackeado, no el propio script) y se lanzó la
  comprobación: `rc=1` y `AssertionError: el código lee variables que '.env.example' no
  declara: ZZZ_PRUEBA`. Revertido con la copia previa. Pass.
- **E-02** (AC-07.3) — árbol de trabajo aparte (`git worktree add --detach` sobre `665e2fb`,
  en el scratchpad, para no tocar la plantilla de hoy), con el `test_entorno.py` de HOY
  copiado dentro. `rc=1` y el mensaje nombra **19** nombres, que son exactamente los de
  AC-01.2: `ELEVENLABS_API_KEY, ELEVENLABS_MODELO, ELEVENLABS_MODELO_RAPIDO, ELEVENLABS_SPEED,
  ELEVENLABS_STABILITY, ELEVENLABS_VOICE_ID, INTERVALS_ESPERA_MAX_S, JARVIS_BACKEND,
  JARVIS_BUCKET, JARVIS_MULETILLAS, JARVIS_REF_AUDIO, JARVIS_SESION, JARVIS_STT, JARVIS_TTS,
  JARVIS_TTS_MODELO, JARVIS_TTS_SPEED, JARVIS_TTS_TEMP, JARVIS_XTTS_DIR, KEEP_DOC_ID`.
  Árbol de trabajo eliminado y `git worktree prune`. Pass.
- **E-03** (AC-07.4, NFR-01) — la comprobación lanzada bajo un `sys.addaudithook` que registra
  `socket.connect`, `socket.getaddrinfo`, `urllib.Request`, `http.client.connect`,
  `subprocess.Popen` y `open`. Resultado: **0 eventos de red**, **1 subproceso**
  (`['git', 'ls-files', '*.py']`), **62 aperturas, todas en modo lectura (0 en escritura)** y
  **0 sensibles** (ni `.env` real, ni `jarvis.db`, ni `health-boost-*`, ni `keep.txt`).
  **Control positivo**: el mismo auditor sobre un script que abre un `jarvis.db` de mentira sí
  lo marca (1 apertura sensible), así que el cero no es un cero vacío. Pass.
- **E-04** (AC-08.1) — `loadEnv` de Vite llamado sobre `dashboard/frontend/`, con
  `VITE_JARVIS_PROVEEDOR=exportado` en el entorno. En modo `production` devuelve las tres
  (`VITE_API_BASE`, `VITE_TTS_URL`, `VITE_JARVIS_PROVEEDOR`); en modo `development` devuelve
  **solo la exportada**, o sea que `.env.production` NO se lee con `npm run dev`, que es lo
  que afirma la cabecera. `git check-ignore` confirma que `dashboard/frontend/.env.local` cae
  bajo `.gitignore:7` (`.env.*`). Pass.
- **E-05** (anclaje de rutas de C-02) — `_zz = os.getenv("ZZZ_RAIZ")` añadido a
  `status_pipeline.py` (en la RAÍZ) y la comprobación lanzada **desde `dashboard/`**, donde
  `git ls-files '*.py'` devuelve 22 ficheros, y no los 33 que devuelve desde la raíz (de los
  que el script lee 32, porque se salta a sí mismo). `rc=1` nombrando
  `ZZZ_RAIZ`: el anclaje a `Path(__file__).resolve().parent` funciona y el verde falso que el
  diseño temía no se produce. Revertido. Pass.

### 2.2 Lo que NO cubre esta trazabilidad

- Los criterios de REQ-02, REQ-03 y REQ-04 son juicios sobre prosa y se demuestran por
  inspección, por decisión escrita en `requirements.md` §4. Un criterio puede **pasar a la
  letra** con una frase del comentario equivocada: ha ocurrido en las cuatro ejecuciones, y
  vuelve a ocurrir aquí (Fallos 2, 3 y 6). Es el límite estructural de esta feature, no un
  descuido de esta ejecución.
- La comprobación de REQ-07 mira **nombres, no valores**. Que `.env.example` declare una clave
  no dice nada sobre si su comentario es cierto. Eso lo cubre el barrido de §2.3, que es
  manual.

### 2.3 Barrido de comportamiento de las 38 variables (rehecho desde cero)

Método, el que H-09 fija como criterio de parada: para **cada** variable se listaron **todas**
sus lecturas en lo que git lleva (`os.getenv` / `os.environ.get` / `os.environ[...]` en los 32
`.py` trackeados, sin contar el propio `test_entorno.py`) y se contrastó **cada afirmación de
su comentario contra lo que el código HACE con el valor en cada una de esas lecturas** —no
contra su valor por defecto, que es lo que miraban los barridos de las rondas 1 y 2 y por
donde se colaron `JARVIS_MULETILLAS` y `ELEVENLABS_SPEED`—. Donde el efecto sigue fuera de
Python (el frontend), se siguió hasta ahí.

**53 lecturas en 17 ficheros, para 38 nombres.** Comprobadas: **38 de 38.** Cuadran: **35.**
No cuadran: **3** (`ELEVENLABS_API_KEY`, `KEEP_DOC_ID` y `ELEVENLABS_SPEED`, Fallos 2, 3 y 6
de §4).

> **CORRECCIÓN POSTERIOR A LA REVISIÓN.** La primera versión de esta sección decía «36 cuadran,
> 2 no» y certificaba `ELEVENLABS_SPEED` como **cierta**. La revisión de la ronda 4 (R4-01)
> demostró que no lo es, y al comprobarlo se confirmó: ver el Fallo 6 de §4. El recuento de
> arriba ya es el corregido. Este barrido, que es el criterio de parada que H-09 fija, **dejó
> pasar una frase falsa en una de las dos variables que la ronda anterior venía a arreglar**;
> eso se dice aquí y no se esconde en §4.

Las dos correcciones de `d722553` se comprobaron una a una. **Una es exacta y la otra no**:

- `JARVIS_MULETILLAS` — la plantilla dice ahora que el servicio crea la carpeta al arrancar y
  genera las que falten, que lo dice por el log y que publica cuántas hay en `/salud`.
  Verificado en `servidor_voz.py`: `_preparar_muletillas()` hace `mkdir(parents=True,
  exist_ok=True)` (`:257-264`), genera con `_de_elevenlabs` las que no existan o pesen menos
  de 1000 bytes (`:265-274`), imprime `[muletillas] generada …` por cada una (`:271`) y
  `/salud` devuelve `"muletillas": len(_muletillas_hechas())` (`:291`). Y que sin
  `ELEVENLABS_API_KEY` la carpeta se queda a cero y sale en el log: `_de_elevenlabs` lanza
  `RuntimeError("sin ELEVENLABS_API_KEY")` y el `except` imprime `[muletillas] falló …` antes
  del `return` (`:272-274`). Cierto punto por punto.
- `ELEVENLABS_SPEED` — la plantilla dice que solo la aceptan v2/Flash, que v3 la rechaza con
  un 422 y que con el `eleven_v3` que ella misma entrega no toca la voz de las respuestas,
  «solo la de las muletillas, que van por el modelo rápido». **Las dos primeras mitades son
  ciertas** (`servidor_voz.py:99-103`: `es_v3 = modelo.startswith("eleven_v3")` y `if not
  es_v3: ajustes["speed"] = VELOCIDAD`). **La tercera es falsa**: las muletillas pregrabadas
  NO van por el modelo rápido. Ver el Fallo 6. **No cuadra.**

Y la tercera corrección de esta tanda, `JARVIS_PROVEEDOR`: la plantilla añade el valor `falso`
y la forma `proveedor:modelo`. Verificado en `proveedor.py:343-354`: `spec.partition(":")`, y
las tres ramas `anthropic` / `ollama` / `falso`. Cierto.

**Lo que el barrido encontró y nadie tenía apuntado (los dos de §4; el tercero, el Fallo 6,
lo encontró la revisión y no este barrido):**

- `ELEVENLABS_API_KEY` (`.env.example:178-181`) — Fallo 2.
- `KEEP_DOC_ID` (`.env.example:66-70`) — Fallo 3.

**Lo comprobado que cuadra, por bloques** (una línea por variable, con la lectura contra la
que se contrastó):

Bloque 1 — `INTERVALS_API_KEY` (`status_pipeline.py:42`, usada en `:54`; el `missing` de
`:573-576` sale con el texto exacto que cita la plantilla) ✓ · `INTERVALS_ATHLETE_ID` (`:43`,
usada en `/athlete/<ID>/wellness` en `:79` y `:166`) ✓ · `GOOGLE_SA_JSON` (5 lecturas:
`status_pipeline.py:44`, `sheets.py:48`, `formularios.py:238`, `entreno_pipeline.py:375`,
`respaldar_memoria.py:44`) ✓ · `SHEET_ID` (6 lecturas: `status_pipeline.py:45`,
`sheets.py:71,117`, `formularios.py:246`, `ajustes.py:41`, `plan_pestanas.py:80`) ✓.

Bloque 2 — `DRIVE_EXCEL_ID` (`:47`; el aviso de `:299` es literal, carácter por carácter, y
`drive_lookups()` devuelve `{}` en `:236-237`) ✓ · `KEEP_TXT` (`status_pipeline.py:46` **sin
default** y `entreno_pipeline.py:370` con default `""`; el aviso de `:296` nombra las dos
variables y `build_entreno` devuelve vacío, o sea que se salta el entreno entero) ✓ ·
`INTERVALS_REINTENTOS` / `INTERVALS_ESPERA_S` / `INTERVALS_ESPERA_MAX_S` (`:74-76`, los tres
dentro de un `int(...)` de nivel de módulo → `ValueError` con la clave vacía; usados en
`:135-140`, donde `ESPERA_MAX_S` es de verdad el tope **total** gastado y no el de una espera)
✓.

Bloque 3 — `JARVIS_USUARIO` (`personalidad.py:21`, `.strip() or "el usuario"`; orden de carga
verificado en I-5) ✓ · `JARVIS_PROVEEDOR` (`main.py:75` y `proveedor.py:343`: vacía, `main.py`
coge la rama de «no es ollama» y se salta el precalentado sin decir nada, y el `ValueError`
sale en el primer mensaje, que es exactamente lo que dice la plantilla) ✓ · `OLLAMA_URL`
(`proveedor.py:29`) ✓ · `OLLAMA_MODELO` (`:32`, default `qwen2.5:7b` ≠ ejemplo `qwen2.5:3b`,
diferencia justificada con la medida de VRAM) ✓ · `ANTHROPIC_API_KEY` (ver I-1; además
`anthropic.Anthropic(api_key="")` **construye sin lanzar**, medido en esta ejecución, que es
lo que respalda la frase «declarada y VACÍA tampoco avisa») ✓ · `ANTHROPIC_MODELO` (`:33`) ✓ ·
`GROQ_API_KEY` (`rapido.py:52`, y `disponible()` en `:109-111` apaga la pieza sin romper nada)
✓ · `GROQ_MODELO` (`:53`, default vacío a propósito; el ERROR del catálogo caducado existe de
verdad: `log.error` en el `status_code == 404` de `:177-186`) ✓ · `GROQ_ESFUERZO` (`:67`, y
`:165-166` solo lo mete en el cuerpo `if ESFUERZO`) ✓ · `GROQ_TIMEOUT_MS` (`:59`, `float(...)`
de nivel de módulo, y `main.py:22` importa `rapido` al arrancar → se cae el backend entero,
no solo las muletillas) ✓ · `GROQ_URL` (`:51`) ✓.

Bloque 4 — `ELEVENLABS_VOICE_ID` (`servidor_voz.py:50`, el valor de la plantilla es el default
del código) ✓ · `ELEVENLABS_MODELO` (`:55`, `eleven_v3`) ✓ · `ELEVENLABS_MODELO_RAPIDO`
(`:57`, `eleven_flash_v2_5`, usado solo cuando `rapido=True` en `:98`) ✓ ·
`ELEVENLABS_STABILITY` (`:60`, `float(...)` de módulo, y va siempre en `ajustes`) ✓ ·
`ELEVENLABS_SPEED` (ver arriba) ✓ · `JARVIS_MULETILLAS` (ver arriba) ✓ · `JARVIS_XTTS_DIR` y
`JARVIS_REF_AUDIO` (dos lecturas cada una: `servidor_voz.py:66-67` y `servidor_xtts.py:32,34`;
en `servidor_voz.py` solo las usa `_cargar_xtts()`, o sea solo el respaldo local, como dice la
plantilla) ✓.

Bloque 5 — `JARVIS_BUCKET` (`respaldar_memoria.py:38`; el aviso de `:51-53` es literal y
`return 0`, así que el cron lo da por bueno) ✓.

Bloque 6 — `JARVIS_BACKEND` (`escucha.py:55`) ✓ · `JARVIS_TTS` (`:56`) ✓ · `JARVIS_SESION`
(`:61`, y `sesion()` en `:64-71` pega la fecha; el navegador la monta igual en `chat.ts:78-85`
con su propia base fija; exportada y vacía da `-AAAA-MM-DD`) ✓ · `JARVIS_STT` (`:92`) ✓ ·
`JARVIS_TTS_MODELO` (`servidor.py:36`; el comentario del código confirma que el default es la
variante grande y que sirve para alternar sin tocar código) ✓ · `JARVIS_TTS_SPEED` y
`JARVIS_TTS_TEMP` (`servidor_xtts.py:37,39`, `float(...)` de módulo). Comprobado además que
`servidor_voz._de_xtts` **no** las lee —cablea `temperature=0.65, speed=1.15` en `servidor_voz.py:141`—, que
es coherente con que la plantilla las ponga solo en el bloque 6 y no prometa nada del servicio
vivo ✓.

**Afirmaciones de cabecera comprobadas aparte del barrido:** que una `[=]` declarada y vacía
devuelve la cadena vacía y no el default (cierto, es cómo funciona `os.getenv`); que hay
**exactamente una** `[=]` vacía (R-2: `JARVIS_SESION`); que Vite no lee este fichero (E-04); y
las seis afirmaciones del párrafo de las `VITE_*` (R-7 + E-04).

---

## 3. Cualidades

| NFR | Cómo se verificó | Objetivo | Medido | Resultado |
|---|---|---|---|---|
| NFR-01 | Experimento E-03 (audit hook) | 0 peticiones de red, 0 lecturas de `.env` / `jarvis.db` / la hoja | 0 red, 0 aperturas sensibles, 0 aperturas en escritura, 1 subproceso (`git ls-files`) | Pass |
| NFR-02 | Inspección + `git diff` | un fichero, sin dependencias nuevas | `test_entorno.py`, 104 líneas, importa solo `re`, `subprocess` y `pathlib` (stdlib); `git diff 665e2fb HEAD -- requirements.txt` → **0 líneas** | Pass |
| NFR-03 | `git diff --name-only main HEAD` | solo la plantilla, el script y documentación | Fuera de `specs/`, los únicos ficheros que difieren de `main` son **`.env.example`** y **`test_entorno.py`**. `dashboard/escucha/escucha.py` sale en el diff contra la base `665e2fb` pero es **idéntico a `main`** (`git diff main HEAD -- …` → 0 líneas): viene del merge `be9f533`, no de la feature. Ningún `.py` ni `.ts` del producto tocado. Las 10 comprobaciones siguen pasando | Pass |
| NFR-04 | Inspección | todo en español; commits en inglés | `.env.example` y `test_entorno.py`, íntegramente en español, comentarios y mensajes de error incluidos. Los 14 mensajes de commit de la rama, en inglés; los dos últimos cierran con `Co-Authored-By: Claude Opus 5` | Pass |
| NFR-05 | Inspección (AC-04.2 y AC-02.1) | montar el proyecto sin abrir ningún `.py` | Se puede: cada variable dice su carácter, el bloque 1 dice el mínimo y el bloque 6 dice que no hay que rellenarlo. **Con tres salvedades**: las frases de los Fallos 2, 3 y 6 son precisamente lo que un lector sin el código delante no puede contrastar | Pass con salvedad |

### 3.1 Cualidades sin verificar

Ninguna. `requirements.md` marca NFR-05 como `Provisional` porque es un juicio y no una
medida, no porque falte entorno para verificarla; se verifica por inspección, como dice su
campo *Verificar*. No se abre entrada de decisión nueva.

---

## 4. Lo que falló

### Fallo 1: `design.md`@6 y `plan.md`@5 arrastran todavía parte del Fallo 3 de la ejecución 3

- **Concierne:** el registro (`design.md` §5.2, `plan.md`), no el producto. Ningún criterio
  de aceptación falla por esto.
- **Observado:** `d722553` corrigió la fila de `ANTHROPIC_API_KEY` de `design.md` §5.2 y la
  línea equivalente de `plan.md`, pero dejó tres cosas que el `blocked-by` de `state.yaml`
  pedía en el mismo fallo:
  1. **`design.md:312`**, fila de `JARVIS_MULETILLAS`: «Busca las muletillas donde dice el
     default; **si no están, no suenan**». Es la afirmación que `d722553` acaba de corregir en
     la plantilla por ser falsa: el servicio las genera al arrancar. §5.2 dice de sí misma, en
     su encabezado (`:280-281`), que «Build escribe los comentarios **desde esta tabla**, sin
     volver a deducirlos», que es exactamente el argumento por el que la fila de
     `ANTHROPIC_API_KEY` sí se arregló.
  2. **`design.md:306`**, fila de `ELEVENLABS_API_KEY`: sigue sin el respaldo XTTS, que es lo
     que el `blocked-by` nombraba («arrastra también la fila de `ELEVENLABS_API_KEY`, sin el
     respaldo XTTS»). *(El `blocked-by` la situaba en `:303` porque estaba escrito sobre
     `design.md@5`, cuyo frontmatter tenía tres líneas menos; lo señaló R4-04 y se comprobó.)*
  2bis. **`design.md:309`**, fila de `ELEVENLABS_MODELO_RAPIDO`: «Se usa Flash para las
     muletillas (~0,8 s)». Es el mismo error que el Fallo 6, un escalón más arriba: las
     muletillas **pregrabadas** se generan con v3, no con Flash. Se añade aquí al descubrirse
     el Fallo 6.
  3. **Los `upstream` atrasados**, que el mismo `blocked-by` nombraba: `design.md`@6 apunta a
     `requirements.md@3` (hoy va por la @5) y `plan.md`@5 apunta a
     `[design.md@4, requirements.md@2]` (hoy @6 y @5). Los dos documentos subieron de versión
     en `d722553` **sin tocar su `upstream`**.
- **Esperado:** que la tabla de la que Build copia no contenga ninguna afirmación que la
  plantilla ya ha corregido por falsa, y que los `upstream` apunten a las versiones vivas
  (`sdd-methodology`, versiones y obsolescencia).
- **Causa probable (inferencia):** el arreglo se hizo **sin pasar por Design**, directamente
  sobre la rama y atribuido a T-01/T-02, igual que `d568e67`. Sin tarea de arreglo propia, la
  lista del `blocked-by` se atendió por lo que dolía (la frase de la plantilla) y no entera.
- **Está en:** el diseño y el plan.

### Fallo 2: `.env.example:178-181` afirma que sin XTTS te quedas sin audio, y no es así

- **Concierne:** REQ-02 (enunciado) y NFR-05. AC-02.1 **pasa a la letra**: la variable lleva
  su marca y su comentario dice una consecuencia; lo que falla es que una de sus frases es
  falsa.
- **Observado:** el comentario de `ELEVENLABS_API_KEY` dice: «No se queda mudo del todo: /voz
  recoge ese fallo y tira del respaldo local (XTTS), **así que sin audio te quedas solo donde
  XTTS no esté montado**». La segunda mitad no es cierta. Si XTTS no está montado,
  `_de_xtts` revienta en su primer `import librosa` (`servidor_voz.py:134`), `/voz` devuelve
  500, y el frontend **cae a la voz del navegador**: `generar()` lanza con cualquier respuesta
  que no sea 200 (`voz.ts:1090`, `if (!r.ok) throw new Error(String(r.status))`) y el `catch`
  llama a `decirNavegador(limpio)` (`voz.ts:1156`) o a `decirNavegadorTrozo` (`:1292`). O sea
  que sin clave y sin XTTS **sí hay audio**: peor voz, no silencio.
- **Esperado:** REQ-02 pide «la consecuencia observable de dejarla sin valor», y para una `[~]`
  o una degradación, «qué deja de funcionar y qué se usa en su lugar». Aquí se nombra el
  primer respaldo (XTTS) y se afirma un final —el silencio— que el segundo respaldo
  (`speechSynthesis`) desmiente.
- **Causa probable (inferencia):** es la **misma familia** que los cuatro defectos anteriores:
  una afirmación que un criterio da por buena sin comprobar si lo que afirma es verdad. Y es
  de la variante más difícil: la cadena de degradación sale de Python y termina en el
  frontend, fuera del alcance que el barrido tenía declarado («todas sus lecturas» son
  lecturas de entorno en `.py`).
- **Está en:** el código de la feature (`.env.example`).

### Fallo 3: `.env.example:69-70` dice que nada avisa, y hay un sitio donde sí avisa

- **Concierne:** REQ-02 (enunciado). AC-02.3 **pasa**: exige tres cosas y las tres están y son
  ciertas. La frase que falla es una cuarta que el criterio no pide.
- **Observado:** el comentario de `KEEP_DOC_ID` cierra con «…que puede estar atrasado respecto
  a lo que se haya apuntado desde otro sitio, **y nada lo avisa**». `huecos.py:226-261` sí
  avisa, en un caso: cuando la última sesión del keep va por detrás de la de la hoja
  (`ultimo_keep < ultimo_hoja`), la luz «Entreno (keep)» se pone en `aviso` y su detalle dice,
  si la variable no está, «esta máquina lee el keep LOCAL (**le falta `KEEP_DOC_ID` en su
  `.env`**), así que va por su cuenta». Ese mensaje se escribió el 2026-11-16 justo para este
  caso.
- **Esperado:** o la frase se acota («al leerlo no salta ningún error; el único sitio donde se
  nota es la luz de entreno del panel, y solo cuando el keep se queda por detrás de la hoja»),
  o se quita.
- **Causa probable (inferencia):** misma familia que el Fallo 2. El barrido contrastó las dos
  lecturas de `KEEP_DOC_ID` (`entreno_pipeline.py:369` y `huecos.py:259`) y de ahí sale el
  hallazgo; en las rondas anteriores solo se miraba la lectura «obvia», la del pipeline.
  **CORRECCIÓN (R4-05):** la primera versión de este fallo decía que el diseño no afirmaba
  nada sobre avisos. **Es inexacto.** `design.md:290` califica la degradación de «Opcional que
  degrada **en silencio**» y además lista `huecos.py` como una de las dos lectoras de la
  variable, en esa misma fila. O sea que el diseño dice lo mismo que la plantilla y el arreglo
  toca a los dos, no solo a la plantilla.
- **Gravedad:** menor, y menor que el Fallo 2: el error va del lado prudente (hace creer que
  no hay ninguna señal cuando hay una), no manda a nadie a buscar nada.
- **Está en:** el código de la feature (`.env.example`).

### Fallo 4: el registro no refleja dónde está la feature

- **Concierne:** el registro (`state.yaml`, `stack.yaml`). Ningún criterio ni cualidad.
- **Observado:** `state.yaml` sigue en `phase: design`, `status: blocked`, con los cinco
  `blocked-by` de la ejecución 3 y una sección `stale` que nombra «`design.md@5`» y
  «`plan.md@4`», versiones que ya no existen (hoy @6 y @5). Ni `d722553` ni `6e5b807` lo
  tocaron, así que el fichero que `sdd-methodology` define como «el primer fichero que se lee
  al retomarla» describe un estado anterior a los dos arreglos. Aparte: `stack.yaml:418` sigue
  listando **7** `test_*.py` y no incluye `test_entorno.py`, que es el entregable de T-03, así
  que quien corra la suite por el comando del stack **no corre la comprobación de esta
  feature**.
- **Esperado:** `sdd-methodology` («Running records»): el checkpoint se toma al final de cada
  fase y antes de cada parada, y el registro de estado dice dónde está la feature y por qué.
- **Causa probable (inferencia):** la misma del Fallo 1 — arreglo aplicado sin pasar por
  Design ni por Build, así que no hubo checkpoint de ninguna de las dos fases.
- **Está en:** el registro.

### Fallo 5: referencia muerta a `scratchpad/elegir_modelo.py` (conocido, fuera de alcance)

- **Concierne:** nada de esta feature. Se repite aquí porque sigue en pie.
- **Observado:** `dashboard/backend/rapido.py:18` («`scratchpad/elegir_modelo.py` cronometra
  los modelos…») y `:182` («…los mide con la clave del usuario») mandan a un fichero que no
  existe y que nunca podrá existir en el repositorio, porque `scratchpad/` no se trackea. La
  plantilla **sí** lo dice bien (`.env.example:153-154`: «el script que los medía vivía en
  `scratchpad/`, que no va al repositorio»), así que el defecto es del código, no de la
  plantilla.
- **Esperado:** no se arregla aquí: NFR-03 prohíbe tocar ningún `.py` del producto. Ya está
  apuntado en `decisions.md` §4 y va al roadmap.
- **Está en:** el código del producto, fuera del alcance de la feature.

---

### Fallo 6: `.env.example:196-199` — con los valores que la propia plantilla entrega, `ELEVENLABS_SPEED` no hace nada

**Lo encontró la revisión (R4-01), no esta ejecución. Y contradice algo que §2.3 había dado
por cierto.** Comprobado entero al aceptarlo.

- **Concierne:** REQ-02 (enunciado) y NFR-05. AC-02.1 pasa a la letra; la frase que falla es
  la que la ronda 3 añadió para arreglar el defecto R3-03.
- **Observado:** el comentario dice «…con el `ELEVENLABS_MODELO` que entrega esta plantilla
  (`eleven_v3`), esto NO toca la voz de las respuestas: **solo la de las muletillas, que van
  por el modelo rápido**». Las muletillas **pregrabadas no van por el modelo rápido**:
  `_preparar_muletillas()` llama a `_de_elevenlabs(frase)` **sin** el argumento `rapido`
  (`servidor_voz.py:270`), así que usa `MODELO_11` = `eleven_v3` y `speed` no se manda
  (`:99-103`). El propio módulo lo dice en `:176-177`: «Se generan con v3 … a propósito»,
  porque v3 es el que entiende las etiquetas `[sarcastic]`. El **único** sitio del sistema que
  pide `rapido: true` es `voz.ts:1245`, dentro de `if (escrita)`, y `escrita` solo llega cuando
  el backend manda `muletilla_texto`, lo que exige `rapido.disponible()` (`main.py:331-337`),
  o sea `GROQ_API_KEY` **y** `GROQ_MODELO`. **La plantilla entrega `GROQ_API_KEY=` vacía.** Con
  sus propios valores, por tanto, `ELEVENLABS_SPEED` no interviene en ningún audio: ni en las
  respuestas, ni en las pregrabadas, ni en las de a medida, que no existen.
- **Esperado:** la frase tendría que decir que con los valores de la plantilla la variable no
  se manda nunca, y que solo entra en juego si se baja `ELEVENLABS_MODELO` a v2/Flash o si se
  configura Groq para las muletillas a medida.
- **Causa probable (inferencia):** el arreglo de la ronda 3 siguió la cadena hasta
  `MODELO_RAPIDO` y se paró ahí, sin preguntar **quién** pide el modo rápido. El barrido de
  esta ejecución repitió exactamente ese corte. Es la demostración más clara de que el
  criterio de parada de H-09 no basta por sí solo: **el barrido se hizo y falló aquí.**
- **Está en:** el código de la feature (`.env.example`), y arrastra `design.md:309` (ver el
  Fallo 1, punto 2bis).

### Fallo 7: `brief.md@2:234-241` sigue afirmando el hecho refutado, y es la fuente canónica

**Lo encontró la revisión (R4-03), no esta ejecución.** Comprobado al aceptarlo.

- **Concierne:** el registro. Ningún criterio falla por esto, pero es **el mecanismo** que
  reinyectó el defecto en las rondas 2 y 3.
- **Observado:** ASM-03 en el brief dice «`ANTHROPIC_API_KEY` … solo se ejecuta cuando el
  proveedor es `anthropic`. Con `ollama` no hace falta», con **Estado: Confirmed**, y un campo
  **Default** que manda escribir en la plantilla «obligatoria **si**
  `JARVIS_PROVEEDOR=anthropic`» — justo el texto que `d568e67` quitó por falso.
  `requirements.md@5` §5 la marca **REFUTADA** y remite al brief como fuente, con la frase
  «están en el brief §7 y §8 y **no se duplican aquí**». O sea que el documento al que los
  requisitos mandan ir a leer la asunción afirma hoy lo contrario del entregable y de AC-02.2.
- **Esperado:** las rondas 2 y 3 persiguieron esta misma afirmación en la plantilla, en
  `design.md` y en `plan.md`. Nadie subió al brief, que es de donde cuelgan los tres.
- **Está en:** el brief, que es un **artefacto aprobado**: corregirlo necesita el visto bueno
  del dueño, como H-05 y H-06.

---

## 5. Límites

- **Los criterios de REQ-02, REQ-03 y REQ-04 se demuestran por inspección**, no por ejecución.
  Es una decisión escrita (`requirements.md` §4: automatizar «¿el comentario explica bien qué
  pasa si falta?» sería un analizador de prosa), pero el precio es que esos criterios pueden
  pasar a la letra con el comentario equivocado. Los Fallos 2, 3 y 6 son justo eso.
- **El barrido de §2.3 es manual y su alcance está declarado**: las lecturas de entorno en los
  `.py` que git lleva. El Fallo 2 vive **más allá** de ese límite —la consecuencia de la
  variable se decide en `voz.ts`, no en Python— y se encontró porque esta ejecución siguió la
  cadena fuera de Python en los casos en que el comentario afirma algo sobre lo que ve el
  usuario. No hay garantía de que no quede otra afirmación así: lo que hay es que las tres
  cadenas que cruzan a TypeScript (`JARVIS_SESION`→`chat.ts`, las `VITE_*`→Vite,
  `ELEVENLABS_API_KEY`→`voz.ts`) se han mirado las tres. **Y eran cuatro**: la revisión
  encontró una más (`ELEVENLABS_SPEED`→quién pide `rapido:true`→`voz.ts:1245`→`main.py:331`)
  que este barrido no siguió, y ahí estaba el Fallo 6. El límite, dicho con exactitud: no
  existe una lista cerrada de cadenas que cruzan al frontend, así que «las he mirado todas»
  no es una afirmación que este barrido pueda sostener. Esto es lo que hay que ponerle
  delante al dueño junto con H-09.
- **Nada se ejecutó contra servicios reales.** No se arrancó el pipeline, ni el backend, ni el
  servicio de voz, ni se llamó a Intervals, Google, Anthropic, Groq, ElevenLabs ni
  Open-Meteo. Todo lo que afirma esta evidencia sobre esos procesos sale de **leer el código**
  y de las dos únicas ejecuciones de biblioteca que se hicieron
  (`anthropic.Anthropic(api_key="")` y `loadEnv` de Vite), no de verlos fallar.
- **No se abrió `.env`, `.env.bak.*` ni ningún `health-boost-*.json`**, por la regla de
  seguridad del repositorio público. Lo que haya hoy en el `.env` de cada máquina queda, por
  tanto, sin comprobar — y está fuera del alcance a propósito (brief RISK-02).
- **El árbol quedó limpio.** Los tres experimentos que modificaron ficheros (`huecos.py`,
  `status_pipeline.py` y un árbol de trabajo aparte sobre `665e2fb`) se revirtieron y se
  verificó con `git status --short` vacío. **Sin push**: lo decide el dueño.

---

## 6. Guía de mantenimiento

Este documento registra UNA ejecución de Verify. No se edita después; la siguiente ejecución
lo sustituye con el número siguiente. **No habrá siguiente: el dueño ha cerrado la feature en
esta.**

- `result` es `fail`. Los 10 chequeos pasan y los 24 criterios tienen prueba y ninguno falla a
  la letra, pero §4 recoge **siete** fallos: uno en el diseño y el plan (Fallo 1), **tres
  frases falsas en la plantilla entregada** (Fallos 2, 3 y 6), uno en el registro (Fallo 4),
  uno en el brief (Fallo 7) y uno conocido y fuera de alcance (Fallo 5). Una evidencia con
  fallos abiertos no es un `pass`, aunque la decisión de cierre sea otra cosa: eso lo decide el
  dueño, no este documento.
- **Qué cambió después de la revisión.** Este fichero se escribió antes de la ronda 4 de
  revisión y se corrigió al contestarla (`reviews/feature-4-answers.md`), que es como se
  hizo en las tres ejecuciones anteriores. Lo corregido: §2.3 pasa de «36 cuadran / 2 no» a
  «35 / 3» porque `ELEVENLABS_SPEED` estaba certificada como cierta y no lo es (Fallo 6
  nuevo); el Fallo 7 es nuevo; el Fallo 1 gana el punto 2bis y corrige `:303` → `:306`; y el
  Fallo 3 corrige una afirmación mía sobre el diseño que era inexacta.
- **Recuento.** Todas las cifras de este documento salen de un script lanzado en esta
  ejecución o de un `grep`/`git` concreto, y están puestas con el comando al lado para que se
  puedan repetir. Las que vienen de contar a mano (24 criterios, 53 lecturas, 17 ficheros,
  5 `load_dotenv`, 38 variables, 19 nuevas) se recontaron al escribir esta sección. **La
  revisión recontó todas y se cayeron dos**, las dos corregidas aquí: «54 lecturas» eran 53
  (ya corregido antes de recibir la revisión) y «los 32 de la raíz» son 33 que devuelve git,
  de los que el script lee 32. Es la segunda ejecución seguida en la que el recuento aguanta
  casi entero; no aguanta del todo.

### Fuente de verdad

- Este documento es el registro canónico de lo que observó la comprobación completa.
- La revisión de la feature la juzga contra los requisitos, el diseño y esta evidencia; su
  veredicto va en `reviews/feature-4.md`.
- `requirements.md` define los criterios y las cualidades; esto no los cambia nunca.
