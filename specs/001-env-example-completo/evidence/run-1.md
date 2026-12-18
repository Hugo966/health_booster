---
artifact: evidence
feature: F001
run: 1
checked: be9f53336bbed3fd9a1adb5710748a6a0e4fa7cf   # rama feature/001-env-example-completo
date: 2026-12-17
result: fail
upstream: [requirements.md@2, design.md@4, plan.md@4]
---

# Evidencia: Completar `.env.example`

> Registra lo que enseñó la comprobación completa de la feature: qué se ejecutó y con qué
> resultado, qué prueba cada criterio de aceptación, cómo se verificó cada cualidad y qué
> falló. Dice lo observado, nunca lo esperado.

---

## 1. Comprobaciones

Todas corridas contra la rama `feature/001-env-example-completo` en `be9f533`, con el árbol
de trabajo limpio (`git status --porcelain` vacío antes y después).

| Comprobación | Comando | Resultado | Notas |
|---|---|---|---|
| Pruebas Python (8) | `for t in test_*.py; do ./venv/bin/python $t; done` | Pass | 8 de 8. `test_cafeina` OK, `test_entorno` OK, `test_entreno` OK, `test_formularios` «OK precarga», `test_memoria` OK, `test_meteo` «ok — 6 casos», `test_panorama` OK, `test_vocabulario` OK |
| Prueba del VAD | `node test_vad.cjs` | Pass | salida `OK`, código de salida 0 |
| Build del frontend (y `tsc -b`) | `cd dashboard/frontend && npm run build` | Pass | `✓ 857 modules transformed`, `✓ built in 4.54s`, código de salida 0. Avisa de que un chunk pasa de 500 kB: es un aviso de Vite anterior a esta feature, no un fallo |
| Sin dependencias nuevas | `git diff 665e2fb HEAD -- requirements.txt` | Pass | diff vacío (0 líneas) |

`stack.yaml` lista en `commands.test` los **siete** `test_*.py` de antes; `test_entorno.py` es
el octavo y se añade a esa lista en Document (así lo dejó dicho `design.md@4` §6). Aquí se
ejecutó igual, con el mismo intérprete y el mismo patrón.

### 1.1 Fallos conocidos

`state.yaml` cierra Build con `known-failures: []` y con la línea base medida
(«las 8 pruebas y el build del frontend pasan, CERO fallos conocidos»).

- Ninguno. No había fallos conocidos al empezar, así que cualquier rojo sería de esta feature.
  No hubo ninguno.

---

## 2. Trazabilidad

Los 24 criterios de `requirements.md@2`. La columna **Prueba** dice con qué se demostró en
esta ejecución, no en cuál se confió.

| Requisito | Criterio | Componentes e interfaces | Tareas | Prueba | Resultado |
|---|---|---|---|---|---|
| REQ-01 | AC-01.1 | C-02, IF-02 | T-02 | `test_entorno.py` (`leidas - declaradas`, línea 101-102): ejecutado, `OK` | Pass |
| REQ-01 | AC-01.2 | C-01, IF-01 | T-02 | Inspección I-01: los 19 nombres buscados uno a uno como clave declarada | Pass |
| REQ-01 | AC-01.3 | C-01 | T-01 | Inspección I-02: claves de `665e2fb:.env.example` ⊆ claves de hoy | Pass |
| REQ-02 | AC-02.1 | C-01, IF-01 | T-01, T-02 | Inspección I-03: las 38 claves llevan `[!]`, `[=]` o `[~]` | Pass |
| REQ-02 | AC-02.2 | C-01, IF-01 | T-01 | Inspección I-04: comentarios de `GOOGLE_SA_JSON`, `SHEET_ID` y `ANTHROPIC_API_KEY` contra el código | Pass |
| REQ-02 | AC-02.3 | C-01, IF-01 | T-01 | Inspección I-05: comentario de `KEEP_DOC_ID` (líneas 63-68) | Pass |
| REQ-02 | AC-02.4 | C-01, IF-01 | T-01 | Inspección I-06: diff de los comentarios antes/después | Pass |
| REQ-03 | AC-03.1 | C-01, IF-01 | T-02 | Inspección I-07: cabecera del bloque 6 (líneas 217-219) | Pass |
| REQ-03 | AC-03.2 | C-01, IF-01 | T-01 | Inspección I-08: líneas 187-189 | Pass |
| REQ-03 | AC-03.3 | C-01, IF-01 | T-01 | Inspección I-09: `grep -i export` sobre la plantilla entera | Pass |
| REQ-04 | AC-04.1 | C-01, IF-01 | T-02 | Inspección I-10: encabezado y comentario del bloque 6 | Pass |
| REQ-04 | AC-04.2 | C-01, IF-01 | T-01 | Inspección I-11: lectura de arriba abajo de la plantilla | Pass |
| REQ-05 | AC-05.1 | C-01 | T-01 | Inspección I-12: valor de las diez claves nombradas | Pass |
| REQ-05 | AC-05.2 | C-01 | T-01, T-02 | Inspección I-13: los 27 valores no vacíos buscados en los `.py` | Pass |
| REQ-05 | AC-05.3 | C-01, C-02 | T-01, T-02, T-03 | Inspección I-14: registro de la feature y auditoría de ejecución | Pass |
| REQ-06 | AC-06.1 | C-01 | T-01 | Inspección I-15: `status_pipeline.py:74-75` contra las líneas 81 y 84 | Pass |
| REQ-06 | AC-06.2 | C-01 | T-01 | Inspección I-16: default del código de cada clave con ejemplo | Pass |
| REQ-07 | AC-07.1 | C-02, IF-02 | T-03 | `./venv/bin/python test_entorno.py` → `OK`, salida 0 | Pass |
| REQ-07 | AC-07.2 | C-02, IF-02 | T-03 | Experimento E-01: `os.getenv("ZZZ_PRUEBA")` añadido y revertido | Pass |
| REQ-07 | AC-07.3 | C-02, IF-02 | T-03 | Experimento E-02: ejecutada contra `665e2fb:.env.example` | Pass |
| REQ-07 | AC-07.4 | C-02, IF-02 | T-03 | Experimento E-03: ejecución con `sys.addaudithook` | Pass |
| REQ-07 | AC-07.5 | C-02 | T-03 | Inspección I-17: docstring de cabecera (líneas 2-49) | Pass |
| REQ-08 | AC-08.1 | C-01, IF-01 | T-01 | Inspección I-18: `VITE_` en la plantilla | Pass |
| REQ-08 | AC-08.2 | C-02, IF-02 | T-03 | `test_entorno.py` pasa y ninguna `VITE_*` entra en `leidas` | Pass |

24 de 24. Ningún criterio sin demostrar.

### 2.1 Inspecciones

**Por qué hay tantas.** De los 24 criterios, 19 hablan de **lo que dice un fichero de texto**
(qué explica un comentario, en qué orden van los bloques, si un valor está vacío). Eso no lo
puede comprobar ninguna prueba sin convertirse en un analizador de prosa, y `requirements.md@2`
§4 lo excluye a propósito. Donde la inspección se podía mecanizar —contar, comparar conjuntos,
buscar valores en el código— se mecanizó, y se dice el comando.

- **I-01 (AC-01.2):** se restaron los 19 nombres del criterio del conjunto de claves declaradas
  en la plantilla. *Observado:* faltan **ninguna**; los 19 están declarados. **Pass**
- **I-02 (AC-01.3):** `git show 665e2fb:.env.example` → 19 claves; la plantilla de hoy → 38.
  *Observado:* desaparecidas, **ninguna**; las 19 nuevas son exactamente las 19 de AC-01.2.
  Ningún cambio de nombre. **Pass**
- **I-03 (AC-02.1):** para cada una de las 38 claves se buscó el marcador `[!]`/`[=]`/`[~]` más
  cercano hacia arriba dentro de su bloque de comentario. *Observado:* 38 de 38 con carácter,
  cero sin él, y los 38 coinciden uno a uno con la clasificación de `design.md@4` §5.2
  (6 `[!]`: las 4 del bloque 1 más `ANTHROPIC_API_KEY` y `ELEVENLABS_API_KEY`; 8 `[~]`; 24 `[=]`; 6+8+24=38).
  La leyenda de los tres caracteres está en la cabecera, líneas 7-20. **Pass**
- **I-04 (AC-02.2):** `GOOGLE_SA_JSON` (43-46) y `SHEET_ID` (48-49) dicen que el pipeline sale
  nombrándolas y que el backend revienta con `KeyError`; comprobado contra
  `status_pipeline.py:573-576` (`missing = [...]` con las cuatro, `sys.exit("Faltan variables
  en .env: …")`) y `dashboard/backend/sheets.py:48,71` (`os.environ[...]`). `ANTHROPIC_API_KEY`
  (120-122) dice «Obligatoria SI `JARVIS_PROVEEDOR=anthropic`… `KeyError` al crear el cliente…
  con "ollama" no hace falta para nada», que es ASM-03. **Pass**
- **I-05 (AC-02.3):** líneas 63-68. *Observado:* dice literalmente «SIN ELLA NO SE PRODUCE
  NINGÚN ERROR», que se lee el fichero local que diga `KEEP_TXT`, y que esa máquina «pasa
  entonces a trabajar con el keep que tenga en disco, que puede estar atrasado… y nada lo
  avisa». Las tres cosas que pide el criterio. **Pass**
- **I-06 (AC-02.4):** se compararon todas las líneas de comentario de antes y de ahora. Las 12
  que no aparecen literalmente después se revisaron una a una: 7 son la misma frase con el
  prefijo del carácter delante (`[~] A quién le habla Jarvis…`, `[~] El identificador EXACTO…`,
  `[~] La clave sale de console.groq.com…`, `[~] Solo para modelos que razonan…`,
  `[=] Jarvis (Fase 2) — qué modelo…`, y las dos del reflujo de `GROQ_URL`), 4 son
  encabezados del orden viejo por servicio («Google», «Intervals.icu», «Log de entreno»,
  «Opcionales del pipeline…») que el criterio permite reorganizar —y cuya explicación de los
  reintentos sigue entera en las líneas 75-77—, y **1 es un cambio deliberado**: «La RTX 3060
  del Nitro 5» → «La RTX 3060 del portátil» (commit `d040c7c`, decisión del dueño por
  `constitution.md` NC-002). Ninguna explicación borrada ni acortada perdiendo información.
  **Pass**
- **I-07 (AC-03.1):** cabecera del bloque 6, líneas 217-219: «ESOS TRES PROCESOS NO CARGAN EL
  .env: escribir un valor aquí NO SURTE EFECTO. Para cambiar cualquiera de las siete hay que
  EXPORTARLA en el entorno del proceso». Cubre las siete de una vez, que es donde el diseño la
  puso. **Pass**
- **I-08 (AC-03.2):** líneas 187-189: «Las dos siguientes las lee también
  dashboard/tts/servidor_xtts.py, que NO carga el .env; pero el que está vivo es el servicio de
  voz, y PARA ÉL ESTE .env SÍ VALE». **Pass**
- **I-09 (AC-03.3):** `grep -n -i "export|no carga el .env|NO CARGAN EL" .env.example`.
  *Observado:* 7 coincidencias, **todas** en el bloque 6 (217, 218, 219, 221, 236, 246) salvo
  la 187, que es la aclaración de AC-03.2 y dice lo contrario de una advertencia. Ninguna
  variable de los bloques 1 a 5 lleva marca de exportación. **Pass**
- **I-10 (AC-04.1):** encabezado «6. PIEZAS QUE HOY NO SE USAN — NO HACE FALTA RELLENAR NADA DE
  AQUÍ» y, debajo, «El sistema entero funciona sin tocar nada de este bloque: ninguno de estos
  valores hay que conseguirlo». Nombra las tres piezas (`escucha.py`, `servidor.py`,
  `servidor_xtts.py`). **Pass**
- **I-11 (AC-04.2):** lectura de arriba abajo. *Observado:* el bloque 1 se titula «SIN ESTO NO
  ARRANCA EL PIPELINE» y aísla las cuatro que `status_pipeline.py` comprueba; las dos que el
  backend también necesita (`GOOGLE_SA_JSON`, `SHEET_ID`) dicen en su propio comentario que sin
  ellas el backend revienta. Se puede contestar «qué hace falta para arrancar» sin abrir ningún
  `.py`. **Pass**
- **I-12 (AC-05.1):** valor leído de las diez claves del criterio. *Observado:* `INTERVALS_API_KEY`,
  `ANTHROPIC_API_KEY`, `GROQ_API_KEY`, `ELEVENLABS_API_KEY`, `SHEET_ID`, `DRIVE_EXCEL_ID`,
  `KEEP_DOC_ID`, `INTERVALS_ATHLETE_ID`, `JARVIS_BUCKET` y `JARVIS_USUARIO` están las diez
  **vacías**. **Pass**
- **I-13 (AC-05.2):** los **27** valores no vacíos de la plantilla, buscados con `git grep -F`
  en los `.py` trackeados (excluido `test_entorno.py`). *Observado:* **22** aparecen en el código
  como default literal del `os.getenv`/`os.environ.get` de su propia variable (comprobado uno a
  uno contra `status_pipeline.py:74-76`, `proveedor.py:29-33,343`, `rapido.py:51-67`,
  `servidor_voz.py:49-67,168`, `servidor_xtts.py:32-39`, `servidor.py:36`, `escucha.py:55-92`).
  Los otros **cinco** no son el default de su variable, y ninguno es dato de nadie:
  `./health-boost-XXXXXX.json` (el marcador falso que el propio criterio nombra como bueno, y
  que ya estaba), `./keep.txt` (ruta relativa genérica que la plantilla declara
  explícitamente como ejemplo y no como default, líneas 69-72) y los tres que AC-06.2 permite
  por llevar su diferencia explicada: `qwen2.5:3b`, `openai/gpt-oss-120b` y `low` —los tres
  son identificadores públicos de modelo o un literal de tres letras—. **Cero valores
  reales.** **Pass**
- **I-14 (AC-05.3):** el registro de la feature (`decisions.md` §3, entrada del 2026-12-17:
  «No se abrió ningún `.env` ni ningún `health-boost-*.json`») más la auditoría E-03, que lista
  las **58** aperturas de fichero de la comprobación: los **32** `.py` trackeados que escanea
  (los 33 que lista `git ls-files '*.py'` menos él mismo), `.env.example`, y el resto
  aperturas del propio intérprete (`.pyc` de la biblioteca estándar).
  Ninguna es `.env`, `.env.bak.*`, `jarvis.db`, `keep.txt` ni `health-boost-*.json`. En esta
  fase de Verify tampoco se abrió ninguno. **Pass**
- **I-15 (AC-06.1):** `status_pipeline.py:74` → `int(os.getenv("INTERVALS_REINTENTOS", "6"))` y
  `:75` → `int(os.getenv("INTERVALS_ESPERA_S", "60"))`. Plantilla: `INTERVALS_REINTENTOS=6`
  (línea 81) e `INTERVALS_ESPERA_S=60` (línea 84). **Coinciden**, que es la primera vía del
  criterio; se cierra así el 3/8 que decía la plantilla vieja. **Pass**
- **I-16 (AC-06.2):** cada clave con default en el código y valor de ejemplo en la plantilla.
  *Observado:* coinciden todas menos tres, y las tres llevan su explicación escrita:
  `OLLAMA_MODELO` (ejemplo `qwen2.5:3b` contra default `qwen2.5:7b`, con la medida de VRAM — es
  el caso que el propio criterio da por bueno), `GROQ_MODELO` (default vacío **a propósito**,
  explicado en las líneas 137-144: los catálogos caducan) y `GROQ_ESFUERZO` (default vacío; el
  comentario dice qué significa vacío y el de `GROQ_MODELO` dice por qué el modelo de ejemplo
  necesita `low`). `KEEP_TXT` no tiene default en el código y la plantilla lo dice con esas
  palabras. **Pass**
- **I-17 (AC-07.5):** líneas 2-49 de `test_entorno.py`. *Observado:* «QUÉ SE ROMPE SI ESTO
  FALLA» con el caso de `KEEP_DOC_ID` («se desincroniza de la otra y no da ningún error») y el
  de `JARVIS_USUARIO`, que es exactamente «por qué no se vería sin ella» (EP-003). Lleva además
  qué NO comprueba, dónde mira y por qué, y las razones de la autoexclusión, del anclaje de
  rutas y del `assert` de cordura. **Pass**
- **I-18 (AC-08.1):** `VITE_` aparece una sola vez en la plantilla, en la línea 22, dentro de un
  comentario que remite a `dashboard/frontend/.env.production`. **Ninguna** `VITE_*` aparece
  como clave declarada. El criterio pide eso y eso se cumple: **Pass**.
  **Pero la remisión no es cierta para una de las tres,** y eso lo destapó la revisión de la
  feature (R1-01), no esta inspección: `dashboard/frontend/.env.production` declara dos claves,
  `VITE_API_BASE=` y `VITE_TTS_URL=/tts`. `VITE_JARVIS_PROVEEDOR` **no está ahí** —es un
  override de desarrollo (`chat.ts:27-29`), y ese fichero ni siquiera lo lee `npm run dev`,
  como dice su propia cabecera—. El enunciado de REQ-08 pide nombrar **dónde se configuran**
  las `VITE_*`, y para esa manda al único sitio donde escribirla no surte efecto. Va como
  Fallo 1 de §4.

### 2.2 Experimentos

- **E-01 (AC-07.2):** se añadió `_PRUEBA_VERIFY = os.getenv("ZZZ_PRUEBA")` al final de
  `dashboard/backend/huecos.py` (un `.py` trackeado **distinto** del propio script, como obliga
  su cabecera) y se ejecutó la comprobación. *Observado:* salida 1 y
  `AssertionError: el código lee variables que '.env.example' no declara: ZZZ_PRUEBA`.
  El fichero se restauró; `git status --porcelain` quedó vacío. **Pass**
- **E-02 (AC-07.3):** se puso en su sitio la plantilla anterior (`git show 665e2fb:.env.example`)
  y se ejecutó la comprobación. *Observado:* salida 1 y el `AssertionError` nombrando **19**
  variables: `ELEVENLABS_API_KEY, ELEVENLABS_MODELO, ELEVENLABS_MODELO_RAPIDO, ELEVENLABS_SPEED,
  ELEVENLABS_STABILITY, ELEVENLABS_VOICE_ID, INTERVALS_ESPERA_MAX_S, JARVIS_BACKEND,
  JARVIS_BUCKET, JARVIS_MULETILLAS, JARVIS_REF_AUDIO, JARVIS_SESION, JARVIS_STT, JARVIS_TTS,
  JARVIS_TTS_MODELO, JARVIS_TTS_SPEED, JARVIS_TTS_TEMP, JARVIS_XTTS_DIR, KEEP_DOC_ID` — las
  mismas 19 de AC-01.2. La plantilla se restauró y la comprobación volvió a dar `OK`. Reproduce
  lo que T-03 dejó en `evidence/ac-07.3-plantilla-anterior.txt`. **Pass**
- **E-03 (AC-07.4 y NFR-01):** se ejecutó `test_entorno.py` bajo un `sys.addaudithook` que
  registra `open`, `socket.connect`, `socket.getaddrinfo`, `socket.create_connection`,
  `urllib.Request` y `subprocess.Popen`. *Observado:* **cero** eventos de red; **un** subproceso,
  `['git', 'ls-files', '*.py']`; **58** aperturas de fichero (32 `.py` trackeados + `.env.example` + aperturas del intérprete), y de ellas la única que cae bajo el
  filtro de sensibles es `.env.example` —la propia plantilla, no el `.env`—. Ni `jarvis.db`, ni
  `keep.txt`, ni `health-boost-*.json`, ni ninguna petición a la hoja. **Pass**

---

## 3. Cualidades

| NFR | Cómo se verificó | Objetivo | Medido | Resultado |
|---|---|---|---|---|
| NFR-01 | Experimento E-03 (audit hook) + inspección de los `import` | Cero peticiones de red; cero lecturas de `.env`/`jarvis.db`/la hoja | 0 eventos de red, 1 subproceso (`git ls-files`), 58 aperturas (32 `.py` trackeados + `.env.example` + las del intérprete). Importa solo `re`, `subprocess`, `pathlib` | Pass |
| NFR-02 | Ejecución + `git diff` de `requirements.txt` | Un fichero, con `assert`, sin framework, sin dependencias nuevas | `./venv/bin/python test_entorno.py` → `OK`; 104 líneas en un solo fichero; 5 `assert`, ningún framework; diff de `requirements.txt` vacío | Pass |
| NFR-03 | `git show --stat` de los cinco commits de la feature + la suite entera | Solo cambian `.env.example`, el script y documentación; ningún `.py`/`.ts` del producto | Los cinco commits propios (`9955c52`, `443672a`, `2c8ad39`, `d040c7c`, `62ca2c8`) tocan `.env.example`, `test_entorno.py` y `specs/`, nada más. Las 8 pruebas y el build siguen en verde. Ver la salvedad de abajo | Pass |
| NFR-04 | Inspección | Comentarios, mensajes y nombres en español; commits en inglés | Plantilla y script íntegramente en español, incluidos los 5 mensajes de `assert` y los nombres `nombres_leidos`, `declaradas`, `ficheros_py`, `faltan`. Los 5 mensajes de commit, en inglés | Pass |
| NFR-05 | Inspecciones I-03 y I-11 (lo que manda el propio NFR) | Montar el proyecto sin abrir un `.py` | La leyenda de los tres caracteres está en la cabecera, las 38 claves la llevan, el bloque 1 aísla el mínimo y el 6 dice que no hay que tocarlo. Una excepción conocida y aceptada: el default de `JARVIS_SESION` no se reproduce (REQ-05 manda sobre NFR-05) y la plantilla remite a `escucha.py` | Pass |

**La salvedad de NFR-03, dicha entera.** El diff de la rama contra `665e2fb` incluye un fichero
de producto, `dashboard/escucha/escucha.py`. **No es de esta feature**: viene del commit
`1033957` («Let the voice listener reach the same thread as the browser»), hecho en `main`
aparte por decisión del dueño, y entró en la rama por el merge `be9f533`. Los cinco commits de
la feature no lo tocan. Se verifica aquí porque la plantilla afirma lo que ese código hace:
la línea 228-238 dice que `JARVIS_SESION` es la **BASE** y que el escuchador le pega la fecha
(`base-AAAA-MM-DD`) para caer en el mismo hilo que el navegador. Comprobado contra
`escucha.py:61,64-71` (`SESION_BASE = os.environ.get("JARVIS_SESION", "hugo")` y
`return f"{SESION_BASE}-{time.strftime('%Y-%m-%d')}"`) y contra
`dashboard/frontend/src/lib/chat.ts:68,78-85` (`const SESION_BASE = "hugo"` e
`idSesion()` → `${SESION_BASE}-${hoyISO()}`): **la plantilla y el código dicen lo mismo**,
incluido que exportada y vacía la sesión sería `-AAAA-MM-DD` sin dar error. La afirmación
caducada que la revisión de T-02 encontró (la que remitía a `SESION_FIJA` de `chat.ts`,
constante que ya no existe) está corregida en los dos sitios.

### 3.1 Cualidades sin verificar

Ninguna. Las cinco se verificaron en este entorno.

NFR-05 sigue siendo **Provisional** en `requirements.md@2` por su propia naturaleza —es un
juicio, no una medida, y el documento dice por qué no hay forma barata de medirlo con un solo
usuario—. Se verifica por las dos inspecciones que el propio NFR nombra, así que no es una
cualidad sin verificar: es una cualidad cuya verificación es una inspección por diseño. No se
abre decisión.

---

## 4. Qué falló

Ninguna comprobación, ningún criterio y ninguna cualidad. El fallo está un escalón más
arriba: en el **enunciado** de un requisito que sus criterios no llegan a cubrir.

### Fallo 1: la plantilla manda a configurar `VITE_JARVIS_PROVEEDOR` donde no surte efecto

- **Afecta a:** REQ-08 (su enunciado). **AC-08.1 pasa a la letra**: la remisión existe en un
  comentario y ninguna `VITE_*` está declarada como clave.
- **Observado:** `.env.example:22-24` dice «Las tres variables del frontend (`VITE_API_BASE`,
  `VITE_TTS_URL` y `VITE_JARVIS_PROVEEDOR`) NO se declaran aquí: Vite no lee este fichero.
  Viven en `dashboard/frontend/.env.production`». Ese fichero declara **dos** claves:
  `VITE_API_BASE=` y `VITE_TTS_URL=/tts`. `VITE_JARVIS_PROVEEDOR` no está en él, y no podría
  estarlo con ese efecto: es un override de desarrollo (`chat.ts:27-29`, «`VITE_JARVIS_PROVEEDOR=falso`
  desarrolla el frontend sin modelo») y la cabecera de `.env.production` dice que `npm run dev`
  **no** lo lee. Quien siga la plantilla escribe la variable en el único sitio donde no hace
  nada, y nada le avisa.
- **Esperado:** REQ-08 («la plantilla DEBE nombrar, sin declararlas como claves, **dónde se
  configuran** las variables `VITE_*` del frontend»). Y `constitution.md` PR-001: es el mismo
  fallo silencioso que REQ-03 previene dos líneas más abajo, dentro del fichero cuya única
  razón de ser es no mentir sobre la configuración.
- **Causa probable (inferencia):** al escribir la cabecera se dio por hecho que las tres
  `VITE_*` que el frontend lee viven en el mismo sitio, sin abrir `.env.production` para
  contar cuáles declara. Es exactamente el error que la feature arregla en el `.env`,
  cometido en la frase que habla del frontend.
- **Está en:** el código de la feature (una frase de `.env.example`). Se arregla sin tocar
  ningún `.py` ni `.ts`, así que no roza NFR-03.
- **Y arrastra un segundo sitio:** la justificación de REQ-08 en `requirements.md@2` dice lo
  mismo («viven en `dashboard/frontend/.env.production`, que sí está trackeado»). Ese es un
  problema **en los requisitos**, y los requisitos están aprobados: arreglarlo es de Define y
  lo decide el usuario. Arreglar solo la plantilla dejaría el requisito mintiendo.

### Fallo 2 (menor, en el diseño): `design.md@4` §5.2 quedó desfasado sobre `JARVIS_SESION`

- **Afecta a:** ningún criterio. La plantilla dice lo correcto.
- **Observado:** la fila de `JARVIS_SESION` de §5.2 dice «Con default: un nombre de sesión
  **fijo**, el que está en `escucha.py`». Desde `1033957` el código lo usa como **base** a la
  que le pega la fecha. §5.2 se anuncia como la tabla de la que Build escribe los comentarios
  «sin volver a deducirlos», así que quien la lea hoy escribiría la afirmación vieja.
- **Esperado:** que la tabla de hechos del diseño diga lo que el código hace.
- **Está en:** el diseño. T-02 ya se apartó de él para seguir al código, que es lo acertado;
  lo que falta es que el diseño se ponga al día.

---

## 5. Límites

- **Lo que dice un comentario no lo comprueba ninguna prueba.** 19 de los 24 criterios se
  demuestran por inspección, y eso es lo decidido en `requirements.md@2` §4, no un hueco de
  esta ejecución. La consecuencia que hay que saber: `test_entorno.py` defiende que la
  plantilla no se quede **corta**, no que lo que dice siga siendo **cierto**. Si mañana cambia
  un default del código, la comprobación sigue en verde y la plantilla pasa a mentir. Es el
  mismo riesgo que RISK-04 del diseño, y lo que lo contiene es la tabla de `design.md@4` §5.2.
- **No se probó a montar el proyecto de cero en una máquina limpia.** AC-04.2 y NFR-05 hablan
  de «alguien que acaba de clonar el repositorio» y se verifican leyendo la plantilla, no
  clonando. Un montaje real necesitaría credenciales, que es justo lo que CON-01 prohíbe tocar.
- **El efecto de dejar una clave vacía no se ejecutó.** Las afirmaciones de `design.md@4` §5.4
  —que vaciar una `[=]` dentro de un `int()`/`float()` revienta al importar— se verificaron
  leyendo el código (`status_pipeline.py:74-76`, `rapido.py:59`, `servidor_voz.py:60,62`,
  `servidor_xtts.py:37,39`, `proveedor.py:343`), no arrancando los procesos con un `.env`
  trucado: arrancar el pipeline o el backend toca la hoja de verdad (PR-007).
- **`JARVIS_MULETILLAS`, `JARVIS_XTTS_DIR`, `JARVIS_REF_AUDIO`, `JARVIS_TTS_MODELO`** llevan
  rutas de Windows (`E:/…`) que son el default del código y que en esta máquina no existen. Se
  verificó que **coinciden con el código**, que es lo que piden AC-05.2 y AC-06.2; que esas
  rutas sirvan en la máquina donde corre el servicio de voz no se comprobó aquí.
- **`OQ-05` sigue abierta** (si D-02 merece ser el ADR-0001). No es una cualidad ni un criterio
  y no bloquea nada: está apuntada en `state.yaml` como `waiting-for-human`.

---

## 6. Guía de mantenimiento

**Qué se corrigió de este fichero antes de cerrarlo, y por qué se dice.** La revisión de la
feature (R1-03) reprodujo cuatro recuentos de la primera redacción y no le salieron: los `[~]`
y los `[=]` de I-03 (eran 8 y 24, no 7 y 25), las coincidencias del `grep` de I-09 (7, no 6),
cuántos de los 27 valores no vacíos son el default literal de su propia variable en I-13 (22,
no 25) y el desglose de las 58 aperturas de E-03 (32 `.py` trackeados, no 57). Los cuatro se
volvieron a medir y están corregidos arriba. **Ninguno cambiaba un veredicto** —los `Pass` de
I-03, I-09, I-13 y E-03 se sostienen con los números buenos—, pero una evidencia que no
cuadra al recontarla no vale para lo que existe. Queda apuntado porque el fallo fue mío y es
reproducible: los números de un informe de verificación se sacan del comando, no se redondean
de memoria.

Este documento registra UNA ejecución de Verify. No se edita después; la siguiente ejecución lo
reemplaza, con el número de ejecución siguiente y la versión que haya comprobado.

- `result` es `pass` solo cuando todas las comprobaciones pasan sin más fallos que los
  conocidos, cada criterio tiene prueba o inspección que pasa, y cada cualidad pasa o se le ha
  puesto al usuario como no verificada.
- Se registra lo observado. Nada se marca como pasado si no se ejecutó.

### Fuente de verdad

- Este documento es el registro canónico de lo que enseñó la comprobación completa.
- La revisión de la feature la juzga contra los requisitos, el diseño y esta evidencia; su
  veredicto va en su propio fichero de revisión.
- `requirements.md@2` define los criterios y las cualidades; este documento nunca los cambia.
