---
artifact: review
feature: F001
kind: feature
target: espacio de trabajo de la feature, rama `feature/001-env-example-completo` @ e452c1d84fc61b7b8e2309f1570156dff4c17e9b
sources: [requirements.md@3, design.md@5, plan.md@4, evidence/run-2.md]
round: 2
verdict: changes-required
---

# Review: la feature F001 entera (e452c1d), ronda 2

> Registra una ronda de revisión independiente: los hallazgos sobre el objetivo, juzgado contra
> las fuentes de las que salió, y el veredicto.
> La revisión juzga el trabajo, nunca la explicación de quien lo hizo, y nunca edita lo revisado.
> Un fichero de revisión no se cambia una vez escrito. Las respuestas a sus hallazgos van en un
> fichero aparte, y la ronda siguiente es un fichero nuevo.

---

## 1. Hallazgos anteriores

| Hallazgo | Respuesta | Estado | Nota |
|---|---|---|---|
| R1-01 (bloqueante) | Fixed (`e452c1d`) | **Resuelto** | La cabecera (líneas 22-27) ya no manda las tres `VITE_*` a `.env.production`. Comprobadas sus afirmaciones una a una, abriendo los ficheros: `git show HEAD:dashboard/frontend/.env.production` declara solo `VITE_API_BASE=` y `VITE_TTS_URL=/tts`; `git ls-files` lo lista; `chat.ts:27-29` confirma que `VITE_JARVIS_PROVEEDOR` es override de desarrollo; `.gitignore:7` (`.env.*`) deja `.env.local` fuera del repositorio. Reproducido con la API de Vite: `loadEnv('development', …, 'VITE_')` → `{}` y `loadEnv('production', …)` → solo esas dos claves. Queda una imprecisión de redacción, R2-02 |
| R1-02 (menor) | Fixed (`design.md@5`) | **Resuelto** | `design.md@5` §5.2 dice «Con default: la BASE del nombre de sesión, a la que `escucha.py` le añade la fecha de hoy», que es lo que hacen `escucha.py:61` y `:64-71`. La plantilla (231-241) dice lo mismo |
| R1-03 (menor) | Fixed (recontado en `run-1.md` y vuelto a medir en `run-2.md`) | **No resuelto del todo** | Los cuatro recuentos señalados sí se reproducen ahora (I-03 6/8/24, I-08 ocho coincidencias en las líneas que lista, I-13 22+5, E-03). Pero `run-2.md` trae **dos cifras nuevas que no se reproducen** (I-09 «172 líneas de comentario hoy» e I-18 «4 ocurrencias» de `VITE_`): R2-03 |
| R1-04 (menor) | Fixed (`requirements.md@3`, H-05) | **Resuelto** | La justificación de REQ-08 ya dice «Las DOS primeras viven en `dashboard/frontend/.env.production`… la tercera NO está ahí, y no debe estarlo». El dueño lo aprobó como H-05. Arrastra la misma frase laxa que R2-02 |
| R1-05 (menor) | Rechazado como arreglo; aceptado como candidato de roadmap | **Rechazo aceptado** | Se apoya en AC-02.4, que prohíbe empobrecer el texto anterior, y en que arreglarlo amplía el alcance. `.env.example:145` sigue mandando a `scratchpad/elegir_modelo.py`, que `git ls-files scratchpad` no devuelve; queda para Document/roadmap, como se contestó |

---

## 2. Hallazgos

### R2-01: La plantilla afirma que con `ollama` la clave de Anthropic «no hace falta para nada», y el enrutador la usa en cada mensaje

- **Severidad:** Bloqueante
- **Dónde:** `.env.example:123-126` (bloque 3, comentario de `ANTHROPIC_API_KEY`), en concreto
  la línea 125: «Con el proveedor "ollama" no hace falta para nada».
- **Qué está mal:** `ANTHROPIC_API_KEY` se lee en **dos** sitios, y solo uno depende del
  proveedor. El segundo es el enrutado del chat, que corre en **todos** los mensajes sea cual
  sea `JARVIS_PROVEEDOR`. Con la configuración que la propia plantilla propone
  —`JARVIS_PROVEEDOR=ollama` (línea 106) y `ANTHROPIC_API_KEY=` vacía (línea 126)— el enrutador
  muere **en silencio**: se pierde el atajo de las respuestas cortas (un «hola» pasa por el
  camino largo) y, sobre todo, **no se emite ninguna muletilla**, con lo que el usuario se come
  entero el silencio que las muletillas existen para tapar. Nada lo registra ni lo avisa.
  O sea que para quien use Ollama —el default— la variable no es «no hace falta para nada»,
  sino una **opcional que degrada en silencio**, que es exactamente la categoría que REQ-02 y
  AC-02.1 obligan a declarar, y el modo de fallo (`KEEP_DOC_ID`) que motivó la feature.
- **Evidencia:**
  - `dashboard/backend/main.py:267` → `ruta = chat_mod.enrutar(m.mensaje)`, primera línea útil
    de `/chat/stream`, sin mirar `JARVIS_PROVEEDOR`. `dashboard/frontend/src/lib/chat.ts:322`
    (y el comentario de `:106`, «El chat consume `/chat/stream` (SSE), no `/chat`») muestran
    que ese es el endpoint que usa el chat.
  - `dashboard/backend/chat.py:554` → `_CLASIFICADOR = "claude-haiku-4-5-20251001"`;
    `chat.py:613` → `_cliente().messages.create(model=_CLASIFICADOR, …)`; `chat.py:587-593` →
    `_cliente()` hace `anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])`.
  - `chat.py:626-628` → `except Exception: pass` seguido de
    `return {"respuesta": "", "muletilla": ""}`: el `KeyError` se traga sin log.
  - `main.py:331` → `if ruta["muletilla"]:` es lo único que encola la coletilla
    (`main.py:332-342`); con la ruta vacía no se encola ninguna.
  - Fuentes contra las que choca: `requirements.md@3` REQ-02 («la plantilla DEBE decir su
    carácter y la consecuencia observable de dejarla sin valor») y AC-02.1 (una opcional que
    degrada dice **qué** deja de funcionar); `constitution.md` PR-001, que el propio
    `design.md@5` §1.2 pone como lo que más condiciona el diseño.
  - El mismo hecho falso está en `design.md@5` §5.2 (fila `ANTHROPIC_API_KEY`: «Con `ollama` no
    hace falta (ASM-03)»), de donde Build escribe los comentarios, y en ASM-03 tal y como está
    redactada. Es la misma herencia que R1-04: arreglar solo la plantilla deja la tabla de
    hechos diciendo lo que no es.
- **Arreglo recomendado:** en el comentario de `ANTHROPIC_API_KEY`, separar los dos usos: que
  **obligatoria** lo es solo con `JARVIS_PROVEEDOR=anthropic` (como ya dice), y que con
  `ollama` sigue haciendo falta para el **enrutado** (`chat.py`), de modo que sin ella se pierden
  el atajo de respuestas cortas y las muletillas, sin dar ningún error. Es una frase de
  `.env.example`: no toca ningún `.py` ni `.ts`, así que no roza NFR-03. Arreglar también la
  fila de `design.md` §5.2 y la redacción de ASM-03, o el próximo que escriba desde esa tabla
  lo volverá a escribir mal.

---

### R2-02: «El único sitio donde no surtiría efecto» no es cierto: ahí sí surte efecto, en el bundle de producción

- **Severidad:** Menor
- **Dónde:** `.env.example:24-26`; la misma frase en `requirements.md@3` REQ-08 (justificación)
  y en `decisions.md` H-05.
- **Qué está mal:** la cabecera dice de `VITE_JARVIS_PROVEEDOR` que «NO está ahí ni serviría de
  nada: es un override de DESARROLLO (chat.ts), así que ese fichero es justo el único sitio
  donde no surtiría efecto». Medido, escribirla en `.env.production` **sí** surte efecto: Vite
  lee ese fichero en modo `production`, o sea que la variable entraría en el bundle compilado.
  Lo que no hace es surtir efecto en **desarrollo**, que es para lo único que la variable
  existe. El consejo que da la frase (no la pongas ahí) es el bueno y el sitio que nombra
  (`.env.local` o exportada) es el correcto, así que AC-08.1 y REQ-08 se cumplen; lo que falla
  es la precisión de la afirmación, en el mismo fichero cuya razón de ser es no mentir sobre
  la configuración.
- **Evidencia:** reproducido con la función que usa el propio Vite,
  `loadEnv('production', 'dashboard/frontend', 'VITE_')` → `{VITE_API_BASE:'', VITE_TTS_URL:'/tts'}`,
  o sea que ese fichero se lee entero al compilar y cualquier `VITE_*` que lleve acaba en el
  bundle; `loadEnv('development', …)` → `{}`. Lo mismo midió `evidence/run-2.md` E-04, y su
  I-18 deja la imprecisión apuntada sin taparla.
- **Arreglo recomendado:** cambiar «no surtiría efecto» por «no surtiría efecto en desarrollo,
  que es para lo único que sirve: en producción se colaría en el bundle», en la plantilla y en
  la justificación de REQ-08. Si el dueño prefiere dejarlo —la frase la aprobó él en H-05 con
  esas palabras—, basta con decirlo en las respuestas.

---

### R2-03: Dos recuentos nuevos de `evidence/run-2.md` no se reproducen

- **Severidad:** Menor
- **Dónde:** `evidence/run-2.md` §2.1, inspecciones I-09 e I-18
- **Qué está mal:** es el defecto que R1-03 señaló en la ejecución 1 y que §6 de este informe da
  por cerrado («cada número salió de un comando y se comprobó que la partición cuadra»). Dos
  cifras nuevas no salen al repetir la medición. Ninguna cambia un `Pass`.
- **Evidencia:**
  - **I-09 (AC-02.4):** dice «**43** líneas de comentario en `665e2fb`, **172** hoy». Las 43 de
    `665e2fb` sí salen, y las 12 que no aparecen hoy literalmente son exactamente las que
    lista. Pero hoy hay **194** líneas que empiezan por `#` (`grep -c '^#' .env.example`), y
    ninguna variante razonable da 172: **182** quitando las 12 líneas separadoras `# =====`, y
    **182** también quitando las 12 líneas `#` sueltas.
  - **I-18 (AC-08.1):** dice «`VITE_` aparece en la plantilla en **3 líneas** (22, 23 y 24),
    **4 ocurrencias**». Las líneas son esas tres, pero las ocurrencias de `VITE_` son **3**
    (`grep -o "VITE_" .env.example | wc -l` → 3). La cuarta solo aparece si se cuenta
    *case-insensitive*, y entonces lo que se cuenta es la palabra «Vite» de la línea 22, que no
    es una variable.
- **Arreglo recomendado:** `evidence/run-2.md` registra una ejecución y no se edita. Las cifras
  corregidas van en las respuestas a esta revisión, o en la ejecución siguiente si la hay.

---

### R2-04: El comentario de `ELEVENLABS_API_KEY` dice «no sale audio» y se calla el respaldo XTTS

- **Severidad:** Menor
- **Dónde:** `.env.example:169-171`
- **Qué está mal:** el comentario afirma que sin la clave «el servicio ARRANCA igual, pero al
  sintetizar lanza `RuntimeError("sin ELEVENLABS_API_KEY")` y no sale audio». Las dos primeras
  mitades son ciertas; la tercera no siempre: el endpoint captura esa excepción y cae al
  respaldo local XTTS, que es justo lo que la propia plantilla describe doce líneas más abajo
  (190-192, «solo afectan al respaldo local de voz»). En la máquina con el modelo XTTS sí sale
  audio, por el respaldo. En la VM, donde no hay XTTS, el resultado final sí es quedarse sin
  audio, así que la frase acierta donde el sistema corre de verdad y se queda corta en la otra
  máquina.
- **Evidencia:** `dashboard/tts/servidor_voz.py:90-94` lanza el `RuntimeError`, y su propio
  docstring dice «para que el llamante caiga al respaldo»; `servidor_voz.py:313-317` →
  `try: … _de_elevenlabs(…) except Exception as e: … return Response(content=_de_xtts(texto))`.
  Fuente: REQ-02 / AC-02.1 (qué deja de funcionar y **qué se usa en su lugar**).
- **Arreglo recomendado:** añadir media frase: «…y la voz cae al respaldo local XTTS; donde no
  esté instalado (la VM), no sale audio».

---

### R2-05: `plan.md@4` sigue apuntando a `design.md@4` y `requirements.md@2`, y `state.yaml` dice `stale: []`

- **Severidad:** Menor
- **Dónde:** `specs/001-env-example-completo/plan.md` (frontmatter, `upstream: [design.md@4,
  requirements.md@2]`); `state.yaml:47` (`stale: []`)
- **Qué está mal:** las dos fuentes del plan subieron de versión en `e452c1d` (diseño a `@5`,
  requisitos a `@3`), así que por la regla que el propio `design.md@5` §13 escribe —«todo
  artefacto que liste una versión anterior de este documento en su `upstream` —hoy `plan.md`—
  queda obsoleto y hay que repasarlo»— el plan quedó obsoleto y nadie lo repasó ni lo registró
  como tal. Revisado el contenido, **no hay contradicción**: el plan no reproduce el hecho viejo
  de `JARVIS_SESION` ni la frase de las `VITE_*`, así que es papeleo de trazabilidad, no un
  defecto del producto.
- **Evidencia:** frontmatter de `plan.md`; frontmatter de `design.md@5` y de `requirements.md@3`;
  `design.md@5` §13; `state.yaml:47`.
- **Arreglo recomendado:** confirmar el plan actualizando su `upstream` a `design.md@5` y
  `requirements.md@3` (sin subir su contenido), o dejar anotado en `state.yaml` por qué se queda
  como está.

---

## 3. Veredicto

- **Veredicto:** Changes required
- **Hallazgos bloqueantes:** 1 — R2-01
- **Hallazgos menores:** 4 — R2-02, R2-03, R2-04, R2-05
- **Convergiendo:** sí, con una reserva. El bloqueante de la ronda 1 está cerrado y comprobado
  abriendo los ficheros de los que habla, y los cinco hallazgos de aquella ronda están
  contestados. Pero el bloqueante de esta ronda es **de la misma clase** que el de la anterior
  —una afirmación de la plantilla que se cumple como criterio y no es cierta como hecho—, solo
  que en otro comentario, y el recuento de bloqueantes no ha bajado (1 → 1). La revisión de los
  comentarios se hizo esta vez variable a variable contra el código (ver límites), así que no
  deberían quedar más de esta familia; si la ronda 3 encontrara otro, la convergencia habría que
  dársela por rota y llevarlo al dueño.
- **Límites de esta revisión:**
  - **No se abrió ningún fichero con valores reales.** Ni `.env`, ni `.env.bak.20261112`, ni
    ningún `health-boost-*.json`. REQ-05 se comprobó sobre lo que la plantilla **contiene**:
    las 38 claves, sus 27 valores no vacíos buscados en los `.py` trackeados (22 son el default
    literal de su propia variable; los 5 restantes son el marcador falso
    `./health-boost-XXXXXX.json`, `./keep.txt` y los tres que AC-06.2 permite por llevar su
    diferencia explicada) y las 11 vacías (las 10 de AC-05.1 más `JARVIS_SESION`, la excepción
    de D-08). Que durante Build no se abriera ninguno de esos ficheros (AC-05.3) no es
    verificable desde aquí y se toma del registro de la feature.
  - **No se arrancó ningún proceso del producto.** Lo que pasa con una clave declarada y vacía
    (`design.md@5` §5.4) y las rutas de fallo de §5.2 se verificaron **leyendo** el código:
    `status_pipeline.py:42-47,74-76,296,299,573-576`, `respaldar_memoria.py:38,44,50-56`,
    `rapido.py:51-67` con `main.py:22`, `servidor_voz.py:49-67,90-94,168,313-317`,
    `servidor_xtts.py:32-39`, `proveedor.py:29-33,178,343-354`, `main.py:75`, `chat.py:554-628`,
    `escucha.py:55-71,92`, `servidor.py:36`, `entreno_pipeline.py:369-375`. Todos los defaults y
    los mensajes que la plantilla cita coinciden con el código, salvo lo dicho en R2-01 y R2-04.
  - **No se repitió la auditoría de E-03** (el `sys.addaudithook`). NFR-01 se comprobó leyendo
    los `import` del script (`re`, `subprocess`, `pathlib`) y las únicas rutas que abre (los
    `.py` que lista `git ls-files` y `.env.example`), y ejecutándolo.
  - **Lo que un comentario explica «bien» es un juicio.** AC-02.x, AC-04.x y NFR-05 se revisaron
    por inspección, como decidió `requirements.md@3` §4. No se montó el proyecto de cero en una
    máquina limpia; AC-04.2 y NFR-05 se leyeron, no se clonaron.
  - **Las rutas `E:/…`** se comprobaron contra el código, que es lo que piden AC-05.2 y AC-06.2;
    que existan en la máquina donde corre la voz no se comprobó.
  - **El frontend se midió con `loadEnv`**, la misma función que usa Vite, no arrancando
    `npm run dev`.
  - **OQ-05** (si D-02 merece el ADR-0001) sigue abierta y no la decide una revisión.
  - **La lista de impacto en documentación** no se juzgó: la produce la fase Document.
  - **Independencia:** sí. Esta revisión se hizo en un agente aparte, con los ficheros y la
    ejecución de las comprobaciones, sin el informe de quien construyó la feature.
  - **Estado del árbol:** el único experimento que tocó un fichero (añadir
    `_PRUEBA_REVISION = os.getenv("ZZZ_PRUEBA")` al final de `dashboard/backend/huecos.py`) se
    revirtió con `git checkout --`. `git status --porcelain` quedó como estaba al empezar: solo
    `evidence/run-2.md` sin seguir. No se tocó `.env.example`, `test_entorno.py`, ni los
    requisitos, el diseño, el plan o la evidencia.

### 3.1 Qué conviene conservar

- **Lo ejecutado pasa entero y se reproduce.** Las 8 pruebas `test_*.py` con salida 0,
  `node test_vad.cjs` → `OK`, `npm run build` en verde (`✓ 857 modules transformed`, aviso de
  chunk anterior a la feature), `git diff 665e2fb HEAD -- requirements.txt` vacío.
  `test_entorno.py` da `OK` desde la raíz **y desde `dashboard/`** (el anclaje de rutas
  funciona), y falla con salida 1 nombrando `ZZZ_PRUEBA` cuando se añade la lectura a otro `.py`
  trackeado. Contra la plantilla de `665e2fb` faltan exactamente **las 19** variables de
  AC-01.2, una a una.
- **La medición base se reproduce entera:** 33 `.py` trackeados, 17 con lecturas, 53
  ocurrencias, 38 nombres distintos, 38 claves declaradas, `leídas − declaradas` y
  `declaradas − leídas` vacíos los dos, ninguna `VITE_*` entre las leídas. Y los recuentos de
  I-03 (6 `[!]` + 8 `[~]` + 24 `[=]` = 38, ninguna clave sin carácter), I-08 (ocho coincidencias
  en las líneas 27, 190, 220, 221, 222, 224, 239 y 249, ninguna advertencia de exportación en
  los bloques 1 a 5), I-13 (22+5=27) e I-02 (19 claves antes, 38 ahora, cero desaparecidas).
- **NFR-03 se sostiene contra la línea base viva:** `git diff --name-only main..HEAD` solo trae
  `.env.example`, `test_entorno.py` y `specs/`. Los 8 commits propios tocan, fuera de `specs/`,
  únicamente esos dos ficheros; `dashboard/escucha/escucha.py` entra por el merge `be9f533` desde
  `main` (`1033957`), como dice la salvedad de la evidencia.
- **La estructura de la plantilla responde a lo que el diseño pidió:** 4+6+11+9+1+7 = 38 claves
  en los seis bloques de `design.md@5` C-01, con el bloque 1 aislado como «lo mínimo», el bloque
  6 con su marca de exportación en la cabecera (cierta: los cinco `load_dotenv` son los cinco
  que el diseño lista y ninguno es `escucha.py`, `servidor.py` ni `servidor_xtts.py`) y la regla
  de §5.4 cumplida (solo 11 claves vacías, diez dentro de la lista cerrada de las 14 y la
  undécima `JARVIS_SESION`, con su comentario explicando la cadena vacía).
- **Las tres defensas de `test_entorno.py` contra el verde falso siguen en pie** (autoexclusión,
  anclaje a su carpeta con `cwd=RAIZ`, `assert` de cordura), y su cabecera dice qué se rompe si
  falla, dónde mira y por qué, y qué NO comprueba (AC-07.5).

---

## 4. Guía de mantenimiento

Este fichero no se cambia una vez escrito.

- Las respuestas van en `feature-2-answers.md`, una línea por hallazgo:
  `R2-01: fixed (.env.example@<commit>)` o `R2-01: rejected: <razón>`. Un rechazo se apoya en los
  requisitos, en una decisión ya tomada o en evidencia.
- Tras la revisión del trabajo, la ronda siguiente es un fichero nuevo con el número siguiente.
- Un desacuerdo que sobreviva a una revisión, o rondas que dejen de converger, van al usuario por
  `decisions.md`.

### Fuente de verdad

- Este fichero es el registro canónico de lo que encontró esta ronda y de su veredicto.
- El fichero de respuestas registra cómo se resolvió cada hallazgo.
- El objetivo y sus fuentes son los artefactos revisados; este fichero nunca repite su contenido.
