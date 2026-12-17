---
artifact: review
feature: F001
kind: design
target: design.md@3
sources: [brief.md@2, requirements.md@2, decisions.md, .sdd/constitution.md, .sdd/architecture.md, .sdd/stack.yaml, CLAUDE.md, el código y .env.example del repositorio (2026-12-17)]
round: 3
verdict: approve
---

# Revisión: `design.md@3`, ronda 3

> Registra una ronda independiente de revisión: los hallazgos sobre el objetivo, juzgado
> contra las fuentes de las que salió, y el veredicto.
> La revisión juzga el trabajo, nunca la explicación de su autor, y nunca edita lo que revisa.
> Un fichero de revisión no se cambia una vez escrito. Las respuestas a sus hallazgos van en
> un fichero de respuestas aparte, y la ronda siguiente es un fichero nuevo.

---

## 1. Hallazgos anteriores

Los cinco se comprobaron **en `design.md@3` y contra el código**, no en
`design-2-answers.md`.

| Hallazgo | Respuesta | Estado | Nota |
|---|---|---|---|
| R2-01 (bloqueante) | Arreglado | **Resuelto** | §5.4 se invierte: enumera las **14** para las que vaciar equivale a quitar y la regla pasa a «toda clave que no esté en las 14 va con su valor escrito». Verificado contra el código clave por clave (detalle abajo): la partición 14 + 9 + 15 = 38 es **exacta**, sin solapes, sin omisiones, y coincide nombre a nombre con las 38 que leen los `.py` trackeados. Las 14 son todas seguras de publicar en blanco. La regla queda **cerrada**: una variable nueva sin clasificar cae del lado de «lleva valor» |
| R2-02 | Arreglado | **Resuelto** | `grep -nE '\b45\b' design.md` → **cero** resultados. §1.1, §1.3, ASM-01 y ASM-06 dicen 53. Recontado: 53 lecturas en 17 ficheros, 38 nombres distintos, `.env.example` 71 líneas |
| R2-03 | Arreglado | **Resuelto** | C-02 punto 1 lo dice donde se va a leer: la prueba de AC-07.2 «tiene que hacerse en **otro** fichero `.py` trackeado, nunca dentro del propio script, porque ahí no lo vería y la comprobación pasaría en verde», y manda ponerlo en la cabecera y en el plan. Comprobado que el plan lo lleva (`plan.md:290`, «un `.py` trackeado **que NO sea** …», con el «y se quita» detrás) |
| R2-04 | Arreglado | **Resuelto en parte** | ASM-06 (línea 592) dice ya «las ocho envueltas en `int(...)`/`float(...)`, **las ocho a nivel de módulo**», y es cierto: las ocho lecturas están en la columna 0 (`status_pipeline.py:74-76`, `rapido.py:59`, `servidor_voz.py:60,62`, `servidor_xtts.py:37,39`), y no hay ninguna novena envuelta en `int`/`float` en todo el repositorio. Pero IF-01 (líneas 217-218) resolvió la misma frase **ampliando el error en vez de quitarlo**: ahora atribuye «al importar el módulo» a las **nueve**, `JARVIS_PROVEEDOR` incluida, que no lo es. Ver R3-01 |
| R2-05 | Arreglado | **Resuelto** | `decisions.md` §3 línea 167: fila nueva que corrige la de arriba sin tocarla (append-only), con ASM-06 en `Rejected`, la medición, las dos rondas citadas y el puntero a `design.md@3` §5.4. Es lo que el hallazgo pedía |

### Verificación clave por clave de las 14 (lo que esta ronda tenía que comprobar)

Criterio aplicado: **¿se comporta igual una clave declarada y vacía (`X=`) que una clave
ausente?** Es lo que decide si puede publicarse en blanco sin romper una instalación.

| # | Clave | Evidencia en el código | ¿Vacía ≡ ausente? |
|---|---|---|---|
| 1 | `INTERVALS_API_KEY` | `status_pipeline.py:42` sin default; `:572-576` `missing = [… if not v]` → `sys.exit` | **Sí** (guarda `if not`) |
| 2 | `INTERVALS_ATHLETE_ID` | `status_pipeline.py:43`, misma guarda | **Sí** |
| 3 | `GOOGLE_SA_JSON` | `status_pipeline.py:44` + misma guarda; `sheets.py:48`, `formularios.py:238`, `entreno_pipeline.py:375`, `respaldar_memoria.py:44` con `os.environ[...]` | **Sí** — por la segunda mitad del criterio de §5.4: ausente da `KeyError`, vacía da `FileNotFoundError` en `from_service_account_file("")`; las dos paran el acceso a la hoja y se ven |
| 4 | `SHEET_ID` | `status_pipeline.py:45` + guarda; `sheets.py:71,117`, `formularios.py:246`, `ajustes.py:41`, `plan_pestanas.py:80` | **Sí**, igual que la anterior (`open_by_key("")` falla visible) |
| 5 | `DRIVE_EXCEL_ID` | `status_pipeline.py:47` sin default; `:298` `if not DRIVE_EXCEL_ID` → aviso | **Sí** |
| 6 | `KEEP_DOC_ID` | `entreno_pipeline.py:369` `or os.getenv(…,"").strip()` + `if doc_id`; `huecos.py:259` `if …strip() else` | **Sí** |
| 7 | `KEEP_TXT` | `status_pipeline.py:46` sin default (solo se nombra en el aviso `:296`); `entreno_pipeline.py:370` `ruta or os.getenv("KEEP_TXT","")` | **Sí** (`None` y `""` los dos falsy) |
| 8 | `JARVIS_USUARIO` | `personalidad.py:21` `.strip() or "el usuario"` | **Sí** |
| 9 | `ANTHROPIC_API_KEY` | `chat.py:592`, `proveedor.py:178` con `os.environ[...]` | **Sí, con matiz**: ausente da `KeyError` al crear el cliente; vacía **no** lo da (el SDK solo exige `api_key is not None`, `_client.py:214-268`) y el fallo llega como 401 en la primera petición. Las dos se ven y el asistente no contesta igual, así que cabe en la segunda mitad del criterio; y además **AC-05.1 la manda vaciar**, así que su sitio en las 14 no cambia nada |
| 10 | `GROQ_API_KEY` | `rapido.py:52` default `""` + `.strip()`; `:111` `bool(API_KEY and MODELO)` | **Sí** |
| 11 | `GROQ_MODELO` | `rapido.py:53` default `""` + `.strip()`; misma guarda | **Sí** (el vacío **es** el default) |
| 12 | `GROQ_ESFUERZO` | `rapido.py:67` default `""`; `:165` `if ESFUERZO` | **Sí** (el vacío es el default) |
| 13 | `ELEVENLABS_API_KEY` | `servidor_voz.py:49` default `""` + `.strip()`; `:93-94` `if not API_KEY: raise RuntimeError` | **Sí** |
| 14 | `JARVIS_BUCKET` | `respaldar_memoria.py:38` default `""` + `.strip()`; `:51-53` `if not BUCKET` → aviso y `return 0` | **Sí** |

**Ninguna de las 14 sobra**, que es la dirección peligrosa: ninguna tiene en el código un
default útil que se perdería al publicarla en blanco (las seis primeras y `KEEP_TXT` no
tienen default ninguno; `KEEP_DOC_ID`, `GROQ_*`, `ELEVENLABS_API_KEY` y `JARVIS_BUCKET` lo
tienen vacío; `JARVIS_USUARIO` tiene `or`).

**Y ninguna de las otras 24 debería estar dentro**: las **24** tienen todas un default **no
vacío** en el código, así que vaciarlas cambia el comportamiento. Comprobadas una a una,
incluidas las que no son ni ruta ni URL: `ELEVENLABS_VOICE_ID` (`servidor_voz.py:50`) lleva
`.strip()` pero **no** `or`, así que vacía manda un identificador vacío a la API, no la voz
del default — está bien clasificada fuera de las 14, que es donde el diseño la pone.

**El reparto 9 + 15 = 24 es exacto.** Las nueve que revientan: las ocho de `int`/`float`
—comprobado que son **exactamente** ocho en todo el repositorio y **las ocho en la columna
0**, con el fichero y la línea de la tabla de §5.4 correctos uno a uno— más
`JARVIS_PROVEEDOR`, que sí revienta (`ValueError: JARVIS_PROVEEDOR desconocido: ''`) pero
**no al importar**: ver R3-01. Las quince restantes nombradas en §5.4 son las que quedan, sin
solapes.

### La regla de §5.4 frente a AC-05.1 y a D-08

- **No choca con AC-05.1.** Verificado nombre a nombre: las **diez** claves que AC-05.1 manda
  vaciar (`INTERVALS_API_KEY`, `ANTHROPIC_API_KEY`, `GROQ_API_KEY`, `ELEVENLABS_API_KEY`,
  `SHEET_ID`, `DRIVE_EXCEL_ID`, `KEEP_DOC_ID`, `INTERVALS_ATHLETE_ID`, `JARVIS_BUCKET`,
  `JARVIS_USUARIO`) están **las diez dentro de las 14**. La aclaración que el diseño añade
  por si algún día no fuera así (manda AC-05.1 y el comentario avisa) es la prioridad
  correcta: Must sobre una regla de diseño.
- **D-08 es la única excepción, y está bien acotada.** `JARVIS_SESION` está en las 15, así
  que la regla pediría escribir su valor, y su valor es el nombre de pila del autor —
  `escucha.py:60`, `os.environ.get("JARVIS_SESION", "hugo")` —, que REQ-05 (Must) no deja
  reproducir en un repositorio público. El diseño no esconde el choque: lo nombra en §5.2 y
  otra vez en §5.4, deja la clave vacía, y **exige que su comentario diga qué pasa con la
  cadena vacía**, que es justo lo que la regla protege. Comprobado además que es la **única**
  de las 24 cuyo valor escrito infringiría REQ-05: las rutas `E:/jarvis_tts/...` no llevan
  datos de nadie, y `ELEVENLABS_VOICE_ID` sale del código y AC-05.2 lo permite
  expresamente.

### Cobertura de §11 y §12

**Ningún criterio se queda sin tarea.** Recontados los 24 de `requirements.md@2` contra el
reparto de §11: T-01 entrega 14, T-02 entrega 7, T-03 entrega 7 = 28 asignaciones; los
duplicados son los tres declarados (AC-02.1 y AC-05.2 en T-01 y T-02, AC-05.3 en las tres),
28 − 4 = **24 criterios distintos**, que son exactamente los 3 + 4 + 3 + 2 + 3 + 2 + 5 + 2 de
REQ-01 a REQ-08. Ninguno inventado, ninguno fuera de `requirements.md@2`. La tabla de §12
(requisitos → componente/interfaz) cubre los ocho REQ y los cinco NFR. Las 31 vivas de T-01
cuadran con los bloques 0-5 de C-01 (4 + 6 + 11 + 9 + 1) y las 7 de T-02 con el bloque 6.

---

## 2. Hallazgos

Solo lo que el `@3` introdujo o lo que las respuestas de la ronda 2 dejaron abierto.

### R3-01: IF-01 dice que las nueve revientan «al importar el módulo», y `JARVIS_PROVEEDOR` no

- **Severidad:** Menor
- **Dónde:** `design.md` IF-01, apartado «Compatibilidad», líneas 217-218
- **Qué está mal:** el arreglo de R2-04 cambió «cuatro a nivel de módulo» por una frase que
  mete a las **nueve** en el mismo saco: «nueve de ellas lanzan `ValueError` **al importar el
  módulo** —las ocho envueltas en `int(...)`/`float(...)` más `JARVIS_PROVEEDOR`—, **así que
  el proceso que las lee ni arranca**». Para las ocho es cierto y está medido. Para
  `JARVIS_PROVEEDOR` no: con la clave vacía el backend **arranca perfectamente**, se salta el
  precalentado **sin decir nada**, y el `ValueError` no llega hasta el primer mensaje. O sea
  que la frase promete un fallo ruidoso y temprano donde el comportamiento real es
  silencioso al arrancar y tardío al fallar — que es el tipo de afirmación que PR-001 y esta
  propia feature existen para quitar. Y vuelve a dejar el diseño diciendo dos cosas distintas
  del mismo hecho, que es literalmente lo que R2-04 señalaba.
- **Evidencia:** `proveedor.py:343` está dentro de `def obtener()` (línea 336) y el `raise
  ValueError` en `:352-354`, o sea en tiempo de llamada, no de importación;
  `dashboard/backend/main.py:75` está dentro de `_arranque()`, el manejador
  `@app.on_event("startup")` (línea 67), y solo compara con `"ollama"` — no lanza nada. Las
  ocho de `int`/`float` sí están en la columna 0 (`status_pipeline.py:74-76`,
  `rapido.py:59`, `servidor_voz.py:60,62`, `servidor_xtts.py:37,39`). El propio diseño lo
  dice bien en los otros dos sitios: la fila de `JARVIS_PROVEEDOR` de la tabla de §5.4 **no**
  dice «al importar» (sí lo dicen las ocho filas de arriba), y ASM-06 (línea 592) acota el
  «a nivel de módulo» a «**las ocho**». `decisions.md` §3 línea 167 arrastra la misma frase
  («nueve revientan al importar el módulo»), por si se corrige de paso.
- **Arreglo recomendado:** en IF-01, sacar `JARVIS_PROVEEDOR` del «al importar el módulo» y
  decir de ella lo que ya dice la tabla: revienta, pero en la primera llamada, y en el
  arranque se come la rama sin avisar. Dejar el «ni arranca» para las ocho.

### R3-02: la fila de §8 sobre publicar una clave vacía se quedó en la versión de @2 de la regla

- **Severidad:** Menor
- **Dónde:** `design.md` §8, fila «Una clave de la plantilla se publica **vacía** cuando su
  lectura va envuelta en `int`/`float`» (línea 466)
- **Qué está mal:** §5.4 se reescribió al revés en el `@3` —ya no obliga «a las ocho» sino a
  **las 24 que no están en las 14**— y la tabla de modos de fallo no siguió: el enunciado de
  la fila sigue acotado a `int`/`float` y su recuperación remite a «§5.4 **lista las ocho** y
  obliga a escribirlas con su valor», que es la redacción que R2-01 tumbó. Consecuencia
  concreta: el modo de fallo que de verdad motiva REQ-02 —**una de las 15 publicada vacía
  cambia de comportamiento sin dar ningún error**, `OLLAMA_MODELO=` vacía pidiéndole a Ollama
  un modelo sin nombre junto a un comentario que dice «con default: `qwen2.5:7b`»— no tiene
  fila en §8, y §8 es donde se va a mirar qué puede salir mal. No es bloqueante porque la
  obligación operativa sí está completa en §5.4 y en `plan.md:32`, así que Build no se queda
  sin la regla; lo que falta es el registro del fallo.
- **Evidencia:** `design.md:466` («su lectura va envuelta en `int`/`float`» … «§5.4 lista las
  ocho») frente a `design.md` §5.4 («toda clave que no esté en las 14 va con su valor
  escrito») y a REQ-02 («la consecuencia observable de dejarla **sin valor**»).
  `proveedor.py:32`: `os.getenv("OLLAMA_MODELO", "qwen2.5:7b")`, sin `or` ni `strip`.
- **Arreglo recomendado:** ampliar el enunciado de esa fila a «una clave que no está en las
  14 se publica vacía», y partir la detección en dos: las nueve se ven (el proceso revienta)
  y las quince **no se ven** — para esas la única red es la revisión clave por clave de T-01
  y T-02, que ya está en el diseño.

---

## 3. Veredicto

- **Veredicto:** Approve
- **Hallazgos bloqueantes:** 0
- **Hallazgos menores:** 2 — R3-01, R3-02
- **Convergiendo:** sí, y cerrado. Ronda 1: 4 bloqueantes + 6 menores. Ronda 2: 1 bloqueante
  + 4 menores. Ronda 3: 0 bloqueantes + 2 menores. El bloqueante de la ronda 2 está resuelto
  en el fondo **y en la forma**: la regla de §5.4 es ahora una lista cerrada verificada contra
  el código, no una lista de ejemplos. Los dos menores de esta ronda son frases del diseño que
  no acompañaron a los arreglos (una de ellas, R3-01, es el residuo de corregir R2-04
  ampliando el error de más); ninguno es un desacuerdo y **ninguno se rechaza nada, así que no
  hay nada que llevar al usuario** salvo OQ-05, que ya estaba.
- **Límites de esta revisión:**
  - **No se abrió** `.env`, `.env.bak.20261112` ni ningún `health-boost-*.json` (CON-01 y la
    instrucción de esta ronda). Todo lo que se afirma del comportamiento sale de los `.py`
    trackeados, de `.env.example` y del SDK instalado en el venv.
  - **No se ejecutó nada del producto** y no se escribió en el repositorio: solo lecturas,
    `grep`, `git ls-files`, `wc` y un script de comprobación de conjuntos **fuera** del
    repositorio, en el scratchpad de la sesión.
  - **Ronda acotada a propósito.** No se repitió la verificación de las rondas 1 y 2. De la
    tabla de §5.2 solo se recomprobaron las filas que sostienen el reparto 14 / 9 / 15 y los
    números de línea que ese reparto cita; el resto se verificó entero en la ronda 1 y no
    cambió en el `@3`. Tampoco se revisaron de nuevo C-02, D-01 a D-08, §7 ni la estructura de
    bloques de C-01, salvo para cuadrar los recuentos de §11 y §12.
  - **`plan.md` no es el objetivo de esta ronda.** Se leyeron dos líneas (32 y 290) solo para
    comprobar que los arreglos de R2-01 y R2-03 están donde la respuesta dice; no es una
    revisión del plan, que es lo que toca en la comprobación de consistencia de la fase.
  - **No se verificó** AC-05.3 («durante el trabajo no se abrió ningún fichero con valores»):
    es una propiedad del registro de trabajo del autor, no del repositorio.
  - **No se verificó** la medición de ASM-04 (crontab de la VM y su log): no hay acceso a la
    VM. Se acepta como la registró el usuario en `decisions.md` Q-04.
  - **OQ-05** (¿D-02 merece el ADR-0001?) sigue abierta y la contesta el usuario. No bloquea:
    el diseño es construible con ella abierta.
  - **Independencia:** sí. Esta revisión no escribió el diseño, no habló con su autor y no
    recibió su razonamiento. Leyó `design-1-answers.md` y `design-2-answers.md` porque la
    metodología lo manda a partir de la ronda 2, y comprobó cada arreglo en `design.md@3` y
    contra el código en vez de fiarse de ellos — de ahí que R2-04 salga «resuelto en parte».

### 3.1 Qué merece conservarse

- **La inversión de §5.4 es el mejor cambio que ha tenido este diseño**, y no por el
  contenido sino por la forma: una lista cerrada de «las buenas» hace que lo que nadie
  clasifique caiga del lado seguro. La frase que lo explica («una variable nueva que nadie
  clasifique cae por defecto del lado seguro») es lo que impide que alguien la «simplifique»
  a una lista de excepciones dentro de seis meses. Verificado: la partición es exacta contra
  las 38 que lee el código.
- **Que la lista de las 14 contenga sin excepción las diez de AC-05.1** no es casualidad y
  conviene que el diseño lo diga: es lo que hace que la regla de §5.4 y el criterio de
  seguridad no puedan empujar en direcciones contrarias.
- **El tratamiento de `JARVIS_SESION`**: es el único punto donde REQ-05 y la regla de §5.4 se
  cruzan, el diseño lo encuentra, decide con la prioridad correcta (Must sobre Should) y
  **además** se obliga a explicar la consecuencia de la cadena vacía en vez de dejarlo en
  «va vacía porque sí».
- **Las tablas con fichero y línea** (§5.2 y las nueve de §5.4). Son el tipo de hecho que
  cuesta medir y que no se vuelve a redescubrir; esta ronda las pudo verificar una a una en
  minutos precisamente porque están así.
- **El párrafo de §11 que explica por qué tres criterios se repiten entre tareas**, por la
  misma razón que ya dijo la ronda 2: sin la razón escrita, alguien lo «limpia» y reabre
  R1-04.

---

## 4. Guía de mantenimiento

Este fichero no se cambia una vez escrito.

- Las respuestas van en `design-3-answers.md`, una línea por hallazgo:
  `R3-01: arreglado (design.md@4)` o `R3-01: rechazado: <razón>`. Un rechazo se apoya en los
  requisitos, en una decisión ya tomada o en evidencia.
- El veredicto es `approve`: los dos hallazgos son menores, así que se contestan en el
  fichero de respuestas y la fase sigue sin abrir una ronda 4. Si se arreglan, se sube la
  versión del diseño; si se rechazan, basta la razón.
- Un desacuerdo que sobreviva a una revisión, o rondas que dejen de converger, van al usuario
  por el registro de decisiones de la feature.

### Fuente de verdad

- Este fichero es el registro canónico de lo que encontró esta ronda y de su veredicto.
- El fichero de respuestas registra cómo se resolvió cada hallazgo.
- El objetivo y sus fuentes son los artefactos revisados; este fichero nunca repite su
  contenido.
