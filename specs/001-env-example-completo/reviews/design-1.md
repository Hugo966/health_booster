---
artifact: review
feature: F001
kind: design
target: design.md@1
sources: [brief.md@2, requirements.md@2, decisions.md, .sdd/constitution.md, .sdd/architecture.md, .sdd/stack.yaml, .sdd/skills.yaml, CLAUDE.md, el código y .env.example del repositorio (2026-12-17)]
round: 1
verdict: changes-required
---

# Revisión: `design.md@1`, ronda 1

> Registra una ronda independiente de revisión: los hallazgos sobre el objetivo, juzgado
> contra las fuentes de las que salió, y el veredicto.
> La revisión juzga el trabajo, nunca la explicación de su autor, y nunca edita lo que revisa.
> Un fichero de revisión no se cambia una vez escrito. Las respuestas a sus hallazgos van en
> un fichero de respuestas aparte, y la ronda siguiente es un fichero nuevo.

---

## 1. Hallazgos anteriores

No aplica: es la ronda 1.

---

## 2. Hallazgos

### R1-01: §5.2 atribuye a `KEEP_TXT` un valor por defecto del código que no existe

- **Severidad:** Bloqueante
- **Dónde:** `design.md` §5.2, fila `KEEP_TXT` («Con default (`./keep.txt`)»)
- **Qué está mal:** `KEEP_TXT` **no tiene valor por defecto en el código**. El `./keep.txt`
  es el valor de EJEMPLO que la plantilla de hoy ya trae (`.env.example:14`), no un default
  del código. La fila lo clasifica además como «Con default», y AC-02.1 define ese carácter
  como «la plantilla dice **cuál** es el default del código». Como §5.2 ordena que «Build
  escribe los comentarios **desde esta tabla**, sin volver a deducirlos», el comentario
  saldría afirmando un default inexistente: exactamente el fallo que REQ-06 existe para
  cerrar (una plantilla que miente sobre el comportamiento por defecto), cometido mientras
  se arregla.
- **Evidencia:**
  - `status_pipeline.py:46` → `KEEP_TXT = os.getenv("KEEP_TXT")` — sin segundo argumento, o
    sea `None` si falta.
  - `entreno_pipeline.py:370` → `ruta = ruta or os.getenv("KEEP_TXT", "")` — el default es la
    cadena vacía, y `leer_keep` devuelve `""` (`if not ruta or not os.path.exists(ruta)`).
  - `grep -rn "keep.txt"` sobre los `.py` trackeados: ninguna aparición de `./keep.txt` como
    default; la única está en `.env.example:14`.
  - Contraste: las filas con default sí cuadran todas (`INTERVALS_REINTENTOS` 6,
    `INTERVALS_ESPERA_S` 60, `INTERVALS_ESPERA_MAX_S` 300, `OLLAMA_MODELO` `qwen2.5:7b`,
    `ELEVENLABS_MODELO` `eleven_v3`, etc.). `KEEP_TXT` es la única fila falsa de las 38.
- **Arreglo recomendado:** reclasificar `KEEP_TXT` como «opcional que degrada» (sin ella y
  sin `KEEP_DOC_ID`: aviso `keep vacío o no encontrado` y se salta el entreno) y dejar dicho
  que `./keep.txt` es el ejemplo de la plantilla, no un default del código — o, si se
  prefiere conservarlo como ejemplo, decirlo así en el comentario.

### R1-02: ASM-06 e IF-01 garantizan que «una clave vacía se comporta igual que una ausente» y el código lo desmiente

- **Severidad:** Bloqueante
- **Dónde:** `design.md` §10, ASM-06 (estado `Confirmed`); `design.md` IF-01, apartado
  «Compatibilidad»
- **Qué está mal:** la afirmación es falsa para al menos diez de las 38. En las lecturas
  envueltas en `int(...)` / `float(...)`, una clave **declarada y vacía** no cae al default:
  revienta con `ValueError`. Y en varias de texto, la vacía **no** equivale a la ausente, sino
  que cambia el comportamiento en silencio. Importa porque sobre esa garantía se apoyan dos
  cosas del propio diseño: que copiar la plantilla completa a un `.env` no cambia nada
  (IF-01), y que dejar `JARVIS_SESION` vacía es gratis (§5.2). Si Build publica alguna de
  esas claves vacía —que es lo natural cuando se duda—, el servicio de voz deja de arrancar.
- **Evidencia:**
  - `ValueError` con la clave vacía: `status_pipeline.py:74-76`
    (`int(os.getenv("INTERVALS_REINTENTOS", "6"))` y las dos esperas),
    `dashboard/backend/rapido.py:59` (`float(... "GROQ_TIMEOUT_MS" ...)`),
    `dashboard/tts/servidor_voz.py:60,62` (`float(... "ELEVENLABS_STABILITY" ...)`,
    `ELEVENLABS_SPEED`), `dashboard/tts/servidor_xtts.py:37,39` (`JARVIS_TTS_SPEED`,
    `JARVIS_TTS_TEMP`). En `servidor_voz.py` son de nivel de módulo (líneas 49-67): la
    excepción salta **al importar**, no al sintetizar.
  - Distinto sin dar error: `escucha.py:60` (`JARVIS_SESION` vacía → nombre de sesión `""`,
    no `"hugo"`), `servidor_voz.py:168` (`Path("")` → `.`, las muletillas no se encuentran),
    `proveedor.py:29,33` (`OLLAMA_URL` / `ANTHROPIC_MODELO` vacíos → petición a una URL vacía
    o modelo vacío), `rapido.py:51` (`GROQ_URL` vacía → `"".rstrip("/")`).
  - La base escrita en ASM-06 («en todos los casos que miran el valor (`.strip()` +
    `if not …`)») solo describe a una parte de las lecturas; las trece de arriba no la cumplen.
- **Arreglo recomendado:** corregir ASM-06 y la «Compatibilidad» de IF-01, y añadir a §5.2 la
  columna o la nota que diga **qué claves tienen que ir con su valor escrito en la plantilla**
  porque vaciarlas no equivale a quitarlas (las numéricas, por el `int`/`float`) y cuáles
  cambian en silencio si se dejan vacías. Para `JARVIS_SESION`, decir qué pasa con la cadena
  vacía en vez de dar por hecho que es inocua.

### R1-03: la comprobación se escanea a sí misma, así que nace en rojo

- **Severidad:** Bloqueante
- **Dónde:** `design.md` C-02 y §2 (el diagrama y «se comprueba a sí mismo con dos `assert`
  sobre textos de mentira»), con D-01 (§9.1)
- **Qué está mal:** el diseño fija tres cosas que juntas no se sostienen: (1) el script es un
  `test_entorno.py` **trackeado** en la raíz; (2) extrae los nombres con una expresión regular
  por líneas sobre **todos** los `.py` que lista `git ls-files '*.py'` — incluido él mismo; y
  (3) lleva dentro textos de mentira con forma de lectura, más una cabecera que explica qué se
  rompe (AC-07.5) y qué hacer con el rojo falso. Cualquier `os.getenv("LO_QUE_SEA")` escrito
  en sus propios fixtures o en su cabecera entra en el conjunto `leidas`, no está declarado en
  la plantilla, y el script falla contra un repositorio sano. Eso contradice AC-07.1 («se
  ejecuta y termina con éxito»), y es indistinguible del fallo de verdad que pide AC-07.2.
- **Evidencia:**
  - §2: «Las dos funciones son puras y reciben texto, así que el script se comprueba a sí
    mismo con dos `assert` sobre textos de mentira». Un texto que ejercite `leidas()` tiene
    por fuerza la forma `os.getenv("NOMBRE")`.
  - D-01 descarta `ast` precisamente porque hoy «no hay ni una aparición de
    `os.getenv`/`os.environ` dentro de un comentario o un docstring» (verificado: 0 con
    `tokenize` sobre los 17 ficheros). El propio fichero nuevo es el primer contraejemplo, y
    el diseño no lo cuenta entre sus modos de fallo (§8 solo contempla el comentario ajeno).
  - El script es un `.py` trackeado en la raíz (C-02), así que `git ls-files '*.py'` lo
    devuelve: no hay nada en el diseño que lo excluya.
- **Arreglo recomendado:** decidirlo en el diseño, no en Build: o el script se excluye a sí
  mismo de la lista (una línea, y dicho en la cabecera), o sus fixtures usan solo nombres que
  la plantilla ya declara, o se construyen de forma que la expresión regular no los vea. Sea
  cual sea, que quede escrito en C-02 y en §8.

### R1-04: T-01 carga con criterios que su entregable no puede cumplir, y T-02 escribe 7 claves sin ningún criterio de REQ-02/REQ-05

- **Severidad:** Bloqueante
- **Dónde:** `design.md` §11 (reparto de criterios), con §5.2 (la nota de `JARVIS_SESION`) y
  RISK-01
- **Qué está mal:** AC-02.1 («**cualquier** variable declarada en la plantilla» tiene uno de
  los tres caracteres) está asignado solo a T-01, cuyo entregable son los bloques 0 a 5 — las
  31 vivas. Las 7 claves del bloque 6 las escribe T-02, así que T-01 no puede entregar AC-02.1
  y T-02 no tiene ningún criterio que obligue a ponerles su carácter. Lo mismo con AC-05.2
  (los valores de ejemplo no vacíos salen del código), que aplica a lo que T-02 escribe. El
  caso con nombre es `JARVIS_SESION`: el propio diseño lo marca como «el único caso con un
  matiz de REQ-05» (su default en el código es el nombre de pila del autor) y lo escribe T-02,
  la tarea sin criterio de REQ-05. Y RISK-01 justifica partir la plantilla en dos tareas
  justamente «para que la revisión de REQ-05 sea clave por clave», cosa que la revisión de
  T-02 no hará si REQ-05 no está en sus criterios. La plantilla de la metodología pide que
  cada criterio lo entregue **al menos** una tarea, así que repetirlo está permitido; la
  propiedad de «sin repetir ninguno» que §12 se impone es lo que abre el hueco.
- **Evidencia:** §11, fila T-01 (AC-02.1, AC-05.1, AC-05.2 …) contra su columna «Entrega»
  («bloques 0 a 5, con las **31 variables vivas**»); fila T-02 (AC-01.1, AC-01.2, AC-03.1,
  AC-04.1) contra «las 7 variables de las piezas sin mantener»; `requirements.md@2` AC-02.1
  («Dado **cualquier** variable declarada en la plantilla»); `design.md` §5.2, párrafo de
  `JARVIS_SESION`; RISK-01; `escucha.py:60` (`os.environ.get("JARVIS_SESION", "hugo")`).
- **Arreglo recomendado:** añadir AC-02.1 y AC-05.2 también a T-02 (y, si se quiere, AC-05.3
  como criterio de las tres, que es de la feature entera), y ajustar la cuenta de §12 para que
  deje de exigir un reparto sin repeticiones.

### R1-05: las cifras de §1.1 no cuadran con el repositorio (45 lecturas, 72 líneas)

- **Severidad:** Menor
- **Dónde:** `design.md` §1.1 (`.env.example` «72 líneas»; «38 nombres distintos, 45
  lecturas») y §10, ASM-01 («Las 45 lecturas usan nombre literal»)
- **Qué está mal:** las lecturas son **53**, no 45 (52 si se cuentan pares fichero-variable
  distintos), y la plantilla tiene **71** líneas, no 72. La conclusión de ASM-01 no se mueve
  —comprobado aparte: las 53 usan nombre literal y ninguna aparece en comentario ni en
  docstring—, pero la base de la asunción cita un recuento que no es el del repositorio, y
  este proyecto rige por PR-006 («medir antes de adivinar») y por EP-009 (las cifras medidas).
- **Evidencia:** `git ls-files '*.py' | xargs grep -coE 'os\.(getenv|environ\.get)\(\s*["''][A-Za-z_]…'`
  suma 53 (9 en `status_pipeline.py`, 9 en `servidor_voz.py`, 5 en `proveedor.py`, 5 en
  `rapido.py`, 4 en `escucha.py`, 4 en `servidor_xtts.py`, 3 en `sheets.py`, 3 en
  `entreno_pipeline.py`, 2 en `formularios.py`, 2 en `respaldar_memoria.py`, 1 en cada uno de
  los siete restantes). `wc -l < .env.example` = 71 (el fichero acaba en salto de línea).
  Lo demás de §1.1 sí se verifica exacto: 17 ficheros, 38 nombres, 19 declaradas, 19 que
  faltan y 0 que sobran; los cinco `load_dotenv` son `status_pipeline.py`,
  `respaldar_memoria.py`, `sheets.py`, `proveedor.py` y `servidor_voz.py`; 9 bloques
  comentados; 7 `test_*.py` en la raíz; `venv/` tiene **4.852** ficheros `.py` (D-02, exacto);
  `scratchpad/` no está en `.gitignore` (de hecho el directorio ni existe).
- **Arreglo recomendado:** corregir las dos cifras en §1.1 y en ASM-01, o decir con qué
  criterio se contaron 45.

### R1-06: la expresión regular de D-01 solo acepta nombres en mayúsculas, y ese error cae del lado del verde

- **Severidad:** Menor
- **Dónde:** `design.md` §9.1, D-01 («seguidos de un literal en mayúsculas»)
- **Qué está mal:** D-01 elige la expresión regular sobre `ast` con el argumento de que,
  cuando se equivoca, «se equivoca hacia el rojo». Acotar el literal a mayúsculas rompe esa
  propiedad en una dirección concreta: un `os.getenv("mi_var")` —o cualquier nombre con
  minúsculas— no lo vería nadie, y eso es el verde falso que PR-001 prohíbe y que §8 ya
  identifica como el único fallo que no se detecta solo. Hoy las 38 son mayúsculas, así que no
  hay daño; el coste de cerrarlo es una clase de caracteres.
- **Evidencia:** D-01, texto citado; §8, fila «La comprobación da un **verde falso**»; las 38
  nombres medidos son todos `[A-Z_]`, luego ampliar la clase no añade ni un falso positivo hoy.
- **Arreglo recomendado:** capturar cualquier identificador (`[A-Za-z_][A-Za-z0-9_]*`) en vez
  de solo mayúsculas, y dejar la razón escrita junto a la expresión regular.

### R1-07: cómo se demuestra AC-07.3 queda sin definir, y una de las dos salidas deja un test frágil

- **Severidad:** Menor
- **Dónde:** `design.md` §11 (nota bajo la tabla) e IF-02 (operaciones)
- **Qué está mal:** AC-07.3 exige que la comprobación, corrida contra la plantilla de ANTES,
  falle nombrando las 19. IF-02 declara una sola operación, *(sin argumentos)*, que lee
  `.env.example` del árbol de trabajo, así que no hay forma de apuntarla a otra plantilla. La
  nota de §11 dice que se demuestra «ejecutándola contra la plantilla anterior sacada del
  histórico de git» sin decir cómo. Las dos lecturas posibles no son equivalentes: si el
  script lleva dentro un `git show <rev>:.env.example` permanente, el `assert` depende de
  dónde esté `HEAD` y deja de significar nada (o falla) en cuanto el cambio se commitea; si es
  una demostración de una vez, hay que registrarla como evidencia y no como parte del script.
- **Evidencia:** `requirements.md@2` AC-07.3; `design.md` IF-02, «Operaciones»; `design.md`
  §11, nota final.
- **Arreglo recomendado:** decir cuál de las dos es, y si es la permanente, cómo se ancla sin
  depender de `HEAD` (por ejemplo pasándole a la función pura `declaradas()` un texto fijo con
  las 19 ausencias, que es lo que de verdad prueba el criterio).

### R1-08: citas de secciones de `architecture.md` que no corresponden

- **Severidad:** Menor
- **Dónde:** `design.md` §1.1 («las piezas que §9.2 da por abandonadas»); y en las fuentes,
  `brief.md@2` REF-03 y §5.1, `requirements.md@2` REQ-04 («`architecture.md` §5 y §8»)
- **Qué está mal:** `architecture.md` §9.2 («Huecos y deuda») solo recoge el hueco del
  escuchador; quienes declaran `servidor.py` y `servidor_xtts.py` «restos de intentos
  anteriores» son §3.1 (líneas 186-187) y §8.3 («Compromisos y límites conocidos», líneas
  549-550). Las fuentes aprobadas van más desviadas: citan «§5 (piezas abandonadas)» —§5 es
  «Datos»— y «§8 (huecos conocidos)» —los huecos están en §9.2—. No cambia ninguna conclusión,
  pero PR-009 existe para que el porqué se encuentre donde se va a buscar, y estas remisiones
  mandan al sitio equivocado. Se registra contra las fuentes, no como licencia para que el
  diseño las cambie.
- **Evidencia:** índice de `architecture.md`: §5 «Datos» (línea 320), §8.3 «Compromisos y
  límites conocidos» (539), §9.2 «Huecos y deuda arquitectónica» (566), con el gap de
  `.env.example` en la línea 585 y el del escuchador en la 610.
- **Arreglo recomendado:** en el diseño, citar §8.3 (y §3.1) para las piezas abandonadas y
  §9.2 para el hueco. Las de `brief.md@2` y `requirements.md@2` se corrigen cuando toque
  tocarlos; no justifican una nueva aprobación.

### R1-09: la base escrita de ASM-05 en los requisitos aprobados es falsa (el diseño lo corrige bien)

- **Severidad:** Menor
- **Dónde:** `requirements.md@2` §5, ASM-05 («`scratchpad/` y los ficheros locales no van al
  repositorio»); corregido en `design.md` §9.1 D-02 y §10 ASM-05
- **Qué está mal:** `scratchpad/` no está en `.gitignore` (ni existe el directorio), así que la
  justificación escrita de ASM-05 en el artefacto aprobado no se sostiene. El diseño lo detecta,
  lo dice y pone otra base —git es el único canal entre las dos máquinas, luego lo que git no
  lleva no puede desincronizar— sin tocar ningún requisito, que es lo correcto. Se deja
  constancia para que la corrección no se pierda y para que nadie vuelva a apoyarse en la base
  vieja.
- **Evidencia:** `cat .gitignore` (no aparece `scratchpad`), `git check-ignore -v scratchpad/`
  → sin coincidencia (salida 1), `ls -d scratchpad` → no existe. La plantilla de hoy cita
  `python scratchpad/elegir_modelo.py` en el bloque de Groq, así que la carpeta se usa aunque
  no esté versionada.
- **Arreglo recomendado:** ninguno en el diseño. Dejarlo anotado para que Document o la próxima
  revisión de `requirements.md` arregle la base de ASM-05.

### R1-10: nada impide el verde con cero ficheros escaneados

- **Severidad:** Menor
- **Dónde:** `design.md` §8 (fila de `git`) y C-02 («Al fallar»)
- **Qué está mal:** el diseño es explícito en que un `except` que devolviera «cero ficheros
  leídos» sería el verde falso de PR-001, y hace bien en no capturar el error de `subprocess`.
  Pero el verde con cero ficheros también se alcanza **sin ninguna excepción**: `git ls-files`
  devuelve rutas relativas al directorio actual, así que lanzado desde otro sitio el listado
  sale vacío o parcial, `leidas` queda vacío, `leidas - declaradas` es el conjunto vacío y el
  script imprime `OK`. El diseño prohíbe el camino que lanza y deja abierto el que no lanza.
- **Evidencia:** C-02, «**No** se captura para devolver "0 variables leídas", que sería un
  verde falso»; §8, fila de `git`. Ninguna de las dos cubre el listado vacío sin error.
- **Arreglo recomendado:** anclar las rutas al directorio del propio script
  (`Path(__file__).resolve().parent`) y añadir un `assert` de cordura —que el listado traiga
  ficheros y que el número de nombres leídos no sea cero— con su razón en la cabecera.

---

## 3. Veredicto

- **Veredicto:** Changes required
- **Hallazgos bloqueantes:** 4 — R1-01, R1-02, R1-03, R1-04
- **Hallazgos menores:** 6 — R1-05, R1-06, R1-07, R1-08, R1-09, R1-10
- **Convergiendo:** no aplica (ronda 1)
- **Límites de esta revisión:**
  - **No se abrió** `.env`, `.env.bak.20261112` ni ningún `health-boost-*.json` (CON-01 y la
    instrucción de esta revisión). Todo lo que se afirma del comportamiento sale del código,
    de `.env.example` y de `.gitignore`.
  - **No se ejecutó nada del producto** ni se escribió en ninguna parte: solo lecturas,
    `grep`, `git ls-files`, `git check-ignore`, `wc` y un `tokenize` de la biblioteca estándar
    sobre los 17 ficheros, en un script temporal fuera del repositorio.
  - **No se verificó** que durante Design no se abriera ningún fichero con valores (§12 lo
    afirma): es una propiedad del registro de trabajo del autor, no del repositorio.
  - **No se verificó** la medición de ASM-04 (crontab de la VM y su log): no hay acceso a la
    VM desde aquí. Se acepta tal como la registró el usuario en `decisions.md` Q-04.
  - **No se comprobó** la cabecera de los siete `test_*.py` uno a uno; se leyó la de
    `test_meteo.py` como muestra del patrón que C-02 dice seguir.
  - Las cifras que sí se reprodujeron están en R1-05.
  - **Independencia:** sí. Esta revisión no escribió el diseño, no habló con su autor y no
    recibió su razonamiento: solo los ficheros y el repositorio.
  - **Fuera de los hallazgos, para quien recoja la revisión:** `state.yaml` dice «8 decisiones
    propias (D-01 a D-08)» y `design.md@1` solo trae D-01 a D-04. No es un hallazgo contra el
    diseño (ni `state.yaml` es una fuente contra la que se le juzgue), pero conviene mirar si
    se perdieron cuatro decisiones por el camino o si la línea del registro está de más. Y
    **OQ-05** (¿D-02 merece el ADR-0001?) sigue abierta: el diseño argumenta bien que no
    bloquea, pero la contesta el usuario, no la revisión.

### 3.1 Qué merece conservarse

- **La tabla de hechos de §5.2 es el núcleo del diseño y está bien hecha**: se comprobaron las
  38 filas contra el código y solo falla una (R1-01). Las referencias a líneas concretas son
  exactas: `status_pipeline.py:573-576` (el `sys.exit` que nombra las cuatro obligatorias),
  `status_pipeline.py:298-299` (el aviso de `DRIVE_EXCEL_ID`), `servidor_voz.py:93-94`
  (`RuntimeError("sin ELEVENLABS_API_KEY")`), y el `(aviso) sin JARVIS_BUCKET … no se sube
  nada.` con su `return 0` de `respaldar_memoria.py:51-53`. Que Build escriba los comentarios
  desde una tabla medida, en vez de volver a deducirlos, es lo que evita que el fichero nuevo
  repita el fallo del viejo.
- **D-02 y la medición de `venv/`** (4.852 ficheros `.py`, exacto) convierten la frontera de la
  comprobación en una decisión medida en vez de una preferencia, y de paso corrigen una base
  falsa que venía de los requisitos (R1-09).
- **El reparto de las 38 en seis bloques cierra sin solapes** (4+6+11+9+1+7) y coincide nombre
  a nombre con las 38 que lee el código y con las 19 de AC-01.2. La decisión de **mover** sin
  reescribir los tres bloques ya explicados (Groq, Ollama, `JARVIS_USUARIO`) es lo que hace
  verificable AC-02.4.
- **El matiz de §5.3 sobre `entreno_pipeline.py`** —punto de entrada documentado que no carga
  el `.env`, pero que en la práctica se arranca desde `status_pipeline.py`— es exacto y está
  resuelto como precisión y no como advertencia, que es lo que AC-03.3 permite.
- **La negativa a capturar el error de `git`** (C-02, §8) es la lectura correcta de PR-001;
  R1-10 solo pide extenderla al camino que no lanza.

---

## 4. Guía de mantenimiento

Este fichero no se cambia una vez escrito.

- Las respuestas van en `design-1-answers.md`, una línea por hallazgo:
  `R1-03: arreglado (design.md@2)` o `R1-03: rechazado: <razón>`. Un rechazo se apoya en los
  requisitos, en una decisión ya tomada o en evidencia.
- Tras una revisión, la ronda siguiente es un fichero nuevo con el número de ronda siguiente.
- Un desacuerdo que sobreviva a una revisión, o rondas que dejen de converger, van al usuario
  por el registro de decisiones de la feature.

### Fuente de verdad

- Este fichero es el registro canónico de lo que encontró esta ronda y de su veredicto.
- El fichero de respuestas registra cómo se resolvió cada hallazgo.
- El objetivo y sus fuentes son los artefactos revisados; este fichero nunca repite su
  contenido.
