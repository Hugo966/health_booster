---
artifact: review
feature: F001
kind: feature
target: espacio de trabajo de la feature, rama `feature/001-env-example-completo` @ d568e676d5be6a7534be4238e499cdd1051e5b43
sources: [requirements.md@4, design.md@5, plan.md@4, evidence/run-3.md]
round: 3
verdict: changes-required
---

# Review: la feature F001 entera (d568e67), ronda 3

> Registra una ronda de revisión independiente: los hallazgos sobre el objetivo, juzgado contra
> las fuentes de las que salió, y el veredicto.
> La revisión juzga el trabajo, nunca la explicación de quien lo hizo, y nunca edita lo revisado.
> Un fichero de revisión no se cambia una vez escrito. Las respuestas a sus hallazgos van en un
> fichero aparte, y la ronda siguiente es un fichero nuevo.

---

## 1. Hallazgos anteriores

| Hallazgo | Respuesta | Estado | Nota |
|---|---|---|---|
| R2-01 (bloqueante) | Fixed (`d568e67`) | **Resuelto a medias** | La plantilla ya dice lo cierto: `.env.example:122-131` separa los dos usos y describe la degradación silenciosa con Ollama. Comprobado abriendo los ficheros: `main.py:267` llama a `chat_mod.enrutar` como primera línea del turno sin mirar el proveedor, `chat.py:592` construye el cliente con `os.environ[...]`, `chat.py:625` es un `except Exception: pass`, `main.py:331` es lo único que encola muletilla, y `proveedor.py:178` revienta dentro del `__init__`. `ASM-03` está refutada en `requirements.md@4` y `AC-02.2` corregido. **Lo que la propia revisión pedía además —la fila de `design.md` §5.2— sigue sin hacer**: R3-02 |
| R2-02 (menor) | Fixed en la plantilla (H-07) | **Resuelto a medias** | `.env.example:24-27` ya no dice «el único sitio donde no surtiría efecto»; dice que `.env.production` no se lee con `npm run dev`, que es cierto. La misma frase sigue en `requirements.md@4:323-326`, que es el otro sitio que el arreglo recomendado nombraba: R3-04 |
| R2-03 (menor) | Fixed (recontado) | **Resuelto** | Las cifras de `evidence/run-3.md` se volvieron a sacar con un script propio y **todas** se reproducen: 33 `.py` trackeados, 17 con lecturas, 53 ocurrencias, 38 nombres, 38 claves declaradas, las dos diferencias vacías, 6 `[!]` + 24 `[=]` + 8 `[~]` = 38, 27 valores no vacíos + 11 vacíos, 4.852 `.py` en `venv/`, 22 desde `dashboard/`, 104 líneas y 5 `assert` en el script, 10 commits propios sin merges. Ninguna discrepancia |
| R2-04 (menor) | Fixed (`d568e67`) | **Resuelto en la plantilla** | `.env.example:176-179` ya dice que `/voz` recoge el fallo y tira de XTTS, y que mudo solo se queda donde XTTS no esté. Verificado en `servidor_voz.py:90-94` y `:312-317`. La fila de `design.md` §5.2 sigue sin el respaldo: va dentro de R3-02 |
| R2-05 (menor) | Aceptado (Fallo 3 de `run-2`) | **No resuelto** | `plan.md@4:6` sigue con `upstream: [design.md@4, requirements.md@2]` y `state.yaml:59-60` solo apunta esa obsolescencia. Ahora hay una segunda: `design.md@5:6` apunta a `requirements.md@3`, superada por la `@4` en `d568e67`. R3-05 |

---

## 2. Hallazgos

### R3-01: La plantilla dice que las muletillas hay que tenerlas en disco y que su ausencia no avisa; el servicio las genera solo al arrancar y lo registra

- **Severidad:** Bloqueante
- **Dónde:** `.env.example:196-198` (comentario de `JARVIS_MULETILLAS`)
- **Qué está mal:** el comentario dice «Carpeta con las muletillas **pregrabadas**. Default del
  código: la ruta de abajo. **Si ahí no hay ficheros, no suena ninguna muletilla y no se
  avisa**». Las dos afirmaciones del final son falsas, cada una por un camino:
  1. Una carpeta vacía es el estado **normal** del primer arranque. El servicio de voz crea la
     carpeta y **genera** las que falten en el arranque, así que «no hay ficheros» no implica
     «no suena ninguna muletilla»: implica que todavía no se han generado.
  2. Cuando de verdad no las hay —no se puede crear la carpeta, o falla la síntesis porque no
     hay clave— el servicio **sí lo dice** por el log, y `/salud` publica cuántas hay.
  Importa por lo mismo que REQ-04 y NFR-05: quien monte el proyecto leyendo esto sale a buscar
  unos MP3 que no tiene que conseguir, y se queda creyendo que existe un fallo silencioso donde
  no lo hay. Es la tercera ronda seguida con un defecto de esta clase —una frase que un criterio
  da por buena y que el código no sostiene—, y es la que `d568e67` decía haber cerrado barriendo
  las 38 variables (`decisions.md` H-08).
- **Evidencia:**
  - `dashboard/tts/servidor_voz.py:168` → `MULETILLAS_DIR = Path(os.environ.get("JARVIS_MULETILLAS", …))`.
  - `servidor_voz.py:257-273` `_preparar_muletillas()`: `MULETILLAS_DIR.mkdir(parents=True, exist_ok=True)`,
    y para cada frase que no exista o pese menos de 1 KB, `destino.write_bytes(_de_elevenlabs(frase))`
    con `print(f"[muletillas] generada {destino.name}: {frase!r}")`.
  - `servidor_voz.py:283-285` → `@app.on_event("startup")` lanza ese trabajo en un hilo, o sea
    en **cada arranque** del servicio.
  - Los tres avisos que la frase niega: `servidor_voz.py:263` (`[muletillas] no puedo crear …`),
    `:273` (`[muletillas] falló …`) y `:291` (`/salud` devuelve `"muletillas": len(_muletillas_hechas())`).
  - Fuente contra la que choca: `requirements.md@4` REQ-02 («la plantilla DEBE decir … la
    consecuencia observable»), y el propósito que REQ-04 y NFR-05 escriben, que es que nadie
    crea que tiene que conseguir un valor o un fichero que no hace falta. `evidence/run-3.md` §4
    lo registra como Fallo 1 y pone el `result` de la ejecución en `fail`; esta revisión lo
    reprodujo abriendo el fichero antes de darlo por bueno.
- **Arreglo recomendado:** reescribir las dos frases: que la carpeta la crea y la rellena el
  propio servicio de voz al arrancar —no hay nada que conseguir—, que para generarlas hace falta
  `ELEVENLABS_API_KEY`, y que cuando no se pueden generar el servicio lo dice en su log. Es una
  frase de `.env.example`: no toca ningún `.py` ni `.ts`, así que no roza NFR-03. Y, por lo
  mismo que en las dos rondas anteriores, el arreglo tiene que alcanzar también la fila de esa
  variable en `design.md` §5.2 («Busca las muletillas donde dice el default; si no están, no
  suenan»), o el siguiente que escriba desde esa tabla lo repetirá.

---

### R3-02: El diseño —la tabla de la que Build copia— sigue afirmando el hecho que `requirements.md@4` refutó

- **Severidad:** Bloqueante
- **Dónde:** `design.md@5` §5.2, fila `ANTHROPIC_API_KEY` (línea 296) y fila `ELEVENLABS_API_KEY`
  (línea 303); `plan.md@4` §1, T-01 paso 4 (líneas 95-96)
- **Qué está mal:** `design.md@5:296` dice «Obligatoria **si** `JARVIS_PROVEEDOR=anthropic` …
  Con `ollama` no hace falta (ASM-03)», que es exactamente la afirmación que `requirements.md@4`
  marca como **refutada por medición** y que `AC-02.2` ahora prohíbe. `plan.md@4:95-96` manda
  escribirla en la plantilla con esas palabras. La fila de `ELEVENLABS_API_KEY` tiene el mismo
  defecto en menor grado: no menciona el respaldo XTTS que R2-04 obligó a decir en la plantilla.
  No es papeleo: el encabezado de §5.2 dice que es la tabla desde la que «Build escribe los
  comentarios **sin volver a deducirlos**», así que una tarea de arreglo que arranque de ahí
  reintroduce el bloqueante de la ronda 2. Es además el arreglo que la ronda 2 recomendó
  explícitamente («arreglar también la fila de `design.md` §5.2 y la redacción de ASM-03») y que
  la respuesta a R2-01 aceptó: se hizo la mitad.
- **Evidencia:**
  - `design.md@5:296` y `plan.md@4:95-96`, citados arriba.
  - `requirements.md@4` §5: «**ASM-03** … REFUTADA por medición el 2026-12-18 (H-06)»; `AC-02.2`
    pide ahora decir que hace falta «en todos los casos».
  - `.env.example:122-131` dice ya lo contrario que el diseño, verificado contra
    `main.py:267`, `chat.py:592,625` y `proveedor.py:178`. O sea que el entregable y su fuente
    se contradicen.
  - `design.md@5:303` («Obligatoria para la voz … lanza `RuntimeError`») frente a
    `servidor_voz.py:312-317`, que captura esa excepción y devuelve `_de_xtts(texto)`.
  - `reviews/feature-2.md` R2-01, arreglo recomendado; `reviews/feature-2-answers.md`, respuesta
    a R2-01 («Arrastra `design.md@5` §5.2 (la fila de esa variable)»).
- **Arreglo recomendado:** corregir las dos filas de §5.2 y la línea del plan, subiendo la
  versión de los dos artefactos y poniendo al día sus `upstream`. Si se prefiere no tocar el
  diseño aprobado sin pasar por Design, entonces la tarea de arreglo tiene que decir por escrito
  que §5.2 ya no es la fuente de esos dos comentarios, porque hoy su propio encabezado dice que
  sí lo es.

---

### R3-03: `ELEVENLABS_SPEED` no cambia la voz de Jarvis con el modelo que la propia plantilla configura

- **Severidad:** Menor
- **Dónde:** `.env.example:194-195`, leído junto a `.env.example:185` (`ELEVENLABS_MODELO=eleven_v3`)
- **Qué está mal:** el comentario dice «`[=]` Velocidad del habla. Default del código: 1.0
  (normal)». El default es correcto, pero `VELOCIDAD` solo se manda a la API cuando el modelo
  **no** es v3, y la plantilla entrega `eleven_v3` para las respuestas. Con la configuración que
  ella misma propone, cambiar este número solo afecta a las muletillas, que van en Flash. Quien
  lo toque para que Jarvis hable más despacio no verá ningún cambio y no habrá ningún error. No
  incumple `AC-02.1` ni `AC-06.2` a la letra —el carácter y el default están dichos—, por eso es
  menor; pero es el mismo tipo de frase incompleta que R3-01, en el mismo fichero.
- **Evidencia:** `servidor_voz.py:62` (`VELOCIDAD = float(os.environ.get("ELEVENLABS_SPEED", "1.0"))`),
  `:99` (`es_v3 = modelo.startswith("eleven_v3")`) y `:102-103` (`if not es_v3: ajustes["speed"] = VELOCIDAD`),
  con el comentario del propio código: «`speed` solo lo aceptan los modelos v2/Flash; v3 lo
  rechaza con 422». `HANDOFF.md:944` ya lo tenía escrito. Registrado también en
  `evidence/run-3.md` §4 como Fallo 2.
- **Arreglo recomendado:** media frase en el comentario: «solo surte efecto con los modelos
  v2/Flash; con `eleven_v3` (el de arriba) se ignora, así que hoy solo afecta a las muletillas».

---

### R3-04: `requirements.md@4` conserva la frase sobre `VITE_JARVIS_PROVEEDOR` que la plantilla ya corrigió

- **Severidad:** Menor
- **Dónde:** `requirements.md@4:323-326` (justificación de REQ-08)
- **Qué está mal:** sigue diciendo que `.env.production` «sería el único sitio donde no surte
  efecto». La ronda 2 (R2-02) demostró que ahí **sí** surte efecto —Vite lee ese fichero al
  compilar—, y `d568e67` corrigió la frase en la plantilla con la decisión H-07. El arreglo
  recomendado nombraba los dos sitios; se aplicó a uno. Queda un requisito aprobado diciendo
  algo que el entregable ya no dice, que es la misma situación que H-05 vino a cerrar: quien lea
  el requisito para comprobar la plantilla volverá a escribirlo mal.
- **Evidencia:** `requirements.md@4:323-326`; `.env.example:24-27`; `reviews/feature-2.md`
  R2-02 y su medición con `loadEnv('production', …)`; `decisions.md` H-07.
- **Arreglo recomendado:** la misma corrección que se hizo en la plantilla, en la justificación
  de REQ-08, subiendo `requirements.md` a `@5`. No cambia ningún criterio.

---

### R3-05: El registro no acompañó al arreglo: `upstream` atrasados, `stale` incompleto y ninguna tarea de arreglo

- **Severidad:** Menor
- **Dónde:** `design.md@5:6` (`upstream: [brief.md@2, requirements.md@3]`); `plan.md@4:6`
  (`upstream: [design.md@4, requirements.md@2]`); `state.yaml:59-60` (`stale`) y `state.yaml`
  entero (`phase`, `step`, `next`, `blocked-by` describen todavía la ejecución 2)
- **Qué está mal:** `d568e67` cambió `.env.example`, `requirements.md` y `decisions.md`, y se
  atribuye a `F001/T-01, F001/T-02`, las tareas originales. No hay tarea de arreglo en el plan,
  el diseño no se tocó, `state.yaml` sigue diciendo `phase: design`, `status: blocked` con los
  tres fallos de `run-2` como `blocked-by`, y la lista `stale` solo nombra `plan.md@4` cuando
  ahora `design.md@5` también apunta a una versión superada de los requisitos. Ninguno de estos
  puntos incumple un criterio de aceptación; lo que rompen es la trazabilidad con la que se
  decide qué está hecho, y son la misma omisión que dejó viva la contradicción de R3-02.
- **Evidencia:** los frontmatter citados; `git show --stat d568e67`; `evidence/run-3.md` §4,
  Fallo 3; `reviews/feature-2-answers.md`, respuesta a R2-05.
- **Arreglo recomendado:** que la vuelta a Design que abre esta ronda saque las tareas de
  arreglo de R3-01 a R3-04, y que al cerrarlas se pongan al día `upstream`, `stale` y
  `state.yaml` en la misma pasada.

---

### R3-06: La lista de impacto en documentación no recoge la referencia muerta que queda en el código

- **Severidad:** Menor
- **Dónde:** `decisions.md` §4 (tabla de impacto en documentación)
- **Qué está mal:** `d568e67` quitó de la plantilla la línea que mandaba ejecutar
  `scratchpad/elegir_modelo.py`, script que el repositorio no lleva. La misma referencia sigue
  viva en `dashboard/backend/rapido.py:18` y `:182`, y NFR-03 prohíbe tocar ese fichero en esta
  feature,
  así que es justo lo que la tabla de §4 existe para no perder: hoy recoge los otros dos casos
  de esta familia (el comentario caducado de `escucha.py` y la cita equivocada de
  `architecture.md` en el propio diseño) y no este.
- **Evidencia:** `dashboard/backend/rapido.py:18,182`; `.env.example:150-152` (texto ya corregido);
  `evidence/run-3.md` §5.2, Observación 3; `decisions.md` §4.
- **Arreglo recomendado:** una fila más en `decisions.md` §4, con el mismo tratamiento que el
  comentario de `escucha.py`: candidato del inbox del roadmap, no arreglo de esta feature.

---

## 3. Veredicto

- **Veredicto:** Changes required
- **Hallazgos bloqueantes:** 2 — R3-01 (la plantilla afirma de `JARVIS_MULETILLAS` un fallo
  silencioso que no existe y niega unos avisos que sí existen), R3-02 (el diseño y el plan, de
  donde Build copia, siguen afirmando el hecho que `requirements.md@4` refutó)
- **Hallazgos menores:** 4 — R3-03, R3-04, R3-05, R3-06
- **Convergiendo: no.** Es la tercera ronda seguida con un bloqueante de la **misma clase**: una
  frase de `.env.example` que cumple su criterio a la letra y que el código no sostiene (R1-01
  las `VITE_*`, R2-01 `ANTHROPIC_API_KEY`, R3-01 `JARVIS_MULETILLAS`). La ronda 2 dejó escrito
  el criterio que lo decide —«si la ronda 3 encontrara otro, la convergencia habría que dársela
  por rota»— y se cumple. A eso se suma un arreglo aceptado en la ronda 2 y no ejecutado
  (R3-02). **Esto va al dueño**, con dos matices que conviene que tenga delante y que juegan a
  favor del trabajo:
  1. El método **sí** cambió. Los dos defectos que esta ronda confirma los encontró la propia
     ejecución de Verify (`evidence/run-3.md` §4 Fallos 1 y 2, `result: fail`), no esta revisión;
     en las dos rondas anteriores no se vio ninguno desde dentro. Esta revisión los reprodujo
     abriendo los ficheros, y no encontró **ningún** defecto de esa clase que el barrido de
     `run-3.md` §2.3 no hubiera visto ya.
  2. Lo que falló del barrido de `d568e67` está acotado y dicho: comprobó que el **valor** por
     defecto de las 24 `[=]` coincide con el del código (y coincide, verificado aquí), no qué
     hace el código con la variable. R3-01 y R3-03 son los dos casos que caen en ese hueco.
- **Límites de esta revisión:**
  - **No se abrió ningún fichero con valores reales**: ni `.env`, ni `.env.bak.20261112`, ni
    ningún `health-boost-*.json`. REQ-05 se juzgó sobre lo que la plantilla contiene: las 11
    claves vacías (las diez de AC-05.1 más `JARVIS_SESION`) y los 27 valores no vacíos, ninguno
    de los cuales es una credencial, un ID de hoja o de documento ni una ruta con datos de
    nadie. Que durante Build no se abriera ninguno de esos ficheros (AC-05.3) no es verificable
    desde aquí; se toma del registro.
  - **No se arrancó ningún proceso del producto.** El pipeline, el backend, el servicio de voz y
    el escuchador no se ejecutaron; su comportamiento se leyó del código
    (`status_pipeline.py:40-48,70-80,294-300,568-580`, `respaldar_memoria.py:35-56`,
    `rapido.py:48-70` con `main.py:22`, `servidor_voz.py:47-67,90-115,245-291,312-317`,
    `chat.py:586-628`, `main.py:260-345`, `escucha.py:55-92`, `servidor.py:33-36`,
    `entreno_pipeline.py:369-375`, `personalidad.py:21`).
  - **De las 10 comprobaciones del proyecto solo se ejecutó una**: `./venv/bin/python test_entorno.py`
    → `OK`, salida 0. Las otras nueve (7 `test_*.py`, `node test_vad.cjs`, `npm run build`) se
    toman de `evidence/run-3.md` §1. Sí se comprobó, sin tocar el árbol, que
    `git diff 1033957..HEAD -- requirements.txt dashboard/backend/requirements.txt` está vacío
    (NFR-02) y que fuera de `specs/` solo cambian `.env.example` y `test_entorno.py` (NFR-03).
  - **No se repitieron los experimentos E-01, E-03 ni E-04** (añadir una lectura a otro `.py`,
    la auditoría con `sys.addaudithook`, el anclaje desde `dashboard/`): habrían modificado
    ficheros del repositorio. Sí se rehízo por otra vía, leyendo objetos de git y sin tocar el
    árbol, la medición de AC-07.3: contra `665e2fb` faltan **19** nombres y son exactamente los
    de AC-01.2.
  - **No se recorrieron una a una las 36 filas «Cierto» de `run-3.md` §2.3.** Se comprobaron
    contra el código unas quince (las cuatro del bloque 1, `DRIVE_EXCEL_ID`, `KEEP_DOC_ID`,
    `KEEP_TXT`, las tres de Intervals, `JARVIS_USUARIO`, `GROQ_*`, `ANTHROPIC_API_KEY`,
    `JARVIS_BUCKET`, `GOOGLE_SA_JSON` en el respaldo, las del bloque 6) y la medición base
    entera. Ninguna falló.
  - **Lo que un comentario explica «bien» es un juicio.** AC-02.x, AC-04.x y NFR-05 se revisaron
    por inspección, como decidió `requirements.md` §4. No se montó el proyecto de cero en una
    máquina limpia.
  - **Las rutas `E:/…`** se comprobaron contra el código, no contra un disco.
  - **`evidence/run-3.md` no está en `d568e67`**: es un fichero sin seguir en el árbol de
    trabajo. Se juzgó tal y como se entregó.
  - **OQ-05** (si D-02 merece el ADR-0001) sigue abierta; no la decide una revisión.
  - **Independencia:** sí. Esta revisión se hizo en un agente aparte, a partir de los ficheros y
    del código, sin el informe de quien construyó la feature.
  - **Estado del árbol:** no se modificó ningún fichero del repositorio. Las mediciones se
    hicieron con scripts en el scratchpad y con `git show` / `git ls-tree`.

### 3.1 Qué conviene conservar

- **Las dos correcciones de `d568e67` son exactas**, verificadas contra el código y no contra su
  explicación: la cadena del enrutado (`main.py:267` → `chat.py:592` → `chat.py:625` →
  `main.py:331`) y el respaldo XTTS de `/voz` (`servidor_voz.py:312-317`). La plantilla dice hoy
  de esas dos variables algo que se sostiene línea a línea.
- **La medición base se reproduce entera, con un script independiente**: 33 `.py` trackeados, 17
  con lecturas, 53 ocurrencias, 38 nombres leídos, 38 claves declaradas, `leídas − declaradas` y
  `declaradas − leídas` vacías las dos, ninguna `VITE_*` entre las leídas, 6 `[!]` + 24 `[=]` +
  8 `[~]` = 38 sin ninguna clave sin marcador, 11 vacías + 27 con valor, y las diez de AC-05.1
  vacías. Y contra `665e2fb`, las 19 que faltaban, una a una.
- **El recuento ya no es el problema.** Es la primera ronda en la que ninguna cifra de la
  evidencia se cae al recontarla; las dos anteriores fallaron ahí.
- **`test_entorno.py` sigue siendo proporcionado y honesto**: 104 líneas, 5 `assert`, solo
  `re`/`subprocess`/`pathlib`, las tres defensas contra el verde falso en pie (autoexclusión,
  `cwd=RAIZ`, cordura) y una cabecera que dice qué se rompe si falla, dónde mira, por qué ahí y
  qué **no** comprueba.
- **La estructura de la plantilla responde a lo que pedía el diseño** (4+6+11+9+1+7 = 38, el
  bloque 1 aislado como mínimo, el 6 con su marca de exportación cierta: los cinco `load_dotenv`
  son los cinco que el diseño lista) y la regla de §5.4 se cumple: de las 11 vacías, diez están
  en la lista cerrada de las 14 y la undécima es `JARVIS_SESION`, con su comentario explicando
  la cadena vacía.

---

## 4. Guía de mantenimiento

Este fichero no se cambia una vez escrito.

- Las respuestas van en `feature-3-answers.md`, una línea por hallazgo:
  `R3-01: fixed (.env.example@<commit>)` o `R3-01: rejected: <razón>`. Un rechazo se apoya en los
  requisitos, en una decisión ya tomada o en evidencia.
- Tras la revisión del trabajo, la ronda siguiente es un fichero nuevo con el número siguiente.
- Un desacuerdo que sobreviva a una revisión, o rondas que dejen de converger —que es el caso de
  esta—, van al usuario por `decisions.md`.

### Fuente de verdad

- Este fichero es el registro canónico de lo que encontró esta ronda y de su veredicto.
- El fichero de respuestas registra cómo se resolvió cada hallazgo.
- El objetivo y sus fuentes son los artefactos revisados; este fichero nunca repite su contenido.
