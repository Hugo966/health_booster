---
artifact: brief
feature: F001
status: approved
version: 3
# La 3 (2026-12-18) pasa ASM-03 a Refuted. Era la raíz: el diseño, el plan y los
# requisitos copiaban de aquí, y arreglarlos a ellos sin subir hasta el brief dejaba el
# hecho falso listo para volver a bajar.
upstream: []
approved: 2026-12-17          # aprobado en la versión 1 (H-01). La 2 solo registra las
                              # respuestas del usuario a Q-01..Q-04 en §7 y §8: no cambia el
                              # problema, el alcance, el resultado ni los criterios de éxito.
---

# Brief: Completar `.env.example`

> El problema que motiva la feature, a quién afecta, el resultado que debe conseguir, cómo
> se mide y los límites del cambio. Describe QUÉ hace falta y POR QUÉ, nunca cómo se
> construye.

---

## 1. Problema

**El hecho medido (2026-12-17).** El código Python del proyecto lee **38 variables de
entorno** distintas. `.env.example` documenta **19**. Las otras **19 no aparecen en
ninguna parte de la plantilla**:

| Grupo | Variables sin documentar |
|---|---|
| El keep | `KEEP_DOC_ID` |
| Intervals | `INTERVALS_ESPERA_MAX_S` |
| Respaldo de la memoria | `JARVIS_BUCKET` |
| Servicio de voz (`servidor_voz.py`) | `ELEVENLABS_API_KEY`, `ELEVENLABS_VOICE_ID`, `ELEVENLABS_MODELO`, `ELEVENLABS_MODELO_RAPIDO`, `ELEVENLABS_STABILITY`, `ELEVENLABS_SPEED`, `JARVIS_MULETILLAS`, `JARVIS_XTTS_DIR`, `JARVIS_REF_AUDIO` |
| Escuchador local (sin mantener) | `JARVIS_BACKEND`, `JARVIS_TTS`, `JARVIS_SESION`, `JARVIS_STT` |
| Restos de intentos anteriores de TTS | `JARVIS_TTS_MODELO`, `JARVIS_TTS_SPEED`, `JARVIS_TTS_TEMP` |

La lista se obtuvo buscando `os.getenv` / `os.environ` en los 17 ficheros trackeados que
leen entorno, y comparando esos nombres con las claves de la plantilla. **En ningún
momento se abrió ningún `.env` ni ningún fichero de credenciales.**

**Por qué duele, y no es cosmético.** Una máquina sin `KEEP_DOC_ID` **no da error**:
`entreno_pipeline.leer_keep` elige el documento de Drive si la variable está puesta y, si
no, abre el fichero local `KEEP_TXT`. O sea que el segundo equipo lee un keep viejo de
disco y la hoja se le desincroniza en silencio, exactamente el fallo que PR-001 prohíbe
(«un número equivocado es peor que un error»), cometido en la plantilla de configuración.
Es, además, la **única excepción viva registrada hoy en `constitution.md` §5.2**, y uno de
los huecos abiertos de `architecture.md` §8.

**Dos problemas más que salieron al medir**, y que la plantilla hoy tampoco resuelve:

1. **Hay variables que se leen en procesos que no cargan el `.env`.** Solo cinco ficheros
   llaman a `load_dotenv`. El escuchador (`escucha.py`), `servidor.py` y `servidor_xtts.py`
   **no**, así que sus variables solo surten efecto si están exportadas en el entorno del
   proceso. Documentarlas en el `.env` sin decirlo promete algo que no pasa: se escribe el
   valor, no da error, y no se aplica. Es la misma familia de fallo que el problema de
   partida.
2. **Dos valores de ejemplo ya no cuadran con el código.** La plantilla trae
   `INTERVALS_REINTENTOS=3` y `INTERVALS_ESPERA_S=8`; los valores por defecto del código
   son `6` y `60`. No rompe nada (el `.env` gana), pero quien lea la plantilla para saber
   cómo se comporta el sistema sin tocar nada, lee dos cifras falsas.

**Lo que la plantilla sí hace bien y hay que conservar.** Los bloques de Groq, Ollama y
`JARVIS_USUARIO` no son una lista de nombres: explican qué pasa si falta el valor, por qué
el modelo por defecto es el que es, y qué se degrada. Ese es el nivel que se quiere para
las 19 que faltan, no una lista pelada.

---

## 2. Usuarios y contexto

- **El desarrollador** (`product.md` §3.1): la misma persona en su otro papel. Mantiene el
  sistema en **dos equipos sincronizados solo por git**, más una VM. El `.env` **no viaja
  por git** ni con `./desplegar.sh`, así que cada máquina tiene el suyo y la plantilla es
  el único sitio donde está escrito qué debe contener. Su objetivo relevante aquí: «no
  romper lo que ya funciona» y poder retomar el proyecto meses después sin redescubrir las
  decisiones.
- **El atleta** lo sufre indirectamente: si una máquina lee un keep viejo, lo que ve mal es
  él, en los paneles de carga y de fuerza, sin que nada avise.
- **Quien lea el repositorio** (`product.md` §3.2): desde el 2026-11-19 es público y el
  README está escrito para que lo lean empresas. `.env.example` es lo primero que mira
  quien intenta montarlo, y hoy está incompleta a la vista.

El momento en que el problema aparece es siempre el mismo: **montar o reinstalar el
proyecto en una máquina**, o **añadir una variable nueva** sin acordarse de la plantilla,
que es como se llegó hasta aquí.

---

## 3. Resultado deseado

Quien monte el proyecto en una máquina nueva abre `.env.example` y ve **todas** las
variables que el código lee, y para cada una **qué pasa si la deja en blanco**: si el
proceso no arranca, si hay un valor por defecto (cuál), o si algo se degrada en silencio.
Cuando una variable solo surte efecto exportada en el entorno, la plantilla lo dice, para
que nadie la ponga en el `.env` y dé por hecho que se aplica.

Y el hueco **no vuelve a abrirse**: si alguien añade una lectura de entorno al código sin
documentarla, hay una comprobación ejecutable que falla.

---

## 4. Criterios de éxito

### SC-01: Ninguna variable que el código lee queda fuera de la plantilla

- **Medición:** el conjunto de nombres leídos con `os.getenv` / `os.environ` en los
  ficheros Python trackeados, menos el conjunto de claves declaradas en `.env.example`, es
  vacío.
- **Línea base:** 19 de 38 sin documentar (medido el 2026-12-17).
- **Objetivo:** 0 de 38.

### SC-02: Cada variable dice qué pasa si falta

- **Medición:** inspección. Cada variable de la plantilla lleva, en su línea o en el
  comentario de su bloque, su **carácter** (obligatoria / con valor por defecto / opcional
  que degrada) y la **consecuencia observable** de dejarla vacía.
- **Línea base:** las 19 documentadas lo traen de forma desigual (Groq y `JARVIS_USUARIO`
  lo explican; `SHEET_ID` o `DRIVE_EXCEL_ID` solo dicen qué son).
- **Objetivo:** las 38, sin excepción.

### SC-03: El hueco no se puede volver a abrir sin que se note

- **Medición:** existe una comprobación ejecutable que compara lo que lee el código con lo
  que declara la plantilla y **falla** si sobra algo en el lado del código. Se comprueba
  añadiendo temporalmente un `os.getenv("ZZZ_PRUEBA")` y viendo que falla.
- **Línea base:** no existe; el hueco se detectó a mano en el onboarding de SDD.
- **Objetivo:** existe y pasa en el estado actual del repositorio.

### SC-04: La excepción de la constitución se puede cerrar

- **Medición:** la excepción viva de `constitution.md` §5.2 (PR-001 aplicado a
  `ELEVENLABS_*` y `KEEP_DOC_ID`) y el hueco correspondiente de `architecture.md` §8 ya no
  describen el estado del repositorio.
- **Línea base:** ambas abiertas.
- **Objetivo:** ambas se pueden cerrar en la fase Document.

---

## 5. Alcance

### 5.1 Dentro del alcance

- Documentar en `.env.example` las **19 variables** que el código lee y la plantilla no
  declara, con su carácter y la consecuencia de dejarlas vacías.
- Completar ese mismo dato en las **19 que ya están** y no lo traen.
- Marcar explícitamente las variables que se leen en procesos que **no cargan el `.env`**,
  y las que pertenecen a **piezas sin mantener** (el escuchador) o a **restos de intentos
  anteriores** (`servidor.py`, `servidor_xtts.py`), para que quien monte el proyecto sepa
  que no le hacen falta.
- Alinear los dos valores de ejemplo que ya no cuadran con los defaults del código
  (`INTERVALS_REINTENTOS`, `INTERVALS_ESPERA_S`), o decir cuál es el default real.
- Una **comprobación ejecutable** que falle cuando el código lea una variable que la
  plantilla no declara.
- Nombrar en la plantilla, en una línea, dónde viven las tres variables `VITE_*` del
  frontend (`dashboard/frontend/.env.production`, que sí está trackeado), para que la lista
  esté completa de cara a quien monta el proyecto.

### 5.2 Fuera del alcance (no-goals)

- **Cambiar el comportamiento del código**: ningún valor por defecto, ninguna validación de
  arranque, ningún `raise` nuevo si falta una variable. La plantilla documenta lo que hay.
- **Tocar el `.env` de ninguna máquina**, ni el de la VM. La plantilla no es el `.env`.
- **Declarar las `VITE_*` como claves de `.env.example`**: Vite no lee ese fichero, y
  ponerlas ahí sería prometer un efecto que no ocurre (el mismo fallo del problema 1).
- **Borrar el código muerto** (`servidor.py`, `servidor_xtts.py`, el escuchador). Es
  limpieza, es otro item, y borrarlo aquí mezclaría dos cambios. Va al inbox del roadmap.
- **Montar el lanzador de la suite** que haga correr esta comprobación junto con las demás:
  eso es **RM-02**, el item siguiente. Aquí la comprobación se deja ejecutable a mano.
- **Exportar automáticamente las variables a los procesos que no cargan el `.env`** (que
  `escucha.py` llame a `load_dotenv`, o que `run.sh` exporte). Es un cambio de código y
  arregla el problema de verdad, no solo lo documenta; va al inbox del roadmap.
- **Documentar la infraestructura de despliegue** (`$ZONA`, `$PROYECTO`, `$CUENTA` de
  `desplegar.sh`): son variables internas del script, no configuración de entorno.

---

## 6. Restricciones

### CON-01: No se abre ningún `.env` ni ningún fichero de credenciales

- **Origen:** el repositorio es público desde el 2026-11-19 (`CLAUDE.md`, `product.md`
  §3.2). `.env`, `.env.bak.*` y `health-boost-*.json` contienen claves reales. La lista de
  variables se obtiene del **código**, nunca de un fichero con valores.

### CON-02: Ningún valor real llega a la plantilla

- **Origen:** PR de publicidad del repositorio. Los ejemplos van vacíos o con un valor
  genérico y evidentemente falso (`./health-boost-XXXXXX.json`), como ya hace la plantilla.
  Ni IDs de hoja, ni IDs de documento, ni `voice_id` sacados de un `.env`. El
  `ELEVENLABS_VOICE_ID` que aparezca será el que ya está **en el código** como valor por
  defecto, que es público desde hace meses.

### CON-03: Nada de frameworks para la comprobación

- **Origen:** `constitution.md` EP-003 y PR-008. Un script `test_*.py` en la raíz, con
  `assert`, ejecutable con `./venv/bin/python test_X.py`, y una cabecera que diga qué se
  rompe si falla.

### CON-04: Todo en español

- **Origen:** `CLAUDE.md`, decisión firme. Código, comentarios y plantilla en español; solo
  el mensaje de commit va en inglés.

### CON-05: La plantilla no puede quedarse en una lista de nombres

- **Origen:** `constitution.md` PR-009 («el porqué se escribe donde se va a volver a
  buscar»). El valor de esta plantilla está en los comentarios, no en las claves.

---

## 7. Asunciones

### ASM-01: La fuente de verdad de «qué lee el código» son las lecturas de entorno en Python

- **Base:** los 17 ficheros trackeados que leen entorno lo hacen todos con `os.getenv` o
  `os.environ`, sin indirecciones ni nombres construidos dinámicamente (comprobado el
  2026-12-17). El frontend usa `import.meta.env`, que es otro mecanismo y otro fichero.
- **Default:** la comprobación ejecutable busca esos dos patrones en los ficheros Python
  trackeados.
- **Impacto si es falsa:** una variable leída de otra forma se escaparía de la comprobación
  y el hueco podría reabrirse sin que nadie se entere.
- **Estado:** Unverified (verificable con una lectura del código; hoy no hay contraejemplo).

### ASM-02: Las variables de las piezas sin mantener se documentan igual, en una sección aparte

- **Base:** el item del roadmap dice «las variables que el código ya lee», y el escuchador y
  los dos servidores de TTS viejos siguen en el repositorio y siguen leyéndolas. Pero
  `architecture.md` §8 los da por abandonados, así que mezclarlas con las vivas haría
  parecer obligatorio lo que no lo es.
- **Default:** van en una sección propia, encabezada por una línea que diga que son de
  piezas que hoy no se usan y que **no hace falta rellenarlas**.
- **Impacto si es falsa:** si el usuario prefiere no documentarlas, SC-01 cambia de
  denominador (38 → 29) y la comprobación necesita una lista de exclusiones.
- **Estado:** Confirmed (el usuario, 2026-12-17, OQ-01: sí, en sección aparte).

### ASM-03: `JARVIS_PROVEEDOR` decide qué variables son obligatorias de verdad

- **Base:** se creía que `ANTHROPIC_API_KEY` solo se ejecuta cuando el proveedor es
  `anthropic`. **Es falso**, medido el 2026-12-18: el enrutado rápido la usa en CADA mensaje
  sin mirar `JARVIS_PROVEEDOR` (`main.py:267` → `chat.py:592`).
- **Qué dice la plantilla ahora:** que hace falta siempre, también con `ollama`, y que ahí
  no revienta sino que degrada en silencio — sin muletilla y sin el atajo de las cortas,
  porque un `except` se traga el fallo (`chat.py:626`).
- **Impacto de haberla dado por buena:** no era «precisión en el comentario». Mandaba a
  quien montara el proyecto a no poner una clave que necesita, y el sistema no se queja.
- **Estado:** **Refuted** el 2026-12-18 (H-06). Esta asunción es de donde colgaban las
  copias del diseño, del plan y de los requisitos: las rondas 2 y 3 persiguieron la frase
  en los tres sin subir hasta aquí, y por eso volvía a aparecer.

### ASM-04: El respaldo de la memoria sigue vivo

**Ya no es una asunción: está medido.** El usuario lo comprobó contra la VM el 2026-12-17 —
`respaldar_memoria.py` está en el crontab (`30 3 * * *`) y su log se escribió ese mismo día
a las 03:30. Se conserva el ID y el encabezado porque los IDs no se reutilizan.

- **Base:** la medición de arriba, más que el fichero está trackeado y lee `JARVIS_BUCKET`;
  con la variable vacía no respalda nada y no avisa.
- **Default:** se documenta como variable **viva**, opcional, diciendo que sin ella **no hay
  respaldo de `jarvis.db`** (que es lo que se pierde: las conversaciones).
- **Impacto si es falsa:** ninguno pendiente; la medición lo cierra.
- **Estado:** Confirmed (medición del usuario contra la VM, 2026-12-17, OQ-04).

---

## 8. Preguntas abiertas

**Las cuatro están resueltas** (el usuario, 2026-12-17). Sus respuestas literales están en
`decisions.md` §2, ronda 1. Las cuatro coincidieron con el default propuesto, así que el
alcance de este brief no se movió. Se conservan con su ID y su encabezado porque los IDs no
se reutilizan y porque el porqué de cada una sigue siendo el contexto de Design.

### OQ-01: ¿Las variables de las piezas abandonadas entran en la plantilla?

- **Por qué importa:** son 7 de las 19 que faltan (`JARVIS_BACKEND`, `JARVIS_TTS`,
  `JARVIS_SESION`, `JARVIS_STT`, `JARVIS_TTS_MODELO`, `JARVIS_TTS_SPEED`,
  `JARVIS_TTS_TEMP`). Cambia el alcance y el denominador de SC-01.
- **Default propuesto:** sí, en una sección aparte marcada como «no hace falta rellenar
  nada de esto» (ASM-02). Razón: la plantilla es la lista de lo que el código lee —que es
  justo lo que la comprobación puede verificar sola— y una lista con excepciones a mano se
  desincroniza igual que la de hoy.
- **Estado:** Resolved
- **Resolución:** Sí, con la recomendación — sección aparte cuyo encabezado diga que no hace
  falta rellenar nada de ese bloque. Razón que el usuario hizo suya: una lista con
  excepciones a mano se desincroniza igual que la plantilla de hoy, y lo que se quiere es
  algo que una comprobación pueda verificar sola (2026-12-17, Q-01). Fija AC-01.2 en los 19
  nombres y la forma de REQ-04.

### OQ-02: ¿Se deja la comprobación ejecutable (SC-03), o solo se completa la plantilla?

- **Por qué importa:** es la diferencia entre arreglar el hueco una vez y que no se pueda
  volver a abrir. Son ~20 líneas. El item del roadmap lo apunta en Notes, no en Boundaries,
  y Boundaries dice «Not in: cambiar código» — un `test_*.py` no es código de producto,
  pero es un fichero nuevo.
- **Default propuesto:** sí, se deja. Razón: el hueco se abrió **exactamente** por añadir
  variables sin tocar la plantilla, y EP-003 pide comprobación ejecutable para lo que puede
  fallar sin dar error. Sin ella, esta feature caduca en cuanto se añada la siguiente
  variable.
- **Estado:** Resolved
- **Resolución:** Sí, se deja. «El hueco se abrió exactamente por añadir variables sin tocar
  la plantilla; sin esto la feature caduca con la siguiente variable» (2026-12-17, Q-02).
  REQ-07 y NFR-01/NFR-02 se quedan, y SC-03 sigue en pie.

### OQ-03: ¿Se corrigen los dos valores de ejemplo que no cuadran con el código?

- **Por qué importa:** `INTERVALS_REINTENTOS=3` y `INTERVALS_ESPERA_S=8` contra `6` y `60`
  en el código. Boundaries del item dice «Not in: cambiar valores por defecto», que se
  refiere a los del código; el de la plantilla es documentación.
- **Default propuesto:** alinear la plantilla con el código (3→6, 8→60) y decir en el
  comentario que ese es el default. Razón: una plantilla que miente sobre el
  comportamiento por defecto es el mismo fallo de fondo, en pequeño. **Pero si esos 3 y 8
  son los valores que el usuario quiere de verdad en sus máquinas, lo que hay que cambiar
  es el código, y eso es otro item.**
- **Estado:** Resolved
- **Resolución:** Manda el código. La plantilla pasa a `6` y `60`; el código no se toca y no
  sale item nuevo (2026-12-17, Q-03). Entra en el alcance de esta feature, que es donde ya
  estaba (§5.1). AC-06.1 se cumple por su primera vía, y **no se reescribe**: el texto
  aprobado ya la contemplaba.

### OQ-04: ¿`respaldar_memoria.py` y `JARVIS_BUCKET` siguen en uso?

- **Por qué importa:** decide si `JARVIS_BUCKET` va en la sección viva o en la de piezas sin
  mantener (ASM-04).
- **Default propuesto:** viva. Razón: respalda `jarvis.db`, que no va por git y es el único
  sitio donde están las conversaciones.
- **Estado:** Resolved
- **Resolución:** Sigue en uso, y **medido, no supuesto**: crontab de la VM `30 3 * * *` y
  log escrito el 2026-12-17 a las 03:30 (2026-12-17, Q-04). `JARVIS_BUCKET` va con las
  variables vivas. Cierra ASM-04.

---

## 9. Riesgos

### RISK-01: Un valor real se cuela en la plantilla

- **Probabilidad:** Baja — **Impacto:** Alto
- **Mitigación:** CON-01 y CON-02. Los valores de ejemplo salen del **código** (los
  defaults que ya son públicos) o van vacíos; no se abre ningún `.env`. La revisión de la
  fase Build comprueba clave por clave que ninguna trae algo que parezca una credencial.

### RISK-02: La plantilla completa pero el `.env` de una máquina sigue incompleto

- **Probabilidad:** Alta — **Impacto:** Medio
- **Mitigación:** ninguna dentro de esta feature: es por diseño (no-goal «tocar el `.env`
  de ninguna máquina»). Lo que esta feature entrega es que el problema se pueda **ver**. El
  arreglo activo —que un proceso avise de lo que le falta— es un candidato de roadmap, no
  esto.

### RISK-03: La comprobación ejecutable da un falso rojo

- **Probabilidad:** Media — **Impacto:** Bajo
- **Mitigación:** una variable leída de forma dinámica, o un `os.getenv` dentro de un
  comentario o de un script de scratchpad, haría fallar la comprobación sin que falte nada.
  Se acota a los ficheros Python **trackeados** y se deja en la cabecera del script qué
  hacer cuando eso pase.

---

## 10. Referencias

### REF-01: `.sdd/roadmap.md`, item RM-01

- **Propósito:** el item que esta feature entrega, con su Outcome y sus Boundaries.

### REF-02: `.sdd/constitution.md` — PR-001, PR-008, PR-009, EP-003, §5.2

- **Propósito:** el principio que el hueco incumple, la excepción viva que lo registra, y
  las prácticas que acotan la forma de la comprobación.

### REF-03: `.sdd/architecture.md` §8 (huecos conocidos) y §5 (piezas abandonadas)

- **Propósito:** registra el hueco de `.env.example` y dice cuáles de los módulos que leen
  entorno están abandonados.

### REF-04: El propio código — los 17 ficheros Python trackeados que leen entorno

- **Propósito:** es la fuente de la lista de 38 variables y de qué pasa si falta cada una
  (si es `os.environ[...]`, si hay default, cuál).

### REF-05: `CLAUDE.md`, sección «Convenciones» y «Ficheros que NUNCA van al repo»

- **Propósito:** el idioma, el carácter público del repositorio, y la advertencia de que lo
  que se olvida son las variables **nuevas**.

**Límite de la evidencia:** no se ha verificado qué variables tiene puestas hoy ninguna de
las máquinas ni la VM, porque hacerlo exigiría abrir un `.env` (CON-01). Todo lo que este
brief afirma sobre el comportamiento sale del código, no del estado de ninguna instalación.

---

## 11. Guía de mantenimiento

Este documento debe seguir reflejando la intención acordada de la feature.

Se sube la `version` en cada cambio posterior a la primera revisión o aprobación. Un cambio
en el problema, el alcance, el resultado deseado o los criterios de éxito tiene que volver a
aprobarse. Todo artefacto que liste una versión anterior en su `upstream` queda obsoleto y
hay que repasarlo.

Los IDs no se reutilizan. Un item que deja de aplicar conserva su encabezado, marcado
`[withdrawn]`.

### Fuente de verdad

- Este documento es la referencia canónica de por qué existe la feature y qué debe
  conseguir.
- `requirements.md` define el comportamiento observable exacto que lo entrega.
- `.sdd/roadmap.md` tiene el item que entrega (RM-01) y los items que recogen lo que este
  brief deja fuera.
- `.sdd/product.md`, `.sdd/constitution.md` y `.sdd/stack.yaml` describen el producto, los
  principios y las tecnologías.
- `decisions.md` tiene las preguntas, respuestas y aprobaciones detrás de este brief.
