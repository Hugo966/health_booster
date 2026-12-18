---
artifact: requirements
feature: F001
status: approved
version: 5
# La 5 (2026-12-18) corrige la justificación de REQ-08, que conservaba la frase sobre
# .env.production que H-07 ya había corregido en la plantilla.
# La 4 (2026-12-18) refuta ASM-03 y corrige AC-02.2 en consecuencia: ANTHROPIC_API_KEY hace
# falta también con el proveedor "ollama". Ningún requisito ni NFR cambia de contenido; el
# único criterio tocado es AC-02.2, que pedía afirmar un hecho que resultó ser falso.
upstream: [brief.md@2]
approved: 2026-12-18          # aprobado en la versión 1 (H-02), sobre brief.md@1. La 2 solo
                              # quita los condicionales que las respuestas del usuario a
                              # Q-01..Q-04 cerraron: ningún requisito, criterio ni NFR cambia
                              # de contenido. La 3 corrige un HECHO falso en la justificación
                              # de REQ-08 (H-05, 2026-12-18): decía que las tres VITE_* viven
                              # en .env.production y solo viven dos. Ningún requisito, criterio
                              # ni NFR cambia de contenido.
---

# Requisitos: Completar `.env.example`

> Define el comportamiento observable que debe tener la feature, los criterios de aceptación
> que lo demuestran y las cualidades que debe cumplir. Describe QUÉ, nunca CÓMO.

---

## Convenciones

- Requisitos funcionales: `### REQ-nn`
- Criterios de aceptación: `#### AC-nn.m`, que pertenece a `REQ-nn`
- Requisitos no funcionales: `### NFR-nn`

Los IDs son estables una vez referenciados. Un item retirado conserva su ID y su
encabezado, con `[withdrawn]` al final. Los IDs de asunción (`ASM`), pregunta abierta (`OQ`)
y riesgo (`RISK`) continúan la numeración del brief.

**Vocabulario de este documento:**

- **«La plantilla»** = `.env.example`.
- **«Variable leída por el código»** = un nombre que aparece como argumento literal de
  `os.getenv(...)`, `os.environ.get(...)` o `os.environ[...]` en un fichero `.py`
  **trackeado** por git (ver ASM-01).
- **«Declarada»** = aparece en la plantilla como una línea `NOMBRE=` al principio de línea
  (con o sin valor de ejemplo detrás). Un nombre mencionado solo dentro de un comentario
  **no** está declarado.
- **«Carácter»** de una variable: una de las tres categorías de AC-02.1.

---

## 1. Requisitos funcionales

### REQ-01: La plantilla declara todas las variables que el código lee

La plantilla DEBE declarar todas las variables leídas por el código.

- **Prioridad:** Must
- **Origen:** brief §3, SC-01; RM-01 Outcome
- **Justificación:** es el item. Hoy 19 de 38 están sin declarar y una de ellas
  (`KEEP_DOC_ID`) desincroniza una máquina en silencio.

#### AC-01.1: Ninguna variable del código queda sin declarar

- **Dado** el repositorio tras el cambio
- **Cuando** se extraen los nombres leídos por el código y se restan las claves declaradas
  en la plantilla
- **Entonces** el resultado es el conjunto vacío.

#### AC-01.2: Las 19 que faltaban están, nombre a nombre

- **Dado** el repositorio tras el cambio
- **Cuando** se busca cada uno de estos nombres como clave declarada en la plantilla:
  `KEEP_DOC_ID`, `INTERVALS_ESPERA_MAX_S`, `JARVIS_BUCKET`, `ELEVENLABS_API_KEY`,
  `ELEVENLABS_VOICE_ID`, `ELEVENLABS_MODELO`, `ELEVENLABS_MODELO_RAPIDO`,
  `ELEVENLABS_STABILITY`, `ELEVENLABS_SPEED`, `JARVIS_MULETILLAS`, `JARVIS_XTTS_DIR`,
  `JARVIS_REF_AUDIO`, `JARVIS_BACKEND`, `JARVIS_TTS`, `JARVIS_SESION`, `JARVIS_STT`,
  `JARVIS_TTS_MODELO`, `JARVIS_TTS_SPEED`, `JARVIS_TTS_TEMP`
- **Entonces** los 19 aparecen.
- **Nota:** los 19 están decididos. El usuario resolvió OQ-01 el 2026-12-17: las 7 de las
  piezas abandonadas también se documentan, en sección aparte (REQ-04). Este criterio no
  tiene ya ninguna rama condicional.

#### AC-01.3: Las 19 que ya estaban siguen estando

- **Dado** el repositorio tras el cambio
- **Cuando** se comparan las claves declaradas antes y después
- **Entonces** ninguna de las 19 anteriores ha desaparecido ni ha cambiado de nombre.

---

### REQ-02: Cada variable dice qué pasa si se deja vacía

Para cada variable declarada, la plantilla DEBE decir su carácter y la consecuencia
observable de dejarla sin valor.

- **Prioridad:** Must
- **Origen:** brief §3, SC-02; RM-01 Outcome («con qué pasa si falta cada una»);
  `constitution.md` PR-009
- **Justificación:** una lista de nombres no resuelve el problema. Lo que hace daño no es
  no saber que `KEEP_DOC_ID` existe, es no saber que sin ella **no pasa nada visible**.

#### AC-02.1: Cada variable tiene uno de los tres caracteres

- **Dado** cualquier variable declarada en la plantilla
- **Cuando** se lee su línea y el comentario de su bloque
- **Entonces** queda claro si es:
  - **obligatoria** (sin ella el proceso que la usa falla al intentar usarla), o
  - **con valor por defecto** (y la plantilla dice **cuál** es el default del código), o
  - **opcional que degrada** (y la plantilla dice **qué** deja de funcionar y qué se usa en
    su lugar).

#### AC-02.2: Las obligatorias dicen qué proceso falla y cuándo

- **Dado** `GOOGLE_SA_JSON`, `SHEET_ID` y `ANTHROPIC_API_KEY`
- **Cuando** se lee su comentario
- **Entonces** dice qué deja de funcionar sin ellas, y en el caso de `ANTHROPIC_API_KEY`
  cuándo hace falta de verdad: en todos los casos, porque el enrutado la usa en cada
  mensaje sin mirar el proveedor (ASM-03, refutada el 2026-12-18).

#### AC-02.3: `KEEP_DOC_ID` dice explícitamente que su ausencia no da error

- **Dado** `KEEP_DOC_ID` en la plantilla
- **Cuando** se lee su comentario
- **Entonces** dice que sin ella se lee el fichero local `KEEP_TXT`, que **no se produce
  ningún error**, y que la consecuencia es que esa máquina trabaja con un keep que puede
  estar atrasado.
- **Justificación:** es el caso concreto que motivó el item y la excepción viva de
  `constitution.md` §5.2.

#### AC-02.4: Lo que ya estaba explicado no se empobrece

- **Dado** los bloques de Groq, Ollama y `JARVIS_USUARIO`, que hoy ya explican su porqué
- **Cuando** se compara la plantilla antes y después
- **Entonces** ninguna de esas explicaciones se ha borrado ni acortado perdiendo
  información (puede reorganizarse o corregirse).

---

### REQ-03: Las variables que no se leen del `.env` van marcadas como tales

Si una variable se lee en un proceso que no carga el `.env`, entonces la plantilla DEBE
decir que ponerla ahí no surte efecto y que hay que exportarla en el entorno del proceso.

- **Prioridad:** Must
- **Origen:** brief §1, problema 2; `constitution.md` PR-001
- **Justificación:** declarar una variable en una plantilla de `.env` promete que
  escribirla ahí funciona. Para `escucha.py`, `servidor.py` y `servidor_xtts.py` no es
  cierto: solo cinco ficheros llaman a `load_dotenv`. Sin la marca, esta feature
  introduciría un fallo silencioso nuevo mientras arregla el viejo.

#### AC-03.1: Las variables de procesos sin `load_dotenv` llevan la marca

- **Dado** `JARVIS_BACKEND`, `JARVIS_TTS`, `JARVIS_SESION`, `JARVIS_STT`,
  `JARVIS_TTS_MODELO`, `JARVIS_TTS_SPEED` y `JARVIS_TTS_TEMP`
- **Cuando** se lee su línea o el encabezado de su bloque
- **Entonces** dice que el proceso que las lee no carga el `.env` y que hay que exportarlas
  en el entorno.

#### AC-03.2: Las que se leen por los dos caminos lo dicen

- **Dado** `JARVIS_XTTS_DIR` y `JARVIS_REF_AUDIO`, que las lee `servidor_voz.py` (que sí
  carga el `.env`) y también `servidor_xtts.py` (que no)
- **Cuando** se lee su comentario
- **Entonces** dice que para el servicio de voz vivo el `.env` sí vale.

#### AC-03.3: Las del `.env` de verdad no llevan la marca

- **Dado** cualquier variable leída únicamente por el pipeline, el backend, el servicio de
  voz o el respaldo de la memoria
- **Cuando** se lee su bloque
- **Entonces** no lleva ninguna advertencia de exportación, porque esos procesos sí cargan
  el `.env`.

---

### REQ-04: Las variables de piezas sin mantener están separadas de las vivas

La plantilla DEBE separar las variables de las piezas que hoy no se usan de las que hacen
falta para que el sistema funcione.

- **Prioridad:** Must
- **Origen:** brief §5.1, ASM-02, OQ-01; `architecture.md` §5 y §8
- **Justificación:** 7 de las 19 que faltan son del escuchador abandonado y de dos
  servidores de TTS que son restos de intentos anteriores. Mezcladas con las vivas, quien
  monte el proyecto creería que tiene 38 valores que conseguir en vez de los que de verdad
  necesita.

#### AC-04.1: Hay una sección aparte y dice que no hay que rellenarla

- **Dado** la plantilla tras el cambio
- **Cuando** se leen las variables del escuchador y de los dos servidores de TTS viejos
- **Entonces** están bajo un encabezado propio cuyo comentario dice que son de piezas que
  hoy no se usan y que **no hace falta rellenar nada de ese bloque** para que el sistema
  funcione.

#### AC-04.2: Lo mínimo para arrancar se puede leer de un vistazo

- **Dado** alguien que acaba de clonar el repositorio
- **Cuando** lee la plantilla de arriba abajo
- **Entonces** puede decir cuáles son las variables sin las que el pipeline y el backend no
  arrancan, sin leer código.

---

### REQ-05: Ningún valor de ejemplo contiene una credencial ni un dato identificable

La plantilla NO DEBE contener ningún valor real: ni claves de API, ni IDs de hoja o de
documento, ni rutas con datos de nadie.

- **Prioridad:** Must
- **Origen:** brief CON-01, CON-02, RISK-01; `CLAUDE.md` «El repo es PÚBLICO»
- **Justificación:** el repositorio es público. Un valor real commiteado se publica ese
  mismo día y ya no hay una limpieza pendiente detrás.

#### AC-05.1: Las claves van vacías

- **Dado** `INTERVALS_API_KEY`, `ANTHROPIC_API_KEY`, `GROQ_API_KEY`, `ELEVENLABS_API_KEY`,
  `SHEET_ID`, `DRIVE_EXCEL_ID`, `KEEP_DOC_ID`, `INTERVALS_ATHLETE_ID`, `JARVIS_BUCKET` y
  `JARVIS_USUARIO`
- **Cuando** se lee su línea
- **Entonces** el valor está vacío, o es un marcador evidentemente falso del estilo del
  `./health-boost-XXXXXX.json` que ya usa la plantilla.

#### AC-05.2: Los valores de ejemplo que sí van salen del código, no de un `.env`

- **Dado** cualquier valor de ejemplo no vacío de la plantilla (por ejemplo el
  `ELEVENLABS_VOICE_ID` por defecto, los modelos, las URLs, los números)
- **Cuando** se busca ese valor en el código
- **Entonces** aparece ahí como valor por defecto, o es un valor genérico (una URL pública,
  un número).

#### AC-05.3: Durante el trabajo no se abre ningún fichero con valores

- **Dado** el registro del trabajo de la feature
- **Cuando** se revisa qué ficheros se leyeron
- **Entonces** no aparece `.env`, ni `.env.bak.*`, ni ningún `health-boost-*.json`.

---

### REQ-06: Los valores de ejemplo no contradicen los valores por defecto del código

Si la plantilla trae un valor de ejemplo para una variable que el código tiene por defecto,
entonces ese valor DEBE coincidir con el del código, o la plantilla DEBE decir cuál es el
del código.

- **Prioridad:** Must
- **Origen:** brief §1, problema 3; OQ-03
- **Justificación:** hoy la plantilla dice 3 reintentos y 8 s de espera, y el código usa 6
  y 60. Quien lea la plantilla para saber cómo se comporta el sistema sin tocar nada lee
  dos cifras falsas.

#### AC-06.1: Las dos de Intervals cuadran

- **Dado** `INTERVALS_REINTENTOS` e `INTERVALS_ESPERA_S`
- **Cuando** se comparan sus valores de ejemplo con los del código
- **Entonces** coinciden, o el comentario dice explícitamente cuál es el default del código
  y por qué el ejemplo es otro.

#### AC-06.2: Ninguna otra variable contradice a su default

- **Dado** cada variable con default en el código y con valor de ejemplo en la plantilla
- **Cuando** se comparan los dos
- **Entonces** o coinciden, o el comentario explica la diferencia (como ya hace
  `OLLAMA_MODELO`, cuyo ejemplo `qwen2.5:3b` difiere del default `qwen2.5:7b` del código y
  lo justifica con la VRAM medida).

---

### REQ-07: Una comprobación ejecutable falla si el código lee algo sin declarar

El proyecto DEBE tener una comprobación ejecutable a mano que falle cuando el código lea
una variable que la plantilla no declara.

- **Prioridad:** Must. Confirmado por el usuario el 2026-12-17 (OQ-02): la comprobación se
  deja, y con ella SC-03 del brief.
- **Origen:** brief §3 y SC-03; RM-01 Notes; `constitution.md` EP-003
- **Justificación:** el hueco se abrió por añadir variables sin tocar la plantilla. Sin una
  comprobación, esta feature caduca en cuanto se añada la siguiente.

#### AC-07.1: Pasa con el repositorio arreglado

- **Dado** el repositorio tras el cambio
- **Cuando** se ejecuta la comprobación
- **Entonces** termina con éxito y lo dice.

#### AC-07.2: Falla si el código lee algo que la plantilla no declara

- **Dado** el repositorio tras el cambio
- **Cuando** se añade temporalmente una lectura `os.getenv("ZZZ_PRUEBA")` a un fichero `.py`
  trackeado y se ejecuta la comprobación
- **Entonces** falla, y el mensaje nombra `ZZZ_PRUEBA`.

#### AC-07.3: Habría fallado con el repositorio de hoy

- **Dado** el estado del repositorio antes del cambio
- **Cuando** se ejecuta la comprobación contra esa plantilla
- **Entonces** falla y nombra las 19 variables que faltaban.
- **Justificación:** demuestra que la comprobación detecta el fallo que dice detectar, en
  vez de pasar por vacía.

#### AC-07.4: No toca nada real

- **Dado** la comprobación
- **Cuando** se ejecuta
- **Entonces** no lee ni escribe en la hoja de Google, ni en `jarvis.db`, ni en el `.env`,
  ni hace ninguna petición de red.

#### AC-07.5: Su cabecera dice qué se rompe si falla

- **Dado** el script de la comprobación
- **Cuando** se leen sus primeras líneas
- **Entonces** dicen qué deja de ser cierto cuando falla y por qué no se vería sin ella
  (EP-003).

---

### REQ-08: La plantilla dice dónde viven las variables del frontend

La plantilla DEBE nombrar, sin declararlas como claves, dónde se configuran las variables
`VITE_*` del frontend.

- **Prioridad:** Should
- **Origen:** brief §5.1 y §5.2
- **Justificación:** son 3 variables que el frontend lee (`VITE_API_BASE`, `VITE_TTS_URL`,
  `VITE_JARVIS_PROVEEDOR`). Las DOS primeras viven en `dashboard/frontend/.env.production`,
  que sí está trackeado; la tercera NO está ahí, y no debe estarlo: es un override de
  desarrollo y ese fichero no se lee con `npm run dev`, que es justo cuando haría falta. Declararlas en `.env.example` sería prometer un efecto que no ocurre: Vite no
  lee ese fichero. Pero quien monta el proyecto tiene que saber que existen, o compila un
  bundle con `localhost` dentro — que ya pasó el 2026-09-09.

#### AC-08.1: La remisión está y no son claves

- **Dado** la plantilla tras el cambio
- **Cuando** se busca `VITE_`
- **Entonces** aparece en un comentario que remite a
  `dashboard/frontend/.env.production`, y **ninguna** `VITE_*` aparece como clave declarada
  al principio de línea.

#### AC-08.2: La comprobación no las exige

- **Dado** la comprobación de REQ-07
- **Cuando** se ejecuta
- **Entonces** no falla por las `VITE_*`, porque no las lee ningún `.py`.

---

## 2. Requisitos no funcionales

### NFR-01: La comprobación corre sin red y sin tocar datos reales

La comprobación shall ejecutarse leyendo solo ficheros del repositorio.

- **Prioridad:** Must
- **Origen:** `constitution.md` PR-007 («los datos reales del usuario no se ensucian para
  probar»)
- **Objetivo:** cero peticiones de red, cero lecturas de `.env` / `jarvis.db` / la hoja.
- **Condiciones:** cualquier máquina del proyecto, con o sin `.env` presente.
- **Verificar:** AC-07.4, e inspección de las rutas que abre el script.
- **Estado:** Confirmed

### NFR-02: La comprobación cabe en el estilo de pruebas del proyecto

La comprobación shall ser un script con `assert` y sin framework, ejecutable con
`./venv/bin/python <script>.py`.

- **Prioridad:** Must
- **Origen:** `constitution.md` EP-003 y PR-008; brief CON-03
- **Objetivo:** un solo fichero, sin dependencias nuevas en `requirements.txt`.
- **Condiciones:** el venv del proyecto tal y como está hoy.
- **Verificar:** se ejecuta con ese comando y pasa; `git diff` de `requirements.txt` vacío.
- **Estado:** Confirmed

### NFR-03: El comportamiento del sistema no cambia

La feature shall no alterar ninguna ruta de ejecución del producto.

- **Prioridad:** Must
- **Origen:** brief §5.2 (no-goals); RM-01 Boundaries
- **Objetivo:** los únicos ficheros con cambios son `.env.example`, el script de la
  comprobación y documentación. Ningún `.py` ni `.ts` del producto se toca.
- **Condiciones:** el conjunto de cambios de la feature frente a la línea base.
- **Verificar:** revisar la lista de ficheros cambiados; las pruebas que ya existen siguen
  pasando igual que antes.
- **Estado:** Confirmed

### NFR-04: Todo en español

La plantilla y la comprobación shall estar escritas en español.

- **Prioridad:** Must
- **Origen:** `CLAUDE.md`, «Convenciones» (decisión firme del 2026-08-15)
- **Objetivo:** comentarios, mensajes de error y nombres de variables en español; el mensaje
  de commit, en inglés.
- **Condiciones:** todos los ficheros que la feature escribe.
- **Verificar:** inspección.
- **Estado:** Confirmed

### NFR-05: La plantilla se lee sin tener el código delante

La plantilla shall permitir montar el proyecto sin abrir ningún fichero `.py`.

- **Prioridad:** Should
- **Origen:** brief §3; `constitution.md` PR-009
- **Objetivo:** las variables obligatorias, lo que cada bloque habilita y qué se degrada
  están en la propia plantilla, sin remitir al código para averiguarlo.
- **Condiciones:** alguien que no conoce el proyecto.
- **Verificar:** AC-04.2 y AC-02.1, por inspección.
- **Estado:** Provisional — es un juicio, no una medida. No hay forma barata de medirlo con
  un solo usuario, y proponer una sería inventarse una línea base (brief §4).

---

## 3. Cualidades consideradas y descartadas

- **Rendimiento:** no aplica. No hay ruta de ejecución nueva; la comprobación lee una
  veintena de ficheros de texto.
- **Disponibilidad y tolerancia a fallos:** no aplica. Nada de esto corre en producción.
- **Accesibilidad:** no aplica. No hay interfaz (EP-007 aplica a interacciones nuevas, y
  aquí no hay).
- **Compatibilidad:** no aplica. La plantilla no se consume por ningún programa; completar
  claves no rompe ningún `.env` existente, porque el `.env` de cada máquina no se toca.
- **Seguridad:** sí aplica, y está cubierta por REQ-05 en vez de por un NFR aparte, porque
  aquí es comportamiento observable (qué dice el fichero), no una propiedad medible.
- **Privacidad:** igual que la seguridad — REQ-05 y brief CON-02.

---

## 4. Exclusiones aclaradas al escribir los requisitos

- La comprobación de REQ-07 **no verifica el contenido de los comentarios**: REQ-02, REQ-03
  y REQ-04 se verifican por inspección en la revisión, no automáticamente. Automatizar «¿el
  comentario explica bien qué pasa si falta?» sería un analizador de prosa, y eso es
  exactamente lo que PR-008 llama complejidad.
- La comprobación **no comprueba el camino inverso** (una clave declarada en la plantilla
  que ningún código lee). Hoy no hay ninguna, y hacer que falle por eso rompería la sección
  de piezas sin mantener si algún día se borra ese código muerto. Queda como nota en la
  cabecera del script.
- **No se añade la comprobación a ningún lanzador** ni a `run.sh`: eso es RM-02.

---

## 5. Asunciones y preguntas abiertas

Las asunciones ASM-01 a ASM-04 y las preguntas OQ-01 a OQ-04 están en el brief §7 y §8 y no
se duplican aquí. **Las cuatro preguntas están resueltas** (el usuario, 2026-12-17); lo que
queda vivo para Design son dos asunciones sin verificar. Qué afecta cada cosa de este
documento:

**Sin verificar — Design carga con ellas:**

- **ASM-01** (la fuente de verdad son los `os.getenv` / `os.environ` en Python trackeado):
  define el vocabulario de este documento y el alcance de REQ-01 y REQ-07. Si es falsa, la
  comprobación pasa en verde con un hueco abierto. Es la asunción con más consecuencia de la
  feature.
- **ASM-05** (ver abajo): acota a qué ficheros mira la comprobación.

**Resueltas — ya no condicionan nada:**

- **ASM-02 / OQ-01** → Confirmed: las piezas abandonadas se documentan en sección aparte.
  AC-01.2 queda fijado en los 19 nombres y REQ-04 en su forma escrita.
- **ASM-03** (`ANTHROPIC_API_KEY` es obligatoria solo con `JARVIS_PROVEEDOR=anthropic`):
  **REFUTADA por medición el 2026-12-18** (H-06). El enrutado rápido de `chat.py` la lee en
  cada mensaje sin mirar `JARVIS_PROVEEDOR`, así que hace falta también con `ollama`: ahí no
  revienta, degrada en silencio (sin muletilla y sin el atajo de las cortas). AC-02.2 se
  cumplía a la letra sobre una frase falsa, que es el mismo patrón de H-05.
- **ASM-04 / OQ-04** → Confirmed **por medición** (crontab de la VM `30 3 * * *` y log del
  2026-12-17 a las 03:30): `JARVIS_BUCKET` va en la sección de variables vivas de REQ-04.
- **OQ-02** → la comprobación se deja. REQ-07 y NFR-01/NFR-02 se quedan.
- **OQ-03** → manda el código: la plantilla pasa a `6` y `60`. AC-06.1 se cumple por su
  primera vía; no se abre item nuevo.

### ASM-05: «Trackeado por git» es un criterio estable para acotar la comprobación

- **Base:** `scratchpad/` y los ficheros locales no van al repositorio, así que un
  `os.getenv` de un script de pruebas de Hugo no debe hacer fallar la comprobación.
- **Impacto:** acota REQ-07 y evita el falso rojo de RISK-03.
- **Estado:** Unverified — nadie lo ha contradicho, pero no está escrito en ninguna regla
  del proyecto.
- **Resolución:** pendiente.

---

## 6. Trazabilidad y cobertura

- **Cobertura del alcance del brief:** cada punto de brief §5.1 tiene requisito.
  Documentar las 19 que faltan → REQ-01. Completar el «qué pasa si falta» en las 19 que ya
  estaban → REQ-02. Marcar las que no se leen del `.env` → REQ-03. Separar las piezas sin
  mantener → REQ-04. Alinear los valores de ejemplo → REQ-06. La comprobación ejecutable →
  REQ-07. Nombrar las `VITE_*` → REQ-08. Las restricciones de publicidad del repositorio,
  que el brief pone como CON-01/CON-02 → REQ-05.
- **Criterios de éxito del brief:** SC-01 → REQ-01; SC-02 → REQ-02; SC-03 → REQ-07;
  SC-04 → se consigue cumpliendo REQ-01 a REQ-04, y se cierra en la fase Document (no es un
  requisito de comportamiento).
- **Huecos de cobertura:** ninguno dentro del alcance. **Fuera** del alcance queda, a
  propósito, que el `.env` de cada máquina siga incompleto (brief RISK-02): esta feature
  entrega que se pueda **ver**, no que se arregle.
- **Dependencias sin resolver:** ninguna pregunta abierta. OQ-01 a OQ-04 se resolvieron el
  2026-12-17 y ninguna respuesta se apartó del default que ya estaba aplicado, así que
  ningún requisito cambió de contenido. Lo único que entra a Design sin verificar son
  **ASM-01** y **ASM-05** (§5), las dos sobre cómo se acota la comprobación de REQ-07.

---

## 7. Guía de mantenimiento

Se sube la `version` en cada cambio posterior a la primera revisión o aprobación, y
`upstream` sigue apuntando a la versión del brief de la que salen. Cuando cambie la versión
del brief, hay que repasar estos requisitos: confirmarlos actualizando `upstream`, o
revisarlos.

Un cambio en el comportamiento exigido, en el alcance o en los criterios de aceptación tiene
que volver a aprobarse.

### Fuente de verdad

- Este documento es la referencia canónica del comportamiento exigido a la feature.
- `brief.md` dice por qué existe, su resultado deseado y su alcance.
- El diseño dirá cómo se cumplen; nunca los cambia.
- `.sdd/constitution.md` gobierna los principios y restricciones que aplican a toda feature.
