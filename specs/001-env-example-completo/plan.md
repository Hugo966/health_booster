---
artifact: plan
feature: F001
status: checked
version: 6
# La 6 (2026-12-18) solo apunta upstream a las versiones vivas.
# La 5 (2026-12-18) arrastra la misma corrección de ANTHROPIC_API_KEY.
upstream: [design.md@7, requirements.md@5]
---

# Plan: Completar `.env.example`

> Cómo se aborda cada tarea de la lista del diseño: qué entrega, de qué depende, qué
> tecnologías, skills y ficheros toca, cómo se comprueba y sus riesgos. Es el diseño
> aprobado hecho concreto, con el detalle suficiente para empezar una tarea sin adivinar.
> No contiene código, y nunca cambia el diseño.

---

## Convenciones

Cada tarea es un encabezado que empieza por su ID: `### T-01: …`. Los IDs y las tareas
coinciden con la lista de `design.md` §11. Una tarea retirada conserva su ID con
`[withdrawn]`; los IDs no se reutilizan.

**Lo que vale para las tres tareas y no se repite en cada una:**

- **Prohibido abrir `.env`, `.env.bak.*` y cualquier `health-boost-*.json`** (CON-01,
  AC-05.3, criterio de las tres tareas). Todo lo que la plantilla afirma sale del **código**,
  y ya está medido en `design.md` §5.2: se escribe **desde esa tabla**, no se vuelve a deducir.
- **Vacía NO es lo mismo que ausente** (`design.md` §5.4; salió de la ronda 1 de la revisión y
  la ronda 2 lo dejó en su forma definitiva). `os.getenv("X","6")` con `X=` declarada y vacía
  devuelve `""`, no `"6"`. **La regla se aplica por la lista de las BUENAS, que es cerrada:**
  solo estas **14** se pueden dejar vacías — `INTERVALS_API_KEY`, `INTERVALS_ATHLETE_ID`,
  `GOOGLE_SA_JSON`, `SHEET_ID`, `DRIVE_EXCEL_ID`, `KEEP_DOC_ID`, `KEEP_TXT`, `JARVIS_USUARIO`,
  `ANTHROPIC_API_KEY`, `GROQ_API_KEY`, `GROQ_MODELO`, `GROQ_ESFUERZO`, `ELEVENLABS_API_KEY`,
  `JARVIS_BUCKET`—. **Cualquier otra va con su valor escrito, nunca vacía**, y su comentario
  dice que vaciarla no es quitarla. **Las ocho** envueltas en `int`/`float` **revientan al
  importar el módulo** y dejan sin arrancar al proceso que las lee: el pipeline, **el backend**
  (`GROQ_TIMEOUT_MS`) o el servicio de voz. `JARVIS_PROVEEDOR` también revienta, pero más
  tarde: el backend arranca, se salta el precalentado sin decir nada y el `ValueError` sale en
  el primer mensaje. Las 15 restantes cambian de comportamiento sin dar error. Única
  excepción deliberada: `JARVIS_SESION`, que va vacía porque REQ-05 no deja reproducir su
  default, y por eso su comentario tiene que decir qué pasa con la cadena vacía.
- **Todo en español** (NFR-04), salvo el mensaje del commit.
- **No se toca ningún `.py` ni `.ts` del producto** (NFR-03). Los únicos ficheros que la
  feature cambia son `.env.example` y `test_entorno.py`.
- **Nada de dependencias nuevas**: `git diff requirements.txt` tiene que quedar vacío
  (NFR-02).
- **Skill a cargar en las tres:** `ponytail:ponytail` (PR-008). En las revisiones de tarea,
  además `code-review-and-quality`.

---

## 1. Tareas

### T-01: La plantilla reorganizada, con las 31 variables vivas

- **Entrega:** AC-01.3, AC-02.1, AC-02.2, AC-02.3, AC-02.4, AC-03.2, AC-03.3, AC-04.2,
  AC-05.1, AC-05.2, AC-05.3, AC-06.1, AC-06.2, AC-08.1
- **Implementa:** C-01 (bloques 0 a 5), IF-01
- **Depende de:** ninguna
- **Stack:** `lenguaje-backend` solo como **fuente de los hechos**; no se ejecuta ni se toca
  código
- **Skills:** `ponytail:ponytail`
- **Ficheros:** `.env.example` (cambia)

**Enfoque.** En este orden:

1. **La cabecera (bloque 0).** Cuatro cosas, y nada más: qué es el fichero y que se copia a
   `.env` (eso ya está, se conserva); la **leyenda de los tres caracteres** —obligatoria /
   con valor por defecto (y cuál) / opcional que degrada (y qué deja de funcionar)—, que es
   lo que hace legible el resto; la remisión a `dashboard/frontend/.env.production` para las
   tres `VITE_*` (`VITE_API_BASE`, `VITE_TTS_URL`, `VITE_JARVIS_PROVEEDOR`), **en comentario
   y sin declararlas como clave** (AC-08.1); y una línea diciendo que
   `./venv/bin/python test_entorno.py` comprueba que esta plantilla no se ha quedado atrás.
2. **Bloque 1 — «sin esto no arranca el pipeline»:** `INTERVALS_API_KEY`,
   `INTERVALS_ATHLETE_ID`, `GOOGLE_SA_JSON`, `SHEET_ID`. Las cuatro juntas y las primeras, y
   el comentario del bloque dice que `status_pipeline.py` sale con un mensaje nombrando la
   que falte. Eso es lo que entrega AC-04.2 y AC-02.2.
3. **Bloque 2 — el pipeline y el keep:** `DRIVE_EXCEL_ID`, `KEEP_DOC_ID`, `KEEP_TXT`,
   `INTERVALS_REINTENTOS`, `INTERVALS_ESPERA_S`, `INTERVALS_ESPERA_MAX_S`. Tres cosas con
   nombre propio: el comentario de **`KEEP_DOC_ID`** tiene que decir las tres cosas de
   AC-02.3 —que sin ella se lee el fichero local `KEEP_TXT`, que **no hay ningún error**, y
   que la consecuencia es trabajar con un keep que puede estar atrasado—; **`KEEP_TXT` no
   tiene valor por defecto en el código** y su comentario no puede decir que lo tenga —el
   `./keep.txt` que trae la plantilla de hoy es el valor de EJEMPLO, y así hay que escribirlo
   (`design.md` §5.2, corregido en la ronda 1 de la revisión)—; y los dos valores de Intervals
   pasan a **`6`** y **`60`** (AC-06.1, decidido en Q-03: manda el código), con
   `INTERVALS_ESPERA_MAX_S=300`. **Las tres de Intervals van con su número escrito, no
   vacías** (§5.4). Aquí va también la **precisión** de `design.md` §5.3: el
   pipeline carga el `.env` desde `status_pipeline.py`, que es como se arranca. Una línea, y
   **no** redactada como advertencia de exportación, que es lo que AC-03.3 prohíbe.
4. **Bloque 3 — el asistente.** Los tres bloques que hoy ya explican su porqué (Groq, Ollama
   y `JARVIS_USUARIO`) se **mueven enteros, sin reescribirlos** (AC-02.4): es texto que ya
   está bien y cualquier reescritura solo puede perder información. Se les añade, a los que
   no lo digan, el carácter. `ANTHROPIC_API_KEY` dice que hace falta **siempre**,
   también con `ollama`, porque el enrutado la usa en cada mensaje sin mirar el proveedor
   (AC-02.2; ASM-03 refutada el 2026-12-18). `OLLAMA_MODELO` conserva su comentario
   medido y dice que el default del código es **`qwen2.5:7b`**, distinto del ejemplo
   `qwen2.5:3b`, que es el caso que AC-06.2 pone como modelo a seguir.
5. **Bloque 4 — la voz.** Las seis `ELEVENLABS_*` y `JARVIS_MULETILLAS`. `ELEVENLABS_API_KEY`
   va **vacía** (AC-05.1) y dice que el servicio arranca pero revienta al sintetizar.
   **`ELEVENLABS_STABILITY` y `ELEVENLABS_SPEED` van con su número (`0.0` y `1.0`), NUNCA
   vacías**: están en el `float(...)` de nivel de módulo de `servidor_voz.py`, así que una
   clave vacía deja el servicio de voz sin arrancar (§5.4). `JARVIS_XTTS_DIR` y
   `JARVIS_REF_AUDIO` van aquí con la aclaración de **AC-03.2**: las lee también
   `servidor_xtts.py`, que no carga el `.env`, pero **para el servicio de voz vivo el `.env`
   sí vale**.
6. **Bloque 5 — el respaldo:** `JARVIS_BUCKET`, vacía, viva (ASM-04, medida contra el
   crontab), y el comentario dice lo importante: sin ella **no hay respaldo de `jarvis.db`**,
   avisa y **sale con 0**, así que el cron no se entera.
7. **Repaso de REQ-05, clave por clave**, antes de dar la tarea por hecha: las diez claves que
   nombra AC-05.1 van vacías; cada valor de ejemplo no vacío se busca en el código y tiene que
   aparecer ahí como default o ser genérico (AC-05.2).

**Cómo se comprueba.**

- **Por inspección**, que es como `requirements.md` §4 dice que se verifican REQ-02 a REQ-06:
  AC-02.1 (cada variable tiene uno de los tres caracteres), AC-02.2, AC-02.3, AC-04.2,
  AC-05.1 y AC-05.2.
- **Con `git diff .env.example`**: AC-01.3 (ninguna de las 19 que ya estaban desaparece ni
  cambia de nombre) y AC-02.4 (ninguna de las tres explicaciones buenas se ha borrado ni
  acortado perdiendo información). El diff es la prueba de las dos, porque enseña
  exactamente lo que se fue.
- **Con `grep -cE '^[A-Za-z_][A-Za-z0-9_]*=' .env.example`**: tienen que salir **31** claves al
  acabar T-01 (las 38 menos las 7 del bloque 6).
- **Con `git diff --name-only`**: solo `.env.example` (NFR-03).
- **AC-05.3** se comprueba repasando qué ficheros se abrieron: ni `.env`, ni `.env.bak.*`,
  ni ningún `health-boost-*.json`.
- La comprobación automática de REQ-07 **todavía no existe** y **no puede pasar aún**: la
  plantilla estará completa al acabar T-02. Es a propósito (`design.md` D-07).

**Requisitos técnicos.**

- Una clave se declara como `NOMBRE=` **al principio de línea**, sin espacios delante: es la
  definición de «declarada» de `requirements.md` y lo que leerá `test_entorno.py`. Un nombre
  dentro de un comentario **no** cuenta.
- Las `VITE_*` **no pueden** aparecer al principio de línea en ninguna forma (AC-08.1).
- `JARVIS_SESION` no es de esta tarea, pero la regla que la gobierna vale para cualquiera que
  aparezca: **ningún default que sea un dato identificable se reproduce** (`design.md` D-08).

**Riesgos.**

- **RISK-01** (un valor real se cuela): es el riesgo principal de esta tarea. Por eso el paso
  7 es un repaso clave por clave y por eso las 7 del bloque 6 van aparte.
- **RISK-04** (se pierde algo de lo que hoy explica bien): la tentación de «armonizar el
  estilo» de los tres bloques buenos al moverlos. No se armonizan: se mueven.

---

### T-02: El bloque de las piezas sin mantener

- **Entrega:** AC-01.1, AC-01.2, AC-02.1, AC-03.1, AC-04.1, AC-05.2, AC-05.3
- **Implementa:** C-01 (bloque 6), IF-01
- **Depende de:** T-01
- **Stack:** —
- **Skills:** `ponytail:ponytail`
- **Ficheros:** `.env.example` (cambia)

**Enfoque.**

1. Al final del fichero, **detrás de todo lo vivo**, un encabezado de bloque que diga las dos
   cosas, juntas y en la cabecera del bloque para no repetirlas siete veces:
   - que son de piezas que **hoy no se usan** —el escuchador local y dos servidores de TTS que
     son restos de intentos anteriores (`architecture.md` §5 y §9.2)— y que **no hace falta
     rellenar nada de este bloque** para que el sistema funcione (AC-04.1);
   - que esos procesos **no cargan el `.env`**, así que escribir aquí un valor **no surte
     efecto**: hay que exportarlo en el entorno del proceso (AC-03.1).
2. Las siete claves con su default, de `design.md` §5.2: `JARVIS_BACKEND`
   (`http://localhost:8099`), `JARVIS_TTS` (`http://localhost:8123`), `JARVIS_SESION`,
   `JARVIS_STT` (`small`), `JARVIS_TTS_MODELO`, `JARVIS_TTS_SPEED` (`1.15`),
   `JARVIS_TTS_TEMP` (`0.65`).
3. **`JARVIS_SESION` va vacía** y su comentario remite a `escucha.py` en vez de reproducir el
   default, que es el nombre de pila del autor (`design.md` D-08: REQ-05 Must manda sobre
   NFR-05 Should). Es la única de las siete con esta excepción, y hay que dejarla escrita en
   su comentario para que nadie la «complete» después creyendo que falta un dato.
4. Las tres rutas de Windows (`JARVIS_TTS_MODELO`, y las de `JARVIS_XTTS_DIR` /
   `JARVIS_REF_AUDIO` que ya fueron en T-01) se ponen tal como están en el código: son
   genéricas, no identifican a nadie (AC-05.2).
5. **`JARVIS_TTS_SPEED` y `JARVIS_TTS_TEMP` van con su número (`1.15` y `0.65`), no vacías**
   (§5.4): están dentro de un `float(...)` de nivel de módulo.
6. **Las siete llevan su carácter**, igual que las 31 de T-01: AC-02.1 habla de «cualquier
   variable declarada», no solo de las vivas. Las siete son «con valor por defecto», salvo
   `JARVIS_SESION`, cuyo comentario tiene que decir qué pasa con la cadena vacía.

**Cómo se comprueba.**

- **AC-01.1 y AC-01.2 por recuento**: al acabar, `grep -cE '^[A-Za-z_][A-Za-z0-9_]*=' .env.example` da **38**,
  y los 19 nombres que lista AC-01.2 aparecen todos como clave al principio de línea. Se
  comprueba a mano aquí porque `test_entorno.py` es la tarea siguiente; cuando exista, será
  él quien lo haga.
- **AC-03.1 y AC-04.1 por inspección** del encabezado del bloque.
- **AC-02.1 y AC-05.2 por inspección de las siete**, una a una: su carácter, y que su valor de
  ejemplo no vacío aparezca tal cual en el código. Están aquí y no solo en T-01 porque los
  dos criterios hablan de **cualquier** variable declarada, y si solo estuvieran en T-01 la
  revisión de esta tarea no miraría las siete que ella misma escribe — que es donde está el
  caso delicado de REQ-05 (`JARVIS_SESION`).
- **AC-05.3:** repasar que no se abrió ningún fichero con valores.
- `git diff --name-only`: solo `.env.example`.

**Requisitos técnicos.** Las siete van declaradas de verdad (`NOMBRE=` al principio de línea),
no solo nombradas en el comentario: si no, `test_entorno.py` fallará en T-03, que es
exactamente lo que tiene que pasar si alguien las deja a medias.

**Riesgos.** Que el encabezado suene a «esto es opcional» en vez de a «esto no hace falta». La
diferencia importa: lo opcional se rellena si se puede, y esto no se rellena.

---

### T-03: `test_entorno.py`, la comprobación ejecutable

- **Entrega:** AC-05.3, AC-07.1, AC-07.2, AC-07.3, AC-07.4, AC-07.5, AC-08.2
- **Implementa:** C-02, IF-02
- **Depende de:** T-02 (con la plantilla incompleta la comprobación entraría **roja** en la
  suite; `design.md` D-07)
- **Stack:** `lenguaje-backend` (Python 3, **solo biblioteca estándar**: `re`, `subprocess`,
  `pathlib`), `control-de-versiones` (`git ls-files`), `verificacion` (el patrón `test_*.py`
  de EP-003)
- **Skills:** `ponytail:ponytail`
- **Ficheros:** `test_entorno.py` (nuevo, en la raíz)

**Enfoque.** Un fichero, unas 35 líneas, en este orden:

1. **La cabecera** (AC-07.5), que es media tarea. Dice:
   - **qué deja de ser cierto si esto falla**: que la plantilla declare todas las variables
     que el código lee, y por qué eso no se ve solo — una máquina sin `KEEP_DOC_ID` lee su
     keep de disco, se desincroniza y **no da ningún error** (es el caso que abrió el hueco y
     la excepción viva de `constitution.md` §5.2);
   - **qué NO comprueba**: el camino inverso (una clave declarada que ningún código lee).
     Decidido en `requirements.md` §4, y el porqué: haría fallar el bloque de las piezas sin
     mantener el día que se borre ese código muerto;
   - **qué hacer con un rojo falso** (RISK-03): si señala un nombre que nadie lee de verdad,
     casi seguro es un `os.getenv("X")` escrito dentro de un comentario — o se documenta la
     clave, o se reescribe el comentario para que no tenga la forma de una lectura;
   - **cuál es la frontera y por qué** (`design.md` D-02): mira lo que lista
     `git ls-files '*.py'`, porque git es el único canal entre las dos máquinas, así que lo
     que git no lleva no puede desincronizar nada. Y porque `venv/` tiene 4.852 ficheros
     `.py`;
   - **que el script se excluye a sí mismo**, y por qué (sus textos de mentira tienen forma de
     lectura; sin la exclusión nacería en rojo), con la coletilla de que él no lee ninguna
     variable de entorno, así que no se pierde nada;
   - **por qué las rutas se anclan a su carpeta y por qué hay un `assert` de cordura**: porque
     `git ls-files` lista lo que cuelga del directorio actual y, lanzado desde otro sitio,
     el script diría `OK` sin haber mirado el pipeline — y eso no lanza ninguna excepción.
2. **`leidas()`**: `subprocess.run(["git", "ls-files", "*.py"], …, check=True)` para la lista,
   y por cada fichero un `re.findall` del patrón de lectura. Devuelve un conjunto de nombres.
   **Tres cosas obligatorias**, las tres de `design.md` C-02 y las tres por PR-001:
   - **`check=True`**: sin él, un `git` que falla devuelve cero ficheros y el script diría
     `OK` con cero variables leídas. **No se captura la excepción.**
   - **El `cwd` del `subprocess` y la ruta de `.env.example` se anclan a
     `Path(__file__).resolve().parent`**, no al directorio desde el que se lanza.
     `git ls-files` devuelve lo que cuelga del directorio actual: medido, desde `dashboard/`
     devuelve 22 ficheros y se deja fuera los tres de la raíz, y el script imprimiría `OK`
     **sin lanzar ninguna excepción**. Es el verde falso que `check=True` no cubre.
   - **El script se salta a sí mismo** en el recorrido (el fichero cuyo nombre es el suyo).
     Lleva dentro textos de mentira con la forma `os.getenv("ALGO")` y una cabecera que habla
     de lecturas, así que sin esto se señalaría a sí mismo y **nacería en rojo** contra un
     repositorio sano, que es lo contrario de AC-07.1. En la cabecera queda dicho, y también
     que el propio script no lee ninguna variable de entorno, así que no se pierde nada.
3. **`declaradas(texto)`**: `re.findall` de `^([A-Za-z_][A-Za-z0-9_]*)=` con `re.MULTILINE` sobre el
   texto de la plantilla. Función pura: recibe texto, no una ruta, para poder probarla con un
   texto de mentira.
4. **El `assert` de cordura, ANTES del de verdad**: que la lista de ficheros no venga vacía y
   que el número de nombres leídos no sea cero. Una comprobación que no ha mirado nada no
   puede decir `OK`. Su razón va **en la cabecera**, no en un comentario al lado, o alguien lo
   quitará por redundante.
5. **El `assert` de verdad** (AC-07.1): `leidas() - declaradas(<.env.example>)` tiene que ser
   vacío, y el mensaje del `assert` lista los nombres `sorted(...)`, que es lo que hace útil
   el fallo (AC-07.2 pide que el mensaje nombre la variable).
6. **Dos `assert` sobre textos de mentira**, para que el script no pueda pasar por vacío: uno
   que comprueba que `declaradas` recoge `UNA=1` al principio de línea y **no** recoge un
   `# OTRA=2` comentado (es la definición de «declarada» de los requisitos, y si se rompiera,
   una clave comentada contaría como documentada); y otro que comprueba que el patrón de
   lectura saca el nombre de las tres formas —`os.getenv("A")`, `os.environ.get("B")` y
   `os.environ["C"]`— sobre un texto suelto. Para eso, el patrón de lectura vive en una
   función pura que recibe texto, igual que `declaradas`.
7. `print("OK")` al final, como los otros siete.

**El patrón de lectura.** Una sola expresión con un grupo, que cubre las tres formas:
`os.getenv(`, `os.environ.get(` y `os.environ[`, seguidas de un literal entrecomillado.
**El nombre se captura como identificador cualquiera (`[A-Za-z_][A-Za-z0-9_]*`), NO solo en
mayúsculas** (`design.md` D-01): acotarlo a mayúsculas dejaría pasar en silencio un
`os.getenv("mi_var")`, y el verde falso es justo el error que el diseño no se permite. Hoy los
38 nombres son todos mayúsculas, así que ampliar la clase no añade ni un falso positivo.
**Medido durante el diseño:** con ese patrón salen exactamente **38** nombres, y restándoles
las 19 claves de la plantilla de hoy salen exactamente los **19** de AC-01.2. El código solo
usa comillas dobles (comprobado: cero apariciones con comilla simple), pero el patrón acepta
las dos, que son dos caracteres.

**Cómo se comprueba.**

- **AC-07.1:** `./venv/bin/python test_entorno.py` → `OK` y salida 0, con la plantilla ya
  completa por T-02.
- **AC-07.2:** se añade a mano `os.getenv("ZZZ_PRUEBA")` a un `.py` trackeado **que NO sea
  `test_entorno.py`** —el script se excluye a sí mismo, así que puesto ahí dentro no lo vería y
  la comprobación pasaría en verde (R2-03 de la ronda 2)—, se ejecuta, se comprueba que
  **falla y que el mensaje dice `ZZZ_PRUEBA`**, y **se quita**. Dejar ese cambio puesto
  rompería NFR-03, así que el `git status` tiene que quedar limpio después.
- **AC-07.3:** se ejecuta contra la plantilla **anterior**, sacada del histórico de git
  (`git show <commit base>:.env.example` a un fichero temporal fuera del repositorio) y se
  comprueba que falla nombrando **las 19**. Se guarda la salida como evidencia. No hace falta
  red y no se toca nada real. **No se convierte en un `assert` permanente**: es una
  demostración de una vez, y dejarla dentro ataría el script al histórico de git.
- **AC-07.4 y NFR-01 por inspección:** los `import` son solo `re`, `subprocess` y `pathlib`
  (ni `requests`, ni `gspread`, ni `sqlite3`, ni `dotenv`), y las únicas rutas que abre son
  las que da `git ls-files` y `.env.example`. Ninguna a `.env`, `jarvis.db`, `keep.txt` ni
  `health-boost-*.json`.
- **AC-07.5 por inspección** de las primeras líneas.
- **AC-08.2:** se ejecuta y **no** falla por las `VITE_*`, porque ningún `.py` las lee. Se
  comprueba de paso que ninguna aparece en la salida.
- **NFR-02:** `git diff requirements.txt` vacío.
- **NFR-03:** `git diff --name-only` da solo `test_entorno.py` (nuevo) en esta tarea.
- **Los siete `test_*.py` que ya existen siguen pasando** (el bucle de
  `stack.yaml` `commands.test`), que es lo que comprueba que esta tarea no ha roto nada.

**Requisitos técnicos.**

- Nada de `try/except` alrededor del `subprocess` ni de la lectura de ficheros: si algo no se
  puede leer, que reviente. Un error se ve; un `OK` con cero variables, no.
- `encoding="utf-8"` explícito al leer los ficheros: los comentarios del proyecto llevan
  tildes y hay máquinas Windows de por medio.
- Sin argumentos de línea de comandos, sin fichero de configuración y sin lista de
  exclusiones: la frontera la da `git ls-files` y la plantilla es siempre `.env.example`
  (PR-008 — nada de configuración para un valor que no cambia).
- **No se añade el script a `run.sh` ni a ningún lanzador** (`requirements.md` §4: eso es
  RM-02). Meterlo en `commands.test` de `stack.yaml` es de la fase Document.

**Riesgos.**

- **El verde falso** es el riesgo de fondo de toda la tarea, y lo que lo acota es ASM-01, hoy
  medida. Lo que la tarea puede hacer es no añadir ninguno propio: de ahí `check=True` y la
  prohibición de capturar.
- Que alguien «mejore» el script más tarde metiéndole un `except` para que no reviente en una
  máquina sin git. Por eso el porqué va en la cabecera, no en un comentario suelto (PR-009).

---

## 2. Orden

| Grupo | Tareas | Espera a |
|---|---|---|
| 1 | T-01 | — |
| 2 | T-02 | Grupo 1 |
| 3 | T-03 | Grupo 2 |

Las tres van **en serie**, y no hay nada que paralelizar: T-01 y T-02 cambian el mismo fichero
(`.env.example`), y T-03 solo puede integrarse en verde cuando la plantilla está completa
(`design.md` D-07). Son tres tareas y no una porque la revisión de REQ-05 se hace clave por
clave y 38 claves en un solo diff es donde se escapa un valor real (RISK-01, `design.md` D-06).

---

## 3. Comprobación de consistencia

- **Las tareas coinciden con la lista del diseño:** sí. T-01, T-02 y T-03, con los mismos IDs
  y el mismo reparto de criterios que `design.md` §11.
- **Cada criterio de aceptación lo entrega alguna tarea:** sí, los 24 de `requirements.md@2`.
  T-01 entrega 14 (AC-01.3, AC-02.1, AC-02.2, AC-02.3, AC-02.4, AC-03.2, AC-03.3, AC-04.2,
  AC-05.1, AC-05.2, AC-05.3, AC-06.1, AC-06.2, AC-08.1); T-02 entrega 7 (AC-01.1, AC-01.2,
  AC-02.1, AC-03.1, AC-04.1, AC-05.2, AC-05.3); T-03 entrega 7 (AC-05.3, AC-07.1 a AC-07.5,
  AC-08.2). **Tres criterios los entregan varias tareas a propósito** —AC-02.1 y AC-05.2 en
  T-01 y T-02, AC-05.3 en las tres—, porque hablan de «cualquier variable declarada» o son
  propiedad de la feature entera; el motivo está en `design.md` §11 y vino de la ronda 1 de la
  revisión (R1-04). Unión de los tres conjuntos = los 24, sin huecos. La condición que se
  exige es «al menos una tarea por criterio», no un reparto disjunto.
- **Cada tarea dice qué entrega, su stack y sus ficheros:** sí. T-02 no tiene stack propio
  porque solo escribe texto en un fichero que ya existe, y lo dice.
- **Cada tarea implementa componentes o interfaces del diseño:** sí. T-01 y T-02 → C-01 e
  IF-01 (bloques distintos del mismo componente); T-03 → C-02 e IF-02. Ninguna es enabler.
- **Las dependencias no tienen ciclos:** sí. Es una cadena, T-01 → T-02 → T-03.
- **Tareas en paralelo que toquen el mismo fichero:** ninguna, porque no hay paralelismo. El
  solape entre T-01 y T-02 sobre `.env.example` está resuelto por la dependencia.

Resultado:

- **Consistencia:** Clean
- **Incidencias:** una, resuelta. En la `@1` de este plan AC-02.1 y AC-05.2 estaban solo en
  T-01, cuyo entregable son las 31 claves vivas, así que las 7 del bloque 6 —las que escribe
  T-02— se quedaban sin ningún criterio que obligase a ponerles su carácter ni a comprobar su
  valor de ejemplo. Lo encontró la ronda 1 de la revisión del diseño (R1-04) y está arreglado
  en `design.md@2` §11 y en esta `@2`.

---

## 4. Guía de mantenimiento

Se sube la `version` en cada cambio, y `upstream` sigue apuntando a las versiones del diseño
y de los requisitos de las que sale. Si cambia cualquiera de los dos, hay que repasar este
plan: confirmarlo actualizando `upstream`, o revisarlo.

El plan no tiene aprobación propia: su `status` pasa a `checked` cuando supera la
comprobación de consistencia. Un cambio que alterase el diseño aprobado es un cambio del
diseño y vuelve al usuario a través de él.

### Fuente de verdad

- Este documento es la referencia canónica de cómo se aborda cada tarea.
- `design.md` define el enfoque y la lista de tareas; este plan lo detalla y no lo cambia.
  En particular, la tabla de hechos de `design.md` §5.2 es de donde Build saca lo que escribe
  en los comentarios de la plantilla.
- `requirements.md@2` define los criterios de aceptación que cada tarea entrega.
- `state.yaml` lleva el estado de cada tarea durante Build.
