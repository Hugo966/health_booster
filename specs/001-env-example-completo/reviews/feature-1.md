---
artifact: review
feature: F001
kind: feature
target: espacio de trabajo de la feature, rama `feature/001-env-example-completo` @ be9f53336bbed3fd9a1adb5710748a6a0e4fa7cf
sources: [requirements.md@2, design.md@4, plan.md@4, evidence/run-1.md]
round: 1
verdict: changes-required
---

# Review: la feature F001 entera (be9f533), ronda 1

> Registra una ronda de revisión independiente: los hallazgos sobre el objetivo, juzgado contra
> las fuentes de las que salió, y el veredicto.
> La revisión juzga el trabajo, nunca la explicación de quien lo hizo, y nunca edita lo revisado.
> Un fichero de revisión no se cambia una vez escrito. Las respuestas a sus hallazgos van en un
> fichero aparte, y la ronda siguiente es un fichero nuevo.

---

## 1. Hallazgos anteriores

No aplica: es la ronda 1 de la revisión de la feature.

---

## 2. Hallazgos

### R1-01: La plantilla dice que las TRES `VITE_*` viven en `.env.production`, y una de las tres no está ahí

- **Severidad:** Bloqueante
- **Dónde:** `.env.example:22-24` (bloque 0, la cabecera)
- **Qué está mal:** la cabecera afirma:

  > «Las tres variables del frontend (VITE_API_BASE, VITE_TTS_URL y VITE_JARVIS_PROVEEDOR) NO
  > se declaran aquí: Vite no lee este fichero. Viven en dashboard/frontend/.env.production,
  > que sí está en el repositorio.»

  `dashboard/frontend/.env.production` declara **dos** claves, `VITE_API_BASE` y `VITE_TTS_URL`.
  `VITE_JARVIS_PROVEEDOR` **no está en ese fichero**, y además es la única de las tres que se usa
  en **desarrollo**, modo en el que Vite **no lee** `.env.production` — lo dice el propio
  comentario de ese fichero: «`npm run dev` NO la usa». O sea que quien siga la remisión para
  configurarla llega al sitio equivocado y, si la escribe ahí, no surte efecto y nada avisa.

  Es el mismo fallo que REQ-03 previene una línea más abajo (declarar algo donde escribirlo no
  tiene efecto), y la clase de defecto que PR-001 prohíbe: contestar con un valor plausible en
  vez de con un error. AC-08.1 se cumple a la letra (la remisión existe y ninguna `VITE_*` está
  declarada como clave), pero REQ-08 exige nombrar **dónde se configuran**, y para una de las
  tres el sitio que nombra es falso.

- **Evidencia:**
  - `git show HEAD:dashboard/frontend/.env.production` → solo `VITE_API_BASE=` (línea 10) y
    `VITE_TTS_URL=/tts` (línea 11).
  - `git grep -n "VITE_"` sobre el código: `api.ts:3` (`VITE_API_BASE`), `voz.ts:203`
    (`VITE_TTS_URL`) y `chat.ts:29` (`VITE_JARVIS_PROVEEDOR`). Las tres se leen; solo dos se
    declaran en `.env.production`.
  - `chat.ts:27` documenta el uso real: «Override de entorno (`VITE_JARVIS_PROVEEDOR=falso`
    desarrolla el frontend sin…)». `HANDOFF.md:1011` y `:1103` lo confirman como override de
    desarrollo, no de compilación de producción.
  - Fuente contra la que choca: `requirements.md@2` REQ-08 («La plantilla DEBE nombrar […] dónde
    se configuran las variables `VITE_*` del frontend»); `constitution.md` PR-001.
- **Arreglo recomendado:** separar las dos afirmaciones en esa frase: que las tres existen y no
  se declaran aquí porque Vite no lee este fichero; que `VITE_API_BASE` y `VITE_TTS_URL` viven en
  `dashboard/frontend/.env.production` (compilación de producción) y que `VITE_JARVIS_PROVEEDOR`
  es un override de desarrollo que se pasa en el entorno de `npm run dev` (hoy no está en ningún
  fichero del repositorio). Es un cambio de una frase en `.env.example`; no toca ningún `.py`
  ni `.ts`, así que no roza NFR-03.

---

### R1-02: `design.md@4` §5.2 quedó desfasado sobre `JARVIS_SESION` y nadie subió su versión

- **Severidad:** Menor
- **Dónde:** `design.md@4` §5.2, fila `JARVIS_SESION`; contrastar con `.env.example:228-238`
- **Qué está mal:** §5.2 es, por su propio encabezado, la tabla de la que Build escribe los
  comentarios «sin volver a deducirlos». Su fila dice que el default de `JARVIS_SESION` es «un
  nombre de sesión **fijo**, el que está en `escucha.py`». Desde `1033957` eso ya no es cierto:
  el código lo usa como **base** a la que pega la fecha. La plantilla entregada dice lo correcto
  (base + fecha), o sea que el entregable se **apartó** de su fuente para seguir al código — que
  es lo acertado —, pero el diseño aprobado se quedó con el hecho viejo y sigue en `@4`. Quien
  vuelva a §5.2 como «fuente de los hechos» (que es lo que el propio documento promete) leerá el
  dato caducado.
- **Evidencia:**
  - `dashboard/escucha/escucha.py:61` → `SESION_BASE = os.environ.get("JARVIS_SESION", "hugo")`;
    `:64-71` → `sesion()` devuelve `f"{SESION_BASE}-{time.strftime('%Y-%m-%d')}"`.
  - `dashboard/frontend/src/lib/chat.ts:68` → `const SESION_BASE = "hugo"`; `:78-85` →
    `idSesion()` devuelve `${SESION_BASE}-${hoyISO()}`. La plantilla y el código coinciden.
  - `design.md@4` sigue con `version: 4` y sin entrada de revisión posterior al cambio.
  - `sdd-methodology`, principio 8 («Changes propagate»): lo derivado de algo que cambió se
    vuelve a comprobar.
- **Arreglo recomendado:** corregir esa fila de §5.2 (y la frase de §5.2 que habla del «nombre de
  sesión por defecto») subiendo `design.md` a `@5`, o dejar registrada la desviación en las
  respuestas a esta revisión si se prefiere tocarlo en Document. La plantilla no cambia.

---

### R1-03: Varios recuentos de `evidence/run-1.md` no se reproducen

- **Severidad:** Menor
- **Dónde:** `evidence/run-1.md` §2.1, inspecciones I-03, I-09 e I-13, y §2.2 experimento E-03
- **Qué está mal:** la evidencia manda decir «lo observado». Cuatro de sus cifras no salen al
  repetir la medición. Ninguna cambia un `Pass` —los cuatro criterios afectados se cumplen—,
  pero una evidencia con números que no se reproducen deja de servir como registro.
- **Evidencia:**
  - **I-03 (AC-02.1):** dice «(4 `[!]` del bloque 1 + `ANTHROPIC_API_KEY` + `ELEVENLABS_API_KEY`;
    **7** `[~]`; **25** `[=]`)». Contadas las 38 claves con su marcador más cercano hacia arriba:
    6 `[!]`, **8** `[~]` (`DRIVE_EXCEL_ID`, `KEEP_DOC_ID`, `KEEP_TXT`, `JARVIS_USUARIO`,
    `GROQ_API_KEY`, `GROQ_MODELO`, `GROQ_ESFUERZO` y **`JARVIS_BUCKET`**) y **24** `[=]`. La
    suma da 38 en los dos casos, y el reparto que sí es cierto —el que importa— es que los 38
    coinciden uno a uno con el carácter de `design.md@4` §5.2.
  - **I-09 (AC-03.3):** dice «6 coincidencias». El `grep -n -i -E "export|no carga el .env|NO
    CARGAN EL" .env.example` devuelve **7** (187, 217, 218, 219, 221, 236, 246). La conclusión
    —ninguna advertencia de exportación fuera del bloque 6, y la 187 es la aclaración de
    AC-03.2— sí se sostiene.
  - **I-13 (AC-05.2):** dice que de los 27 valores no vacíos, «**25** aparecen en el código como
    default literal del `os.getenv`/`os.environ.get` **de su propia variable**» y que los otros
    dos son `./health-boost-XXXXXX.json` y `./keep.txt`. Son **22** los que son el default de su
    propia variable; **cinco** no lo son: esos dos, más `OLLAMA_MODELO=qwen2.5:3b` (el default es
    `qwen2.5:7b`; `qwen2.5:3b` solo aparece en `comparar.py:37`, que es otra cosa),
    `GROQ_MODELO=openai/gpt-oss-120b` (default `""`; el valor solo aparece en un **comentario**,
    `rapido.py:66`) y `GROQ_ESFUERZO=low` (default `""`; `"low"` no aparece en `rapido.py`).
    AC-05.2 se cumple igual por su segunda vía (identificadores públicos genéricos) y AC-06.2 da
    los tres por buenos explícitamente, pero la frase de I-13 no describe lo observado.
  - **E-03 (AC-07.4 / NFR-01):** dice «**58** ficheros abiertos, y de ellos … **57** `.py` del
    repositorio y `.env.example`». Repetido el hook: 58 `open` en total, de los cuales **35** son
    del repositorio (32 `.py` trackeados —`git ls-files '*.py'` da 33, menos el propio script— y
    `.env.example`) y **23** son `.pyc`/módulos de la biblioteca estándar bajo
    `/usr/lib/python3.12`. Lo que el experimento demuestra —0 eventos de red, 1 subproceso
    (`git ls-files '*.py'`) y ningún fichero sensible— se reproduce exactamente.
- **Arreglo recomendado:** `evidence/run-1.md` registra una ejecución y no se edita (su §6). Las
  cifras corregidas se recogen en las respuestas a esta revisión, o en la ejecución 2 si la hay.

---

### R1-04: La justificación de REQ-08 arrastra el mismo error que R1-01

- **Severidad:** Menor
- **Dónde:** `requirements.md@2` REQ-08, párrafo «Justificación»
- **Qué está mal:** dice «son 3 variables que el frontend lee (`VITE_API_BASE`, `VITE_TTS_URL`,
  `VITE_JARVIS_PROVEEDOR`) y viven en `dashboard/frontend/.env.production`, que sí está
  trackeado». La primera mitad es cierta; la segunda no lo es para la tercera variable. La
  plantilla no inventó el error: lo heredó de su fuente aprobada, así que arreglar solo
  `.env.example` deja el requisito diciendo algo falso para la próxima persona que lo lea.
- **Evidencia:** la misma de R1-01. `requirements.md@2` está `approved`, así que corregirlo es
  una decisión del usuario, no del equipo.
- **Arreglo recomendado:** al contestar R1-01, poner al usuario la corrección de esa frase de
  REQ-08 (es texto de justificación, no cambia el comportamiento exigido ni ningún criterio, así
  que debería bastar con subir `requirements.md` a `@3` dejándolo dicho). Si se prefiere no tocar
  un requisito aprobado, dejarlo apuntado para Document.

---

### R1-05: La plantilla manda ejecutar `scratchpad/elegir_modelo.py`, que el repositorio no lleva

- **Severidad:** Menor
- **Dónde:** `.env.example:142` (comentario de `GROQ_MODELO`)
- **Qué está mal:** el comentario dice «Para elegir sustituto: `python scratchpad/elegir_modelo.py`
  (los mide con tu clave)». `scratchpad/` no está trackeado (`git ls-files scratchpad` → vacío) y
  ese fichero no existe ni en esta máquina. En un repositorio público, quien clone y llegue a esa
  línea no tiene ese script. Es texto **anterior** a la feature, conservado tal cual por AC-02.4
  («lo que ya estaba explicado no se empobrece»), así que no es un defecto introducido aquí; pero
  la feature es justamente la que convierte la plantilla en el documento que se lee para montar
  el proyecto (NFR-05), y esa línea ya no se sostiene.
- **Evidencia:** `git ls-files scratchpad` no devuelve nada; `ls scratchpad/elegir_modelo.py` →
  «No such file or directory». `.env.example:142`.
- **Arreglo recomendado:** no arreglarlo dentro de esta feature (AC-02.4 protege ese texto y
  cambiarlo ampliaría el alcance). Anotarlo como candidato de roadmap: o se trackea el script, o
  el comentario deja de prometerlo.

---

## 3. Veredicto

- **Veredicto:** Changes required
- **Hallazgos bloqueantes:** 1 — R1-01
- **Hallazgos menores:** 4 — R1-02, R1-03, R1-04, R1-05
- **Convergiendo:** no aplica (ronda 1)
- **Límites de esta revisión:**
  - **No se abrió ningún fichero con valores reales.** Ni `.env`, ni `.env.bak.20261112`, ni
    ningún `health-boost-*.json`. REQ-05 / AC-05.3 se comprobó sobre lo que la plantilla
    **contiene**, contrastando sus 27 valores no vacíos con el código; que durante Build no se
    abriera ninguno de esos ficheros no es verificable desde aquí y se toma del registro de la
    feature.
  - **No se arrancó ningún proceso del producto.** Las afirmaciones de `design.md@4` §5.4 sobre
    qué revienta con una clave declarada y vacía se verificaron **leyendo** el código
    (`status_pipeline.py:74-76`, `rapido.py:59` + `main.py:22`, `servidor_voz.py:60,62`,
    `servidor_xtts.py:37,39`, `proveedor.py:343-354`, `main.py:75`), igual que hizo la evidencia.
  - **Lo que un comentario explica «bien» es un juicio.** AC-02.x, AC-04.x y NFR-05 se revisaron
    por inspección, como decidieron `requirements.md@2` §4 y la propia evidencia. No se montó el
    proyecto de cero en una máquina limpia.
  - **Las rutas `E:/…`** (`JARVIS_MULETILLAS`, `JARVIS_XTTS_DIR`, `JARVIS_REF_AUDIO`,
    `JARVIS_TTS_MODELO`) se comprobaron contra el código, que es lo que piden AC-05.2 y AC-06.2;
    que existan en la máquina donde corre la voz no se comprobó.
  - **La lista de impacto en documentación** no se juzgó: ni el diseño ni la evidencia la
    declaran, y es la fase Document la que la produce. No se encontró nada que impida escribirla.
  - **OQ-05** (si D-02 merece el ADR-0001) sigue abierta y no la decide una revisión.
  - **Independencia:** sí. Esta revisión se hizo en un agente aparte, sin el informe de quien
    construyó la feature, leyendo los ficheros y ejecutando las comprobaciones.
  - **Estado del árbol:** las comprobaciones que tocaron ficheros (añadir un
    `os.getenv("ZZZ_PRUEBA")` a `dashboard/backend/huecos.py`, y poner la plantilla de `665e2fb`
    en su sitio) se revirtieron. `git status --porcelain` quedó como estaba al empezar
    (`state.yaml` modificado por la sesión que encargó esta revisión, y `evidence/run-1.md` sin
    seguir). No se cambió ningún `.py`, `.ts`, `.env.example`, requisito, diseño ni plan.

### 3.1 Qué conviene conservar

- **Las tres defensas contra el verde falso de `test_entorno.py` están, y funcionan**: el script
  se excluye de su propia lista (`if f != YO`), ancla las rutas a su carpeta
  (`Path(__file__).resolve().parent`, con `cwd=RAIZ` en el `subprocess`) y lleva el `assert` de
  cordura. Reproducido: la comprobación pasa (`OK`, salida 0) con el repositorio sano, falla con
  salida 1 nombrando `ZZZ_PRUEBA` cuando se añade una lectura a otro `.py` trackeado, y falla
  nombrando **las 19** variables exactas de AC-01.2 contra la plantilla de `665e2fb`. `check=True`
  con `stderr` sin capturar deja ver el `fatal: not a git repository` en vez de tragárselo.
- **La tabla de hechos de `design.md@4` §5.2 es, salvo la fila de R1-02, exacta.** Se contrastó
  variable a variable contra el código: los defaults (`6`/`60`/`300`, `ollama`, `qwen2.5:7b`,
  `claude-sonnet-5`, `3000`, `eleven_v3`, `eleven_flash_v2_5`, `0.0`, `1.0`, `1.15`, `0.65`,
  `small`, las URLs y las rutas), los `os.environ[...]` que dan `KeyError`
  (`sheets.py:48,71`, `formularios.py:238,246`, `ajustes.py:41`, `plan_pestanas.py:80`,
  `proveedor.py:178`, `chat.py:592`, `respaldar_memoria.py:44`, `entreno_pipeline.py:375`), el
  `sys.exit("Faltan variables en .env: …")` de `status_pipeline.py:573-576` al principio de
  `main()`, los dos avisos literales (`DRIVE_EXCEL_ID` y «keep vacío o no encontrado»), el
  `RuntimeError("sin ELEVENLABS_API_KEY")` de `servidor_voz.py:93` y el `return 0` de
  `respaldar_memoria.py` sin bucket. Los cinco `load_dotenv` son los cinco que dice §1.1.
- **La regla de §5.4 se cumple en la plantilla**: de las 38 claves solo 11 están vacías; diez
  están dentro de la lista cerrada de las 14 y la undécima es `JARVIS_SESION`, la excepción
  deliberada de D-08, cuyo comentario dice qué pasa con la cadena vacía. Las 24 que no pueden
  vaciarse llevan su valor escrito, y las nueve que revientan lo advierten donde se van a leer.
- **REQ-05 se sostiene clave por clave**: las diez de AC-05.1 están vacías y ninguno de los 27
  valores no vacíos es un dato de nadie. `AC-01.3` reproducido: las 19 claves de `665e2fb` siguen
  las 19, con el mismo nombre, y las añadidas son exactamente las 19 de AC-01.2.
- **NFR-03 está más limpio de lo que la evidencia pudo decir**: la línea base viva es `main`, que
  ya contiene `1033957`; el diff `main..HEAD` **no toca ningún `.py` ni `.ts` del producto**, solo
  `.env.example`, `test_entorno.py` y `specs/`. La salvedad que §3 de la evidencia explica se
  disuelve sola contra la línea base de hoy.
- **La suite entera, reejecutada**: 8/8 `test_*.py`, `node test_vad.cjs` → `OK`, y
  `npm run build` del frontend en verde (857 módulos, el aviso de chunk >500 kB es anterior).
  `git diff 665e2fb..HEAD -- requirements.txt` sigue vacío.

---

## 4. Guía de mantenimiento

Este fichero no se cambia una vez escrito.

- Las respuestas van en `feature-1-answers.md`, una línea por hallazgo:
  `R1-01: fixed (.env.example@be9f533+)` o `R1-01: rejected: <razón>`. Un rechazo se apoya en los
  requisitos, en una decisión ya tomada o en evidencia.
- Tras la revisión del trabajo, la ronda siguiente es un fichero nuevo con el número siguiente.
- Un desacuerdo que sobreviva a una revisión, o rondas que dejen de converger, van al usuario por
  `decisions.md`.

### Fuente de verdad

- Este fichero es el registro canónico de lo que encontró esta ronda y de su veredicto.
- El fichero de respuestas registra cómo se resolvió cada hallazgo.
- El objetivo y sus fuentes son los artefactos revisados; este fichero nunca repite su contenido.
