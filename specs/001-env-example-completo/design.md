---
artifact: design
feature: F001
status: approved
version: 7
# La 7 (2026-12-18) pone §5.2 al día con la plantilla en tres filas (ELEVENLABS_API_KEY,
# ELEVENLABS_MODELO_RAPIDO y JARVIS_MULETILLAS) y apunta upstream a las versiones vivas.
# La 6 (2026-12-18) corrige §5.2: la fila de ANTHROPIC_API_KEY seguía afirmando el hecho
# que requirements.md@4 marcó refutado. Es la tabla de la que Build copia sin volver a
# deducir, así que dejarla mal reinyecta el fallo en la siguiente pasada.
upstream: [brief.md@3, requirements.md@5]
# La 5 solo pone al día §5.2: el default de JARVIS_SESION dejó de ser un nombre de sesión
# fijo cuando el escuchador pasó a montarlo como base + fecha (main, 1033957). La plantilla
# ya decía lo correcto porque T-02 siguió al código; lo que iba atrasado era la tabla de
# hechos de la que Build escribe sin volver a deducir. Nada más del diseño cambia.
reviews:
  - "reviews/design-1.md — ronda 1, changes-required: 4 bloqueantes + 6 menores, los 10 arreglados en @2"
  - "reviews/design-2.md — ronda 2, changes-required: 1 bloqueante + 4 menores, convergiendo, los 5 arreglados en @3"
  - "reviews/design-3.md — ronda 3, APPROVE: 0 bloqueantes + 2 menores, los 2 arreglados en @4"
---

# Diseño: Completar `.env.example`

> Cómo se construye la feature: los componentes e interfaces que añade o cambia, sus datos,
> las tecnologías que usa, cómo cumple sus cualidades, cómo falla, y las tareas que la
> construyen. Cumple los requisitos aprobados; nunca los cambia.

---

## Convenciones

Componentes `### C-nn`, interfaces `### IF-nn`. Cada uno dice en **Cubre** qué requisitos
sirve. Los IDs de asunción (`ASM`), pregunta abierta (`OQ`) y riesgo (`RISK`) continúan la
numeración del brief y de los requisitos.

---

## 1. Contexto

### 1.1 Lo que hay hoy

- **`.env.example`** (71 líneas, raíz). Declara 19 claves en 9 bloques comentados, ordenados
  por **servicio** (Intervals, Google, keep, opcionales del pipeline, `JARVIS_USUARIO`,
  proveedor, Ollama, Anthropic, Groq). Tres bloques —Groq, Ollama y `JARVIS_USUARIO`—
  explican el porqué y la degradación; los demás solo dicen qué es la clave.
- **Los 17 ficheros `.py` trackeados que leen entorno.** 38 nombres distintos, **53**
  lecturas. Las reparte `architecture.md` §10.2: pipeline (`status_pipeline.py`,
  `entreno_pipeline.py`), backend (`dashboard/backend/*`), servicio de voz
  (`dashboard/tts/servidor_voz.py`), respaldo (`respaldar_memoria.py`), y las piezas
  abandonadas (`dashboard/escucha/escucha.py`, `dashboard/tts/servidor.py`,
  `dashboard/tts/servidor_xtts.py`), que dan por restos de intentos anteriores
  `architecture.md` **§3.1 y §8.3** —el escuchador, además, en §9.2—. (Las fuentes aprobadas
  citan aquí «§5 y §8», que no son esas secciones: §5 es «Datos». No se tocan; queda apuntado
  para Document.)
- **Cinco ficheros llaman a `load_dotenv`**: `status_pipeline.py`, `respaldar_memoria.py`,
  `dashboard/backend/sheets.py`, `dashboard/backend/proveedor.py` y
  `dashboard/tts/servidor_voz.py`. El resto hereda el entorno del proceso que los importa,
  o no lo carga en absoluto.
- **Siete `test_*.py` en la raíz**, con `assert`, sin framework, cada uno con una cabecera
  que dice qué se rompe si falla (EP-003). `stack.yaml` los lista en `commands.test` como un
  bucle `for t in …`, sin lanzador único (hueco conocido, `architecture.md` §9.2).
- **`docs/adr/` no existe**: este proyecto todavía no tiene ningún ADR.

### 1.2 Lo que el diseño debe respetar

Sin repetirlo aquí: `brief.md@2` §6 (CON-01 a CON-05), `constitution.md` PR-001, PR-006,
PR-007, PR-008, PR-009 y EP-003, `architecture.md` §6.5 (configuración y secretos) y §9.2
(el hueco que esta feature cierra), y las tecnologías fijadas en `stack.yaml` (Python 3 +
el venv del proyecto, git).

Lo que más condiciona el diseño, por orden:

1. **PR-001 aplicado a la propia plantilla** (brief §1). No basta con listar 38 nombres: lo
   que hace daño es no saber que una ausencia **no da error**. De ahí REQ-02 y REQ-03.
2. **PR-008 (proporción).** Son un fichero de texto y un script. Cualquier cosa que se
   parezca a un validador de configuración, a un esquema o a una dependencia nueva está
   fuera de escala.
3. **NFR-03 (el comportamiento no cambia).** Ningún `.py` ni `.ts` del producto se toca. Eso
   descarta de raíz la salida «hacer que los procesos carguen el `.env`»: aquí solo se
   documenta.
4. **REQ-05 y el repositorio público.** Ningún valor real entra en la plantilla, y durante el
   trabajo no se abre ningún `.env` ni ningún `health-boost-*.json` (CON-01).

### 1.3 Las dos asunciones que llegaron de Define

**ASM-01 queda CONFIRMADA por medición (2026-12-17).** Se buscó cualquier lectura de entorno
cuyo argumento no fuera un literal en mayúsculas (`os.getenv`/`os.environ` seguido de algo
que no empieza por comilla y letra mayúscula) en los ficheros `.py` trackeados: **cero
resultados**. Las 53 lecturas usan todas un nombre literal, así que extraer los nombres con
una expresión regular sobre literales es correcto y no deja huecos. Es la asunción que
sostiene REQ-01 y REQ-07; confirmada, deja de ser un riesgo que el diseño tenga que cargar.

**ASM-05 se resuelve en este diseño** (§9.1, decisión D-02) y pasa a Confirmed, con la base
corregida: no es «scratchpad no va al repositorio» —no lo es, no está en `.gitignore`— sino
que **git es la frontera del problema**. Detalle en §10.

---

## 2. Visión general

La feature entrega **dos ficheros de texto** y no toca nada más:

1. **`.env.example` reescrito** (C-01): las mismas 19 claves que ya estaban, más las 19 que
   faltaban, reagrupadas en **seis bloques por lo que el lector tiene que hacer con ellas**
   —sin esto no arranca / el pipeline y el keep / el asistente / la voz / el respaldo / lo
   que no hace falta rellenar— en vez de por servicio. Cada clave dice su carácter
   (obligatoria, con default, u opcional que degrada) y la consecuencia observable de
   dejarla vacía.
2. **`test_entorno.py`** (C-02): un script de ~35 líneas que saca los nombres que lee el
   código y los compara con las claves de la plantilla, y falla nombrando lo que sobra en el
   lado del código.

El flujo de la comprobación, que es toda la lógica que hay:

```
git ls-files '*.py'  ──►  leidas()      ─┐
   (la frontera: lo que                  ├──►  leidas - declaradas  ──►  vacío?  ──► OK
    git publica, MENOS                   │                                └── no ──► AssertionError
    el propio script)                    │                                           con los nombres
.env.example         ──►  declaradas()  ─┘
```

Las dos funciones son puras y reciben **texto**, así que el script se comprueba a sí mismo con
dos `assert` sobre textos de mentira, además del `assert` que mira el repositorio de verdad.
**El script se excluye de su propia lista de ficheros** (§3, C-02): sus textos de mentira
tienen por fuerza la forma `os.getenv("ALGO")`, y sin esa exclusión se señalaría a sí mismo y
nacería en rojo contra un repositorio sano. Y **ancla las rutas a su propia carpeta**, no al
directorio desde el que se lanza, porque `git ls-files` devuelve lo que cuelga del directorio
actual y desde una subcarpeta daría una lista parcial **sin dar error**.

Nada de esto corre en producción, no hay ruta de ejecución nueva y no hay estado.

---

## 3. Componentes

### C-01: `.env.example` — la plantilla de configuración

- **Responsabilidad:** decir qué variables lee el sistema, cuáles hacen falta de verdad y qué
  pasa al dejar cada una vacía, sin que haya que abrir un `.py`.
- **Cubre:** REQ-01, REQ-02, REQ-03, REQ-04, REQ-05, REQ-06, REQ-08, NFR-04, NFR-05
- **Estado:** Changed (existe; se reorganiza y se completa)
- **Posee:** nada en ejecución. Es documentación: ningún programa la lee.
- **Depende de:** los defaults y las rutas de fallo del código, que son la fuente de lo que
  afirma (§5.2). No al revés: el código no la lee.
- **Al fallar:** no puede fallar en ejecución. Su modo de fallo es **envejecer**: que el
  código añada una lectura y ella no se entere. Eso es lo que C-02 detecta.

**La estructura, bloque a bloque.** El orden es la respuesta a AC-04.2 y NFR-05: quien acaba
de clonar lee de arriba abajo y para de leer cuando ya tiene lo mínimo.

| # | Bloque | Claves | Por qué va donde va |
|---|---|---|---|
| 0 | Cabecera | — | Qué es el fichero, la leyenda de los tres caracteres, la remisión a `dashboard/frontend/.env.production` para las `VITE_*` (REQ-08) y a `test_entorno.py` |
| 1 | **Sin esto no arranca el pipeline** | `INTERVALS_API_KEY`, `INTERVALS_ATHLETE_ID`, `GOOGLE_SA_JSON`, `SHEET_ID` | Son las cuatro que `status_pipeline.py` comprueba y por las que sale con un mensaje (§5.2). Primeras y juntas: es «lo mínimo para arrancar» de AC-04.2 |
| 2 | El pipeline y el keep | `DRIVE_EXCEL_ID`, `KEEP_DOC_ID`, `KEEP_TXT`, `INTERVALS_REINTENTOS`, `INTERVALS_ESPERA_S`, `INTERVALS_ESPERA_MAX_S` | Lo que degrada el pipeline sin pararlo. `KEEP_DOC_ID` va aquí, con el comentario largo que exige AC-02.3 |
| 3 | El asistente | `JARVIS_USUARIO`, `JARVIS_PROVEEDOR`, `OLLAMA_URL`, `OLLAMA_MODELO`, `ANTHROPIC_API_KEY`, `ANTHROPIC_MODELO`, `GROQ_API_KEY`, `GROQ_MODELO`, `GROQ_ESFUERZO`, `GROQ_TIMEOUT_MS`, `GROQ_URL` | Los tres bloques que hoy están bien explicados (AC-02.4) se mueven enteros aquí, sin reescribirlos |
| 4 | La voz | `ELEVENLABS_API_KEY`, `ELEVENLABS_VOICE_ID`, `ELEVENLABS_MODELO`, `ELEVENLABS_MODELO_RAPIDO`, `ELEVENLABS_STABILITY`, `ELEVENLABS_SPEED`, `JARVIS_MULETILLAS`, `JARVIS_XTTS_DIR`, `JARVIS_REF_AUDIO` | Todo lo de `servidor_voz.py`, que sí carga el `.env` (AC-03.2 para las dos últimas) |
| 5 | El respaldo de la memoria | `JARVIS_BUCKET` | Viva y medida (ASM-04). Sola, porque es un proceso aparte del crontab |
| 6 | **Piezas que hoy no se usan — no hace falta rellenar nada de aquí** | `JARVIS_BACKEND`, `JARVIS_TTS`, `JARVIS_SESION`, `JARVIS_STT`, `JARVIS_TTS_MODELO`, `JARVIS_TTS_SPEED`, `JARVIS_TTS_TEMP` | AC-04.1. Al final, detrás de todo lo vivo, y con la marca de exportación de AC-03.1 en la cabecera del bloque |

4 + 6 + 11 + 9 + 1 + 7 = **38**.

### C-02: `test_entorno.py` — la comprobación ejecutable

- **Responsabilidad:** fallar cuando el código lea una variable que la plantilla no declara.
- **Cubre:** REQ-07, REQ-08 (AC-08.2), NFR-01, NFR-02, NFR-04
- **Estado:** New
- **Posee:** nada. No escribe en ninguna parte.
- **Depende de:** `git` en el `PATH` (para `git ls-files`), la biblioteca estándar (`re`,
  `subprocess`, `pathlib`) y los ficheros del repositorio. Ninguna dependencia nueva en
  `requirements.txt`.
- **Al fallar:** termina con `AssertionError` y el mensaje nombra las variables que faltan.
  Si `git` no está o el directorio no es un repositorio, el `subprocess` falla con su propio
  error: se ve, no se traga (PR-001). **No** se captura para devolver «0 variables leídas»,
  que sería un verde falso.

**Tres cosas que el script tiene que hacer para no mentir, y que son parte del diseño, no de
la implementación:**

1. **Excluirse a sí mismo de la lista de ficheros.** Es un `.py` trackeado en la raíz, así que
   `git ls-files '*.py'` lo devuelve; y lleva dentro, a propósito, textos de mentira con la
   forma `os.getenv("ALGO")` (y una cabecera que explica qué hacer con un rojo falso). Sin la
   exclusión, esos nombres entrarían en `leidas`, no estarían declarados en la plantilla, y el
   script **fallaría contra un repositorio sano**, que es justo lo contrario de AC-07.1 y es
   indistinguible del fallo de verdad de AC-07.2. Una línea —saltarse el fichero cuyo nombre
   es el suyo—, y dicho en la cabecera: el propio script no lee ninguna variable de entorno,
   así que no se pierde nada al no mirarlo. **Con una consecuencia que hay que escribir donde
   se va a leer:** la prueba de AC-07.2 —añadir un `os.getenv("ZZZ_PRUEBA")` y ver que falla—
   tiene que hacerse en **otro** fichero `.py` trackeado, nunca dentro del propio script,
   porque ahí no lo vería y la comprobación pasaría en verde. Va en la cabecera y en el plan.
2. **Anclar las rutas a su propia carpeta** (`Path(__file__).resolve().parent`), tanto el
   directorio desde el que se llama a `git ls-files` como la ruta de `.env.example`.
   `git ls-files` devuelve lo que cuelga del directorio actual: medido, lanzado desde
   `dashboard/` lista **22** ficheros y se deja fuera los de la raíz —`status_pipeline.py`,
   `entreno_pipeline.py`, `respaldar_memoria.py`—, con lo que `leidas - declaradas` sale
   vacío y el script imprime `OK`. Es un verde falso que llega **sin ninguna excepción**, así
   que prohibir el `except` no basta para cerrarlo.
3. **Un `assert` de cordura antes del de verdad:** que la lista de ficheros no esté vacía y que
   el número de nombres leídos no sea cero. Es la red de lo anterior: una comprobación que no
   ha mirado nada no puede decir `OK` (PR-001). Su razón va en la cabecera, no en un
   comentario suelto, o la próxima persona lo quitará por redundante.

Va en la raíz y se llama `test_entorno.py` por EP-003 (los `test_*.py` viven en la raíz) y
por NFR-04 (los siete que ya hay llevan nombre español: `test_cafeina`, `test_entreno`,
`test_meteo`…).

---

## 4. Interfaces

### IF-01: La plantilla, leída por una persona

- **Tipo:** File
- **Cubre:** REQ-01, REQ-02, REQ-03, REQ-04, REQ-08, NFR-05
- **La provee:** C-01
- **La usa:** quien monta el proyecto en una máquina; y C-02, que lee solo las claves.
- **Operaciones:** ninguna. Se lee, y se copia a `.env` para rellenarla.
- **Garantías:** cada clave aparece como `NOMBRE=` **al principio de línea** (la definición
  de «declarada» de `requirements.md`). Un nombre que solo aparezca dentro de un comentario
  no cuenta como declarado, ni para el lector ni para C-02. Las `VITE_*` se nombran **solo**
  en comentario, a propósito (AC-08.1).
- **Compatibilidad:** completar claves no rompe ningún `.env` existente, porque el `.env` de
  cada máquina no se toca. **Pero copiar la plantilla nueva a un `.env` NO es inocuo, y esto
  es una obligación de la plantilla, no un detalle:** una clave **declarada y vacía** no es lo
  mismo que una clave ausente. `os.getenv("X", "6")` con `X=` puesta devuelve `""`, no `"6"`.
  Solo en **14** de las 38 da igual; en las otras **24** no. **Las ocho** envueltas en
  `int(...)`/`float(...)` lanzan `ValueError` **al importar el módulo**, así que el proceso que
  las lee ni arranca: el pipeline con las de Intervals, **el backend** con `GROQ_TIMEOUT_MS`,
  el servicio de voz con las de ElevenLabs. `JARVIS_PROVEEDOR` también revienta, pero **no al
  importar**: el backend arranca, se salta el precalentado del modelo sin decir nada
  (`main.py:75`) y el `ValueError` sale en el primer mensaje (`proveedor.py:352-354`). Las 15
  restantes cambian de comportamiento sin dar ningún error. La regla que sale de ahí está en
  §5.4 y la plantilla la cumple: **toda clave que no esté en las 14 va con su valor escrito,
  nunca vacía.**

### IF-02: `./venv/bin/python test_entorno.py`

- **Tipo:** Command
- **Cubre:** REQ-07, NFR-01, NFR-02
- **La provee:** C-02
- **La usa:** el desarrollador a mano, y el lanzador de la suite cuando exista (RM-02).
- **Operaciones:**
  - *(sin argumentos)* → **salida 0** y `OK` por `stdout`; o **salida distinta de 0** con un
    `AssertionError` cuyo mensaje nombra, uno a uno, los nombres que el código lee y la
    plantilla no declara.
  - **No hay segunda operación, y eso decide cómo se demuestra AC-07.3.** El script **no**
    acepta la ruta de otra plantilla: sería configuración para un valor que no cambia
    (PR-008). Que «habría fallado con el repositorio de hoy» se demuestra **una sola vez**, a
    mano, ejecutando la misma extracción contra la plantilla anterior sacada del histórico de
    git, y se guarda la salida como evidencia de la feature. **No se convierte en un `assert`
    permanente**: anclado a `HEAD` dejaría de significar nada —o empezaría a fallar— en cuanto
    el cambio se commitea. Ya está medido durante este diseño: con la plantilla de hoy la
    extracción devuelve exactamente los 19 nombres de AC-01.2.
- **Garantías:** no abre ningún socket, no lee `.env`, ni `jarvis.db`, ni `keep.txt`, ni
  ningún `health-boost-*.json`; no escribe nada. Determinista: la misma copia del
  repositorio da siempre el mismo resultado.
- **Compatibilidad:** interfaz nueva. El contrato que RM-02 va a consumir es el mismo que el
  de los siete scripts que ya existen —salida 0 y `OK`—, así que entra en su bucle sin
  caso especial.

---

## 5. Datos

La feature **no introduce ni cambia ningún dato persistente**: no toca la hoja, ni
`jarvis.db`, ni el `.env` de ninguna máquina, ni ninguna pestaña. Lo que sigue es el dato
que la plantilla documenta y la invariante que C-02 defiende.

### 5.1 La invariante

Sea `L` el conjunto de nombres leídos por el código y `D` el de claves declaradas en la
plantilla. La invariante es **`L ⊆ D`**, y es lo único que C-02 comprueba.

**El camino inverso (`D ⊆ L`) NO se comprueba**, por decisión ya tomada en
`requirements.md` §4: hoy no sobra ninguna clave, y hacer fallar por eso rompería el bloque 6
el día que se borre el código muerto (que es un item del inbox del roadmap). Queda dicho en
la cabecera del script, que es donde se irá a buscar.

### 5.2 Los hechos que la plantilla afirma

Medidos en el código el 2026-12-17. Build escribe los comentarios **desde esta tabla**, sin
volver a deducirlos; cualquier cosa que no esté aquí se mira en el código, no se supone.

| Variable | Quién la lee | Carácter | Qué pasa si falta |
|---|---|---|---|
| `INTERVALS_API_KEY` | `status_pipeline.py` | Obligatoria | `sys.exit("Faltan variables en .env: …")` nombrándola (línea 573-576). Da error, y se ve |
| `INTERVALS_ATHLETE_ID` | `status_pipeline.py` | Obligatoria | Igual |
| `GOOGLE_SA_JSON` | pipeline, backend, respaldo | Obligatoria | Igual en el pipeline; en el backend es `os.environ[...]` → `KeyError` al primer acceso a la hoja |
| `SHEET_ID` | pipeline, backend | Obligatoria | Igual |
| `DRIVE_EXCEL_ID` | `status_pipeline.py` | Opcional que degrada | Aviso `(aviso) DRIVE_EXCEL_ID no definido en .env; los sets saldrán sin nombres.` (línea 298-299) y las series entran sin nombre de ejercicio |
| `KEEP_DOC_ID` | `entreno_pipeline.py`, `huecos.py` | Opcional que degrada **en silencio** | Se lee el fichero local `KEEP_TXT`. **No hay error.** Esa máquina trabaja con el keep que tenga en disco, que puede estar atrasado |
| `KEEP_TXT` | pipeline | **Opcional que degrada** — **NO tiene default en el código** | `status_pipeline.py:46` la lee sin default (`None` si falta) y `entreno_pipeline.py:370` con default `""`. Sin ella y sin `KEEP_DOC_ID`: aviso `keep vacío o no encontrado` y **se salta el entreno entero**. El `./keep.txt` que trae la plantilla de hoy es un **valor de ejemplo**, no un default del código, y el comentario tiene que decirlo así |
| `INTERVALS_REINTENTOS` | `status_pipeline.py` | Con default: **6** | Se usa 6 |
| `INTERVALS_ESPERA_S` | `status_pipeline.py` | Con default: **60** | Se usa 60 (primera espera) |
| `INTERVALS_ESPERA_MAX_S` | `status_pipeline.py` | Con default: **300** | Se usa 300 (tope total de espera) |
| `JARVIS_USUARIO` | `personalidad.py` | Opcional que degrada | El asistente dice «el usuario» |
| `JARVIS_PROVEEDOR` | `main.py`, `proveedor.py` | Con default: `ollama` | Se usa Ollama |
| `OLLAMA_URL` | `proveedor.py` | Con default: `http://localhost:11434` | Se usa esa |
| `OLLAMA_MODELO` | `proveedor.py` | Con default: **`qwen2.5:7b`** | Se usa 7b, que **no cabe** en 6 GB de VRAM (el comentario que ya está lo explica medido) |
| `ANTHROPIC_API_KEY` | `chat.py`, `proveedor.py` | Obligatoria **siempre**, también con `ollama` | `os.environ[...]`. Con `anthropic`, `KeyError` al crear el cliente. Con `ollama` NO revienta y es peor: el enrutado de `chat.py` la usa en CADA mensaje sin mirar el proveedor y un `except` se traga el fallo — sin muletilla y sin el atajo de las cortas, en silencio (**ASM-03 refutada el 2026-12-18**) |
| `ANTHROPIC_MODELO` | `proveedor.py` | Con default: `claude-sonnet-5` | Se usa ese |
| `GROQ_API_KEY` | `rapido.py` | Opcional que degrada | Muletillas pregrabadas en vez de a medida. Ya explicado en la plantilla |
| `GROQ_MODELO` | `rapido.py` | Opcional que degrada (default vacío **a propósito**) | Igual. El comentario que ya está explica por qué no lleva default |
| `GROQ_ESFUERZO` | `rapido.py` | Opcional (default vacío) | No se manda el parámetro |
| `GROQ_TIMEOUT_MS` | `rapido.py` | Con default: `3000` | Se usan 3 s |
| `GROQ_URL` | `rapido.py` | Con default: `https://api.groq.com/openai/v1` | Se usa esa |
| `ELEVENLABS_API_KEY` | `servidor_voz.py` | Obligatoria para la voz de ElevenLabs | El servicio arranca; al sintetizar lanza `RuntimeError` (`:93-94`), `/voz` intenta el respaldo XTTS y, sin XTTS, devuelve 500 y el navegador lee con su propia voz |
| `ELEVENLABS_VOICE_ID` | `servidor_voz.py` | Con default (el que está en el código, público desde hace meses) | Se usa esa voz |
| `ELEVENLABS_MODELO` | `servidor_voz.py` | Con default: `eleven_v3` | Se usa v3 (expresivo, ~3,5 s) |
| `ELEVENLABS_MODELO_RAPIDO` | `servidor_voz.py` | Con default: `eleven_flash_v2_5` | Solo cuando se pide `rapido`; las muletillas se GENERAN sin él, o sea con v3 (`:270`) |
| `ELEVENLABS_STABILITY` | `servidor_voz.py` | Con default: `0.0` | Preset Creative |
| `ELEVENLABS_SPEED` | `servidor_voz.py` | Con default: `1.0` | Velocidad normal |
| `JARVIS_MULETILLAS` | `servidor_voz.py` | Con default: una ruta de Windows | El servicio crea la carpeta al arrancar y GENERA las que falten (`:257-274`), con log y recuento en `/salud`. Vacía es el primer arranque normal |
| `JARVIS_XTTS_DIR` | `servidor_voz.py` **y** `servidor_xtts.py` | Con default: una ruta de Windows | Solo afecta al respaldo local de voz. **Para el servicio vivo el `.env` sí vale** (AC-03.2) |
| `JARVIS_REF_AUDIO` | `servidor_voz.py` **y** `servidor_xtts.py` | Con default: una ruta de Windows | Igual |
| `JARVIS_BUCKET` | `respaldar_memoria.py` | Opcional que degrada **en silencio-ish** | `(aviso) sin JARVIS_BUCKET en el .env; no se sube nada.` y **sale con 0**: el cron no se entera. Sin ella no hay respaldo de `jarvis.db`, que es donde están las conversaciones |
| `JARVIS_BACKEND` | `escucha.py` | Con default: `http://localhost:8099` | — bloque 6 — |
| `JARVIS_TTS` | `escucha.py` | Con default: `http://localhost:8123` | — bloque 6 — |
| `JARVIS_SESION` | `escucha.py` | Con default: la BASE del nombre de sesión, a la que `escucha.py` le añade la fecha de hoy | — bloque 6 — |
| `JARVIS_STT` | `escucha.py` | Con default: `small` | — bloque 6 — |
| `JARVIS_TTS_MODELO` | `servidor.py` | Con default: una ruta de Windows | — bloque 6 — |
| `JARVIS_TTS_SPEED` | `servidor_xtts.py` | Con default: `1.15` | — bloque 6 — |
| `JARVIS_TTS_TEMP` | `servidor_xtts.py` | Con default: `0.65` | — bloque 6 — |

**`JARVIS_SESION` es el único caso con un matiz de REQ-05**: su default en el código es el
nombre de pila del autor. La plantilla lo deja **vacío** y dice «el nombre de sesión por
defecto está en `escucha.py`», en vez de reproducirlo. REQ-05 (Must) manda sobre NFR-05
(Should), y es además la convención de `CLAUDE.md` («en el código se habla de "el usuario"»).
**Y el comentario dice además qué pasa si se deja vacía**, que no es lo mismo que quitarla:
el escuchador usaría la sesión `""` en vez de la de siempre, sin dar error. Dejarla vacía
**no** es gratis por sí solo; lo es porque es de un bloque que nadie tiene que rellenar y que
además no lee el `.env`.

### 5.3 Los procesos que no cargan el `.env`

La marca de REQ-03 se pone cuando **todos** los lectores de una variable son procesos que no
llaman a `load_dotenv`:

- **Las 7 del bloque 6** cumplen eso (`escucha.py`, `servidor.py`, `servidor_xtts.py`) → la
  marca va en la cabecera del bloque, una vez (AC-03.1).
- **`JARVIS_XTTS_DIR` y `JARVIS_REF_AUDIO`** las lee también `servidor_voz.py`, que sí carga
  el `.env` → van en el bloque 4 con la aclaración de AC-03.2, no con la marca.
- **Todo lo demás** lo lee al menos un proceso que sí lo carga → sin marca (AC-03.3).

**Un matiz medido, que la plantilla dice en una línea y no como advertencia.**
`entreno_pipeline.py` es un punto de entrada documentado (`architecture.md` §10.3) y **no**
llama a `load_dotenv`: arrancándolo suelto, `KEEP_DOC_ID` y `KEEP_TXT` no salen del `.env`.
Pero el pipeline de verdad se arranca con `status_pipeline.py` —que lo importa y sí lo
carga—, y es el que está en `run.sh`, en el crontab y en `CLAUDE.md`. El bloque 2 lo dice
así: «el pipeline carga el `.env` desde `status_pipeline.py`, que es como se arranca». No
lleva advertencia de exportación, que es lo que AC-03.3 prohíbe; lleva una precisión.

### 5.4 Vacía no es lo mismo que ausente: qué claves NO pueden ir vacías

Esta regla entró al revisar el diseño y es la corrección más importante de la ronda 1: la
versión anterior daba por hecho lo contrario (ASM-06, hoy **Rejected**).

`os.getenv("X", "6")` con `X=` declarada y vacía devuelve **`""`, no `"6"`**: el default solo
entra cuando la variable **no existe**. Medido el 2026-12-17.

**La regla se escribe al revés: por las que SÍ se pueden vaciar.** La primera versión de esta
sección listaba las que no, y la ronda 2 de la revisión encontró el fallo de forma (R2-01):
una lista de «las malas» deja sin obligación a todo lo que se olvide, y se olvidaron once.
Enumerando las buenas, la lista es **cerrada** y lo que falte cae del lado seguro.

**Las 14 para las que vaciar equivale a quitar** (el código las pasa por `.strip()` y las
protege con un `if not …`, o la ausencia y el vacío fallan las dos igual de visible):
`INTERVALS_API_KEY`, `INTERVALS_ATHLETE_ID`, `GOOGLE_SA_JSON`, `SHEET_ID`, `DRIVE_EXCEL_ID`,
`KEEP_DOC_ID`, `KEEP_TXT`, `JARVIS_USUARIO`, `ANTHROPIC_API_KEY`, `GROQ_API_KEY`,
`GROQ_MODELO`, `GROQ_ESFUERZO`, `ELEVENLABS_API_KEY`, `JARVIS_BUCKET`.

**Las otras 24 van con su valor escrito en la plantilla, nunca vacías**, y su comentario dice
que vaciarlas no es lo mismo que quitarlas. Dos recuentos independientes dan los mismos 14 y
los mismos 24 (el de este diseño y el de la ronda 2). De esas 24, estas **nueve revientan** —
las ocho envueltas en `int(...)`/`float(...)`, donde `int("")` lanza `ValueError`, más
`JARVIS_PROVEEDOR`—:

| Variable | Dónde | Qué pasa con la clave vacía |
|---|---|---|
| `INTERVALS_REINTENTOS` | `status_pipeline.py:74` | `ValueError` **al importar el módulo**: el pipeline no arranca |
| `INTERVALS_ESPERA_S` | `status_pipeline.py:75` | Igual |
| `INTERVALS_ESPERA_MAX_S` | `status_pipeline.py:76` | Igual |
| `GROQ_TIMEOUT_MS` | `rapido.py:59` | `ValueError` al importar: **se cae el arranque del backend**, no solo las muletillas |
| `ELEVENLABS_STABILITY` | `servidor_voz.py:60` | `ValueError` al importar: **el servicio de voz ni arranca** |
| `ELEVENLABS_SPEED` | `servidor_voz.py:62` | Igual |
| `JARVIS_TTS_SPEED` | `servidor_xtts.py:37` | Igual |
| `JARVIS_TTS_TEMP` | `servidor_xtts.py:39` | Igual |
| `JARVIS_PROVEEDOR` | `proveedor.py:343-354`, `main.py:75` | `ValueError: JARVIS_PROVEEDOR desconocido: ''`. Y en `main.py` coge además la rama de «no es ollama» **sin decir nada**. Es el que no caía en ninguna lista de la versión anterior |

**Las 15 restantes de las 24 cambian de comportamiento sin dar ningún error**: se usan tal cual
en una URL, en una ruta o como nombre de modelo. Son `OLLAMA_URL`, `OLLAMA_MODELO`,
`ANTHROPIC_MODELO`, `GROQ_URL`, `ELEVENLABS_VOICE_ID`, `ELEVENLABS_MODELO`,
`ELEVENLABS_MODELO_RAPIDO`, `JARVIS_MULETILLAS`, `JARVIS_XTTS_DIR`, `JARVIS_REF_AUDIO`,
`JARVIS_BACKEND`, `JARVIS_TTS`, `JARVIS_SESION`, `JARVIS_STT` y `JARVIS_TTS_MODELO`. Las de
ruta acaban en `Path("")`, que es `.`, así que buscan los ficheros en el directorio de trabajo;
las de URL hacen la petición a una URL vacía. 9 + 15 = 24.

**La regla que esto impone a C-01, y que Build tiene que seguir:** **una clave que no esté en
la lista de las 14 va con su valor escrito en la plantilla, nunca vacía**, y su comentario dice
que vaciarla no es lo mismo que quitarla. Dicho así —por pertenencia a la lista cerrada de las
buenas— una variable nueva que nadie clasifique cae por defecto del lado seguro.

Dos aclaraciones, para que la regla no choque con nada:

- **No choca con AC-05.1**, que es el criterio que manda vaciar diez claves: **las diez están
  dentro de las 14** (son claves de API, IDs y nombres, y el código las protege con
  `.strip()` + `if not …` o falla igual con las dos). Si algún día hubiera una clave que
  tuviera que ir vacía por AC-05.1 y que no estuviera en las 14, mandaría AC-05.1 —el
  repositorio es público— y el comentario tendría que avisar de qué pasa al dejarla vacía.
- **`JARVIS_SESION` es la única excepción deliberada**, y va vacía: REQ-05 (Must) no deja
  reproducir su default, que es un nombre de pila (D-08). Por eso su comentario **tiene que**
  decir qué pasa con la cadena vacía (§5.2). Es asumible porque está en el bloque 6 —el que
  nadie rellena— y porque además su proceso no lee el `.env`: para que esa cadena vacía llegue
  a `escucha.py` haría falta exportarla a mano.

---

## 6. Tecnologías

**Del stack**, sin añadir nada:

- `lenguaje-backend`: Python 3 y **solo su biblioteca estándar** (`re`, `subprocess`,
  `pathlib`). Ninguna línea nueva en `requirements.txt` (NFR-02).
- `control-de-versiones`: `git ls-files`, como frontera de qué ficheros mira la comprobación
  (§9.1, D-02).
- `verificacion`: el patrón `test_*.py` con `assert` en la raíz de EP-003. El script entra en
  `commands.test` de `stack.yaml`, pero **eso se escribe en Document**, no aquí: es un cambio
  de documentación de proyecto, no una tecnología nueva.

**Nuevo:** nada. No hay tecnología que añadir ni decisión que fijar en `stack.yaml`.

**Skills que aplican** (`skills.yaml`, solo las `approved`):

- `ponytail:ponytail` (PR-008) — es la que decide la forma del script: expresión regular de
  la biblioteca estándar antes que un analizador, un fichero antes que un módulo.
- `sdd-kit:sdd-methodology` — las plantillas.
- `code-review-and-quality` y `debugging-and-error-recovery` aplican en Build/Verify, no aquí.
- `documentation-and-adrs` se consideró y **no hace falta**: no hay ADR (§9.1, D-04).

---

## 7. Cualidades

- **NFR-01 (sin red y sin tocar datos reales):** el script abre exactamente dos cosas: los
  ficheros que lista `git ls-files '*.py'` y `.env.example`. No importa `requests`, ni
  `gspread`, ni `sqlite3`, ni `dotenv`; no hay ninguna ruta a `.env`, `jarvis.db`,
  `keep.txt` ni `health-boost-*.json` en el código. *Verificado por:* AC-07.4, inspección de
  los `import` y de las rutas abiertas, y la revisión de tarea de T-03.
- **NFR-02 (cabe en el estilo de pruebas del proyecto):** un fichero, `test_entorno.py`, en
  la raíz, con `assert` y sin framework. *Verificado por:* se ejecuta con
  `./venv/bin/python test_entorno.py` y pasa; `git diff requirements.txt` vacío.
- **NFR-03 (el comportamiento no cambia):** los únicos ficheros tocados son `.env.example` y
  `test_entorno.py`. Ningún `.py` ni `.ts` del producto entra en el diff. *Verificado por:*
  `git diff --name-only` contra la línea base, y los siete `test_*.py` existentes pasando
  igual que antes.
- **NFR-04 (todo en español):** comentarios, cabecera, nombres de función (`declaradas`,
  `leidas`) y mensajes de error en español; el nombre del fichero también. *Verificado por:*
  inspección.
- **NFR-05 (la plantilla se lee sin el código delante):** lo entregan la leyenda de la
  cabecera (los tres caracteres), el bloque 1 aislado como «lo mínimo» y la columna «qué
  pasa si falta» de §5.2 volcada en los comentarios. *Verificado por:* AC-04.2 y AC-02.1,
  por inspección. Sigue siendo un juicio y no una medida, como dice el propio NFR-05;
  **con una excepción conocida y aceptada**, el default de `JARVIS_SESION` (§5.2), que REQ-05
  obliga a no reproducir.

---

## 8. Modos de fallo

| Fallo | Cómo se detecta | Qué hace el sistema | Cómo se recupera |
|---|---|---|---|
| El código añade una lectura y nadie toca la plantilla (el fallo que abrió el hueco) | `test_entorno.py` falla y nombra la variable | Nada: el producto sigue igual. Lo que falla es la comprobación | Se añade la clave a la plantilla con su carácter |
| La comprobación da un **verde falso** (lee una variable de forma dinámica) | No se detecta sola | El hueco sigue abierto sin que nadie se entere | ASM-01 está medida hoy; si deja de serlo, lo destapa el mismo síntoma que esta vez (una máquina que se comporta distinto sin dar error). La cabecera del script lo deja escrito |
| La comprobación da un **rojo falso** (un `os.getenv("X")` dentro de un comentario, un fichero nuevo sin documentar) | El propio fallo del script | Nada del producto | La cabecera dice qué hacer: documentar la clave, o reescribir el comentario para que no tenga la forma de una lectura. Hoy no hay ni un caso (medido: cero `os.getenv`/`os.environ` en comentarios) |
| `git` no está en el `PATH`, o no se ejecuta dentro del repositorio | `subprocess` lanza su error | El script revienta con ese error | Se ve y se arregla. **No** se captura: un `except` que devolviera «cero ficheros» daría `OK` con cero variables leídas, que es el verde falso de PR-001 |
| **La comprobación se señala a sí misma** y nace en rojo: es un `.py` trackeado y lleva dentro textos de mentira con forma de lectura | Falla contra un repositorio sano, y es indistinguible del fallo de verdad | Nada del producto | Cerrado por diseño: el script se excluye de su propia lista (C-02, punto 1), y la cabecera lo dice |
| **La comprobación mira menos ficheros de los que hay** y da `OK` con cero variables leídas, sin ninguna excepción: lanzada desde una subcarpeta, `git ls-files` solo lista lo que cuelga de ella | No se detecta sola — es el verde falso que llega por el camino que **no** lanza | Diría `OK` sin haber mirado el pipeline | Cerrado por diseño: las rutas se anclan a la carpeta del script y hay un `assert` de cordura de que la lista no está vacía (C-02, puntos 2 y 3) |
| Una clave que **no está en las 14** se publica **vacía**, y vaciar no es quitar | No se detecta hasta que alguien copia la plantilla a su `.env` | Las nueve que revientan: el proceso no arranca (`ValueError` al importar; `JARVIS_PROVEEDOR`, en el primer mensaje) | Cerrado por diseño: §5.4 enumera las **14** que sí se pueden vaciar y obliga a escribir con su valor todas las demás. **Lo que no cubre** la comprobación de C-02: solo mira nombres, no valores |
| Una de las **15 que cambian en silencio** se publica vacía: `OLLAMA_MODELO=` en blanco junto a un comentario que dice «el default del código es `qwen2.5:7b`» | **No se detecta de ninguna forma**: no hay error, y la plantilla afirma un comportamiento que su propio valor vacío desmiente | El modelo, la URL o la ruta salen vacíos y lo que use esa variable se comporta distinto de lo que el comentario promete | Mismo cierre: la regla de §5.4 las cubre a las 24, no solo a las numéricas. Es el modo de fallo que más justifica REQ-02, porque la plantilla sería a la vez la causa y la que dice lo contrario |
| Alguien copia la plantilla nueva a su `.env` y machaca el suyo | No se detecta | Pierde sus valores | Fuera del alcance (no-goal «tocar el `.env` de ninguna máquina»). La cabecera de la plantilla ya dice «copia este archivo a .env»; no se cambia |
| Un valor real se cuela en la plantilla (RISK-01) | Revisión clave por clave en Build, y el diff antes de publicar | Se publicaría | Las claves van vacías (AC-05.1) y los valores no vacíos salen del código (AC-05.2). Por eso T-01 y T-02 se revisan por separado: 38 claves en un solo diff es donde se escapa una |

---

## 9. Decisiones

- **ADRs:** ninguno nuevo, y ninguno existente del que dependa (`docs/adr/` no existe).
  Razón en D-04.
- **Decisiones del usuario:** `H-01` (aprueba el brief) y `H-02` (aprueba los requisitos),
  más las cuatro respuestas `Q-01` a `Q-04` de `decisions.md` §2, que ya están incorporadas a
  los requisitos aprobados. **Ninguna puerta de un solo sentido nueva**: todo lo que decide
  este diseño es un fichero de texto y un script de 35 líneas, reversible borrándolos.
- **Investigación:** ninguna. No hace falta conocimiento de fuera: los 38 nombres, sus
  defaults y sus rutas de fallo están en el código, y se midieron (§5.2).

### 9.1 Alternativas consideradas

**D-01 — Cómo se extraen los nombres: expresión regular sobre literales, no `ast`.**
El script busca `os.getenv(`, `os.environ.get(` y `os.environ[` seguidos de un literal
entrecomillado. **El literal se captura como identificador cualquiera
(`[A-Za-z_][A-Za-z0-9_]*`), no solo en mayúsculas**, y lo mismo en el lado de la plantilla:
acotarlo a mayúsculas dejaría pasar un `os.getenv("mi_var")` sin que nadie lo viera, que es
el verde falso que PR-001 prohíbe y justo la dirección de error que esta decisión dice evitar.
Hoy los 38 nombres son todos `[A-Z_]`, así que ampliar la clase **no añade ni un falso
positivo** y cuesta una clase de caracteres. Alternativas:

- **`ast` de la biblioteca estándar** (recorrer los `Call` y los `Subscript`): no se equivoca
  con un `os.getenv` escrito dentro de un comentario o de un docstring. Cuesta ~12 líneas en
  vez de ~4. **No elegida** por dos razones. La primera, medida: hoy **no hay ni una**
  aparición de `os.getenv`/`os.environ` dentro de un comentario o un docstring en los
  ficheros trackeados, así que la ventaja es hipotética. La segunda, de principio: cuando la
  expresión regular se equivoca, se equivoca **hacia el rojo** —señala de más—, y un rojo
  falso es un error que se ve, mientras que un verde falso es el «número equivocado» que
  PR-001 prohíbe. Errar hacia el lado ruidoso es la dirección correcta en este proyecto. Y si
  algún día ese comentario aparece, cambiar a `ast` son esas 12 líneas: reversible.
- **`grep` desde un script de shell:** no es el estilo del proyecto (EP-003 pide
  `test_*.py`), y encadenar `grep` a un `echo` es exactamente el fallo real que cita PR-001.

**D-02 — Qué ficheros mira la comprobación: los que lista `git ls-files '*.py'`. Resuelve
ASM-05.** Alternativas:

- **Recorrer el árbol con `pathlib.rglob('*.py')`:** descartada **por medición**. `venv/`
  tiene **4.852** ficheros `.py`, que leen entorno a mansalva: la comprobación sería ruido
  puro. Y la salida —una lista de carpetas a excluir— es justo el mecanismo que se
  desincroniza, que es el fallo que esta feature arregla.
- **Trackeados + no trackeados que git no ignora** (`git ls-files --others
  --exclude-standard`): cerraría el hueco del fichero `.py` escrito y todavía sin `git add`.
  Descartada, y aquí **hay que corregir la base que ASM-05 traía escrita**: el brief y los
  requisitos la justifican diciendo que «`scratchpad/` no va al repositorio», y eso es
  **falso** — `scratchpad/` no está en `.gitignore` (medido el 2026-12-17). O sea que esta
  variante sí metería los scripts de scratchpad y reabriría RISK-03, el rojo falso.
- **Por qué los trackeados son la frontera correcta, y no solo la barata:** el fallo contra
  el que protege esta feature es que **una máquina se comporte distinto de otra**, y el único
  canal entre las máquinas es git (`architecture.md` §6.5, `CLAUDE.md`). Un fichero que git
  no lleva no está en la otra máquina, así que no puede desincronizar nada. La frontera del
  problema **es** git. Con eso, ASM-05 pasa a Confirmed con una base distinta —y mejor— de la
  que traía.
- El hueco que queda —un `.py` nuevo, con una variable nueva, todavía sin `git add`— se cierra
  solo en cuanto se commitea, que es lo que tiene que pasar para que el problema exista.
  Queda escrito en la cabecera del script.

**D-03 — Qué separa los bloques: lo que el lector tiene que hacer, no el servicio.**
La plantilla de hoy está ordenada por servicio y eso no contesta a AC-04.2 («¿qué es lo
mínimo para arrancar?»): las cuatro obligatorias están repartidas en dos bloques, con
opcionales en medio. Se consideró **dejar el orden por servicio y poner una lista de «lo
mínimo» en la cabecera**: descartada porque sería una segunda copia de la misma información
en el mismo fichero, que se desincroniza con el cuerpo —el defecto que `CLAUDE.md` le apunta
hoy a su propia lista corta de variables—. Lo que sí se conserva intacto son los tres
bloques bien explicados (Groq, Ollama, `JARVIS_USUARIO`): se **mueven**, no se reescriben
(AC-02.4).

**D-04 — No se escribe ningún ADR.** La decisión candidata era D-02, que sienta precedente
para RM-02 y para cualquier comprobación futura que barra el repositorio
(`constitution.md` §5.1.5). No se escribe porque: (a) `docs/adr/` no existe y abrirlo con
«qué lista de ficheros lee un script de pruebas» fija un listón muy bajo para el primero del
proyecto; (b) la decisión es reversible cambiando una línea, y un ADR es para lo que no lo
es; (c) ya está escrita con su medición y su porqué en este §9.1 y en `decisions.md` §3, que
es donde se va a volver a buscar (PR-009). **Si el usuario prefiere que D-02 sea el ADR-0001
del proyecto, se escribe: son diez minutos y no cambia ni una línea del diseño.**

**Las cuatro decisiones restantes**, sin alternativa que comparar pero sí con una razón que
conviene no redescubrir (están en `decisions.md` §3 con su porqué entero):

- **D-05** — el script se llama `test_entorno.py` y va en la raíz (EP-003, y los siete que ya
  hay llevan nombre español).
- **D-06** — la plantilla se escribe en **dos** tareas, no una, para que la revisión de REQ-05
  sea clave por clave: 38 claves en un solo diff es donde se escapa un valor real (RISK-01).
- **D-07** — T-03 va **detrás** de la plantilla: integrada antes, la comprobación entraría roja
  en la suite y Build tendría que deshacer la integración.
- **D-08** — el default de `JARVIS_SESION` no se reproduce en la plantilla (REQ-05 Must sobre
  NFR-05 Should).

---

## 10. Asunciones, preguntas abiertas y riesgos

### ASM-01: La fuente de verdad son las lecturas de entorno en Python

- **Base:** medición del 2026-12-17: se buscó en los `.py` trackeados cualquier
  `os.getenv`/`os.environ` cuyo argumento no fuera un literal en mayúsculas → **cero
  resultados**. Las 53 lecturas usan nombre literal.
- **Impacto si es falsa:** una variable leída de otra forma se escaparía de la comprobación y
  el hueco podría reabrirse sin que nadie se entere (§8, fila del verde falso).
- **Estado:** **Confirmed** (era `Unverified` al salir de Define).

### ASM-05: «Lo que git lleva» es la frontera de la comprobación

- **Base:** **corregida respecto a la de `requirements.md` §5.** Allí se apoyaba en que
  «`scratchpad/` no va al repositorio», y eso no es cierto: `scratchpad/` **no** está en
  `.gitignore` (medido el 2026-12-17). La base buena es otra: el fallo que la feature
  previene es que dos máquinas se comporten distinto, y el único canal entre ellas es git, así
  que lo que git no lleva no puede causarlo. Y la alternativa de barrer el árbol entero se
  cae sola: `venv/` son 4.852 ficheros `.py`.
- **Impacto si es falsa:** acota REQ-07. Si se demostrara que hace falta mirar también lo no
  trackeado, es una línea del script y vuelve RISK-03.
- **Estado:** **Confirmed**, con la base corregida. Razonamiento completo en §9.1, D-02.

### ASM-06: Una clave vacía se comporta como una clave ausente — **RECHAZADA**

- **Base (la que se escribió y era falsa):** que `""` fuera falsy y el código lo tratara como
  ausencia en todos los casos. Se miraron las lecturas con `.strip()` + `if not …` y se
  generalizó al resto, que es exactamente lo que PR-006 prohíbe hacer.
- **Por qué es falsa, medido el 2026-12-17:** el default de `os.getenv` **solo** entra cuando
  la variable no existe; con `X=` declarada y vacía devuelve `""`. Vaciar equivale a quitar en
  **14** de las 38; en las otras **24** no: nueve lanzan `ValueError` —las ocho envueltas en
  `int(...)`/`float(...)`, **las ocho a nivel de módulo**, así que el proceso que las lee ni
  arranca (el pipeline, el backend o el servicio de voz según cuál sea), más
  `JARVIS_PROVEEDOR`, que revienta más tarde, en el primer mensaje— y quince cambian de
  comportamiento sin dar ningún error. Las listas están en §5.4.
- **Qué cambió en el diseño al rechazarla:** la garantía de compatibilidad de IF-01 se
  reescribió, §5.4 es nueva, y C-01 gana una obligación: esas claves **van con su valor
  escrito**. Si se hubiera quedado como estaba, la plantilla nueva habría podido dejar
  `ELEVENLABS_STABILITY=` vacía y quien la copiara a su `.env` se quedaría sin servicio de voz
  — un fallo introducido por la feature que viene a arreglar fallos silenciosos.
- **Estado:** **Rejected** (ronda 1 de la revisión, R1-02). El ID se conserva y no se reutiliza.

### OQ-05: ¿D-02 merece el primer ADR del proyecto?

- **Impacto:** ninguno en el diseño. Solo decide si la decisión vive en `design.md` §9.1 +
  `decisions.md` §3, o además en `docs/adr/ADR-0001-*.md`.
- **Default propuesto:** no escribirlo (D-04).
- **Estado:** Open
- **Resolución:** —

### RISK-01: Un valor real se cuela en la plantilla

- **Probabilidad:** Baja — **Impacto:** Alto
- **Mitigación:** CON-01/CON-02 y AC-05.1/AC-05.2. Lo que el diseño añade: **la plantilla se
  escribe en dos tareas** (T-01 las 31 vivas, T-02 las 7 del bloque 6), para que la revisión
  de REQ-05 sea clave por clave sobre un diff que se puede leer entero, y el caso con nombre
  (`JARVIS_SESION`) está resuelto por escrito en §5.2.

### RISK-03: La comprobación da un rojo falso

- **Probabilidad:** Baja (bajada de Media: `scratchpad/` ya no entra, D-02) — **Impacto:** Bajo
- **Mitigación:** D-02 acota a los trackeados, y la cabecera del script dice qué hacer cuando
  pase. Medido: hoy cero apariciones de `os.getenv`/`os.environ` en comentarios.

### RISK-04: La plantilla reordenada pierde algo de lo que hoy explica bien

- **Probabilidad:** Media — **Impacto:** Medio
- **Mitigación:** los tres bloques buenos se **mueven** sin reescribirse (D-03), y AC-02.4 lo
  verifica comparando antes y después. La comprobación de C-02 no ayuda aquí: solo mira
  claves, no comentarios (`requirements.md` §4).

---

## 11. Lista de tareas

| Tarea | Entrega | Criterios de aceptación | Tecnologías | Depende de |
|---|---|---|---|---|
| T-01 | `.env.example` reorganizado en los bloques 0 a 5, con las **31 variables vivas** completas: su carácter, su consecuencia, los valores de Intervals alineados con el código, la remisión a las `VITE_*` y la leyenda de la cabecera | AC-01.3, AC-02.1, AC-02.2, AC-02.3, AC-02.4, AC-03.2, AC-03.3, AC-04.2, AC-05.1, AC-05.2, AC-05.3, AC-06.1, AC-06.2, AC-08.1 | `lenguaje-backend` (solo como fuente de los hechos; no se toca código) | Ninguna |
| T-02 | El **bloque 6** de la plantilla: las 7 variables de las piezas sin mantener, bajo un encabezado que dice que no hace falta rellenar nada y que esos procesos no cargan el `.env`. Con esto la plantilla declara las 38 | AC-01.1, AC-01.2, AC-02.1, AC-03.1, AC-04.1, AC-05.2, AC-05.3 | — | T-01 |
| T-03 | `test_entorno.py`: la comprobación ejecutable, su cabecera y la demostración de que habría fallado con la plantilla de antes | AC-05.3, AC-07.1, AC-07.2, AC-07.3, AC-07.4, AC-07.5, AC-08.2 | `lenguaje-backend`, `control-de-versiones`, `verificacion` | T-02 |

Tres tareas, en serie. T-03 va **detrás** de la plantilla a propósito: integrada antes, la
comprobación entraría roja en la suite y Build tendría que deshacerla. Que habría fallado con
la plantilla de hoy (AC-07.3) se demuestra dentro de T-03 ejecutándola contra la plantilla
anterior sacada del histórico de git, sin red y sin tocar nada (IF-02).

**Dos criterios los entregan varias tareas, a propósito.** AC-02.1 habla de «**cualquier**
variable declarada en la plantilla» y AC-05.2 de «cualquier valor de ejemplo no vacío», así
que valen igual para las 31 de T-01 que para las 7 de T-02: si solo estuvieran en T-01, la
revisión de T-02 no miraría el carácter ni el valor de las siete que ella escribe, que es
justo donde está el caso delicado (`JARVIS_SESION`). AC-05.3 («no se abrió ningún fichero con
valores») es una propiedad de la feature entera y va en las tres. La metodología pide que cada
criterio lo entregue **al menos** una tarea; repetir está permitido y aquí hace falta.

---

## 12. Trazabilidad y cobertura

**Requisitos → componente/interfaz:**

| | C-01 | C-02 | IF-01 | IF-02 |
|---|---|---|---|---|
| REQ-01 declara todas | ✔ | | ✔ | |
| REQ-02 qué pasa si falta | ✔ | | ✔ | |
| REQ-03 las que no salen del `.env` | ✔ | | ✔ | |
| REQ-04 separar lo abandonado | ✔ | | ✔ | |
| REQ-05 ningún valor real | ✔ | | | |
| REQ-06 no contradicen los defaults | ✔ | | | |
| REQ-07 comprobación ejecutable | | ✔ | | ✔ |
| REQ-08 dónde viven las `VITE_*` | ✔ | ✔ (AC-08.2) | ✔ | |
| NFR-01 sin red ni datos reales | | ✔ | | ✔ |
| NFR-02 el estilo de pruebas | | ✔ | | ✔ |
| NFR-03 el comportamiento no cambia | ✔ | ✔ | | |
| NFR-04 en español | ✔ | ✔ | | |
| NFR-05 se lee sin el código | ✔ | | ✔ | |

**Criterios de aceptación → tarea:** los **24** criterios de `requirements.md@2` (3 de
REQ-01, 4 de REQ-02, 3 de REQ-03, 2 de REQ-04, 3 de REQ-05, 2 de REQ-06, 5 de REQ-07 y 2 de
REQ-08) están todos entregados: T-01 entrega 14, T-02 entrega 7 y T-03 entrega 7. La suma
pasa de 24 porque **tres criterios los entregan varias tareas a propósito** (AC-02.1 y AC-05.2
en T-01 y T-02; AC-05.3 en las tres), por la razón que explica §11. La condición que se exige
es «cada criterio, al menos una tarea», no un reparto sin repeticiones.

- **Huecos de cobertura:** ninguno.
- **Dependencias sin resolver:** ninguna que bloquee. **OQ-05** (¿ADR para D-02?) está
  abierta y **no bloquea nada**: se puede aprobar el diseño y construirlo con ella abierta, y
  escribir el ADR después no cambia ni una línea.
- **Restricciones:** CON-01 a CON-05 respetadas (durante este diseño no se abrió ningún
  `.env`, `.env.bak.*` ni `health-boost-*.json`); PR-001, PR-006, PR-007, PR-008, PR-009 y
  EP-003 respetadas; ninguna tecnología fijada en `stack.yaml` se toca; no se añade ninguna.

---

## 13. Guía de mantenimiento

Se sube la `version` en cada cambio posterior a la primera revisión o aprobación, y
`upstream` sigue apuntando a las versiones del brief y de los requisitos de las que sale.
Si cambia cualquiera de los dos, hay que repasar este diseño: confirmarlo actualizando
`upstream`, o revisarlo.

Un cambio en el enfoque aprobado vuelve a aprobarse. Todo artefacto que liste una versión
anterior de este documento en su `upstream` —hoy `plan.md`— queda obsoleto y hay que
repasarlo.

### Fuente de verdad

- Este documento es la referencia canónica de cómo se construye la feature.
- `requirements.md@2` define qué debe hacer; este diseño lo cumple y no lo cambia.
- `plan.md` detalla cada tarea; la tabla de §11 es su resumen aprobado.
- `stack.yaml` tiene las tecnologías y `architecture.md` el sistema entero; los dos se
  actualizan en Document, no aquí.
