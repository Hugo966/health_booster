---
artifact: evidence
feature: F001
run: 3
checked: d568e67
date: 2026-12-18
result: fail
upstream: [requirements.md@4, design.md@5, plan.md@4]
---

# Evidencia: Completar `.env.example`

> Qué enseñó la comprobación completa de la feature: las comprobaciones que se ejecutaron y su
> resultado, con qué se demuestra cada criterio de aceptación, cómo se verificó cada cualidad y
> qué falló. Dice lo observado, nunca lo esperado.
> Cada ejecución de Verify reemplaza el fichero con el número siguiente; las anteriores quedan
> en el historial.

**Lo que esta ejecución tenía que decidir.** Las ejecuciones 1 y 2 fallaron por el MISMO tipo
de defecto: una frase que la plantilla afirma y que un criterio da por buena sin abrir el
fichero del que habla. Las dos las encontró la revisión independiente; la comprobación
mecánica no vio ninguna. El commit `d568e67` dice haber barrido las **38** variables
contrastando cada comentario contra **todos** sus usos. Esta ejecución **rehace ese barrido
desde cero** (§2.3) en vez de darlo por bueno.

---

## 1. Comprobaciones

Ejecutadas sobre el árbol de la rama `feature/001-env-example-completo` en `d568e67`, con los
comandos de `stack.yaml` (`commands.test`, `commands.check`).

| Comprobación | Comando | Resultado | Notas |
|---|---|---|---|
| test_cafeina | `./venv/bin/python test_cafeina.py` | Pass | `OK` |
| test_entorno | `./venv/bin/python test_entorno.py` | Pass | `OK`, salida 0 |
| test_entreno | `./venv/bin/python test_entreno.py` | Pass | `OK` |
| test_formularios | `./venv/bin/python test_formularios.py` | Pass | `OK precarga` |
| test_memoria | `./venv/bin/python test_memoria.py` | Pass | `OK` |
| test_meteo | `./venv/bin/python test_meteo.py` | Pass | `ok — 6 casos` |
| test_panorama | `./venv/bin/python test_panorama.py` | Pass | `OK` |
| test_vocabulario | `./venv/bin/python test_vocabulario.py` | Pass | `OK` |
| VAD (frontend) | `node test_vad.cjs` | Pass | `OK` |
| Build + tipos | `cd dashboard/frontend && npm run build` | Pass | `tsc -b` limpio; 857 módulos; `✓ built in 3.70s`. El aviso de «chunks > 500 kB» es anterior a esta feature y no es un error |

**10 comprobaciones, 10 en verde.** Son todas las que tiene el proyecto: `stack.yaml` no
declara linter ni analizador estático aparte del `tsc -b` que va dentro del build.

### 1.1 Fallos conocidos

`state.yaml` declara `known-failures: []`, y la línea base de Build (2026-12-17) midió las 8
pruebas y el build en verde. **Cero fallos conocidos**, así que cualquier rojo sería de esta
feature. No hubo ninguno.

---

## 2. Trazabilidad

Los 24 criterios de `requirements.md@4`. La columna **Prueba** dice con qué se demostró **en
esta ejecución** (nada se hereda de las anteriores).

| Requisito | Criterio | Componentes e interfaces | Tareas | Prueba | Resultado |
|---|---|---|---|---|---|
| REQ-01 | AC-01.1 | C-02, IF-02 | T-02 | `test_entorno.py` ejecutado (`OK`, salida 0) + medición propia M-01 | Pass |
| REQ-01 | AC-01.2 | C-01, IF-01 | T-02 | Inspección I-01 (los 19 nombres, comparados como conjunto) | Pass |
| REQ-01 | AC-01.3 | C-01 | T-01 | Inspección I-02 (claves de `665e2fb` ⊆ claves de hoy) | Pass |
| REQ-02 | AC-02.1 | C-01, IF-01 | T-01, T-02 | Inspección I-03 (las 38 claves con su marcador) | Pass **a la letra** — ver Fallos 1 y 2 |
| REQ-02 | AC-02.2 | C-01, IF-01 | T-01 | Inspección I-04 (las tres obligatorias contra `status_pipeline.py:573`, `sheets.py:44-50`, `formularios.py:234-240`, `respaldar_memoria.py:42-69`, `chat.py:587-629`, `main.py:267`, `proveedor.py:178`) | Pass |
| REQ-02 | AC-02.3 | C-01, IF-01 | T-01 | Inspección I-05 (`KEEP_DOC_ID` contra `entreno_pipeline.leer_keep:363-372` y `huecos.py:250-260`) | Pass |
| REQ-02 | AC-02.4 | C-01, IF-01 | T-01 | Inspección I-06 (diff de los bloques Groq / Ollama / `JARVIS_USUARIO` contra `665e2fb`) | Pass |
| REQ-03 | AC-03.1 | C-01, IF-01 | T-02 | Inspección I-07 (cabecera del bloque 6 + `grep load_dotenv` sobre los tres procesos) | Pass |
| REQ-03 | AC-03.2 | C-01, IF-01 | T-01 | Inspección I-08 (líneas 199-201 contra `servidor_voz.py:47,66-67` y `servidor_xtts.py:32,34`) | Pass |
| REQ-03 | AC-03.3 | C-01, IF-01 | T-01 | Inspección I-09 (búsqueda de advertencias de exportación fuera del bloque 6) | Pass |
| REQ-04 | AC-04.1 | C-01, IF-01 | T-02 | Inspección I-10 (encabezado y comentario del bloque 6, líneas 220-234) | Pass |
| REQ-04 | AC-04.2 | C-01, IF-01 | T-01 | Inspección I-11 (lectura de la plantilla de arriba abajo) | Pass |
| REQ-05 | AC-05.1 | C-01 | T-01 | Inspección I-12, mecanizada (las diez claves nombradas, todas vacías) | Pass |
| REQ-05 | AC-05.2 | C-01 | T-01, T-02 | Inspección I-13, mecanizada (los 27 valores no vacíos contra los defaults del código) | Pass |
| REQ-05 | AC-05.3 | C-01, C-02 | T-01, T-02, T-03 | Inspección I-14 (registro de la feature + auditoría E-03 + esta sesión) | Pass |
| REQ-06 | AC-06.1 | C-01 | T-01 | Inspección I-13 (`status_pipeline.py:74-76` contra las líneas 84, 87 y 89) | Pass |
| REQ-06 | AC-06.2 | C-01 | T-01 | Inspección I-13 (default del código de cada clave con ejemplo) | Pass |
| REQ-07 | AC-07.1 | C-02, IF-02 | T-03 | `./venv/bin/python test_entorno.py` → `OK`, salida 0 | Pass |
| REQ-07 | AC-07.2 | C-02, IF-02 | T-03 | Experimento E-01 (`os.getenv("ZZZ_PRUEBA")` añadido y revertido) | Pass |
| REQ-07 | AC-07.3 | C-02, IF-02 | T-03 | Experimento E-02 (árbol de trabajo aparte en `665e2fb`) | Pass |
| REQ-07 | AC-07.4 | C-02, IF-02 | T-03 | Experimento E-03 (`sys.addaudithook`, con los modos de apertura) | Pass |
| REQ-07 | AC-07.5 | C-02 | T-03 | Inspección I-15 (docstring de cabecera, líneas 2-49) + experimento E-04 | Pass |
| REQ-08 | AC-08.1 | C-01, IF-01 | T-01 | Inspección I-16 (las tres `VITE_*` contra `.env.production`, `api.ts`, `voz.ts`, `chat.ts`) | Pass |
| REQ-08 | AC-08.2 | C-02, IF-02 | T-03 | `test_entorno.py` pasa y ninguna `VITE_*` entra en `leidas` (M-01) | Pass |

**24 de 24 demostrados.** Recuento por requisito: REQ-01 3, REQ-02 4, REQ-03 3, REQ-04 2,
REQ-05 3, REQ-06 2, REQ-07 5, REQ-08 2 → 3+4+3+2+3+2+5+2 = **24**, que son los que declara
`requirements.md@4`. Por vía: **5 por ejecución o experimento** (AC-01.1, AC-07.1 a AC-07.4) y
**19 por inspección**, el reparto que fija `requirements.md` §4.

**Pero dos criterios pasan a la letra sobre frases que no son ciertas** (AC-02.1 para
`JARVIS_MULETILLAS` y para `ELEVENLABS_SPEED`): el criterio solo exige que el carácter y el
default estén dichos, y lo están. Es exactamente el patrón de las ejecuciones 1 y 2, y por eso
los Fallos 1 y 2 de §4 se registran aunque ningún criterio falle a la letra.

### 2.0 La medición base (M-01)

Hecha con un script propio en el scratchpad, **no** con `test_entorno.py`, para que el número
no salga del mismo sitio que la comprobación verificada. Mismo patrón de lectura, misma
frontera (`git ls-files '*.py'`), y se excluye `test_entorno.py` igual que hace él.

- `.py` trackeados: **33**. Con alguna lectura de entorno: **17**. Ocurrencias de lectura: **53**.
- Nombres distintos leídos por el código: **38**.
- Claves declaradas en la plantilla (`^NOMBRE=`): **38**, todas distintas.
- `leídas − declaradas` = **conjunto vacío** (AC-01.1).
- `declaradas − leídas` = **conjunto vacío**: no sobra ninguna, que es lo que `requirements.md`
  §4 dice que hoy pasa y que la comprobación a propósito no exige.
- Ninguna `VITE_*` entre las leídas: ninguna se lee desde un `.py` (AC-08.2).
- Reparto de marcadores: **24 `[=]` + 8 `[~]` + 6 `[!]` = 38**. Las 38 llevan marcador en su
  bloque de comentario contiguo; ninguna se queda sin él.
- Valores: **27 no vacíos + 11 vacíos = 38**. De los 27: **22** coinciden literalmente con el
  default del código, **4** difieren y el comentario lo explica (`KEEP_TXT`, `OLLAMA_MODELO`,
  `GROQ_MODELO`, `GROQ_ESFUERZO`) y **1** es el marcador falso `./health-boost-XXXXXX.json`.
  22+4+1 = 27.
- De los 24 `[=]`, **uno solo va vacío**: `JARVIS_SESION`, que es la excepción que la leyenda
  de la cabecera anuncia y que `design.md` §5.4 autoriza.

### 2.1 Inspecciones

19 de los 24 criterios hablan de **lo que dice un fichero de texto**; `requirements.md` §4
excluye a propósito automatizar eso. Donde la inspección se podía mecanizar —contar, comparar
conjuntos, buscar valores en el código— se mecanizó.

- **I-01 (AC-01.2):** los 19 nombres del criterio, como conjunto, contra las claves declaradas.
  `esperadas19 ⊆ declaradas` → **True**, nada falta. Además `declaradas_hoy − declaradas_665e2fb`
  es **exactamente** ese mismo conjunto de 19: no se coló ninguna de más.
- **I-02 (AC-01.3):** `claves(665e2fb) ⊆ claves(hoy)` → **True**. Perdidas: ninguna. 19 → 38.
- **I-03 (AC-02.1):** las 38 claves tienen `[!]`, `[=]` o `[~]` en el comentario contiguo
  (recuento en M-01). La leyenda de las líneas 7-20 define los tres caracteres y dice que hay
  una `[=]` vacía a propósito; la única es `JARVIS_SESION`.
- **I-04 (AC-02.2):** las tres obligatorias del criterio, contra todos sus usos.
  `GOOGLE_SA_JSON`: `status_pipeline.py:573-576` sale nombrándola; en el backend
  `sheets.client()` y `formularios.cliente()` la leen con `os.environ[...]` **dentro de la
  función**, no al importar, así que el `KeyError` cae en el primer acceso a la hoja, que es lo
  que dice; y `respaldar_memoria._sesion()` se llama en la línea 69, **después** del `if not
  BUCKET` de la 51, que es por lo que el comentario dice «aunque `JARVIS_BUCKET` esté puesta».
  `SHEET_ID`: igual, cinco `os.environ[...]` en cuatro módulos del backend.
  `ANTHROPIC_API_KEY`: ver §2.3, verificado contra `main.py:267`, `chat.py:592,625` y
  `proveedor.py:178`, incluido el caso de la clave declarada y vacía (E-05).
- **I-05 (AC-02.3):** `entreno_pipeline.leer_keep` (líneas 363-372) toma `KEEP_DOC_ID` con
  default `""` y, si está vacío, cae al fichero de `KEEP_TXT`: **no hay ninguna excepción ni
  aviso por ese camino**. `huecos.py:250-260` solo cambia el consejo que da. La plantilla dice
  las tres cosas que pide el criterio (se lee el local, no hay error, el keep puede ir atrasado).
- **I-06 (AC-02.4):** diff de la plantilla de `665e2fb` contra la de hoy en los bloques Groq,
  Ollama y `JARVIS_USUARIO`. Los tres están **íntegros**, con sus medidas y sus fechas. Dos
  cambios de texto, los dos deliberados y registrados: el modelo concreto de portátil pasa a
  «el portátil» (`d040c7c`, convención de `CLAUDE.md`), y la línea que mandaba ejecutar
  `scratchpad/elegir_modelo.py` pasa a decir que ese script no va al repositorio (`d568e67`).
  Ninguna explicación se borró ni se acortó perdiendo información.
- **I-07 (AC-03.1):** `git grep load_dotenv -- '*.py'` da **cinco** ficheros:
  `status_pipeline.py`, `respaldar_memoria.py`, `sheets.py`, `proveedor.py` y
  `servidor_voz.py`. `escucha.py`, `servidor.py` y `servidor_xtts.py` **no están**, y son los
  únicos lectores de las siete del bloque 6. La cabecera del bloque (líneas 229-231) dice que
  escribir ahí no surte efecto y que hay que exportarlas.
- **I-08 (AC-03.2):** líneas 199-201. `JARVIS_XTTS_DIR` y `JARVIS_REF_AUDIO` las leen
  `servidor_voz.py:66-67` (que carga el `.env` en la 47) y `servidor_xtts.py:32,34` (que no).
  La plantilla dice que para el servicio vivo el `.env` sí vale.
- **I-09 (AC-03.3):** fuera del bloque 6 no hay ninguna advertencia de exportación. Lo único
  parecido son las líneas 199-201 (I-08), que son una aclaración a favor del `.env`, y la línea
  59-60 del bloque 2, que precisa que el pipeline carga el `.env` desde `status_pipeline.py`
  —comprobado: `run.sh:46` lo arranca así—.
- **I-10 (AC-04.1):** el bloque 6 tiene encabezado propio («PIEZAS QUE HOY NO SE USAN — NO HACE
  FALTA RELLENAR NADA DE AQUÍ») y su comentario dice que el sistema entero funciona sin tocar
  nada de ahí. Comprobado además que **nada en el repositorio arranca `escucha.py`**:
  `git grep -n 'escucha' -- desplegar.sh run.sh docs/ '*.service'` no devuelve ningún
  lanzamiento; `jarvis-voz` es el servicio de TTS.
- **I-11 (AC-04.2):** leída de arriba abajo, el bloque 1 aísla las cuatro sin las que el
  pipeline no arranca y lo dice en su encabezado; el bloque 6 dice que no hay que rellenarlo.
  Se puede contestar «qué necesito para arrancar» sin abrir un `.py`.
- **I-12 (AC-05.1):** las diez claves del criterio (`INTERVALS_API_KEY`, `ANTHROPIC_API_KEY`,
  `GROQ_API_KEY`, `ELEVENLABS_API_KEY`, `SHEET_ID`, `DRIVE_EXCEL_ID`, `KEEP_DOC_ID`,
  `INTERVALS_ATHLETE_ID`, `JARVIS_BUCKET`, `JARVIS_USUARIO`) están **las diez vacías**.
- **I-13 (AC-05.2, AC-06.1, AC-06.2):** los 27 valores no vacíos, buscados mecánicamente como
  default en los `.py` trackeados. 22 coinciden literalmente. Los 4 que no:
  `OLLAMA_MODELO=qwen2.5:3b` (default `qwen2.5:7b`, explicado con la VRAM medida),
  `GROQ_MODELO` y `GROQ_ESFUERZO` (default `""` a propósito, explicado), y `KEEP_TXT=./keep.txt`
  (el único default del código es el `""` de `entreno_pipeline.py:370`; la plantilla dice
  explícitamente que `./keep.txt` es un ejemplo y no un default). El 27.º es el marcador falso
  `./health-boost-XXXXXX.json`. Las dos de AC-06.1 cuadran: `6` y `60` contra
  `status_pipeline.py:74-75`. **Ningún valor real:** ninguno de los 27 es una credencial, ni un
  ID de hoja o documento, ni una ruta con datos de nadie.
- **I-14 (AC-05.3):** en esta ejecución no se abrió `.env`, ni `.env.bak.20261112`, ni ningún
  `health-boost-*.json`. La auditoría E-03 lo confirma para el script (0 aperturas sensibles), y
  el registro de la feature no los nombra como leídos en ninguna fase.
- **I-15 (AC-07.5):** la cabecera de `test_entorno.py` (líneas 2-49) dice qué deja de ser cierto
  si falla («que `.env.example` sirva para montar el proyecto en otra máquina») y por qué no se
  vería sin ella (el caso `KEEP_DOC_ID`). Sus tres cifras se recontaron y cuadran hoy: `venv/`
  tiene **4.852** `.py`, `git ls-files '*.py'` desde `dashboard/` da **22** y desde la raíz
  **33**.
- **I-16 (AC-08.1):** `import.meta.env` aparece en **tres** sitios del frontend y solo tres:
  `api.ts:3` (`VITE_API_BASE`), `voz.ts:203` (`VITE_TTS_URL`) y `chat.ts:29`
  (`VITE_JARVIS_PROVEEDOR`). Las dos primeras están en `dashboard/frontend/.env.production`,
  que git lleva; la tercera no. **Ninguna `VITE_*` aparece como clave declarada** en la
  plantilla (M-01: las 38 declaradas son exactamente las 38 leídas por Python). La frase de la
  cabecera (líneas 22-27) se verificó también en su parte afirmativa: el propio
  `.env.production` dice en su comentario que `npm run dev` no lo usa, que es lo que la
  plantilla afirma desde `e452c1d`.

### 2.2 Experimentos

Cinco. Los tres que tocaron ficheros se revirtieron y el árbol quedó limpio
(`git status --porcelain` vacío, y `test_entorno.py` en `OK` después de cada uno).

- **E-01 (AC-07.2).** Añadido `_PRUEBA_VERIFY = os.getenv("ZZZ_PRUEBA")` al final de
  `dashboard/backend/huecos.py`, un `.py` trackeado que **no** es el script. Observado:
  `AssertionError: el código lee variables que '.env.example' no declara: ZZZ_PRUEBA`, salida
  **1**. Revertido; `OK`.
- **E-02 (AC-07.3).** En vez de pisar la plantilla, se creó un **árbol de trabajo aparte** en
  `665e2fb` (`git worktree add --detach`) y se copió dentro el `test_entorno.py` de hoy. Así se
  ejecuta contra el repositorio de ANTES sin tocar el de ahora. Observado: falla y nombra
  **19** variables, y el conjunto es **idéntico** al de AC-01.2 (comparado como conjunto, no a
  ojo). Entre ellas `KEEP_DOC_ID` y las seis `ELEVENLABS_*`. El árbol de trabajo se borró.
- **E-03 (AC-07.4, NFR-01).** `test_entorno.py` ejecutado bajo `sys.addaudithook`. Observado:
  **0** eventos de red (`socket.*`, `urllib.*`), **1** subproceso (`git ls-files '*.py'`),
  **58** aperturas de fichero, **todas en modo `'r'`** (ninguna de escritura). De las 58, 23
  están fuera del repositorio y son todas `.pyc` de la biblioteca estándar. Ninguna apertura de
  `.env`, `.env.bak.*`, `health-boost-*.json` ni `jarvis.db`.
- **E-04 (AC-07.5).** La cabecera afirma que sin el anclaje de rutas el script daría un verde
  falso lanzado desde `dashboard/`. Se comprobó lo contrario de verdad: añadido
  `os.getenv("ZZZ_RAIZ")` a `respaldar_memoria.py` (raíz) y ejecutado el script **desde
  `dashboard/`**. Observado: falla nombrando `ZZZ_RAIZ`, o sea que sigue mirando los 33
  ficheros de la raíz y no los 22 que `git ls-files` devuelve ahí. Revertido; `OK`.
- **E-05 (§2.3, `ANTHROPIC_API_KEY`).** `anthropic.Anthropic(api_key="")` construido en el venv
  del proyecto, sin red. Observado: **se construye sin lanzar**, con `api_key == ''`. Confirma
  la frase de la plantilla: declarada y vacía no avisa, el fallo llega al llamar y se lo come el
  `except` de `chat.py:625`.

### 2.3 El barrido de las 38 (lo que decide esta ejecución)

**Hecho desde cero, no heredado.** Para cada una de las 38 variables se listaron **todas** sus
apariciones en lo que git lleva (`*.py`, `*.ts`, `*.tsx`, `*.sh`, `*.md`, `*.yaml`) y se
contrastó cada afirmación de su comentario contra **cada** uso, no contra el fichero donde la
variable obviamente vive. **Comprobadas: 38 de 38.**

**No cuadran: 2.** Las dos son del mismo tipo que las de las ejecuciones 1 y 2 —el comentario
afirma un comportamiento que el código no tiene—, y las dos pasan AC-02.1 a la letra. Van como
Fallos 1 y 2 de §4: `JARVIS_MULETILLAS` y `ELEVENLABS_SPEED`.

**Confirmado cierto (36), con el fichero y la línea donde se comprobó:**

| Variable | Contrastada contra | Veredicto |
|---|---|---|
| `INTERVALS_API_KEY` | `status_pipeline.py:42,573-576` | Cierto |
| `INTERVALS_ATHLETE_ID` | `status_pipeline.py:43,79,166,573` (la ruta `/athlete/<ID>/wellness` existe) | Cierto |
| `GOOGLE_SA_JSON` | `status_pipeline.py:44,574`, `sheets.py:44-50`, `formularios.py:234-240`, `entreno_pipeline.py:375`, `respaldar_memoria.py:42-69` | Cierto |
| `SHEET_ID` | `status_pipeline.py:45,521,574`, `sheets.py:71,117`, `formularios.py:246`, `ajustes.py:41`, `plan_pestanas.py:80` | Cierto |
| `DRIVE_EXCEL_ID` | `status_pipeline.py:47,236,242,298-299` (el aviso es literal) | Cierto |
| `KEEP_DOC_ID` | `entreno_pipeline.py:369`, `huecos.py:259`, `status_pipeline.py:296` | Cierto |
| `KEEP_TXT` | `status_pipeline.py:46` (sin default), `entreno_pipeline.py:370` (default `""`) | Cierto |
| `INTERVALS_REINTENTOS` | `status_pipeline.py:74` (`int(...)`, nivel de módulo), `:136` | Cierto |
| `INTERVALS_ESPERA_S` | `status_pipeline.py:75,135` | Cierto |
| `INTERVALS_ESPERA_MAX_S` | `status_pipeline.py:76,139` | Cierto |
| `JARVIS_USUARIO` | `personalidad.py:21` (`.strip() or "el usuario"`), `desplegar.sh:96-100` | Cierto |
| `JARVIS_PROVEEDOR` | `main.py:75`, `proveedor.py:343-354` | Cierto, con una omisión (Observación 1) |
| `OLLAMA_URL` | `proveedor.py:29,137,328` | Cierto |
| `OLLAMA_MODELO` | `proveedor.py:32,101,329` (default `qwen2.5:7b`) | Cierto |
| `ANTHROPIC_API_KEY` | `main.py:267`, `chat.py:592,625,658`, `proveedor.py:178` + E-05 | Cierto (corregido en `d568e67`) |
| `ANTHROPIC_MODELO` | `proveedor.py:33,179` | Cierto |
| `GROQ_API_KEY` | `rapido.py:52` | Cierto |
| `GROQ_MODELO` | `rapido.py:53,184` (el 404 va a `log.error`) | Cierto (corregido en `d568e67`) |
| `GROQ_ESFUERZO` | `rapido.py:67,165-166` (vacío = no se manda) | Cierto |
| `GROQ_TIMEOUT_MS` | `rapido.py:59` (`float(...)`, nivel de módulo) + `main.py:22` lo importa, así que sí se cae el backend entero | Cierto |
| `GROQ_URL` | `rapido.py:51` | Cierto |
| `ELEVENLABS_API_KEY` | `servidor_voz.py:49,94,309-317` (el respaldo XTTS) | Cierto (corregido en `d568e67`); ver Observación 2 |
| `ELEVENLABS_VOICE_ID` | `servidor_voz.py:50,106` | Cierto |
| `ELEVENLABS_MODELO` | `servidor_voz.py:55,98` | Cierto |
| `ELEVENLABS_MODELO_RAPIDO` | `servidor_voz.py:57,98` | Cierto |
| `ELEVENLABS_STABILITY` | `servidor_voz.py:60,100` (`float(...)` de módulo; sí se manda siempre) | Cierto |
| `JARVIS_XTTS_DIR` | `servidor_voz.py:66`, `servidor_xtts.py:32` | Cierto |
| `JARVIS_REF_AUDIO` | `servidor_voz.py:67`, `servidor_xtts.py:34` | Cierto |
| `JARVIS_BUCKET` | `respaldar_memoria.py:38,51-53` (`return 0`) | Cierto |
| `JARVIS_BACKEND` | `escucha.py:55` | Cierto |
| `JARVIS_TTS` | `escucha.py:56` | Cierto |
| `JARVIS_SESION` | `escucha.py:61,64-71` (base + fecha), `chat.ts:78-85` (el navegador la monta igual) | Cierto |
| `JARVIS_STT` | `escucha.py:92` | Cierto |
| `JARVIS_TTS_MODELO` | `servidor.py:33-36` (el `qwen3-base` es el 1.7B, «la variante grande») | Cierto |
| `JARVIS_TTS_SPEED` | `servidor_xtts.py:36-37` | Cierto |
| `JARVIS_TTS_TEMP` | `servidor_xtts.py:39` | Cierto |

36 ciertas + 2 que no cuadran = **38**.

**Las tres correcciones de `d568e67` se comprobaron una a una, no se dieron por buenas:**

1. `ANTHROPIC_API_KEY` **hace falta siempre**. `main.py:267` llama a `chat_mod.enrutar()` como
   primera línea del turno, sin mirar `JARVIS_PROVEEDOR`; `chat.py:592` construye el cliente con
   `os.environ[...]`; `chat.py:625` es un `except Exception: pass`. Y `main.py:331`
   (`if ruta["muletilla"]:`) es lo ÚNICO que encola muletillas, así que con Ollama y sin clave
   no suena ninguna, ni a medida ni pregrabada, y se pierde el atajo de las cortas, en silencio.
   Con `anthropic`, `proveedor.py:178` revienta con `KeyError` —y está dentro del `__init__`,
   no al importar, así que es «en el primer mensaje», como dice—.
2. `ELEVENLABS_API_KEY` **no garantiza mudez**: `servidor_voz.py:309-317` (`/voz`) captura la
   excepción y llama a `_de_xtts`. Mudo solo donde XTTS no esté montado, que es lo que dice ya.
3. **`scratchpad/elegir_modelo.py` no está** (ni la carpeta `scratchpad/` existe en esta
   máquina). La plantilla ya no manda ejecutarlo.

---

## 3. Cualidades

| NFR | Cómo se verificó | Objetivo | Medido | Resultado |
|---|---|---|---|---|
| NFR-01 | Experimento E-03 (audit hook) + inspección de los `import` | Cero peticiones de red; cero lecturas de `.env` / `jarvis.db` / la hoja | 0 eventos de red; 1 subproceso (`git ls-files`); 58 aperturas, **todas de lectura**, 0 sensibles. Importa `re`, `subprocess` y `pathlib`, nada más | Pass |
| NFR-02 | Ejecución + `git diff` de los dos `requirements.txt` | Un fichero, con `assert`, sin framework, sin dependencias nuevas | `./venv/bin/python test_entorno.py` → `OK`; **104** líneas en un solo fichero; **5** `assert`, ningún framework; diff de `requirements.txt` y de `dashboard/backend/requirements.txt` contra `665e2fb`: **vacío** | Pass |
| NFR-03 | `git diff --name-only 665e2fb..HEAD` + `main...HEAD` + la suite entera | Solo cambian `.env.example`, el script y documentación; ningún `.py`/`.ts` del producto | Los **10** commits propios (sin merges) tocan `.env.example`, `test_entorno.py` y `specs/`. `dashboard/escucha/escucha.py` aparece en el diff de la rama, pero `git diff main...HEAD -- dashboard/escucha/escucha.py` es **vacío**: es idéntico a `main` y entró por el merge `be9f533`, no por esta feature. Las 10 comprobaciones siguen en verde | Pass |
| NFR-04 | Inspección | Comentarios, mensajes y nombres en español; commits en inglés | Plantilla (264 líneas) y script (104) íntegramente en español, nombres de función incluidos (`nombres_leidos`, `declaradas`, `ficheros_py`). De los 5 `assert`, 4 llevan mensaje en español y el quinto (línea 88) lleva el conjunto calculado como mensaje. Los **10** mensajes de commit propios y el del merge, en inglés | Pass |
| NFR-05 | Inspecciones I-11 y I-03 (lo que manda el propio NFR) | Montar el proyecto sin abrir un `.py` | La leyenda está en la cabecera, las 38 claves llevan marcador, el bloque 1 aísla el mínimo y el 6 dice que no hay que tocarlo. **Dos salvedades nuevas**: los Fallos 1 y 2 son justo casos en los que creerse la plantilla sin abrir el código lleva a equivocarse. La excepción conocida sigue: el default de `JARVIS_SESION` no se reproduce (REQ-05 Must manda sobre NFR-05 Should) | Pass, con las salvedades de §4 |

### 3.1 Cualidades sin verificar

Ninguna. NFR-05 sigue siendo un juicio y no una medida (`requirements.md` lo deja en
`Provisional` y el brief §4 explica por qué no se inventa una línea base), pero se verifica por
las inspecciones que el propio NFR nombra, así que no queda sin verificar ni hay que abrir una
decisión nueva por él.

---

## 4. Qué falló

### Fallo 1: la plantilla dice que las muletillas hay que ponerlas, y el servicio se las genera solo

- **Afecta a:** REQ-02 (`JARVIS_MULETILLAS`), NFR-05. AC-02.1 pasa a la letra.
- **Observado:** `.env.example:196-197` dice «Carpeta con las muletillas **pregrabadas**.
  Default del código: la ruta de abajo. **Si ahí no hay ficheros, no suena ninguna muletilla y
  no se avisa**». En `dashboard/tts/servidor_voz.py`, `_preparar_muletillas()` (líneas 257-272)
  corre **en el arranque del servicio** (`@app.on_event("startup")`, líneas 283-285), crea la
  carpeta si no está y **genera las que falten**, imprimiendo `[muletillas] generada <nombre>`
  por cada una. Si no puede crear la carpeta imprime `[muletillas] no puedo crear …` y si la
  síntesis falla imprime `[muletillas] falló …`. O sea: una carpeta vacía es el estado NORMAL
  del primer arranque y no significa quedarse sin muletillas; y cuando de verdad no las hay, el
  log **sí** lo dice, por tres sitios distintos, y `/salud` (línea 291) publica además cuántas
  hay. La lectura que defendería la frase —`/muletilla` devuelve 204 sin decir nada, así que al
  USUARIO no se le avisa— queda apuntada y no la salva: llamar «pregrabadas» a unos ficheros
  que el servicio fabrica solo es lo que de verdad engaña.
- **Esperado:** REQ-02 exige que la plantilla diga «la consecuencia observable» de la variable.
  La que dice no es la que ocurre, y empuja a quien monte el proyecto a buscar unos MP3 que no
  tiene que conseguir —justo lo que REQ-04 y NFR-05 quieren evitar—.
- **Causa probable (inferencia):** el barrido de `d568e67` comprobó de las `[=]` que el
  **valor** por defecto coincidiera con el del código (y coincide), no qué hace el código con
  ella. Es el mismo escalón que faltó en las ejecuciones 1 y 2, un piso más arriba.
- **Está en:** el código de la feature (una frase de `.env.example`). No toca ningún `.py`.
  Arrastra la fila de esa variable en `design.md@5` §5.2, que dice lo mismo («si no están, no
  suenan»).

### Fallo 2 (menor): `ELEVENLABS_SPEED` no hace nada con el modelo que la propia plantilla pone

- **Afecta a:** REQ-02 (`ELEVENLABS_SPEED`), NFR-05. AC-02.1 y AC-06.2 pasan a la letra.
- **Observado:** `.env.example:194` dice «`[=]` Velocidad del habla. Default del código: 1.0
  (normal)». El default es correcto (`servidor_voz.py:62`). Pero `VELOCIDAD` se usa en **un
  solo sitio**, `servidor_voz.py:103`, dentro de `if not es_v3:` — el propio comentario del
  código dice «`speed` solo lo aceptan los modelos v2/Flash; v3 lo rechaza con 422»—. Y la
  plantilla declara `ELEVENLABS_MODELO=eleven_v3` tres líneas más arriba. Con la configuración
  que la plantilla entrega, **cambiar `ELEVENLABS_SPEED` no altera la voz de Jarvis**: solo
  afecta a las muletillas, que van en Flash. `HANDOFF.md:944` ya lo tenía escrito
  («`ELEVENLABS_SPEED` (solo v2/Flash)»).
- **Esperado:** que la plantilla no prometa un efecto que no ocurre (REQ-02, PR-001 de la
  constitución, que es el mismo principio que motivó REQ-03).
- **Causa probable (inferencia):** la misma que el Fallo 1.
- **Está en:** el código de la feature (una frase de `.env.example`). Arrastra la fila de esa
  variable en `design.md@5` §5.2.

### Fallo 3: el diseño y el plan siguen afirmando el hecho que `requirements.md@4` refutó

- **Afecta a:** la coherencia del registro con `requirements.md@4` y con el código entregado.
  Ningún criterio de aceptación falla por esto.
- **Observado:** `design.md@5` §5.2, línea 296, sigue diciendo de `ANTHROPIC_API_KEY`:
  «Obligatoria **si** `JARVIS_PROVEEDOR=anthropic` … Con `ollama` no hace falta (ASM-03)». Y
  `plan.md@4`, líneas 95-96: «`ANTHROPIC_API_KEY` dice «obligatoria **si**
  `JARVIS_PROVEEDOR=anthropic`» (AC-02.2, ASM-03)». `requirements.md@4` marca ASM-03 como
  **refutada** y AC-02.2 pide ahora lo contrario, y `.env.example` ya dice lo contrario. Además
  `design.md@5` §5.2 es, por su propio encabezado, «la tabla de la que Build escribe los
  comentarios **sin volver a deducirlos**»: un Build que arranque de ahí reintroduce el
  bloqueante de la ejecución 2. La fila de `ELEVENLABS_API_KEY` (línea 303) tiene el mismo
  problema en menor grado: no menciona el respaldo XTTS. Y las cabeceras siguen atrasadas:
  `design.md@5` dice `upstream: [brief.md@2, requirements.md@3]` y `plan.md@4` dice
  `upstream: [design.md@4, requirements.md@2]` (este último ya era el Fallo 3 de la ejecución 2,
  y sigue sin arreglar).
- **Esperado:** que el diseño y el plan no contradigan los requisitos aprobados ni lo entregado.
- **Causa probable (inferencia):** la ronda de arreglo que produjo `d568e67` corrigió
  `.env.example`, `requirements.md` y `decisions.md`, pero no pasó por Design: `design.md`,
  `plan.md` y `state.yaml` no se tocaron, y el commit se atribuye a `F001/T-01, F001/T-02`, las
  tareas originales, sin tarea de arreglo nueva.
- **Está en:** el registro (el diseño y el plan).
- **Detalle que añadió la revisión (R3-05), aceptado:** el `stale` de `state.yaml` solo nombra
  `plan.md`, no `design.md`, así que ni siquiera decía que el diseño estaba atrasado.

### Fallo 4: `requirements.md@4` conserva la frase de `VITE_JARVIS_PROVEEDOR` que la plantilla ya corrigió

Lo encontró la **revisión de la feature** (R3-04), no esta comprobación. Verify barrió la
plantilla contra el código, no los requisitos contra la plantilla; queda apuntado como hueco
del método, no solo como fallo del documento.

- **Afecta a:** la coherencia de `requirements.md@4` con `.env.example`. Ningún criterio falla.
- **Observado:** `requirements.md@4:324-326`, en la justificación de REQ-08, sigue diciendo que
  `.env.production` «solo se lee al compilar, así que sería **el único sitio donde no surte
  efecto**». Es la frase que H-07 ya corrigió en la plantilla (`.env.example:24-27` dice ahora
  que ese fichero **no** se lee con `npm run dev`, que es cuando haría falta). Cierta como
  guía, laxa como afirmación.
- **Esperado:** que el requisito aprobado no se quede diciendo lo que la plantilla ya no dice.
  Es el mismo patrón que H-05 y H-06, y los dos acabaron corrigiendo el documento aprobado.
- **Causa probable (inferencia):** `d568e67` corrigió la frase donde la revisión la señaló (la
  plantilla) y en ASM-03, pero no buscó la misma frase en el resto de `requirements.md`.
- **Está en:** los requisitos. Cambiar un documento aprobado necesita el visto bueno del dueño,
  como en H-05 y H-06.

### Fallo 5 (menor, en el registro): la referencia muerta del código no está en el impacto en documentación

- **Afecta a:** `decisions.md` §4, de donde Document saca el inbox del roadmap. Ningún criterio.
- **Observado:** `dashboard/backend/rapido.py` manda ejecutar `scratchpad/elegir_modelo.py` en
  **dos** sitios (`:18`, en el docstring del módulo, y `:182`, en el comentario del 404), y ese
  script no está en el repositorio ni la carpeta existe. `d568e67` quitó la remisión de
  `.env.example` pero no apuntó la que queda en el código. Esta comprobación lo tenía en §5.2
  como Observación 3, pero solo con `:182` y sin llevarlo a `decisions.md`; la segunda aparición
  la encontró la revisión (R3-06).
- **Esperado:** que lo que esta feature no puede arreglar quede apuntado donde Document lo mira.
- **Está en:** el registro. **No se arregla en esta feature**: NFR-03 prohíbe tocar un `.py` del
  producto, igual que con el comentario caducado de `escucha.py` que ya escaló T-02.

---

## 5. Límites

- **No se arrancó nada.** El backend, el servicio de voz, el escuchador y el pipeline no se
  ejecutaron: habría hecho falta `.env` con credenciales reales, que CON-01 y AC-05.3 prohíben
  abrir. Todo lo que §2.3 afirma sobre comportamiento está leído del código y, donde se podía,
  medido sin red (E-05). Los comportamientos de ElevenLabs, XTTS, Groq, Ollama y Anthropic
  **contra sus servicios de verdad** no se observaron.
- **Las rutas de Windows del bloque 4 y 6** (`E:/jarvis_tts/…`) no se comprobaron contra un
  disco: son los defaults del código y así se verificaron.
- **El crontab de la VM** (bloque 5) no se consultó **en la VM**. Sí se verificó contra lo que
  el repositorio documenta: `docs/reconstruir_vm.md:166-167` tiene `status_pipeline.py` cada
  hora y `respaldar_memoria.py` a las 03:30, que es lo que afirman los bloques 2 y 5.
- **NFR-05 no se midió con un usuario nuevo**, porque no hay forma barata de hacerlo con un solo
  usuario (brief §4). Se verificó por inspección, que es lo que el propio NFR manda.
- **Las 38 se barrieron contra lo que git lleva.** Un `.py` sin `git add` no se ve, que es la
  misma frontera que ASM-05 y que el script.

### 5.1 Recuentos, recontados

Las dos ejecuciones anteriores dieron cifras que no aguantaban un recuento. Todas las de este
documento se sacaron con un script y se volvieron a sacar antes de escribirlas:

- 38 leídas = 38 declaradas; diferencias vacías en los dos sentidos.
- 24 `[=]` + 8 `[~]` + 6 `[!]` = 38.
- 27 valores no vacíos + 11 vacíos = 38; y 22 + 4 + 1 = 27.
- 24 criterios = 3+4+3+2+3+2+5+2.
- 36 ciertas + 2 que no cuadran = 38 en el barrido de §2.3.
- 33 `.py` trackeados, 17 con lecturas, 53 lecturas; 22 desde `dashboard/`; 4.852 en `venv/`.
- 10 commits propios sin merges, más el merge `be9f533`.
- 10 comprobaciones ejecutadas, 10 en verde.
- 5 fallos en §4: **3** los encontró esta comprobación (Fallos 1, 2 y 3) y **2** los añadió la
  revisión de la feature (Fallos 4 y 5). La revisión recontó las cifras de arriba una a una y
  **ninguna se cayó**, que es la primera vez en las tres ejecuciones.

### 5.2 Observaciones que no son fallos

- **Observación 1 — `JARVIS_PROVEEDOR`.** El comentario (línea 101) dice «"ollama" o
  "anthropic"». `proveedor.obtener` (línea 336-354) acepta también **`falso`** —el doble que usa
  el frontend para desarrollar sin modelo (`chat.ts:27-29`)— y la sintaxis `proveedor:modelo`
  que usa `comparar.py`. No es falso, es incompleto, y la lista de dos no es exhaustiva por
  escrito. Decisión del dueño si merece una línea.
- **Observación 2 — el marcador de `ELEVENLABS_API_KEY`.** Sigue siendo `[!]` mientras su propio
  texto describe ya una degradación con sustituto, que es la definición de `[~]` en la leyenda.
  Las dos lecturas se sostienen (el proceso que la usa sí falla al usarla), así que AC-02.1 pasa
  de cualquier forma. Es una incoherencia de forma, no un hecho falso.
- **Observación 3 — promovida a Fallo 5.** La referencia muerta a `scratchpad/elegir_modelo.py`
  que queda en `rapido.py` se registró aquí primero como observación (solo `:182`). La revisión
  de la feature encontró una segunda aparición (`:18`) y, sobre todo, que no estaba apuntada en
  `decisions.md` §4, que es de donde Document saca el inbox. Está en §4 como **Fallo 5**.

---

## 6. Guía de mantenimiento

Este documento registra UNA ejecución de Verify. No se edita después; la siguiente la reemplaza
con el número siguiente y la versión guardada que compruebe.

- `result` es `pass` solo si todas las comprobaciones pasan sin más fallos que los conocidos,
  todos los criterios tienen prueba o inspección en verde y todas las cualidades pasan o están
  puestas al usuario como no verificadas. Aquí es **`fail`** por los tres fallos de §4.
- Se registra lo observado. Nada se marca como pasado si no se ejecutó.

### Fuente de verdad

- Este documento es el registro canónico de lo que vio la comprobación completa.
- La revisión de la feature la juzga contra los requisitos, el diseño y esta evidencia; su
  veredicto va en su propio fichero.
- Los requisitos definen los criterios y las cualidades; este documento no los cambia nunca.
