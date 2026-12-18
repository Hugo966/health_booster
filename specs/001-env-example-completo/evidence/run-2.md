---
artifact: evidence
feature: F001
run: 2
checked: e452c1d84fc61b7b8e2309f1570156dff4c17e9b   # rama feature/001-env-example-completo
date: 2026-12-18
result: fail
upstream: [requirements.md@3, design.md@5, plan.md@4]
---

# Evidencia: Completar `.env.example`

> Registra lo que enseñó la comprobación completa de la feature: qué se ejecutó y con qué
> resultado, qué prueba cada criterio de aceptación, cómo se verificó cada cualidad y qué
> falló. Dice lo observado, nunca lo esperado.

**Qué es esta ejecución.** La 1 (`run-1.md`) cerró en `fail`: la comprobación pasó entera y
los 24 criterios tenían evidencia, pero la revisión independiente encontró un bloqueante que
la verificación no vio. El dueño decidió arreglarlo por la vía corta (H-05 en `decisions.md`):
commit `e452c1d`, que corrige la plantilla, la justificación de REQ-08 (`requirements.md@3`)
y la tabla §5.2 del diseño (`design.md@5`). La verificación se repite entera. Todo lo que hay
aquí abajo se volvió a ejecutar y a recontar sobre `e452c1d`; nada se copió de `run-1.md`.

**La lección de la ejecución 1, aplicada.** AC-08.1 está escrito como «aparece un comentario
que remite a X», y eso se cumple igual aunque X sea falso. Así que en esta ejecución, cada
vez que un criterio se conforma con que una frase exista, se abrió el fichero del que la
frase habla y se comprobó si lo que AFIRMA es cierto. Dónde se hizo eso, y qué se midió, está
en I-18 y en el experimento E-04.

---

## 1. Comprobaciones

Todas contra `feature/001-env-example-completo` en `e452c1d`, con el árbol limpio
(`git status --porcelain` vacío antes y después de cada experimento).

| Comprobación | Comando | Resultado | Notas |
|---|---|---|---|
| Pruebas Python (8) | `for t in test_*.py; do ./venv/bin/python $t; done` | Pass | 8 de 8, las ocho con código de salida 0: `test_cafeina` `OK`, `test_entorno` `OK`, `test_entreno` `OK`, `test_formularios` `OK` + `OK precarga`, `test_memoria` `OK`, `test_meteo` `ok — 6 casos`, `test_panorama` `OK`, `test_vocabulario` `OK` |
| Prueba del VAD | `node test_vad.cjs` | Pass | salida `OK`, código de salida 0 |
| Build del frontend (con `tsc -b`) | `cd dashboard/frontend && npm run build` | Pass | `✓ 857 modules transformed`, `✓ built in 3.42s`, código de salida 0. Avisa de que un chunk pasa de 500 kB: aviso de Vite anterior a esta feature, no un fallo |
| Sin dependencias nuevas | `git diff 665e2fb HEAD -- requirements.txt` | Pass | diff vacío (0 líneas) |

`stack.yaml` lista en `commands.test` los **siete** `test_*.py` anteriores; `test_entorno.py`
es el octavo y se añade a esa lista en Document (`design.md@5` §6). Aquí se ejecutó igual, con
el mismo intérprete y el mismo patrón.

### 1.1 Fallos conocidos

`state.yaml` cerró Build con `known-failures: []` y la línea base medida («las 8 pruebas y el
build del frontend pasan, CERO fallos conocidos»).

- Ninguno. No había fallos conocidos, y en esta ejecución no apareció ningún rojo.

---

## 2. Trazabilidad

Los 24 criterios de `requirements.md@3`. La columna **Prueba** dice con qué se demostró **en
esta ejecución**.

| Requisito | Criterio | Componentes e interfaces | Tareas | Prueba | Resultado |
|---|---|---|---|---|---|
| REQ-01 | AC-01.1 | C-02, IF-02 | T-02 | `test_entorno.py` ejecutado (`OK`, salida 0) + recuento propio M-01 | Pass |
| REQ-01 | AC-01.2 | C-01, IF-01 | T-02 | Inspección I-01 (los 19 nombres, uno a uno) | Pass |
| REQ-01 | AC-01.3 | C-01 | T-01 | Inspección I-02 (claves de `665e2fb` ⊆ claves de hoy) | Pass |
| REQ-02 | AC-02.1 | C-01, IF-01 | T-01, T-02 | Inspección I-03 (las 38 claves con `[!]`/`[=]`/`[~]`) | Pass |
| REQ-02 | AC-02.2 | C-01, IF-01 | T-01 | Inspección I-04 (comentarios contra el código que los sostiene) | Pass |
| REQ-02 | AC-02.3 | C-01, IF-01 | T-01 | Inspección I-05 (`KEEP_DOC_ID` contra `entreno_pipeline.leer_keep`) | Pass |
| REQ-02 | AC-02.4 | C-01, IF-01 | T-01 | Inspección I-09 (diff mecánico de las líneas de comentario) | Pass |
| REQ-03 | AC-03.1 | C-01, IF-01 | T-02 | Inspección I-06 (cabecera del bloque 6 + quién lee cada una) | Pass |
| REQ-03 | AC-03.2 | C-01, IF-01 | T-01 | Inspección I-07 (líneas 190-192) | Pass |
| REQ-03 | AC-03.3 | C-01, IF-01 | T-01 | Inspección I-08 (`grep` de marcas de exportación en toda la plantilla) | Pass |
| REQ-04 | AC-04.1 | C-01, IF-01 | T-02 | Inspección I-10 (encabezado y comentario del bloque 6) | Pass |
| REQ-04 | AC-04.2 | C-01, IF-01 | T-01 | Inspección I-11 (lectura de arriba abajo) | Pass |
| REQ-05 | AC-05.1 | C-01 | T-01 | Inspección I-12 (valor de las diez claves nombradas) | Pass |
| REQ-05 | AC-05.2 | C-01 | T-01, T-02 | Inspección I-13 (los 27 valores no vacíos, buscados en el código) | Pass |
| REQ-05 | AC-05.3 | C-01, C-02 | T-01, T-02, T-03 | Inspección I-14 (registro de la feature + auditoría E-03 + esta sesión) | Pass |
| REQ-06 | AC-06.1 | C-01 | T-01 | Inspección I-15 (`status_pipeline.py:74-75` contra las líneas 84 y 87) | Pass |
| REQ-06 | AC-06.2 | C-01 | T-01 | Inspección I-16 (default del código de cada clave con ejemplo) | Pass |
| REQ-07 | AC-07.1 | C-02, IF-02 | T-03 | `./venv/bin/python test_entorno.py` → `OK`, salida 0 | Pass |
| REQ-07 | AC-07.2 | C-02, IF-02 | T-03 | Experimento E-01 (`os.getenv("ZZZ_PRUEBA")` añadido y revertido) | Pass |
| REQ-07 | AC-07.3 | C-02, IF-02 | T-03 | Experimento E-02 (ejecutada contra `665e2fb:.env.example`) | Pass |
| REQ-07 | AC-07.4 | C-02, IF-02 | T-03 | Experimento E-03 (`sys.addaudithook`) | Pass |
| REQ-07 | AC-07.5 | C-02 | T-03 | Inspección I-17 (docstring de cabecera, líneas 2-49) | Pass |
| REQ-08 | AC-08.1 | C-01, IF-01 | T-01 | Inspección I-18 + experimento E-04 (la remisión, comprobada contra los ficheros y contra Vite) | Pass |
| REQ-08 | AC-08.2 | C-02, IF-02 | T-03 | `test_entorno.py` pasa y ninguna `VITE_*` entra en `leidas` (M-01) | Pass |

**24 de 24.** Ningún criterio sin demostrar. Recuento: REQ-01 3, REQ-02 4, REQ-03 3, REQ-04 2,
REQ-05 3, REQ-06 2, REQ-07 5, REQ-08 2 → 3+4+3+2+3+2+5+2 = **24**, que son los que declara
`requirements.md@3`. Por vía: **5 por ejecución o experimento** (AC-01.1, AC-07.1 a AC-07.4) y
**19 por inspección**, el reparto que decide `requirements.md@3` §4.

### 2.0 La medición base (M-01)

Hecha con un script propio en el scratchpad, **no** con `test_entorno.py`, para que el número
no salga del mismo sitio que la comprobación que se está verificando. Mismo patrón de lectura,
misma frontera (`git ls-files '*.py'`).

- `.py` trackeados: **33**. Con alguna lectura de entorno: **17**. Ocurrencias de lectura: **53**.
- Nombres distintos leídos por el código: **38**.
- Claves declaradas en la plantilla (`^NOMBRE=`): **38**.
- `leídas − declaradas` = **conjunto vacío** (AC-01.1).
- `declaradas − leídas` = **conjunto vacío**. No sobra ninguna, que es lo que
  `requirements.md@3` §4 dice que hoy pasa y que la comprobación a propósito no exige.
- Ninguna `VITE_*` está entre las leídas, porque ninguna se lee desde un `.py` (AC-08.2).

### 2.1 Inspecciones

19 de los 24 criterios hablan de **lo que dice un fichero de texto**. Eso no lo comprueba una
prueba sin convertirse en un analizador de prosa, y `requirements.md@3` §4 lo excluye a
propósito. Donde la inspección se podía mecanizar —contar, comparar conjuntos, buscar valores
en el código— se mecanizó, y se dice con qué.

- **I-01 (AC-01.2):** los 19 nombres del criterio, restados del conjunto de claves declaradas.
  *Observado:* faltan **cero**; los 19 están declarados. **Pass**
- **I-02 (AC-01.3):** `git show 665e2fb:.env.example` → **19** claves. Hoy → **38**.
  *Observado:* desaparecidas **cero**, renombradas **cero**; las **19** nuevas son
  exactamente los 19 nombres de AC-01.2 (comparación de conjuntos, no de vista). **Pass**
- **I-03 (AC-02.1):** para cada una de las 38 claves se buscó el marcador `[!]`/`[=]`/`[~]`
  más cercano hacia arriba dentro de su bloque de comentario contiguo. *Observado:* **38 de
  38** con carácter, **cero** sin él. Reparto: **6 `[!]`** (`INTERVALS_API_KEY`,
  `INTERVALS_ATHLETE_ID`, `GOOGLE_SA_JSON`, `SHEET_ID`, `ANTHROPIC_API_KEY`,
  `ELEVENLABS_API_KEY`), **8 `[~]`** (`DRIVE_EXCEL_ID`, `KEEP_DOC_ID`, `KEEP_TXT`,
  `JARVIS_USUARIO`, `GROQ_API_KEY`, `GROQ_MODELO`, `GROQ_ESFUERZO`, `JARVIS_BUCKET`) y
  **24 `[=]`**. 6+8+24 = **38**, y coincide uno a uno con la clasificación de `design.md@5`
  §5.2. La leyenda de los tres caracteres está en la cabecera, líneas 7-20. **Pass**
- **I-04 (AC-02.2):** los tres comentarios, contra el código que los tiene que sostener.
  `GOOGLE_SA_JSON` (46-49) y `SHEET_ID` (51-52) dicen que el pipeline sale nombrándolas y que
  el backend revienta con `KeyError`: comprobado contra `status_pipeline.py:573-576`
  (`missing = [...]` con las cuatro → `sys.exit("Faltan variables en .env: …")`) y contra
  `sheets.py:71,117`, `formularios.py:246`, `ajustes.py:41`, `plan_pestanas.py:80`
  (`os.environ["SHEET_ID"]`) y `sheets.py:48`, `formularios.py:238`, `respaldar_memoria.py:44`
  (`os.environ["GOOGLE_SA_JSON"]`). `ANTHROPIC_API_KEY` (123-125) dice «Obligatoria SI
  `JARVIS_PROVEEDOR=anthropic` … `KeyError` al crear el cliente … con el proveedor "ollama" no
  hace falta para nada»: comprobado en `proveedor.py:178`, que es el `__init__` del proveedor
  de Anthropic, y en `proveedor.py:343`, que es donde se elige proveedor — con `ollama` ese
  `__init__` no se ejecuta nunca. Lo que el criterio pide (que diga qué deja de funcionar, y
  que la de Anthropic solo es obligatoria con ese proveedor) está escrito: **Pass**.
  **Pero la última frase de ese comentario no es cierta**, y lo destapó la revisión de la
  feature (R2-01), no esta inspección: `proveedor.py` no es el único sitio que crea un cliente
  de Anthropic. Va como **Fallo 1** de §4.
- **I-05 (AC-02.3):** líneas 66-71, contra `entreno_pipeline.leer_keep` (líneas 362-392).
  *Observado:* la plantilla dice «SIN ELLA NO SE PRODUCE NINGÚN ERROR», que se lee el fichero
  local que diga `KEEP_TXT`, y que esa máquina «pasa entonces a trabajar con el keep que tenga
  en disco, que puede estar atrasado … y nada lo avisa». El código lo confirma: sin `doc_id`
  cae al `ruta` de `KEEP_TXT` y, si tampoco existe, **devuelve `""`** sin lanzar nada. Las tres
  cosas que pide el criterio, y ciertas. **Pass**
- **I-06 (AC-03.1):** cabecera del bloque 6, líneas 220-222: «ESOS TRES PROCESOS NO CARGAN EL
  .env: escribir un valor aquí NO SURTE EFECTO. Para cambiar cualquiera de las siete hay que
  EXPORTARLA en el entorno del proceso». Cubre las siete de una vez. Verificado que la
  afirmación es cierta: `git grep -l load_dotenv -- '*.py'` devuelve **cinco** ficheros
  (`proveedor.py`, `sheets.py`, `servidor_voz.py`, `respaldar_memoria.py`,
  `status_pipeline.py`) y **ninguno** es `escucha.py`, `servidor.py` ni `servidor_xtts.py`; y
  las siete variables del bloque las lee únicamente alguno de esos tres. **Pass**
- **I-07 (AC-03.2):** líneas 190-192: «Las dos siguientes las lee también
  `dashboard/tts/servidor_xtts.py`, que NO carga el .env; pero el que está vivo es el servicio
  de voz, y PARA ÉL ESTE .env SÍ VALE». Cierto: `JARVIS_XTTS_DIR` y `JARVIS_REF_AUDIO` se leen
  en `servidor_voz.py:66-67` (que sí hace `load_dotenv`) y en `servidor_xtts.py:32,34`. **Pass**
- **I-08 (AC-03.3):** `grep -niE "export|no carga el \.env|NO CARGAN EL|surte efecto"` sobre la
  plantilla entera. *Observado:* **8** coincidencias, en las líneas 27, 190, 220, 221, 222,
  224, 239 y 249. Seis (220, 221, 222, 224, 239, 249) están **dentro del bloque 6**. La 190 es
  la aclaración de AC-03.2, que dice lo contrario de una advertencia. La 27 está en la cabecera
  y habla de `npm run dev`, o sea del frontend, no de una variable declarada en esta plantilla.
  **Ninguna variable de los bloques 1 a 5 lleva marca de exportación.** **Pass**
- **I-09 (AC-02.4):** diff mecánico de las líneas de comentario, antes contra ahora.
  *Observado:* **43** líneas de comentario en `665e2fb` y **194** hoy (`grep -c '^\s*#'`; 42
  y 172 si se cuentan las distintas — ver §6, esta cifra estaba mal en la primera redacción).
  De las 43, **12** no
  aparecen hoy literalmente, y las doce se revisaron una a una: **4** son encabezados del orden
  viejo por servicio (`# Google`, `# Intervals.icu`, `# Log de entreno`, `# Opcionales del
  pipeline (reintentos de Intervals si falta el HRV de ayer)`), que el criterio permite
  reorganizar — y la explicación de los reintentos sigue entera en las líneas 78-80; **7** son
  la misma frase con el prefijo del carácter delante o partida de otra forma (verificado por
  `grep -F` de un fragmento de cada una: «A quién le habla Jarvis», «Jarvis (Fase 2)»,
  «console.groq.com», «El identificador EXACTO», «Solo para modelos que razonan», «habla API de
  OpenAI», «que la exponga» — las siete aparecen hoy); y **1** es un cambio deliberado del
  dueño, «La RTX 3060 del Nitro 5» → «La RTX 3060 del portátil» (commit `d040c7c`, por
  `constitution.md` NC-002). 4+7+1 = **12**. Ninguna explicación borrada ni acortada perdiendo
  información. **Pass**
- **I-10 (AC-04.1):** encabezado «6. PIEZAS QUE HOY NO SE USAN — NO HACE FALTA RELLENAR NADA DE
  AQUÍ» (línea 212) y, debajo, «El sistema entero funciona sin tocar nada de este bloque:
  ninguno de estos valores hay que conseguirlo. Están escritos porque el código los lee, no
  porque haya que ponerlos». Nombra las tres piezas (`dashboard/escucha/escucha.py`,
  `dashboard/tts/servidor.py`, `dashboard/tts/servidor_xtts.py`). **Pass**
- **I-11 (AC-04.2):** lectura de arriba abajo. *Observado:* el bloque 1 se titula «SIN ESTO NO
  ARRANCA EL PIPELINE» y aísla las cuatro que `status_pipeline.py` comprueba antes de hacer
  nada; las dos que el backend también necesita (`GOOGLE_SA_JSON`, `SHEET_ID`) lo dicen en su
  propio comentario. Se puede contestar «qué hace falta para arrancar» sin abrir ningún `.py`.
  **Pass**
- **I-12 (AC-05.1):** valor leído de las diez claves del criterio. *Observado:* `INTERVALS_API_KEY`,
  `ANTHROPIC_API_KEY`, `GROQ_API_KEY`, `ELEVENLABS_API_KEY`, `SHEET_ID`, `DRIVE_EXCEL_ID`,
  `KEEP_DOC_ID`, `INTERVALS_ATHLETE_ID`, `JARVIS_BUCKET` y `JARVIS_USUARIO` están las **diez
  vacías** (el script devuelve el diccionario de las no vacías, y sale `{}`). **Pass**
- **I-13 (AC-05.2):** los **27** valores no vacíos de la plantilla, buscados en los `.py`
  trackeados (excluido `test_entorno.py`). *Observado:* **22** son el valor por defecto literal
  de **su propia** variable — 18 con comilla normal y **4** con prefijo `r""`
  (`JARVIS_MULETILLAS`, `JARVIS_REF_AUDIO`, `JARVIS_TTS_MODELO`, `JARVIS_XTTS_DIR`), que es el
  caso que hay que mirar dos veces porque una expresión regular ingenua los cuenta como «no
  encontrados». Los otros **5** no son el default de su variable, y ninguno es dato de nadie:
  `./health-boost-XXXXXX.json` (el marcador falso que el propio criterio bendice, y que ya
  estaba), `./keep.txt` (ruta relativa genérica que la plantilla declara explícitamente como
  ejemplo y no como default, líneas 72-75 — verificado: `status_pipeline.py:46` y
  `entreno_pipeline.py:370` leen `KEEP_TXT` **sin** default útil) y los tres que AC-06.2 permite
  por llevar su diferencia explicada: `qwen2.5:3b`, `openai/gpt-oss-120b` y `low`, los tres
  identificadores públicos de modelo o un literal de tres letras. 22+5 = **27**.
  **Cero valores reales.** **Pass**
- **I-14 (AC-05.3):** el registro de la feature (`decisions.md` §3: «No se abrió ningún `.env`
  ni ningún `health-boost-*.json`»), más la auditoría E-03, que lista las **58** aperturas de
  fichero de la comprobación y en la que la única que cae bajo el filtro de sensibles es
  `.env.example` —la plantilla, no el `.env`—, más esta sesión de Verify: tampoco aquí se abrió
  `.env`, `.env.bak.20261112` ni ningún `health-boost-*.json`; los experimentos tocaron
  `dashboard/backend/huecos.py`, `.env.example` y un `dashboard/frontend/.env.local` creado y
  borrado, los tres restaurados y con `git status --porcelain` vacío después de cada uno.
  **Pass**
- **I-15 (AC-06.1):** `status_pipeline.py:74` → `int(os.getenv("INTERVALS_REINTENTOS", "6"))` y
  `:75` → `int(os.getenv("INTERVALS_ESPERA_S", "60"))`. Plantilla: `INTERVALS_REINTENTOS=6`
  (línea 84) e `INTERVALS_ESPERA_S=60` (línea 87). **Coinciden**, que es la primera vía del
  criterio; queda cerrado el `3`/`8` que decía la plantilla vieja. **Pass**
- **I-16 (AC-06.2):** cada clave con default en el código y valor de ejemplo en la plantilla.
  *Observado:* coinciden todas menos **tres**, y las tres llevan su explicación escrita:
  `OLLAMA_MODELO` (ejemplo `qwen2.5:3b` contra default `qwen2.5:7b` de `proveedor.py:32`, con
  la medida de VRAM — el caso que el propio criterio da por bueno), `GROQ_MODELO`
  (`rapido.py:53` → default `""`, vacío **a propósito**, explicado en las líneas 140-148: los
  catálogos caducan) y `GROQ_ESFUERZO` (`rapido.py:67` → default `""`; el comentario dice qué
  significa vacío, y el de `GROQ_MODELO` por qué el modelo de ejemplo necesita `low`).
  `KEEP_TXT` y `GOOGLE_SA_JSON` no tienen default útil en el código y la plantilla lo dice con
  esas palabras. **Pass**
- **I-17 (AC-07.5):** líneas 2-49 de `test_entorno.py`. *Observado:* «QUÉ SE ROMPE SI ESTO
  FALLA» con el caso de `KEEP_DOC_ID` («se desincroniza de la otra y no da ningún error») y el
  de `JARVIS_USUARIO` — que es exactamente «por qué no se vería sin ella» (EP-003). Lleva
  además qué NO comprueba, dónde mira y por qué, y las razones de la autoexclusión, del
  anclaje de rutas y del `assert` de cordura. **Pass**
- **I-18 (AC-08.1):** `VITE_` aparece en la plantilla **3 veces**, en 3 líneas (22, 23 y 24),
  todas dentro del comentario de cabecera (`grep -o 'VITE_' | wc -l` → 3; la palabra «Vite»
  suelta sale una cuarta vez en la línea 22, y de ahí salió el «4» que llevaba la primera
  redacción — ver §6). **Ninguna** `VITE_*` está declarada
  como clave al principio de línea (comprobado sobre el conjunto de las 38). Eso es lo que pide
  el criterio a la letra. **Y aquí es donde la ejecución 1 se quedó corta**, así que esta vez se
  comprobó si lo que la frase afirma es cierto, abriendo los ficheros de los que habla:
  - «`VITE_API_BASE` y `VITE_TTS_URL` viven en `dashboard/frontend/.env.production`» →
    **cierto**: ese fichero declara exactamente esas dos claves (líneas 10-11) y ninguna más.
  - «que sí está en el repositorio» → **cierto**: `git ls-files` lo lista (está trackeado desde
    antes; el `.env.*` del `.gitignore` no le afecta por eso).
  - «y que solo se lee al compilar (`npm run build`)» → **cierto y medido**, E-04.
  - «La tercera, `VITE_JARVIS_PROVEEDOR`, NO está ahí» → **cierto**.
  - «es un override de DESARROLLO (`chat.ts`)» → **cierto**: `chat.ts:27-29`, «Override de
    entorno (`VITE_JARVIS_PROVEEDOR=falso` desarrolla el frontend sin modelo). Sirve solo de
    valor inicial».
  - «Va en un `.env.local` (que no se trackea) o exportada antes de `npm run dev`» → **las dos
    vías funcionan, medidas** en E-04; y `git check-ignore -v dashboard/frontend/.env.local`
    confirma que el patrón `.env.*` del `.gitignore` lo ignora.
  **Pass.** Queda dicha una imprecisión que se observó y que no se tapa, para que se juzgue:
  la frase remata «ese fichero es justo el único sitio donde no surtiría efecto». Medido, un
  `VITE_JARVIS_PROVEEDOR` escrito en `.env.production` **sí** entra en un bundle de producción
  (E-04, última línea); lo que no hace es surtir efecto en **desarrollo**, que es para lo único
  que esa variable existe. O sea que la frase es cierta para el uso de la variable y laxa como
  enunciado general. No se registra como fallo: el criterio se cumple, el requisito pide
  nombrar dónde se configura y lo nombra bien (`.env.local` o exportada), y la dirección del
  consejo —no la pongas ahí— es la correcta.

### 2.2 Experimentos

- **E-01 (AC-07.2):** se añadió `_PRUEBA_VERIFY2 = os.getenv("ZZZ_PRUEBA")` al final de
  `dashboard/backend/huecos.py` (un `.py` trackeado **distinto** del propio script, como obliga
  su cabecera) y se ejecutó la comprobación. *Observado:* código de salida **1** y
  `AssertionError: el código lee variables que '.env.example' no declara: ZZZ_PRUEBA`. El
  fichero se restauró; `git status --porcelain` quedó vacío. **Pass**
- **E-02 (AC-07.3):** se puso en su sitio la plantilla anterior (`git show 665e2fb:.env.example`)
  y se ejecutó la comprobación. *Observado:* código de salida **1** y el `AssertionError`
  nombrando **19** variables: `ELEVENLABS_API_KEY, ELEVENLABS_MODELO, ELEVENLABS_MODELO_RAPIDO,
  ELEVENLABS_SPEED, ELEVENLABS_STABILITY, ELEVENLABS_VOICE_ID, INTERVALS_ESPERA_MAX_S,
  JARVIS_BACKEND, JARVIS_BUCKET, JARVIS_MULETILLAS, JARVIS_REF_AUDIO, JARVIS_SESION, JARVIS_STT,
  JARVIS_TTS, JARVIS_TTS_MODELO, JARVIS_TTS_SPEED, JARVIS_TTS_TEMP, JARVIS_XTTS_DIR,
  KEEP_DOC_ID` — contadas una a una, **19**, y son las mismas 19 de AC-01.2. La plantilla se
  restauró y la comprobación volvió a dar `OK`. **Pass**
- **E-03 (AC-07.4 y NFR-01):** se ejecutó `test_entorno.py` bajo un `sys.addaudithook` que
  registra `open`, `socket.connect`, `socket.getaddrinfo`, `socket.create_connection`,
  `socket.gethostbyname`, `urllib.Request` y `subprocess.Popen`. *Observado:* **cero** eventos
  de red; **un** subproceso, `['git', 'ls-files', '*.py']`; **58** aperturas de fichero, que
  desglosadas sin deduplicar suman exacto: **35** son `.py` del repositorio (los **32** que el
  script escanea —33 trackeados menos él mismo— más **3** aperturas del propio
  `test_entorno.py`, que las hace el arnés `runpy` de la auditoría, no el script), **1** es
  `.env.example` y **22** son del intérprete fuera del repositorio (21 `.pyc` de la biblioteca
  estándar y 1 fichero más). 35+1+22 = **58**. La única apertura que cae bajo el filtro de
  sensibles es `.env.example`, la propia plantilla. Ni `.env`, ni `jarvis.db`, ni `keep.txt`,
  ni `health-boost-*.json`, ni una sola petición de red. **Pass**
- **E-04 (AC-08.1, lo que la frase AFIRMA):** se midió qué lee Vite en cada modo, con la API
  del propio Vite instalado (`loadEnv(modo, 'dashboard/frontend', 'VITE_')`), en vez de darlo
  por sabido. *Observado:*
  - modo `development` (lo que usa `npm run dev`), sin nada exportado: **`{}`** — no lee
    `.env.production`. Confirma «solo se lee al compilar».
  - modo `development` con `VITE_JARVIS_PROVEEDOR=falso` exportada:
    **`{VITE_JARVIS_PROVEEDOR: 'falso'}`**. La segunda vía que recomienda la plantilla funciona.
  - modo `development` con un `dashboard/frontend/.env.local` que la declara:
    **`{VITE_JARVIS_PROVEEDOR: 'falso'}`**. La primera vía funciona.
  - modo `production` (lo que usa `npm run build`):
    **`{VITE_API_BASE: '', VITE_TTS_URL: '/tts'}`** — exactamente las dos que la plantilla dice
    que viven ahí, y solo esas.
  - modo `production` con el `.env.local` presente: las tres. De ahí la imprecisión que se
    apunta en I-18: `.env.production` **sí** se lee al compilar, así que escribir la variable
    ahí no es «sin efecto», es «con efecto en el sitio equivocado».
  El `.env.local` se creó y se borró; `git status --porcelain` quedó vacío. **Pass**

---

## 3. Cualidades

| NFR | Cómo se verificó | Objetivo | Medido | Resultado |
|---|---|---|---|---|
| NFR-01 | Experimento E-03 (audit hook) + inspección de los `import` | Cero peticiones de red; cero lecturas de `.env` / `jarvis.db` / la hoja | 0 eventos de red, 1 subproceso (`git ls-files`), 58 aperturas (35 `.py` + `.env.example` + 22 del intérprete). Importa `re`, `subprocess` y `pathlib`, nada más | Pass |
| NFR-02 | Ejecución + `git diff` de `requirements.txt` | Un fichero, con `assert`, sin framework, sin dependencias nuevas | `./venv/bin/python test_entorno.py` → `OK`; **104** líneas en un solo fichero; **5** `assert`, ningún framework; diff de `requirements.txt` **vacío** (0 líneas) | Pass |
| NFR-03 | `git show --name-only` de los commits propios + la suite entera | Solo cambian `.env.example`, el script y documentación; ningún `.py`/`.ts` del producto | Los **8** commits propios (`ee81e6f`, `9955c52`, `443672a`, `2c8ad39`, `d040c7c`, `62ca2c8`, `cdd425b`, `e452c1d`) tocan, entre los tres juntos, `.env.example`, `test_entorno.py` y `specs/`: el único `.py`/`.ts` que aparece es `test_entorno.py`. Las 8 pruebas y el build siguen en verde. Ver la salvedad | Pass |
| NFR-04 | Inspección | Comentarios, mensajes y nombres en español; commits en inglés | Plantilla y script íntegramente en español, nombres incluidos (`nombres_leidos`, `declaradas`, `ficheros_py`, `faltan`, `mentira`). De los 5 `assert`, **4** llevan mensaje en español y el quinto (línea 88) lleva como mensaje el conjunto calculado, no una frase. Los **8** mensajes de commit propios, en inglés | Pass |
| NFR-05 | Inspecciones I-03 y I-11 (lo que manda el propio NFR) | Montar el proyecto sin abrir un `.py` | La leyenda de los tres caracteres está en la cabecera, las 38 claves la llevan, el bloque 1 aísla el mínimo y el 6 dice que no hay que tocarlo. Una excepción conocida y aceptada: el default de `JARVIS_SESION` no se reproduce (REQ-05 Must manda sobre NFR-05 Should) y la plantilla remite a `escucha.py` | Pass |

**La salvedad de NFR-03, dicha entera.** El diff de la rama contra `665e2fb` incluye un fichero
de producto, `dashboard/escucha/escucha.py`. **No es de esta feature**: viene del commit
`1033957` («Let the voice listener reach the same thread as the browser»), hecho en `main` por
decisión del dueño, y entró en la rama por el merge `be9f533` —cuyo diff contra su primer padre
es ese fichero y nada más—. Ninguno de los 8 commits propios lo toca. Se verifica aquí porque
la plantilla afirma lo que ese código hace: las líneas 231-241 dicen que `JARVIS_SESION` es la
**BASE** y que el escuchador le pega la fecha (`base-AAAA-MM-DD`) para caer en el mismo hilo que
el navegador. Comprobado contra `escucha.py:61` (`SESION_BASE = os.environ.get("JARVIS_SESION",
"hugo")`) y `escucha.py:64-71` (`return f"{SESION_BASE}-{time.strftime('%Y-%m-%d')}"`), y contra
`chat.ts:68,78-85` (`const SESION_BASE = "hugo"`, `idSesion()` → `${SESION_BASE}-${hoyISO()}`):
**la plantilla y el código dicen lo mismo**, incluido que exportada y vacía la sesión sería
`-AAAA-MM-DD` sin dar error.

**Y lo que esta ejecución comprueba de nuevo:** `design.md@5` §5.2 (línea 315) dice ahora «Con
default: la BASE del nombre de sesión, a la que `escucha.py` le añade la fecha de hoy». Eso es
lo que hace `escucha.py:61,64-71`. El Fallo 2 de `run-1.md` queda cerrado.

### 3.1 Cualidades sin verificar

Ninguna. Las cinco se verificaron en este entorno.

NFR-05 sigue marcado **Provisional** en `requirements.md@3` por su propia naturaleza —es un
juicio, no una medida, y el documento dice por qué no hay forma barata de medirlo con un solo
usuario—. Se verifica por las dos inspecciones que el propio NFR nombra, así que no es una
cualidad sin verificar: es una cualidad cuya verificación es una inspección por diseño. No se
abre decisión.

---

## 4. Qué falló

Ninguna comprobación, ningún criterio y ninguna cualidad. **El fallo vuelve a estar un escalón
más arriba**: en una frase que un criterio da por buena sin comprobar si es verdad. Lo encontró
la revisión independiente (`reviews/feature-2.md`, R2-01) y se reprodujo aquí antes de
aceptarlo.

### Fallo 1: la plantilla dice que sin `ANTHROPIC_API_KEY` no se pierde nada con Ollama, y se pierden las muletillas

- **Afecta a:** REQ-02 (su enunciado) y a la clasificación de AC-02.1. **AC-02.2 pasa a la
  letra**: el comentario dice que solo es obligatoria con `JARVIS_PROVEEDOR=anthropic`, que es
  lo que el criterio pide palabra por palabra.
- **Observado:** `.env.example:123-125` remata con «Con el proveedor "ollama" no hace falta
  para nada». Falso. `main.py:267` llama a `chat_mod.enrutar(m.mensaje)` como **primera línea**
  de `/chat/stream` —el endpoint que usa el frontend—, sin mirar el proveedor.
  `chat.enrutar` (`chat.py:596-627`) pide a Haiku con el cliente de `chat.py:587-593`, que hace
  `anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])`. Con la clave **ausente** sale
  `KeyError`; con la clave **declarada y vacía**, que es lo que esta plantilla propone
  (`ANTHROPIC_API_KEY=`), el cliente se construye sin quejarse —comprobado: `anthropic.Anthropic(api_key='')`
  no lanza nada— y revienta al pedir. Los dos caminos acaban en el mismo sitio: el
  `except Exception: pass` de `chat.py:626`, que devuelve `{"respuesta": "", "muletilla": ""}`.
  Y `main.py:331` es `if ruta["muletilla"]:`, lo único que encola una muletilla. Con `ollama` y
  sin clave de Anthropic, entonces: **no suena ninguna muletilla, ni la generada ni la
  pregrabada**, y se pierde el atajo de las respuestas cortas. Nada lo avisa.
  (La rama de `main.py:276-278`, que conserva la muletilla con la conversación caliente, no
  salva el caso: solo entra cuando `enrutar` SÍ devolvió una respuesta.)
- **Esperado:** REQ-02 («la plantilla DEBE decir su carácter y **la consecuencia observable de
  dejarla sin valor**»). Y `constitution.md` PR-001: es otra vez un fallo que degrada en
  silencio, descrito como que no pasa nada, dentro del fichero cuya razón de ser es no mentir
  sobre la configuración.
- **Causa probable (inferencia):** al escribir el comentario se buscó `ANTHROPIC_API_KEY` en
  `proveedor.py`, que es donde vive el proveedor, y se dio por hecho que era el único sitio que
  crea un cliente de Anthropic. El segundo (`chat.py`, el enrutado) no depende del proveedor.
  Es el mismo error de método que el Fallo 1 de `run-1.md`: comprobar dónde está la variable
  en vez de comprobar todo lo que la frase afirma.
- **Está en:** el código de la feature (una frase de `.env.example`). Se arregla sin tocar
  ningún `.py` ni `.ts`, así que no roza NFR-03. **Arrastra dos sitios más**, los dos del
  propio registro de la feature y no del producto: la fila de `ANTHROPIC_API_KEY` en
  `design.md@5` §5.2, y **ASM-03** en `requirements.md@3` §5, que está marcada `Confirmed`
  diciendo lo mismo. Como ASM-03 vive en un documento aprobado, corregirla la decide el dueño
  (misma situación que H-05); queda como pregunta abierta **H-06**.

### Fallo 2 (menor): sin `ELEVENLABS_API_KEY` no siempre se queda sin audio

- **Afecta a:** AC-02.1 (el carácter `[!]` de esa variable) y a la exactitud de su comentario.
  Ningún criterio falla a la letra.
- **Observado:** `.env.example:169-171` dice que sin ella el servicio «ARRANCA igual, pero al
  sintetizar lanza `RuntimeError("sin ELEVENLABS_API_KEY")` y **no sale audio**». El
  `RuntimeError` existe, pero `servidor_voz.py:312-317` lo captura —`except Exception as e:`
  en el endpoint `/voz`— y **cae al respaldo local XTTS** (`_de_xtts`). En la VM, donde no hay
  XTTS, el resultado final sí es quedarse sin audio; en la máquina que sí lo tiene, el sistema
  **degrada a la voz local** en vez de callarse. O sea que la variable se comporta como `[~]`
  allí donde hay respaldo, y la plantilla la describe como `[!]` sin matiz.
- **Esperado:** REQ-02 otra vez: la consecuencia observable de dejarla sin valor, dicha como
  es.
- **Está en:** el código de la feature (una frase de `.env.example`), y en la fila de esa
  variable de `design.md@5` §5.2.

### Fallo 3 (menor, en el registro): `plan.md@4` quedó obsoleto y `state.yaml` no lo dice

- **Afecta a:** ningún criterio ni cualidad. Es trazabilidad.
- **Observado:** `plan.md@4` lleva `upstream: [design.md@4, requirements.md@2]`, y las dos
  versiones quedaron superadas en `e452c1d` (`@5` y `@3`). `state.yaml:47` dice `stale: []`.
- **Esperado:** la regla que el propio `design.md@5` §13 escribe: cuando cambia una versión de
  la que algo deriva, lo derivado se marca y se repasa.
- **Está en:** el registro de la feature. Repasado el contenido del plan, **no contradice** a
  las versiones nuevas: lo que cambió en `@3` y `@5` son dos justificaciones y una fila de
  hechos, no un requisito ni una tarea. Es poner al día la cabecera, no rehacer el plan.

---

### Los dos fallos de la ejecución 1, cerrados

Se volvieron a comprobar sobre `e452c1d`, abriendo los ficheros de los que hablan en vez de
leer el arreglo:

- **Fallo 1 (bloqueante): cerrado.** La cabecera de la plantilla (líneas 22-27) ya no dice que
  las tres `VITE_*` vivan en `.env.production`. Dice que viven ahí **dos**, nombra cuáles, dice
  que la tercera no está ahí ni serviría de nada por ser un override de desarrollo, y dice
  dónde sí va. Las seis afirmaciones de esa frase se comprobaron una a una contra
  `.env.production`, `chat.ts`, `git ls-files`, `git check-ignore` y la propia API de Vite
  (I-18 y E-04). La misma frase está corregida en `requirements.md@3` (justificación de REQ-08,
  líneas 318-324), que es lo que el dueño decidió en H-05.
- **Fallo 2 (menor, en el diseño): cerrado.** `design.md@5` §5.2 dice ya «la BASE del nombre de
  sesión», que es lo que hace el código.

Queda apuntada en I-18 una imprecisión **observada y no tapada** en la frase nueva («el único
sitio donde no surtiría efecto»), con la medición que la matiza (E-04). La revisión la levantó
por su cuenta como R2-02 y coincide: la guía que da la frase es correcta y la afirmación es
laxa. **No se registra como fallo**, por dos razones: ningún criterio ni requisito la
incumple —REQ-08 pide nombrar dónde se configura, y lo nombra bien—, y esa redacción exacta es
la que el dueño aprobó en H-05 hace unas horas. Si se toca, se toca a la vez que el Fallo 1,
que está en el mismo fichero; va como pregunta **H-07**, no como tarea.

---

## 5. Límites

- **Lo que dice un comentario no lo comprueba ninguna prueba.** 19 de los 24 criterios se
  demuestran por inspección, y eso es lo decidido en `requirements.md@3` §4, no un hueco de
  esta ejecución. La consecuencia que hay que saber: `test_entorno.py` defiende que la plantilla
  no se quede **corta**, no que lo que dice siga siendo **cierto**. Si mañana cambia un default
  del código, la comprobación sigue en verde y la plantilla pasa a mentir. Es RISK-04 del
  diseño, y lo que lo contiene es la tabla de `design.md@5` §5.2 — que es, precisamente, lo que
  se quedó atrás en el Fallo 2 de la ejecución 1.
- **No se probó a montar el proyecto de cero en una máquina limpia.** AC-04.2 y NFR-05 hablan de
  «alguien que acaba de clonar el repositorio» y se verifican leyendo la plantilla, no clonando.
  Un montaje real necesitaría credenciales, que es justo lo que CON-01 prohíbe tocar.
- **El efecto de dejar una clave vacía no se ejecutó.** Las afirmaciones de `design.md@5` §5.4
  —que vaciar una `[=]` dentro de un `int()`/`float()` revienta al importar— se verificaron
  leyendo el código (`status_pipeline.py:74-76`, `rapido.py:53,67`, `servidor_voz.py`,
  `servidor_xtts.py`, `proveedor.py:343`), no arrancando los procesos con un `.env` trucado:
  arrancar el pipeline o el backend toca la hoja de verdad (PR-007).
- **`JARVIS_MULETILLAS`, `JARVIS_XTTS_DIR`, `JARVIS_REF_AUDIO`, `JARVIS_TTS_MODELO`** llevan
  rutas de Windows (`E:/…`) que son el default del código y que en esta máquina no existen. Se
  verificó que **coinciden con el código**, que es lo que piden AC-05.2 y AC-06.2; que esas
  rutas sirvan en la máquina donde corre el servicio de voz no se comprobó aquí.
- **Comprobar una frase mirando «donde vive la variable» no basta, y esta ejecución lo demuestra
  por segunda vez.** El Fallo 1 de la ejecución 1 y el de esta son el mismo método fallando:
  se verificó el comentario de `ANTHROPIC_API_KEY` contra `proveedor.py` —el fichero del
  proveedor, el sitio obvio— y la frase que fallaba hablaba de **otro** sitio
  (`chat.py`/`main.py`). Lo que lo habría cazado es barrer **todos** los usos del nombre antes
  de dar por buena la frase, y no solo el que la explica. Las inspecciones de esta ejecución
  hicieron ese barrido donde el criterio ya era sospechoso (AC-08.1, I-18 y E-04), no en los
  38 comentarios. Quien repase esto: el barrido completo es `git grep -n <NOMBRE>` sin acotar
  a un fichero, y cuesta un minuto por variable.
- **El frontend se midió con `loadEnv`, no arrancando `npm run dev`.** E-04 usa la misma función
  que Vite emplea para resolver el entorno, así que mide la regla; no mide el servidor de
  desarrollo entero en marcha.
- **`OQ-05` sigue abierta** (si D-02 merece ser el ADR-0001). No es una cualidad ni un criterio
  y no bloquea nada: está en `state.yaml` como `waiting-for-human`.

---

## 6. Guía de mantenimiento

**Las cifras de este informe se recontaron antes de darlas, y aun así se colaron dos.** La
revisión (R2-03) reprodujo los números y encontró dos que no le salían, los dos ya corregidos
arriba:

- **I-09 decía «172 líneas de comentario hoy»** contra las «43» de antes. Mal: el script que
  las contó usaba un **conjunto** para el fichero nuevo y una **lista** para el viejo, así que
  comparaba líneas distintas contra líneas totales. Los números buenos son **43 → 194** en
  total (42 → 172 si se cuentan las distintas). El veredicto no se mueve: lo que sostiene el
  Pass es que **12** de las 43 viejas no aparecen hoy literalmente, y esa comparación es «¿está
  esta línea entre las de hoy?», que no depende de cómo se cuenten las de hoy.
- **I-18 decía «4 ocurrencias» de `VITE_`.** Son **3**. La cuarta aparición es la palabra
  «Vite» suelta, que no es lo mismo. El Pass tampoco se mueve: lo que importa es que las tres
  están en comentario y que ninguna `VITE_*` está declarada como clave.

Es la misma familia que R1-03, que la ejecución 1 daba por aprendida. La lección que queda
escrita, porque la primera redacción de esta misma sección ya presumía de haberla aplicado:
**un recuento solo vale si el comando que lo saca cuenta lo mismo a los dos lados de la
comparación.** Un `set` y un `list` no son la misma cuenta.

Lo demás sí cuadró al recontarlo: 6+8+24 = 38 claves con carácter,
22+5 = 27 valores no vacíos, 4+7+1 = 12 comentarios del viejo no literales, 35+1+22 = 58
aperturas, 3+4+3+2+3+2+5+2 = 24 criterios. Tres números salen distintos de los de `run-1.md`
por un motivo dicho, no por una corrección: las coincidencias del `grep` de I-08 son **8** y no
7 porque el patrón de esta ejecución incluye «surte efecto» y porque el arreglo del Fallo 1
añadió la línea 27; las aperturas de `.py` de E-03 son **35** y no 32 porque este arnés usa
`runpy`, que abre el propio script tres veces; y los commits propios son **8** y no 5 porque
`run-1.md` no contaba `ee81e6f` (la especificación) ni los dos posteriores a aquella ejecución.

Este documento registra UNA ejecución de Verify. No se edita después; la siguiente ejecución lo
reemplaza, con el número de ejecución siguiente y la versión que haya comprobado. `run-1.md`
se queda como está.

- `result` es `pass` solo cuando todas las comprobaciones pasan sin más fallos que los
  conocidos, cada criterio tiene prueba o inspección que pasa, y cada cualidad pasa o se le ha
  puesto al usuario como no verificada.
- Se registra lo observado. Nada se marca como pasado si no se ejecutó.

### Fuente de verdad

- Este documento es el registro canónico de lo que enseñó la comprobación completa.
- La revisión de la feature la juzga contra los requisitos, el diseño y esta evidencia; su
  veredicto va en su propio fichero de revisión.
- `requirements.md@3` define los criterios y las cualidades; este documento nunca los cambia.
