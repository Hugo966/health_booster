---
artifact: decisions
feature: F001
---

# Decisiones: Completar `.env.example`

> Registro de todo lo que se preguntó, se contestó y se decidió sobre la feature. Es
> append-only: se añaden entradas, nunca se reescriben. Apunta a los artefactos por ID y
> versión, y nunca duplica su contenido.

---

## 1. Decisiones del usuario

### H-01: ¿Aprueba el brief de la feature (`brief.md@1`)?

- **Planteada en:** Define / aprobación del brief
- **Afecta a:** `brief.md@1`
- **Bloquea:** la aprobación de los requisitos y el paso a Design. Los requisitos ya están
  escritos sobre `brief.md@1`, así que un cambio en el brief los deja obsoletos.
- **Contexto:** el brief recoge el item RM-01 del roadmap y añade dos problemas que
  aparecieron al medir el hueco: variables que se leen en procesos que **no cargan el
  `.env`** (prometer que ponerlas ahí funciona sería un fallo silencioso nuevo) y dos
  valores de ejemplo que ya no cuadran con los defaults del código. Detalle en `brief.md`
  §1, y el alcance en §5.
- **Opciones:** aprobar / aprobar con cambios / replantear
- **Recomendación (no vinculante):** aprobar, respondiendo de paso las cuatro preguntas
  abiertas (OQ-01 a OQ-04 del brief). Las cuatro llevan default propuesto, así que un
  «adelante con lo recomendado» también vale.
- **Estado:** Decided
- **Respuesta:** «Adelante, apruebo los dos»
- **Decidida el:** 2026-12-17
- **Nota de la aprobación:** aprobó `brief.md@1`. El brief se subió después a `@2` para
  registrar en sus campos las respuestas que él mismo dio a Q-01..Q-04 (secciones §7 y §8);
  no cambia el problema, el alcance, el resultado deseado ni los criterios de éxito, así que
  no requiere volver a aprobarse (`sdd-methodology`, gestión del cambio §9.2).

### H-02: ¿Aprueba los requisitos de la feature (`requirements.md@1`)?

- **Planteada en:** Define / aprobación de los requisitos
- **Afecta a:** `requirements.md@1`, construido sobre `brief.md@1`
- **Bloquea:** el paso a Design.
- **Contexto:** ocho requisitos funcionales (REQ-01 a REQ-08) y cinco no funcionales
  (NFR-01 a NFR-05). Los que codifican una decisión suya son **REQ-04** (separar las
  variables de las piezas abandonadas, OQ-01), **REQ-06** (alinear los valores de ejemplo de
  Intervals con el código, OQ-03) y **REQ-07** (dejar una comprobación ejecutable, OQ-02).
- **Opciones:** aprobar / aprobar con cambios / replantear
- **Recomendación (no vinculante):** aprobar. Si dice que no a la comprobación ejecutable
  (OQ-02), REQ-07 y NFR-01/NFR-02 se retiran y el resto se queda igual.
- **Estado:** Decided
- **Respuesta:** «Adelante, apruebo los dos»
- **Decidida el:** 2026-12-17
- **Nota de la aprobación:** aprobó `requirements.md@1`. Los requisitos se subieron después a
  `@2` para quitar los condicionales que sus propias respuestas resolvieron (el «depende de
  OQ-01» de AC-01.2 y el «depende de OQ-02» de REQ-07) y para apuntar a `brief.md@2`.
  **Ningún requisito, criterio de aceptación ni NFR cambia de contenido**: las cuatro
  respuestas coincidieron con el default que ya estaba aplicado. No requiere volver a
  aprobarse (§9.2).

### H-03: ¿Aprueba el diseño de la feature (`design.md@4`)?

- **Planteada en:** Design / aprobación del diseño
- **Afecta a:** `design.md@4`, construido sobre `brief.md@2` y `requirements.md@2`
- **Bloquea:** el paso a Build. `plan.md@4` ya está escrito y comprobado sobre este diseño, así
  que un cambio de enfoque lo deja obsoleto.
- **Contexto:** dos ficheros y nada más — `.env.example` reorganizado en seis bloques con las
  38 variables y su «qué pasa si falta», y `test_entorno.py`, un script de ~35 líneas que
  compara lo que lee el código con lo que declara la plantilla. Tres tareas en serie.
  **Ninguna puerta de un solo sentido**: todo se revierte borrando dos ficheros. Lo que el
  diseño decidió por su cuenta está en `design.md@4` §9.1 (D-01 a D-08) y en §3 de este
  registro.
- **Lo que conviene que mire antes de decir que sí:**
  1. **El orden nuevo de la plantilla** (§3, C-01): se reordena por «lo que tienes que hacer
     con cada variable» en vez de por servicio, para que lo mínimo para arrancar se lea de un
     vistazo. Es el cambio más visible y el único cuestión de gusto.
  2. **Que su `.env` NO se toca.** Pero la plantilla nueva declara 19 claves más, así que si
     algún día la copia encima de su `.env`, ojo: **vaciar una clave no es lo mismo que
     quitarla** (§5.4).
  3. **OQ-05**, lo único abierto: si quiere que la decisión D-02 sea el **ADR-0001** del
     proyecto. No bloquea nada y se puede contestar después.
- **Opciones:** aprobar / aprobar con cambios / replantear el enfoque
- **Recomendación (no vinculante):** aprobar. El diseño pasó **tres rondas** de revisión
  independiente (10 → 5 → 0 hallazgos bloqueantes) y la última lo aprobó; los 17 hallazgos
  eran ciertos y ninguno se rechazó.
- **Estado:** Decided
- **Respuesta:** «Apruebo, a Build»
- **Decidida el:** 2026-12-17
- **Nota de la aprobación:** aprobó `design.md@4` tal como estaba, sin pedir cambios, así que
  `plan.md@4` sigue siendo válido (está construido sobre esa misma versión). El `status` del
  diseño pasó a `approved` al recogerla. La respuesta llegó a través de quien orquesta las
  fases, no directamente a este agente. **OQ-05 sigue abierta** y no bloqueó nada.

### H-04: ¿`JARVIS_SESION` se deja vacía en la plantilla? (información, no decisión)

- **Planteada en:** Design / §5.2 y D-08
- **Afecta a:** `design.md@4` §5.2, `plan.md@4` T-02
- **Bloquea:** nada. Va decidido y Build puede seguir.
- **Contexto:** el valor por defecto de esa variable en el código es el **nombre de pila del
  autor**, y el repositorio es público. El diseño deja la clave vacía y remite a `escucha.py`
  en vez de reproducirlo: REQ-05 (Must, «ningún dato identificable») manda sobre NFR-05
  (Should, «se lee sin abrir un `.py`»). Es de un bloque que nadie tiene que rellenar.
- **Opciones:** dejarlo así / escribir el valor igualmente (ya es público desde hace meses)
- **Recomendación (no vinculante):** dejarlo así.
- **Estado:** Decided
- **Respuesta:** «Déjalo, ya es público»
- **Decidida el:** 2026-12-17
- **Nota de alcance, importante porque la pregunta que contestó no era exactamente esta:** se
  le preguntó por el **código** —si se tocaba el `os.environ.get("JARVIS_SESION", "hugo")` de
  `escucha.py:60`— y contestó que no. De ahí salen las dos mitades: el código **no se toca**
  (y además NFR-03 ya lo prohibía en esta feature), y la plantilla **no reproduce** ese valor,
  que es lo que H-04 preguntaba y lo que ya recomendaba el diseño (D-08). O sea que
  `JARVIS_SESION` va **vacía** en el bloque 6, con el comentario que remite a `escucha.py` y
  que dice qué pasa con la cadena vacía. «Ya es público» explica por qué el código se queda,
  no autoriza a copiarlo a un fichero nuevo: REQ-05 (Must) sigue mandando.

### H-05: ¿Se corrige también la justificación de REQ-08, que está aprobada y dice algo falso?

- **Planteada en:** Verify / revisión de la feature, R1-01 y R1-04
- **Afecta a:** `requirements.md@2` REQ-08 (su justificación), `.env.example:22-24`
- **Bloquea:** no el arreglo de la plantilla, que se hace igual. Sí la decisión de si los
  requisitos se quedan diciendo algo que no es cierto.
- **Contexto:** la plantilla dice que las **tres** `VITE_*` viven en
  `dashboard/frontend/.env.production`. Ese fichero declara dos; `VITE_JARVIS_PROVEEDOR` no
  está, y no puede estar con ese efecto, porque es un override de desarrollo
  (`chat.ts:27-29`) y ese fichero solo lo lee `npm run build`. La frase falsa está en **dos
  sitios**: la plantilla y la justificación de REQ-08 en `requirements.md@2`. La plantilla la
  arregla una tarea de arreglo en Design. Los requisitos están **aprobados**, así que
  cambiarlos es de Define y lo aprueba el usuario.
- **Opciones:** (a) corregir los dos, para que requisito y plantilla digan lo mismo y cierto;
  (b) corregir solo la plantilla y dejar el requisito como está, asumiendo que su
  justificación miente.
- **Recomendación (no vinculante):** (a). Es una frase, y dejar la justificación mintiendo
  significa que el próximo que lea el requisito para repasar la plantilla la volverá a
  escribir mal.
- **Estado:** Open
- **Respuesta:** —

---

## 2. Preguntas de Discover

### Ronda 1

Las cuatro preguntas de esta ronda se plantearon **sin poder hablar con el usuario**: esta
sesión de Define la ejecutó un subagente sin canal con él, así que se registran con su
respuesta recomendada y el brief y los requisitos se escribieron **con esa recomendación
aplicada**, marcada como pregunta abierta (brief §8). Las respuestas del usuario se rellenan
cuando conteste.

#### Q-01: ¿Las variables de las piezas abandonadas entran en la plantilla?

- **Por qué importa:** son 7 de las 19 que faltan (`JARVIS_BACKEND`, `JARVIS_TTS`,
  `JARVIS_SESION`, `JARVIS_STT`, `JARVIS_TTS_MODELO`, `JARVIS_TTS_SPEED`,
  `JARVIS_TTS_TEMP`), del escuchador local y de los dos servidores de TTS que
  `architecture.md` §5 da por restos de intentos anteriores. Cambia AC-01.2 (19 nombres o
  12) y la forma de REQ-04.
- **Recomendada:** sí, en una sección aparte que diga que no hace falta rellenar nada de ese
  bloque. Razón: la plantilla es la lista de lo que el código lee, que es justo lo que una
  comprobación puede verificar sola; una lista con excepciones a mano se desincroniza igual
  que la de hoy.
- **Respuesta:** «Documentar las variables de las piezas abandonadas: SÍ, con tu
  recomendación — sección aparte cuyo encabezado diga que no hace falta rellenar nada de ese
  bloque. Razón aceptada: una lista con excepciones a mano se desincroniza igual que la
  plantilla de hoy, y lo que queremos es algo que una comprobación pueda verificar sola.»
- **Contestada el:** 2026-12-17

#### Q-02: ¿Se deja una comprobación ejecutable que impida que el hueco vuelva?

- **Por qué importa:** es la diferencia entre arreglarlo una vez y que no se pueda volver a
  abrir. El item lo apunta en Notes, no en Boundaries, y Boundaries dice «Not in: cambiar
  código». Un `test_*.py` no es código de producto, pero es un fichero nuevo. Decide si
  REQ-07 existe.
- **Recomendada:** sí. Razón: el hueco se abrió **exactamente** por añadir variables sin
  tocar la plantilla, y EP-003 pide comprobación ejecutable para lo que puede fallar sin dar
  error. Son ~20 líneas y sin ella la feature caduca con la siguiente variable que se añada.
- **Respuesta:** «Dejar la comprobación ejecutable: SÍ. El hueco se abrió exactamente por
  añadir variables sin tocar la plantilla; sin esto la feature caduca con la siguiente
  variable. REQ-07 se queda.»
- **Contestada el:** 2026-12-17

#### Q-03: ¿Se corrigen los valores de ejemplo que ya no cuadran con el código?

- **Por qué importa:** la plantilla trae `INTERVALS_REINTENTOS=3` e `INTERVALS_ESPERA_S=8`;
  el código usa `6` y `60`. Boundaries dice «Not in: cambiar valores por defecto», que se
  refiere a los del código. Decide REQ-06.
- **Recomendada:** alinear la plantilla con el código y decir en el comentario que ese es el
  default. Razón: una plantilla que miente sobre el comportamiento por defecto es el mismo
  fallo de fondo, en pequeño. **Si esos 3 y 8 son los valores que él quiere de verdad, lo
  que hay que cambiar es el código, y eso es otro item.**
- **Respuesta:** «Manda el código: corrijo la plantilla.» Y, ampliando: «`INTERVALS_REINTENTOS`
  e `INTERVALS_ESPERA_S`: manda el CÓDIGO. La plantilla pasa a `6` y `60`. No se toca el
  código, no sale item nuevo. Entra en el alcance de esta feature.»
- **Contestada el:** 2026-12-17
- **Efecto:** cierra la rama alternativa que AC-06.1 dejaba abierta («coinciden, **o** el
  comentario dice cuál es el default y por qué el ejemplo es otro»). El criterio se cumple
  ahora por la primera vía: los valores de la plantilla pasan a `6` y `60`. **No se reescribe
  AC-06.1**: el texto aprobado ya permitía esta salida, y tocarlo sería cambiar un criterio
  de aceptación después de aprobado.

#### Q-04: ¿`respaldar_memoria.py` y su `JARVIS_BUCKET` siguen en uso?

- **Por qué importa:** decide si `JARVIS_BUCKET` va en la sección de variables vivas o en la
  de piezas sin mantener (REQ-04). Es la única de las 19 cuyo estado no se puede deducir de
  `architecture.md`.
- **Recomendada:** viva, opcional. Razón: respalda `jarvis.db`, que no va por git y es el
  único sitio donde están las conversaciones; sin la variable no respalda nada y no avisa.
- **Respuesta:** «`respaldar_memoria.py` SIGUE EN USO — resuelta con datos, no con una
  asunción. Lo comprobé yo contra la VM: está en el crontab (`30 3 * * *`) y su log se
  escribió hoy a las 03:30. Así que `JARVIS_BUCKET` va con las **vivas**, no con las
  abandonadas.»
- **Contestada el:** 2026-12-17
- **Efecto:** ASM-04 del brief deja de ser una asunción. Pasa a `Confirmed` **citando la
  medición**: entrada de crontab `30 3 * * *` en la VM y log escrito el 2026-12-17 a las
  03:30. `JARVIS_BUCKET` va en la sección de variables vivas de la plantilla (REQ-04), no en
  la de piezas sin mantener. Es la aplicación de PR-006: se midió en vez de suponerlo.

---

## 3. Decidido sobre la marcha

| Fecha | Decisión | Por qué | Refs |
|---|---|---|---|
| 2026-12-17 | La feature es `F001`, carpeta `specs/001-env-example-completo/`. | Es la primera del proyecto; no hay ninguna carpeta en `specs/` ni ninguna rama `feature/*`, así que el 001 está libre. | `state.yaml` |
| 2026-12-17 | **No se creó el espacio de trabajo** (`feature/001-env-example-completo`, EP-001) ni se guardó ninguna versión en los checkpoints. | La sesión que encargó esta fase lo prohibió explícitamente: Define solo escribe especificación, sin ramas ni commits. Es una desviación consciente de los checkpoints de la metodología (`sdd-methodology`, artefactos §7.2). **Build tiene que crear la rama antes de tocar nada**, y los ficheros de `specs/001-*` están hoy sin commitear en `main`. | EP-001, `state.yaml` |
| 2026-12-17 | La lista de las 38 variables salió de buscar `os.getenv` / `os.environ` en los 17 ficheros `.py` trackeados que leen entorno. **No se abrió ningún `.env` ni ningún `health-boost-*.json`.** | El repositorio es público y esos ficheros tienen claves reales. Lo que la feature necesita es qué variables lee el código, no sus valores. | `brief.md@1` §1 y CON-01 |
| 2026-12-17 | Las tres `VITE_*` del frontend **no** se declaran como claves de `.env.example`, solo se nombran en un comentario. | Vite no lee ese fichero; declararlas prometería un efecto que no ocurre, que es el mismo fallo que la feature arregla. Y ya tienen su sitio trackeado en `dashboard/frontend/.env.production`. | `REQ-08` |
| 2026-12-17 | Las 7 variables de procesos que no llaman a `load_dotenv` se marcan en vez de dejarse implícitas. | Solo 5 de los 17 ficheros cargan el `.env`. Declarar las demás sin avisar introduciría un fallo silencioso nuevo mientras se arregla el viejo (PR-001). | `REQ-03` |
| 2026-12-17 | Las cualidades de seguridad y privacidad se expresan como requisito funcional (REQ-05), no como NFR. | Aquí son comportamiento observable del fichero («qué dice la plantilla»), no una propiedad medible del sistema. | `requirements.md@1` §3 |
| 2026-12-17 | No se tocó el roadmap. | Las dos ideas que salieron del alcance (borrar el código muerto; hacer que los procesos sin `load_dotenv` lo carguen) son candidatas del inbox, pero cambiar el roadmap sin el espacio de trabajo de la feature lo metería directo en `main`. Quedan apuntadas aquí y en `brief.md` §5.2 hasta que haya rama. | `brief.md@1` §5.2 |
| 2026-12-17 | Al cerrar Define, `brief.md` pasa a `@2` y `requirements.md` a `@2`, los dos con `status: approved`. | Lo aprobado fue `@1`. El `@2` solo registra en los campos de los artefactos las respuestas que él dio a Q-01..Q-04 y quita los condicionales que esas respuestas resolvieron. Ninguna respuesta se apartó del default ya aplicado, así que ni el alcance ni ningún criterio de aceptación cambian de contenido: es un arreglo dentro de lo aprobado (§9.2) y no vuelve a aprobación. | `brief.md@2`, `requirements.md@2`, H-01, H-02 |
| 2026-12-17 | AC-06.1 se deja **tal cual se aprobó**, aunque Q-03 haya cerrado una de sus dos salidas. | El texto aprobado ya contemplaba «los valores coinciden» como forma válida de cumplirlo, que es justo la que eligió. Reescribirlo para quitar la otra rama sería cambiar un criterio de aceptación después de aprobado, y obligaría a volver a aprobarlo para no ganar nada. | `REQ-06`, Q-03 |
| 2026-12-17 | ASM-04 pasa de `Unverified` a `Confirmed` por medición, no por acuerdo. | Él comprobó el crontab de la VM (`30 3 * * *`) y el log del 2026-12-17 a las 03:30. PR-006: medir antes que adivinar. Una asunción confirmada con evidencia deja de ser un riesgo que Design tenga que cargar. | `brief.md@2` ASM-04, Q-04 |
| 2026-12-17 | **D-01** Los nombres se extraen con una expresión regular sobre literales, no con `ast`. | Medido: hoy no hay ni una aparición de `os.getenv`/`os.environ` dentro de un comentario o docstring en los `.py` trackeados, así que la ventaja de `ast` es hipotética y cuesta el triple de líneas (PR-008). Y cuando la regex se equivoca, se equivoca hacia el ROJO: un rojo falso es un error que se ve, un verde falso es el «número equivocado» que PR-001 prohíbe. | `design.md@1` §9.1 |
| 2026-12-17 | **D-02** La comprobación mira los ficheros que lista `git ls-files '*.py'`. **Resuelve ASM-05.** | Dos medidas y un principio. (1) `venv/` tiene **4.852** ficheros `.py`: barrer el árbol sería ruido puro, y la salida —una lista de exclusiones a mano— es el mecanismo que se desincroniza. (2) La base que ASM-05 traía escrita es FALSA: `scratchpad/` **no** está en `.gitignore`, así que incluir lo no trackeado reabriría el rojo falso de RISK-03. (3) La base buena: el fallo que la feature previene es que dos máquinas se comporten distinto, y el único canal entre ellas es git — lo que git no lleva no puede causarlo. La frontera del problema ES git. | `design.md@1` §9.1 y §10, ASM-05, RISK-03 |
| 2026-12-17 | **D-03** La plantilla se reordena por **lo que el lector tiene que hacer** (6 bloques), no por servicio. | El orden de hoy no contesta a AC-04.2: las cuatro obligatorias están repartidas en dos bloques con opcionales en medio. La alternativa —dejar el orden por servicio y poner una lista de «lo mínimo» en la cabecera— sería una segunda copia de lo mismo en el mismo fichero, que es el defecto que `CLAUDE.md` tiene hoy con su propia lista corta de variables. Los tres bloques que ya explican bien su porqué (Groq, Ollama, `JARVIS_USUARIO`) se MUEVEN, no se reescriben (AC-02.4). | `design.md@1` §9.1, C-01 |
| 2026-12-17 | **D-04** No se escribe ningún ADR en esta feature. | La candidata era D-02, que sienta precedente (`constitution.md` §5.1.5). No se escribe porque `docs/adr/` no existe y abrirlo con «qué lista de ficheros lee un script de pruebas» pone un listón muy bajo al primer ADR del proyecto; porque la decisión se revierte cambiando una línea; y porque ya está escrita con su medición en `design.md` §9.1 y aquí, que es donde se va a volver a buscar (PR-009). **Queda como OQ-05 por si el usuario prefiere lo contrario**: escribirlo no cambia ni una línea del diseño. | `design.md@1` §9.1 D-04, OQ-05 |
| 2026-12-17 | **D-05** El script se llama `test_entorno.py` y va en la raíz. | EP-003 pide `test_*.py` en la raíz, y los siete que ya hay llevan nombre español (`test_cafeina`, `test_meteo`…). `test_env_example.py` quedaría medio en inglés (NFR-04). | `design.md@1` C-02 |
| 2026-12-17 | **D-06** La plantilla se escribe en DOS tareas (T-01 las 31 vivas, T-02 las 7 del bloque 6) en vez de una. | RISK-01: 38 claves en un solo diff es donde se escapa un valor real. Dos tareas = dos revisiones clave por clave. No es por tamaño, es por dónde se mira. | `design.md@1` §11, RISK-01 |
| 2026-12-17 | **D-07** T-03 (la comprobación) va DETRÁS de la plantilla, no delante. | Integrada antes, entraría roja en la suite y Build tendría que deshacer la integración. Que habría fallado con la plantilla de antes (AC-07.3) se demuestra dentro de T-03 contra la plantilla sacada del histórico de git. | `design.md@1` §11 |
| 2026-12-17 | **D-08** El default de `JARVIS_SESION` **no** se reproduce en la plantilla: se deja vacía y se remite a `escucha.py`. | Su default en el código es el nombre de pila del autor. REQ-05 (Must, «ningún dato identificable») manda sobre NFR-05 (Should, «se lee sin abrir un `.py`»), y es la convención de `CLAUDE.md`. Es de un bloque que nadie tiene que rellenar, así que no cuesta nada. | `design.md@1` §5.2, REQ-05 |
| 2026-12-17 | **ASM-01 pasa a Confirmed por medición**, no por acuerdo. | Se buscó en los `.py` trackeados cualquier `os.getenv`/`os.environ` cuyo argumento no fuera un literal en mayúsculas: **cero resultados**. Las 45 lecturas usan nombre literal. Era la asunción con más consecuencia de la feature (un verde falso silencioso); confirmada, Design ya no la carga. | `design.md@1` §1.3 y §10, ASM-01 |
| 2026-12-17 | **ASM-06 nueva**: una clave vacía se comporta igual que una clave ausente. | Hacía falta para poder prometer en IF-01 que copiar la plantilla completa no cambia el comportamiento de un `.env` al que se le añaden claves vacías. Comprobado sobre las 45 lecturas: ninguna variable da un significado propio al valor vacío. | `design.md@1` §10, IF-01 |
| 2026-12-17 | El matiz de `entreno_pipeline.py` se escribe como **precisión**, no como advertencia de exportación. | Es un punto de entrada documentado (`architecture.md` §10.3) y no llama a `load_dotenv`, así que la letra de REQ-03 le apuntaría; pero AC-03.3 prohíbe expresamente la advertencia en las variables del pipeline, y el pipeline real se arranca con `status_pipeline.py`, que sí lo carga. La plantilla lo dice en una línea sin llamarlo advertencia: cumple los dos. | `design.md@1` §5.3, REQ-03, AC-03.3 |
| 2026-12-17 | **Corrige la fila de arriba sobre ASM-06** (append-only: la anterior no se toca). ASM-06 es **FALSA** y pasa a `Rejected`. | La ronda 1 de la revisión del diseño (R1-02) lo midió: el default de `os.getenv` solo entra cuando la variable **no existe**, así que con `X=` vacía devuelve `""`. Solo en **14** de las 38 da igual vaciar que quitar; en las otras 24 no, y nueve revientan al importar el módulo. La ronda 2 (R2-01) corrigió además la FORMA de la regla: se enumera la lista cerrada de las 14 que sí se pueden vaciar, no la de las malas, porque una lista de malas deja sin obligación lo que se olvide — y se habían olvidado once. | `design.md@3` §5.4 y ASM-06, `reviews/design-1.md` R1-02, `reviews/design-2.md` R2-01 |
| 2026-12-17 | Las dos rondas de revisión del diseño y lo que cambiaron. | Ronda 1: 4 bloqueantes y 6 menores, los diez ciertos, ninguno rechazado. Ronda 2: 1 bloqueante y 4 menores, convergiendo. Lo que de verdad salvaron: que la plantilla nueva habría podido publicar `ELEVENLABS_STABILITY=` vacía y dejar sin arrancar el servicio de voz de quien la copiara; que `test_entorno.py` habría nacido en rojo escaneándose a sí mismo; que `KEEP_TXT` habría estrenado un default que no existe; y que las 7 claves del bloque 6 se quedaban sin criterio de REQ-02 ni de REQ-05. | `reviews/design-1.md`, `reviews/design-1-answers.md`, `reviews/design-2.md`, `reviews/design-2-answers.md` |
| 2026-12-17 | **Precisa la fila de arriba** (append-only): de las nueve que revientan con la clave vacía, **ocho** lo hacen al importar el módulo; `JARVIS_PROVEEDOR` no. | La ronda 3 de la revisión (R3-01) lo midió: `proveedor.py:343` está dentro de `obtener()` y `main.py:75` dentro del manejador de arranque, que solo compara. Con la clave vacía el backend **arranca**, se salta el precalentado del modelo **sin decir nada** y el `ValueError` sale en el primer mensaje. Importa porque el comentario de la plantilla tiene que decir lo que pasa de verdad, no algo parecido. | `design.md@4` §5.4 e IF-01, `reviews/design-3.md` R3-01 |
| 2026-12-17 | **Línea base de Build: cero fallos conocidos.** Las 8 pruebas del proyecto (`test_cafeina`, `test_entreno`, `test_formularios`, `test_memoria`, `test_meteo`, `test_panorama`, `test_vocabulario` y `test_vad.cjs`) y el build del frontend pasan antes de tocar nada. | Es lo que permite juzgar cada tarea solo por lo que ella cambia: sin fallos previos, cualquier rojo que aparezca es de esta feature y la integración se deshace. | `state.yaml` `known-failures`, `stack.yaml` `commands.test` |
| 2026-12-17 | **Las tres tareas se construyen en la rama de la feature, sin espacio propio por tarea.** | No es una desviación: es lo que dice EP-001 desde que el usuario lo decidió el 2026-12-17 («una rama por feature, nada más»; ni rama ni worktree por tarea). La trazabilidad de la tarea la da el `F001/T-0n` en el cuerpo del commit, no una rama. Consecuencia práctica: las tareas van en serie de verdad, porque comparten directorio de trabajo — y el plan ya las tenía en serie. | EP-001, `plan.md@4` §2 |
| 2026-12-17 | El primer commit de la rama lleva los ficheros de `specs/001-env-example-completo/`, que venían sin commitear de Define y Design. | Lo pidió el usuario a través de quien orquesta las fases. Define y Design tenían prohibido commitear, así que la especificación entera (brief, requisitos, diseño, plan, revisiones y los dos registros) entra de una vez al abrirse Build, antes de tocar ningún fichero del producto. | EP-001, `state.yaml` |
| 2026-12-17 | Los ficheros de `specs/` se commitean **sin tocarlos**, aunque cinco líneas suyas citen el nombre de pila del autor. | Se comprobó antes de commitear, porque el repositorio es público (NC-002). Cuatro de las cinco son **citas literales de `escucha.py:60`**, que ya está publicado desde el 2026-11-19 y que el usuario acaba de decidir que se queda («Déjalo, ya es público», H-04); la quinta (`requirements.md` §4) le nombra como autor, que es lo que `CLAUDE.md` permite expresamente en documentación interna. Commitear esto **no publica nada nuevo** —el repositorio cuelga de su cuenta y los commits llevan su nombre—, y editar un artefacto aprobado no le toca a Build. Cero valores reales de ninguna clave: la búsqueda de patrones de credencial sale vacía. | NC-002, H-04, D-08, `CLAUDE.md` §Convenciones |
| 2026-12-17 | **T-01, decidido por su implementación:** la frase «vaciar no es lo mismo que quitar» va **una vez en la leyenda** del carácter `[=]`, y **además explícita en el comentario** de las que revientan. | Razón que dio: repetirla en las 24 claves que la exigen tapa lo que sí es específico de cada una. `design.md@4` §5.4 dice «su comentario dice que vaciarla no es lo mismo que quitarla», así que es una interpretación de esa obligación, no un salto. Queda apuntado aquí porque es el punto que la propia implementación señaló como el más discutible, y lo juzga la revisión de la tarea, no Build. | `design.md@4` §5.4, T-01 |
| 2026-12-17 | **T-01:** se quitaron dos afirmaciones que la plantilla había estrenado sobre dónde se saca la clave de Intervals y qué forma tiene el ID de atleta. | No están ni en el código ni en `design.md` §5.2, y el plan prohíbe suponer lo que no esté en esa tabla. Se cambiaron por lo que sí se ve en el código (la ruta `/athlete/<ID>/wellness`). | `plan.md@4` §Convenciones, AC-05.2 |
| 2026-12-17 | **T-01:** el modelo de portátil que nombra el comentario de Ollama se **restauró** tal cual tras haberlo generalizado. | AC-02.4 dice que los tres bloques bien explicados se mueven sin reescribirse, y ese texto ya está publicado. Generalizarlo era una mejora no pedida dentro de un criterio que prohíbe tocarlo. | AC-02.4 |
| 2026-12-17 | **T-01:** tres comentarios que iban al lado de su clave pasan a línea propia. | Con el carácter delante ya no caben en la línea. El contenido va entero. | NFR-05 |
| 2026-12-17 | **La revisión de T-01 (R1-02) encontró una infracción de NC-002 que ya estaba ahí: el comentario de Ollama nombra marca y modelo del portátil.** Se deja como está, por escrito, y se le pregunta al usuario. | Es cierta —NC-002 prohíbe lo que identifique cuál de los dos equipos es cuál— y AC-02.4 no la protege, porque permite «corregir». Pero es **anterior a la feature y está publicada desde el 2026-11-19**, así que quitarla ahora no la despublica; no es el entregable de T-01; y es la misma forma de pregunta que él acaba de contestar sobre `escucha.py:60` («Déjalo, ya es público», H-04). Build no la arregla de tapadillo ni se la calla. | NC-002, AC-02.4, H-04, `reviews/task-T-01-r1-answers.md` |
| 2026-12-17 | **T-02, decidido por su implementación:** `JARVIS_SESION` lleva el carácter `[=]` como las otras seis, pero su comentario **no dice cuál es el default**. | El punto 6 de T-02 en `plan.md` admitía dos lecturas y se resolvió por `design.md@4` §5.2, que prescribe el carácter y la redacción. Hay una tensión real y asumida: AC-02.1 pide que una `[=]` diga cuál es su default, y D-08 lo prohíbe aquí porque ese default es un nombre de pila (REQ-05 Must > NFR-05 Should). El comentario deja escrito que el hueco es deliberado, para que nadie lo «complete» creyendo que falta un dato. | D-08, AC-02.1, REQ-05, H-04 |
| 2026-12-17 | **T-02:** la nota de «vaciar no es quitar» del bloque 6 está redactada sobre **exportar en el entorno**, no sobre el `.env`. | La cabecera del bloque acaba de decir que lo que se escriba ahí no surte efecto, porque esos procesos no cargan el `.env` (AC-03.1): hablar de «una clave vacía aquí» se contradiría con ella. | AC-03.1, `design.md@4` §5.4 |
| 2026-12-17 | **T-02:** el comentario de `JARVIS_SESION` añade que la sesión tiene que coincidir con la que usa el navegador. | Sale del propio comentario de `escucha.py:57-59`. Sin eso, «nombre de sesión» no dice por qué importa, y no reproduce ningún valor. | NFR-05 |
| 2026-12-17 | **Medido al acabar T-02:** hoy `declaradas − leídas` también es vacío, no solo `leídas − declaradas`. | O sea que la invariante inversa que `design.md` §5.1 decide **no** comprobar se cumple de hecho ahora mismo. No cambia la decisión —se dejó fuera para que el bloque 6 no empiece a fallar el día que se borre ese código muerto—, pero conviene que conste medido. | `design.md@4` §5.1, `requirements.md@2` §4 |
| 2026-12-17 | **T-03, decidido por su implementación:** los dos `assert` sobre textos de mentira van **antes** del de cordura y del de verdad, no al final como los numera `plan.md`. | Razón que dio: validan las dos funciones puras de las que dependen los otros dos, así que si el patrón se rompiera lo que debe saltar primero es «el patrón está roto», no un recuento que ya nació vacío. El único orden que el plan exige explícitamente —cordura antes que verdad— se respeta. Es una reordenación, no un cambio de contenido. | `plan.md@4` T-03 punto 6 |
| 2026-12-17 | **T-03:** el script se excluye a sí mismo comparando la **ruta resuelta**, no el nombre del fichero. | Misma línea y mismo efecto hoy, y no se llevaría por delante un hipotético `test_entorno.py` en otra carpeta. El diseño decía «el fichero cuyo nombre es el suyo»; la intención se cumple igual. | `design.md@4` C-02 punto 1 |
| 2026-12-17 | **T-03:** el `assert` de `declaradas` prueba además que una línea **sangrada** no cuenta como declarada. | No lo pedía el plan, pero «al principio de línea» es media definición de «declarada» en los requisitos y costaba cero. | `requirements.md@2`, IF-01 |
| 2026-12-17 | **T-03:** el script no tiene `main()`; todo va a nivel de módulo. | Es el patrón de los siete `test_*.py` que ya existen, y permite verificar criterios importándolo sin tocarlo. | EP-003, NFR-04 |
| 2026-12-17 | **T-03:** el anclaje de rutas se verificó EJECUTANDO, no por inspección. | Lanzado desde `dashboard/`, el script ve 32 ficheros y 38 variables, cuando `git ls-files` desde ahí solo devuelve 22. Era el verde falso que el diseño quería cerrar y queda demostrado cerrado, no supuesto (PR-006). | `design.md@4` C-02 punto 2 |

---

## 4. Impacto en la documentación

| Fecha | Documento | Qué cambia | Refs |
|---|---|---|---|
| 2026-12-17 | `.sdd/constitution.md` §5.2 | Se puede **cerrar la excepción viva** de PR-001 aplicada a `ELEVENLABS_*` y `KEEP_DOC_ID`: era exactamente este hueco. | SC-04, REQ-01 |
| 2026-12-17 | `.sdd/architecture.md` §8 | Se cierra el gap «`.env.example` no documenta `ELEVENLABS_*`, `KEEP_DOC_ID` ni las variables del escuchador y del servicio de voz». | SC-04, REQ-01 |
| 2026-12-17 | `.sdd/architecture.md` §8 (gap nuevo, si no se arregla aquí) | Queda escrito que `escucha.py`, `servidor.py` y `servidor_xtts.py` leen variables de entorno que **no salen del `.env`**, y que eso solo está documentado, no resuelto. | REQ-03, `brief.md@1` §5.2 |
| 2026-12-17 | `.sdd/roadmap.md` | Cerrar RM-01. Añadir al inbox: borrar el código muerto del escuchador y los dos TTS viejos; y que los procesos que leen entorno carguen el `.env` (o que `run.sh` lo exporte), que es el arreglo activo de lo que REQ-03 solo documenta. | `brief.md@1` §5.2 |
| 2026-12-17 | `.sdd/stack.yaml` | Si se añade el script de la comprobación (REQ-07), entra en la lista de comandos de verificación del proyecto. | REQ-07 |
| 2026-12-17 | `CLAUDE.md`, sección «Dos equipos de desarrollo» | Hoy nombra `JARVIS_USUARIO` y `KEEP_DOC_ID` como «las variables nuevas que se olvidan». Conviene que remita a la plantilla en vez de mantener su propia lista corta, que es otra copia que se desincroniza. | REQ-01 |
| 2026-12-17 | `README.md` | Solo si se cuenta con cifra (EP-009): «19 de 38 variables sin documentar» es una cifra medida, pero completar una plantilla no es «algo grande». **Recomendación: no tocarlo.** | EP-009 |
| 2026-12-17 | `.sdd/stack.yaml`, `commands.test` | Añadir `test_entorno` al bucle `for t in …`. **Se escribe en Document, no en Design**: es documentación de proyecto, no una tecnología nueva, y RM-02 (el lanzador de la suite) va a tocar esa misma lista. | `design.md@1` §6, REQ-07 |
| 2026-12-17 | `.sdd/architecture.md` §9.2 | Además de cerrar el hueco de `.env.example`, **corregir la base de ASM-05**: `scratchpad/` NO está en `.gitignore`. No es un hueco de arquitectura, pero sí un dato que se dio por cierto y no lo era. | `design.md@1` §9.1 D-02 |
| 2026-12-17 | `.sdd/architecture.md` §10.3 (puntos de entrada) | Conviene que la tabla diga cuáles de esos puntos de entrada cargan el `.env` y cuáles no. Es el dato que esta feature tuvo que medir y que no estaba en ninguna parte. | `design.md@1` §5.3 |
| 2026-12-17 | `HANDOFF.md` §9 | Nombra a mano las claves del `.env` que hay que llevar al otro equipo. Conviene apuntar (añadiendo, nunca reescribiendo: es histórico narrativo) que la plantilla ya las lleva todas. Lo trajo T-01. | REQ-01, EP-002 |
| 2026-12-17 | `.sdd/architecture.md` §8 (deuda) | Apuntar como deuda conocida que `.env.example` nombra el modelo del portátil del usuario, contra NC-002, desde antes de esta feature. Se deja escrito aquí para que no se pierda si él decide que no se toca. | NC-002, R1-02 |
| 2026-12-17 | `.sdd/constitution.md` §4 | Dice «siete scripts y una compilación». Con `test_entorno.py` son ocho. | REQ-07, EP-003 |
| 2026-12-17 | `dashboard/escucha/escucha.py:57-59` (código, NO documentación) | Su comentario remite a `SESION_FIJA` de `chat.ts`, **constante que ya no existe**: hoy la sesión del navegador lleva la fecha pegada (`chat.ts:78-85`), así que el default del escuchador no puede coincidir nunca. Lo encontró la revisión de T-02. **NFR-03 prohíbe arreglarlo en esta feature**: es candidato del inbox del roadmap y está escalado al usuario. | NFR-03, `reviews/task-T-02-r1.md` R1-02 |
| 2026-12-17 | `design.md@4` §1.1 (del propio artefacto) | Cita `architecture.md` «§5 y §8» donde las secciones buenas son §3.1 y §8.3. Lo vio T-03 y no lo tocó: es un artefacto aprobado. | `design.md@4` §1.1 |
| 2026-12-18 | `dashboard/backend/rapido.py:18` y `:182` (código, NO documentación) | Los dos mandan ejecutar `scratchpad/elegir_modelo.py`, que **no está en el repositorio** ni existe la carpeta. `d568e67` quitó la remisión de `.env.example`; la del código se queda. **NFR-03 prohíbe arreglarlo aquí**: candidato del inbox del roadmap, como el comentario de `escucha.py`. Lo encontró la revisión de la feature (R3-06); Verify solo tenía `:182`. | NFR-03, `reviews/feature-3.md` R3-06 |

---

## 5. Guía de mantenimiento

Este documento es append-only.

- Las entradas se añaden al final de su sección. Nunca se reescribe ni se borra una anterior.
- El único cambio permitido en una entrada existente es rellenar sus campos de respuesta una
  vez, cuando el usuario contesta.
- Para corregir una entrada, se añade otra que diga cuál corrige y por qué.
- Las respuestas del usuario se registran **literales**. Un resumen nunca se registra como
  su respuesta.
- Cada entrada va fechada y nombra los IDs y versiones que afecta.

### Fuente de verdad

- Este documento es el registro canónico de lo que se preguntó, se contestó y se decidió.
- `state.yaml` dice dónde está la feature y apunta a las entradas abiertas de aquí; no las
  repite.
- Una aprobación se registra aquí y se refleja en el `status` del artefacto aprobado. Si los
  dos discrepan, manda este documento y se arregla el artefacto.

## H-05 — La remisión falsa de las VITE_*, corregida en los dos sitios

**Fecha:** 2026-12-18 · **Estado:** Decided · **Quién:** el dueño

**Qué se preguntó.** La revisión de la feature (`reviews/feature-1.md`) encontró que la
plantilla afirmaba que las TRES variables del frontend viven en
`dashboard/frontend/.env.production`. Viven dos: `VITE_JARVIS_PROVEEDOR` es un override de
desarrollo (`chat.ts:27-29`) y ese fichero solo se lee al compilar, así que es justo el
único sitio donde no surtiría efecto. La misma frase estaba en la justificación de REQ-08,
dentro de `requirements.md@2`, que estaba **aprobado**.

**Qué decidió.** Corregir los **dos** sitios. Su razón: dejar el requisito mintiendo
significa que el próximo que lo lea para repasar la plantilla la volverá a escribir mal.

**Y cómo se arregló.** También decidió hacerlo por la **vía corta** en vez de volver a
Design a sacar tareas de arreglo: son dos frases, y el ciclo entero cuesta más que lo que
protege. Lo que NO se saltó es la verificación independiente, que se repite entera — que es
precisamente lo que encontró este fallo cuando la comprobación no lo vio.

**Por qué no se rechazó siendo AC-08.1 un criterio que se cumple a la letra.** Porque el
criterio estaba escrito como «aparece un comentario que remite a X», y eso se satisface
igual si X es falso. El requisito pedía nombrar DÓNDE se configuran, y una dirección
equivocada no es nombrar dónde. Es, además, el mismo fallo silencioso que REQ-03 previene
dos líneas más abajo, cometido dentro del fichero cuya única razón de ser es no mentir
sobre la configuración.

## H-06 — ASM-03 dice que con Ollama la clave de Anthropic no hace falta, y sí hace falta

**Fecha:** 2026-12-18 · **Estado:** Open · **Para:** el dueño

**Qué pasa.** La revisión de la ronda 2 (`reviews/feature-2.md`, R2-01) encontró que
`.env.example:125` afirma «con el proveedor "ollama" no hace falta para nada» sobre
`ANTHROPIC_API_KEY`, y es falso. Reproducido: `main.py:267` llama al enrutado en TODOS los
mensajes sin mirar el proveedor, el enrutado crea un cliente de Anthropic (`chat.py:587-593`)
y el fallo se lo come un `except Exception: pass`. Resultado con Ollama y sin clave: **no
suena ninguna muletilla** y se pierde el atajo de las respuestas cortas, sin ningún aviso.

**La frase de la plantilla y la fila de `design.md@5` §5.2 se arreglan en Design**, como
tareas de arreglo normales. Lo que hay que preguntar es el tercer sitio: **ASM-03**, en
`requirements.md@3` §5, está marcada `Confirmed` diciendo lo mismo. Los requisitos están
aprobados, así que corregir una asunción suya lo decide él — es la misma situación que H-05.

**La recomendación.** Corregir ASM-03 en la misma pasada. Dejarla como está repite exactamente
lo que H-05 vino a evitar: que el documento del que se escribe la plantilla siga afirmando el
hecho falso, y que el próximo que lo lea para repasarla la vuelva a escribir mal.

**Qué contestó.** —

## H-07 — Si se retoca la frase de `VITE_JARVIS_PROVEEDOR` que él mismo acaba de aprobar

**Fecha:** 2026-12-18 · **Estado:** Open · **Para:** el dueño

**Qué pasa.** La frase que H-05 aprobó remata diciendo que `.env.production` «es justo el
único sitio donde no surtiría efecto». Medido con la API de Vite (`evidence/run-2.md` E-04):
ese fichero **sí** se lee al compilar, así que la variable escrita ahí entraría en el bundle
de producción. No es «sin efecto», es «con efecto en el sitio equivocado». La revisión lo
levantó como R2-02, y esta verificación lo había medido por su cuenta.

**No es un fallo y no bloquea.** Ningún criterio ni requisito se incumple: REQ-08 pide nombrar
dónde se configura la variable, y la plantilla lo nombra bien (`.env.local` o exportada antes
de `npm run dev`), las dos vías comprobadas funcionando. La guía es correcta; el remate es
laxo.

**La recomendación.** Si se toca, que se toque **en la misma pasada que el Fallo 1**, que está
en el mismo fichero. No merece un ciclo propio, y la frase lleva su firma de esta mañana.

**Qué contestó.** —

## H-08 — Dos rondas seguidas con un bloqueante de la misma clase: el aviso de convergencia

**Fecha:** 2026-12-18 · **Estado:** Open · **Para:** el dueño

**Qué pasa.** La revisión de la ronda 2 cierra diciendo que converge «con reserva»: el
bloqueante de la ronda 1 está cerrado, pero el de esta es de la **misma clase** —una frase que
un criterio da por buena sin comprobar si lo que afirma es verdad— y el número de bloqueantes
no ha bajado.

**El dato que lo hace accionable.** Los dos salieron del mismo método fallando: verificar un
comentario contra el fichero donde la variable **obviamente** vive (`.env.production` el
primero, `proveedor.py` el segundo), en vez de contra **todos** sus usos. Lo que los habría
cazado a los dos es un `git grep -n <NOMBRE>` sin acotar a un fichero, antes de dar la frase
por buena. Son 38 variables y cuesta un minuto cada una. Queda escrito como límite en
`evidence/run-2.md` §5.

**La recomendación.** Que la tarea de arreglo que salga del Fallo 1 incluya ese barrido para
las 38, no solo para `ANTHROPIC_API_KEY`. Es lo único que corta la serie; arreglar la frase
que la revisión encontró deja las otras 36 sin mirar con ese criterio.

**Qué contestó.** —

## H-06, H-07 y H-08 — El barrido completo, y por qué hacía falta

**Fecha:** 2026-12-18 · **Estado:** Decided

**El problema de fondo, dicho sin adornos.** Dos ejecuciones de Verify, dos bloqueantes de
la MISMA clase: una frase de la plantilla que un criterio da por buena sin comprobar si lo
que afirma es verdad. Las dos veces la encontró la revisión independiente y no la
comprobación. Arreglar solo la frase que aparece deja las otras 36 sin mirar, y la tercera
ronda habría sacado la siguiente.

**Lo que se hizo (H-08).** Barrido de las **38** variables, una a una, contrastando lo que
dice su comentario contra **todos** sus usos en el código (`git grep` por nombre sobre
`*.py`, `*.ts`, `*.tsx`, `*.sh`), no contra el fichero donde la variable obviamente vive.
Es justo el paso que faltó las dos veces.

**Lo que encontró, además del bloqueante ya conocido:**

- **`ANTHROPIC_API_KEY` (bloqueante).** La plantilla decía que con `ollama` «no hace falta
  para nada». Falso: `main.py:267` llama al enrutado como primera línea de `/chat/stream`
  sin mirar el proveedor, `chat.py:592` construye el cliente con `os.environ[...]`, y
  `chat.py:626` se traga la excepción. Con Ollama y sin clave no suena NINGUNA muletilla ni
  funciona el atajo de las respuestas cortas, en silencio. Declarada y vacía, igual: el
  cliente se construye y falla al llamar.
- **`ELEVENLABS_API_KEY` (menor).** Decía que sin ella «no sale audio». `servidor_voz.py`
  recoge el fallo en `/voz` y tira del respaldo local XTTS, así que mudo se queda solo donde
  XTTS no esté montado.
- **`scratchpad/elegir_modelo.py` (menor, anterior a esta feature).** La plantilla mandaba
  ejecutar un script que el repositorio no lleva; `scratchpad/` no va a git.
- **H-07.** La frase de `VITE_JARVIS_PROVEEDOR`, escrita esta misma mañana, remataba con «el
  único sitio donde no surtiría efecto», y `.env.production` SÍ se lee al compilar. Ahora
  dice lo que importa: que no se lee con `npm run dev`, que es cuando haría falta.

**Lo que se comprobó y SÍ era cierto**, para que no se vuelva a mirar: las cuatro del
bloque 1 son las que `status_pipeline.py:573` exige; `servidor_voz.py:47` carga el `.env`,
y `escucha.py`, `servidor.py` y `servidor_xtts.py` no; los defaults de las 24 `[=]`
coinciden con los del código; y el bloque 6 está bien clasificado — **nada en el
repositorio arranca `escucha.py`** (ni `desplegar.sh`, ni un servicio, ni
`docs/reconstruir_vm.md`); `jarvis-voz` es el servidor de TTS.

**H-06 — decidido por el dueño.** Corregir también `ASM-03` en `requirements.md`, que estaba
marcada `Confirmed` afirmando el mismo hecho falso. Es el criterio que ya fijó en H-05:
dejar el requisito mintiendo garantiza que el próximo que lo lea reescriba mal la plantilla.

**Lo que queda dicho para Define, y no se arregla aquí.** `AC-02.2` y `AC-08.1` están
redactados como «que la plantilla diga X», y eso se cumple igual si X es mentira. Mientras
los criterios tengan esa forma, cada verificación depende de que al verificador se le
ocurra desconfiar de la frase correcta. **El barrido de arriba tapa el agujero de hoy; la
forma del criterio es lo que lo deja volver a abrirse.**

## H-09 — Tercera ronda con un bloqueante de la misma clase: ¿qué se hace con la convergencia?

**Fecha:** 2026-12-18 · **Estado:** Open · **Pregunta al dueño**

**Qué ha pasado.** La ejecución 3 de Verify sobre `d568e67` pasó las 10 comprobaciones del
proyecto, demostró los 24 criterios y verificó las 5 cualidades, pero salió con `result: fail`
y la revisión independiente dio **changes-required** (2 bloqueantes, 4 menores,
`reviews/feature-3.md`). La revisión declara la **convergencia rota**: tercera ronda seguida con
un bloqueante de la misma clase —una frase de la plantilla que cumple su criterio a la letra y
que el código no sostiene—. R1-01 fueron las `VITE_*`, R2-01 `ANTHROPIC_API_KEY`, R3-01
`JARVIS_MULETILLAS`. Es el criterio que la propia ronda 2 dejó escrito (H-08) para darla por
rota, así que se activa solo.

**Lo que cambia respecto a las dos rondas anteriores, y que hace falta para decidir:**

1. **Esta vez los encontró Verify, no la revisión.** `evidence/run-3.md` ya salió con los
   Fallos 1 y 2 escritos y con `result: fail` antes de que la revisión arrancara; en las rondas
   1 y 2 fue al revés. La revisión, buscando esa misma familia, **no encontró ninguno más** en
   la plantilla: los dos que añadió (Fallos 4 y 5) son del registro, no del producto.
2. **El hueco del barrido de `d568e67` se puede decir en una línea.** Comprobó que el **valor**
   por defecto de las 24 `[=]` coincide con el del código —coincide, verificado dos veces—, no
   **qué hace el código con la variable**. `JARVIS_MULETILLAS` y `ELEVENLABS_SPEED` son
   exactamente los dos casos que caen por ahí, y son los dos únicos.

**Lo que se recomienda, si no dice otra cosa:**

- La tarea de arreglo barre las 38 **por lo que el código HACE con cada una** (quién la usa,
  bajo qué condición, qué ocurre con el valor que la plantilla entrega), no por su default. Es
  el escalón que faltó, y es acotado: 38 variables, 53 lecturas.
- **El criterio de parada es ese barrido, no «hasta que una ronda salga limpia».** Si sale otro
  defecto de esta clase después de barrer así, es que la forma de los criterios no da más de sí
  y hay que arreglarla en Define (ver lo que H-06/H-07/H-08 dejaron dicho: `AC-02.2` y `AC-08.1`
  están redactados como «que la plantilla diga X», y eso se cumple igual si X es mentira).
- Los cinco fallos de `evidence/run-3.md` §4 van a Design como tareas de arreglo. El **Fallo 4**
  toca `requirements.md`, que está aprobado: necesita el mismo visto bueno que H-05 y H-06.

**Qué contestó.** —

## H-09 — El criterio de parada: el barrido por COMPORTAMIENTO

**Fecha:** 2026-12-18 · **Estado:** Decided · **Quién:** el dueño

**Por qué hizo falta decidirlo.** Tres ejecuciones de Verify, tres bloqueantes de la misma
clase. «Hasta que una ronda salga limpia» no estaba funcionando como criterio de parada:
cada ronda encontraba uno nuevo del mismo tipo porque el barrido anterior miraba la cosa
equivocada.

**El hueco, en una línea.** El barrido de H-08 comprobó que el **valor** por defecto de las
24 `[=]` coincide con el del código — y coincide, verificado tres veces. Lo que no comprobó
es **qué hace el código con la variable**. Los dos fallos de la ronda 3 caen exactamente
ahí: `JARVIS_MULETILLAS` (el default es correcto; lo falso era «pregrabadas» y «no se
avisa») y `ELEVENLABS_SPEED` (el default es correcto; lo falso era que afecte a la voz de
las respuestas).

**Lo que se hizo.** Barrido de las 38 contra **lo que el código hace** en cada una de sus
lecturas. Resultado: las únicas que no cuadraban eran las cinco ya corregidas. Comprobadas
una a una y exactas, entre otras:

- `JARVIS_BUCKET` — sin bucket, `respaldar_memoria.main()` hace `return 0`, así que el cron
  lo da por bueno. La plantilla lo dice con esas palabras, y es el matiz que importa.
- `GROQ_TIMEOUT_MS` — `main.py:22` importa `rapido`, y su `float(...)` es de nivel de
  módulo: declarada y vacía tumba el arranque del backend entero, no solo las muletillas.
- `GROQ_API_KEY` / `GROQ_MODELO` — `disponible()` devuelve `False` sin cualquiera de las
  dos y ni se intenta; igual al agotarse el plazo. En los dos casos sale la pregrabada.
- `KEEP_DOC_ID` — `if doc_id:` y si no, el fichero local. Ningún error, que es justo lo que
  la plantilla avisa que no hay.
- Las cuatro del bloque 1 son las que `status_pipeline.py:573` exige; `servidor_voz.py:47`
  carga el `.env` y `escucha.py`, `servidor.py` y `servidor_xtts.py` no.

**El criterio de parada que fijó el dueño.** Este barrido ES el criterio: una verificación
más y la feature se cierra, **pase o no pase**. No se encadenan más rondas. Lo que aparezca
después se apunta en el roadmap en vez de reabrir F001.

**Lo que NO arregla esto, y queda escrito para Define.** `AC-02.1`, `AC-02.2` y `AC-08.1`
están redactados como «que la plantilla diga X», y eso se cumple igual si X es mentira.
Los tres bloqueantes entraron por esos tres criterios. **El barrido tapa el agujero de hoy;
la forma del criterio es lo que lo deja volver a abrirse.** No se toca ahora porque
reescribir criterios aprobados a la cuarta ronda es rehacer la feature, no terminarla.

**Decisión aparte del dueño sobre el fallo de `ANTHROPIC_API_KEY`:** no se toca el código.
La clave está puesta en el `.env` de la VM y el sistema funciona. El agujero real era que
la plantilla mandaba a quien montara el proyecto de cero a no ponerla, y eso ya está
corregido.

---

## H-09 — Qué pasó con el criterio de parada cuando se ejecutó (Verify, ejecución 4)

Esto no abre una decisión nueva: **registra el resultado del criterio que el dueño fijó**,
que es lo que necesita delante para cerrar.

**El barrido se hizo entero.** Las 38 variables, contra las 53 lecturas de los 17 ficheros
que git lleva, cada afirmación de cada comentario contra lo que el código HACE en cada
lectura. Encontró por su cuenta dos frases falsas que nadie tenía apuntadas
(`ELEVENLABS_API_KEY` y `KEEP_DOC_ID`).

**Y aun así falló.** La revisión independiente (R4-01) demostró que la frase que la ronda 3
había escrito para arreglar `ELEVENLABS_SPEED` **es falsa**, y que **este barrido la
certificó como cierta**. Las pregrabadas no van por el modelo rápido: se generan con v3
(`servidor_voz.py:270`, llamada sin `rapido`), y el único punto que pide el modo rápido
(`voz.ts:1245`) exige Groq configurado, que la plantilla entrega sin clave. Con los valores
que la propia plantilla entrega, esa variable no interviene en ningún audio.

**Por qué falló, dicho con precisión.** El barrido sigue la cadena desde la lectura de
entorno, y se para donde se acaba Python. La cadena de `ELEVENLABS_SPEED` continúa fuera:
quién pide `rapido:true` lo decide el frontend, y eso lo decide a su vez una condición del
backend (`rapido.disponible()`). Las tres cadenas que cruzan a TypeScript que el barrido sí
miró (`JARVIS_SESION`, las `VITE_*`, `ELEVENLABS_API_KEY`) se eligieron a ojo: **no existe
una lista cerrada de cuáles son**, así que «las he mirado todas» no es algo que este método
pueda sostener.

**Lo que eso significa para la decisión de cierre, sin adornarlo:** un barrido más de la
misma clase no garantiza nada que los cuatro anteriores no garantizaran. La causa de fondo
sigue siendo la que ya estaba escrita arriba —`AC-02.1`, `AC-02.2` y `AC-08.1` están
redactados como «que la plantilla diga X», y eso se cumple igual si X es mentira—, y eso no
se arregla barriendo, se arregla reescribiendo criterios aprobados, que es rehacer la
feature.

**Lo que cuesta cada cosa, por si pesa en la decisión:** de los siete fallos de
`evidence/run-4.md` §4, **dos son dos frases de `.env.example`** (Fallos 2 y 6) y no tocan
ningún `.py` ni `.ts`; **tres están en el registro** y no los ve quien usa la plantilla
(Fallos 1, 4 y 7); uno es menor y se equivoca del lado prudente (Fallo 3); y uno ya estaba
fuera de alcance por NFR-03 (Fallo 5). El Fallo 7 toca el **brief**, que está aprobado.
