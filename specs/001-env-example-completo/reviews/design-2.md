---
artifact: review
feature: F001
kind: design
target: design.md@2
sources: [brief.md@2, requirements.md@2, decisions.md, .sdd/constitution.md, .sdd/architecture.md, .sdd/stack.yaml, .sdd/skills.yaml, CLAUDE.md, el código y .env.example del repositorio (2026-12-17)]
round: 2
verdict: changes-required
---

# Revisión: `design.md@2`, ronda 2

> Registra una ronda independiente de revisión: los hallazgos sobre el objetivo, juzgado
> contra las fuentes de las que salió, y el veredicto.
> La revisión juzga el trabajo, nunca la explicación de su autor, y nunca edita lo que revisa.
> Un fichero de revisión no se cambia una vez escrito. Las respuestas a sus hallazgos van en
> un fichero de respuestas aparte, y la ronda siguiente es un fichero nuevo.

---

## 1. Hallazgos anteriores

Cada arreglo se comprobó en `design.md@2` y contra el repositorio, no contra
`design-1-answers.md`.

| Hallazgo | Respuesta | Estado | Nota |
|---|---|---|---|
| R1-01 | Arreglado | **Resuelto** | §5.2, fila `KEEP_TXT`: pasa a «Opcional que degrada — **NO tiene default en el código**» y dice que `./keep.txt` es el valor de ejemplo de la plantilla. Verificado: `status_pipeline.py:46` la lee sin segundo argumento, `entreno_pipeline.py:370` con `""`. Ninguna otra de las 38 filas afirma un default que el código no tenga |
| R1-02 | Arreglado | **Resuelto en parte** | ASM-06 pasa a `Rejected`, IF-01 «Compatibilidad» se reescribe y §5.4 es nueva. Las **ocho** `int`/`float` están exactas, una a una, con fichero y línea (verificado contra el código). Pero la segunda lista —«las que cambian en silencio»— enumera **cinco** de las **dieciséis** que hay, y de ahí sale el único bloqueante de esta ronda: ver R2-01. La parte del hallazgo que hablaba de `int`/`float` y de `JARVIS_SESION` sí está cerrada |
| R1-03 | Arreglado | **Resuelto** | La exclusión de sí mismo está escrita en los cuatro sitios que la respuesta dice (C-02 punto 1, el diagrama de §2, la fila nueva de §8 y la cabecera que la tarea tiene que escribir). Abre un hueco menor en cómo se demuestra AC-07.2: R2-03 |
| R1-04 | Arreglado | **Resuelto** | §11: T-02 gana AC-02.1, AC-05.2 y AC-05.3, y AC-05.3 está en las tres tareas. §12 ya no exige un reparto sin repeticiones. Recontado: T-01 14, T-02 7, T-03 7 = 28 asignaciones, 24 criterios distintos, ninguno sin tarea, ninguno inventado. La decisión de no añadir AC-05.1 a T-02 es correcta: sus diez claves están todas en los bloques 1 a 5 |
| R1-05 | Arreglado | **No resuelto** | §1.1 y §1.3 dicen ya **53** lecturas y **71** líneas (las dos reproducidas: 53 lecturas en 17 ficheros, `wc -l` = 71). Pero **ASM-06 §10 sigue diciendo «Las 45 lecturas usan nombre literal»**, que es la mitad del arreglo que la respuesta da por hecho. Ver R2-02 |
| R1-06 | Arreglado | **Resuelto** | D-01 captura `[A-Za-z_][A-Za-z0-9_]*` en los dos lados y deja escrita la razón. Comprobado con esa clase sobre el repositorio: 38 nombres leídos, 19 declarados, los 19 que faltan son exactamente los de AC-01.2, 0 sobrantes |
| R1-07 | Arreglado | **Resuelto** | IF-02 dice cuál de las dos lecturas es: no hay segunda operación, el script no acepta la ruta de otra plantilla, y AC-07.3 se demuestra una vez a mano guardando la salida como evidencia. Era lo que el hallazgo pedía decidir |
| R1-08 | Arreglado | **Resuelto** | §1.1 cita ahora `architecture.md` §3.1 y §8.3 para las piezas abandonadas y §9.2 para el hueco, y advierte de la errata de las fuentes aprobadas sin tocarlas. Verificado: §3.1 líneas 186-187 y §8.3 líneas 549-550 dicen «restos de intentos anteriores»; el hueco de `.env.example` está en §9.2, línea 585 |
| R1-09 | Nada que arreglar | **Resuelto** (no requería cambio) | El diseño mantiene la base corregida de ASM-05 (§9.1 D-02 y §10) y la errata queda apuntada en `decisions.md` §4 para Document |
| R1-10 | Arreglado | **Resuelto** | C-02 puntos 2 y 3 y la fila nueva de §8: rutas ancladas a `Path(__file__).resolve().parent` y `assert` de cordura. El anclaje cierra el verde falso de verdad, porque elimina la dependencia del directorio de lanzamiento en vez de intentar detectarla |

---

## 2. Hallazgos

Solo lo que la revisión introdujo o lo que las respuestas dejaron abierto.

### R2-01: §5.4 enumera cinco de las dieciséis claves que cambian de comportamiento al dejarse vacías, y la regla que impone a Build solo cubre esas cinco

- **Severidad:** Bloqueante
- **Dónde:** `design.md` §5.4, párrafo «**Las que cambian en silencio si van vacías**, sin dar
  error»; con §5.2 («Build escribe los comentarios **desde esta tabla**») e IF-01
  «Compatibilidad»
- **Qué está mal:** §5.4 existe porque R1-02 demostró que una clave **declarada y vacía** no
  equivale a una ausente, y su conclusión operativa es la regla «toda clave **de las dos
  listas** va con su valor escrito en la plantilla, nunca vacía». La primera lista (las ocho
  `int`/`float`) está completa y exacta. La segunda no: nombra cinco (`JARVIS_SESION`,
  `JARVIS_MULETILLAS`, `OLLAMA_URL`, `GROQ_URL`, `ANTHROPIC_MODELO`) cuando son **once** más
  las que caen en ese mismo mecanismo, con el mismo código delante. Como la regla se define
  *por pertenencia a las listas*, las once quedan **sin obligación de llevar valor**, y
  `JARVIS_XTTS_DIR=` vacía es exactamente tan plausible como `JARVIS_MULETILLAS=` vacía —su
  default es una ruta de Windows que invita a dejarla en blanco— con el mismo resultado:
  `Path("")` es `.`, y no da error. Importa por dos razones concretas, no por simetría:
  1. **REQ-02 pide el caso vacío, no el ausente.** Su enunciado es «Para cada variable
     declarada, la plantilla DEBE decir su carácter y la consecuencia observable de dejarla
     **sin valor**». La columna de §5.2 es «Qué pasa si **falta**», y §5.4 es el único sitio
     donde el diseño cubre la diferencia. Para esas once, Build escribirá —«desde esta tabla,
     sin volver a deducirlo»— la consecuencia del caso ausente como si fuera la del vacío.
  2. **Es el fallo que la feature viene a cerrar, en la propia plantilla.** Un comentario que
     dice «con default: `qwen2.5:7b`» junto a `OLLAMA_MODELO=` vacía promete un
     comportamiento que no ocurre (PR-001), que es el mismo defecto que ASM-06 tenía y que
     esta sección se escribió para quitar.
- **Evidencia:** medido el 2026-12-17 sobre las 53 lecturas. De las 38 claves, **24** se
  comportan distinto vacías que ausentes; §5.4 cubre 13 (8 + 5). Las once que faltan, con su
  línea:
  - `OLLAMA_MODELO` — `proveedor.py:32` (`"qwen2.5:7b"` → `""`)
  - `ELEVENLABS_VOICE_ID` — `servidor_voz.py:50`; `ELEVENLABS_MODELO` — `:55`;
    `ELEVENLABS_MODELO_RAPIDO` — `:57` (los tres: identificador vacío a la API)
  - `JARVIS_XTTS_DIR` — `servidor_voz.py:66` y `servidor_xtts.py:32`; `JARVIS_REF_AUDIO` —
    `:67` y `:34`; `JARVIS_TTS_MODELO` — `servidor.py:36` (los tres: **el mismo mecanismo de
    ruta vacía** que el `JARVIS_MULETILLAS` que sí está en la lista, `servidor_voz.py:168`)
  - `JARVIS_BACKEND` — `escucha.py:55`; `JARVIS_TTS` — `:56`; `JARVIS_STT` — `:81`
  - `JARVIS_PROVEEDOR` — **no cae en ninguna de las dos listas y rompe**: vacía,
    `proveedor.py:343` deja `base = ""` y `crear()` lanza
    `ValueError("JARVIS_PROVEEDOR desconocido: ''")` (líneas 352-354), mientras `main.py:75`
    se salta el precalentado sin decir nada. La primera lista se declara «las ocho que
    revientan si van vacías», acotada a `int`/`float`, así que esta novena no aparece en
    ningún sitio
  - *(Caveat, por honestidad: `GOOGLE_SA_JSON`, `SHEET_ID` y `ANTHROPIC_API_KEY` se leen con
    `os.environ[...]` y vacías dan `""` en vez de `KeyError`; fallan igual y se ven igual, así
    que no se cuentan aquí.)*
- **Arreglo recomendado:** cerrar §5.4 por enumeración y no por ejemplos: o completar la
  segunda lista con las once (y sacar `JARVIS_PROVEEDOR` del limbo entre las dos), o
  sustituir las dos listas por el criterio inverso —**las catorce claves para las que vacía
  SÍ equivale a ausente**, que son las que pueden publicarse en blanco— que es la lista corta
  y la que Build necesita para no equivocarse. Las catorce medidas son `INTERVALS_API_KEY`,
  `INTERVALS_ATHLETE_ID`, `GOOGLE_SA_JSON`, `SHEET_ID`, `DRIVE_EXCEL_ID`, `KEEP_DOC_ID`,
  `KEEP_TXT`, `JARVIS_USUARIO`, `ANTHROPIC_API_KEY`, `GROQ_API_KEY`, `GROQ_MODELO`,
  `GROQ_ESFUERZO`, `ELEVENLABS_API_KEY` y `JARVIS_BUCKET` — que incluye, sin excepción, las
  diez que AC-05.1 manda vaciar, así que el choque que §5.4 descarta sigue descartado por la
  misma medición.

### R2-02: ASM-06 sigue diciendo «45 lecturas» después de que R1-05 se diera por arreglado

- **Severidad:** Menor
- **Dónde:** `design.md` §10, ASM-06, segundo guion («Las 45 lecturas usan nombre literal» en
  la base de ASM-01 corregida; la cifra vieja aparece en la línea 542)
- **Qué está mal:** R1-05 pedía corregir la cifra «en §1.1 **y en ASM-01**», y la respuesta
  dice que las dos se recontaron. §1.1 y §1.3 dicen 53; ASM-01 de §10 —que es la que un
  lector consulta cuando quiere saber sobre qué se midió la asunción— sigue diciendo 45. El
  diseño queda con dos recuentos distintos del mismo hecho, y el que sostiene la asunción
  principal de la feature es el falso.
- **Evidencia:** `grep -n "45" design.md` → línea 542, dentro de ASM-06 §10, frente a las
  líneas 30 y 77 («53 lecturas», «71 líneas»). Recuento reproducido:
  `git ls-files '*.py' | xargs grep -oE 'os\.(getenv|environ\.get)\(|os\.environ\['` suma 53
  en 17 ficheros. `decisions.md` §3 arrastra la misma cifra en dos filas (la de ASM-01 y la de
  ASM-06); es una fuente y no se toca aquí, pero conviene que Document la arregle junto con
  las de R1-08.
- **Arreglo recomendado:** poner 53 también en ASM-01 de §10, o decir con qué criterio se
  contaron 45.

### R2-03: nada dice dónde se mete el `os.getenv("ZZZ_PRUEBA")` de AC-07.2, y el sitio obvio es justo el fichero que el script ya no mira

- **Severidad:** Menor
- **Dónde:** `design.md` C-02 punto 1 (la exclusión de sí mismo) y §11, tarea T-03 (entrega
  AC-07.2)
- **Qué está mal:** el arreglo de R1-03 es correcto, pero crea un punto ciego permanente y
  documentado del que el diseño no saca la consecuencia: AC-07.2 se demuestra «añadiendo
  temporalmente una lectura `os.getenv("ZZZ_PRUEBA")` a un fichero `.py` trackeado», y el
  fichero que quien demuestra tiene abierto delante es `test_entorno.py`. Hecho ahí, la
  comprobación **pasa** y el criterio se daría por fallado —o peor, por cumplido al revés—
  sin que ni el diseño ni la cabecera adviertan de la trampa.
- **Evidencia:** `requirements.md@2` AC-07.2 («a un fichero `.py` trackeado»), contra
  `design.md` C-02 punto 1 («se excluye de su propia lista de ficheros… el propio script no
  lee ninguna variable de entorno, así que no se pierde nada al no mirarlo»). Las dos frases
  son ciertas por separado y se contradicen cuando se juntan en la demostración.
- **Arreglo recomendado:** una línea en C-02 o en T-03: la demostración de AC-07.2 usa un
  fichero que **no** sea el script (y la cabecera, que ya explica la exclusión, lo dice).

### R2-04: ASM-06 e IF-01 dicen «cuatro a nivel de módulo» y son las ocho, lo que contradice la tabla de §5.4 del propio diseño

- **Severidad:** Menor
- **Dónde:** `design.md` §10, ASM-06 («ocho lecturas… **cuatro de ellas a nivel de módulo**,
  así que el servicio de voz ni arranca») e IF-01 «Compatibilidad» («y en `servidor_voz.py` y
  `servidor_xtts.py` son de nivel de módulo»)
- **Qué está mal:** las ocho lecturas envueltas en `int`/`float` están **todas** a nivel de
  módulo, no cuatro. La tabla de §5.4 lo dice bien («Al importar el módulo» en las ocho
  filas), así que el diseño se contradice a sí mismo en el sitio al que remite para el
  porqué. La diferencia no es cosmética: con `INTERVALS_REINTENTOS=` vacía no es que el
  pipeline falle «al usar el valor», es que `status_pipeline.py` **no se puede ni importar**,
  y con `GROQ_TIMEOUT_MS=` vacía se cae el import de `rapido.py`, o sea el backend del
  asistente, no solo el servicio de voz que la frase nombra.
- **Evidencia:** `status_pipeline.py:74-76` y `dashboard/backend/rapido.py:59` están en la
  columna 0, igual que `servidor_voz.py:60,62` y `servidor_xtts.py:37,39`. Las ocho filas de
  la tabla de §5.4 dicen «Al importar».
- **Arreglo recomendado:** corregir la frase de ASM-06 y la de IF-01 para que digan lo mismo
  que la tabla: las ocho revientan al importar, y lo que distingue a las cuatro de voz es que
  ahí el proceso entero es el servicio.

### R2-05: `decisions.md` §3 sigue registrando ASM-06 como decisión vigente, y el diseño manda allí a buscar el porqué

- **Severidad:** Menor
- **Dónde:** `decisions.md` §3, fila «**ASM-06 nueva**: una clave vacía se comporta igual que
  una clave ausente»; contra `design.md` §10 ASM-06 (`Rejected`) y §9.1 («están en
  `decisions.md` §3 con su porqué entero»)
- **Qué está mal:** el registro de decisiones de la feature afirma, sin marca ninguna, lo que
  el diseño acaba de medir que es falso, y lo justifica con una comprobación que no se hizo
  («Comprobado sobre las 45 lecturas: ninguna variable da un significado propio al valor
  vacío»). Quien siga el puntero de §9.1 —que es a donde PR-009 manda ir a buscar— se lleva
  la versión vieja. Se registra contra la fuente, no como licencia para que el diseño la
  cambie: `decisions.md` no es un artefacto aprobado por el usuario y la fase que recoja esta
  revisión puede corregirlo sin volver a aprobar nada.
- **Evidencia:** `decisions.md` §3, fila citada, frente a `design.md` §10, ASM-06
  («**RECHAZADA**… medido el 2026-12-17»). La misma fila arrastra el «45» de R2-02.
- **Arreglo recomendado:** añadir en `decisions.md` §3 la fila que rechaza ASM-06 con su
  medición y su fecha, dejando la vieja marcada, igual que el diseño conserva el ID.

---

## 3. Veredicto

- **Veredicto:** Changes required
- **Hallazgos bloqueantes:** 1 — R2-01
- **Hallazgos menores:** 4 — R2-02, R2-03, R2-04, R2-05
- **Convergiendo:** sí. De los diez de la ronda 1, nueve están resueltos y ninguno se
  rechazó. El único bloqueante que queda es **el resto de R1-02**: el arreglo cerró el
  mecanismo `int`/`float` por enumeración completa y el de texto por ejemplos, y es la mitad
  por ejemplos la que vuelve. Los cuatro menores son nuevos o son residuo de un arreglo
  incompleto, ninguno es un desacuerdo. **Ningún rechazo que llevar al usuario.**
- **Límites de esta revisión:**
  - **No se abrió** `.env`, `.env.bak.20261112` ni ningún `health-boost-*.json` (CON-01 y la
    instrucción de esta revisión). Todo lo que se afirma del comportamiento sale del código,
    de `.env.example`, de `.gitignore` y de `stack.yaml`.
  - **No se ejecutó nada del producto** ni se escribió en el repositorio: solo lecturas,
    `grep`, `git ls-files`, `wc` y un script temporal **fuera** del repositorio que reprodujo
    la extracción de D-01 (38 nombres leídos, 19 declarados, los 19 de AC-01.2 ausentes, 0
    sobrantes) y el recuento de 53 lecturas / 71 líneas.
  - **No se revisó de nuevo lo que @2 no tocó.** Las 38 filas de §5.2 se recomprobaron solo
    en lo que afecta a R1-01 y a R2-01 (el carácter y el default de cada una); el resto de la
    tabla ya se verificó entera en la ronda 1.
  - **No se verificó** que durante Design no se abriera ningún fichero con valores (§12 lo
    afirma): es una propiedad del registro de trabajo del autor, no del repositorio.
  - **No se verificó** la medición de ASM-04 (crontab de la VM y su log): no hay acceso a la
    VM. Se acepta como la registró el usuario en `decisions.md` Q-04.
  - **No se revisó `plan.md`**, que no es el objetivo de esta ronda y que, al salir de
    `design.md@1`, habrá que repasar contra el @3 cuando exista (§13).
  - **OQ-05** (¿D-02 merece el ADR-0001?) sigue abierta y la contesta el usuario. El diseño
    argumenta bien que no bloquea, y `constitution.md` §5.1.5 («una decisión que siente
    precedente se registra en un ADR») es lo único que tira del otro lado.
  - **Independencia:** sí. Esta revisión no escribió el diseño, no habló con su autor y no
    recibió su razonamiento: solo los ficheros y el repositorio. Leyó `design-1-answers.md`
    porque la metodología lo manda en la ronda 2, y comprobó cada arreglo en `design.md@2` en
    vez de fiarse de él — de ahí R1-05.

### 3.1 Qué merece conservarse

- **§5.4 es la sección más valiosa que ha ganado el diseño**, aunque R2-01 pida terminarla.
  La tabla de las ocho `int`/`float` con fichero y línea está exacta y es el tipo de hecho
  que no se vuelve a redescubrir: que el default de `os.getenv` solo entre cuando la variable
  **no existe** es justo lo que hace que una plantilla completa pueda romper una máquina.
- **Los tres puntos de C-02 están bien planteados y bien justificados**, y el punto 2 es el
  mejor de los tres: anclar las rutas **elimina** la dependencia del directorio de lanzamiento
  en vez de intentar detectarla, que es lo que de verdad cierra el verde falso de R1-10. El
  `assert` de cordura queda como red de lo que no se pueda prever, con su razón en la
  cabecera para que nadie lo borre por redundante.
- **La fila corregida de `KEEP_TXT`** es el arreglo más fino de la ronda: distinguir «valor de
  ejemplo de la plantilla» de «default del código» en la única fila de las 38 donde no
  coincidían, y dejar dicho que el comentario lo tiene que decir así.
- **El reparto de criterios de §11 y §12, con el párrafo que explica por qué tres se
  repiten.** Que la razón esté escrita («si solo estuvieran en T-01, la revisión de T-02 no
  miraría el carácter ni el valor de las siete que ella escribe») es lo que evita que alguien
  lo «limpie» en el futuro y reabra el hueco de R1-04.
- **Rechazar ASM-06 en vez de matizarla**, conservando el ID y explicando qué cambió en el
  diseño al caerse. Es el registro que impide que la asunción vuelva por la puerta de atrás.

---

## 4. Guía de mantenimiento

Este fichero no se cambia una vez escrito.

- Las respuestas van en `design-2-answers.md`, una línea por hallazgo:
  `R2-01: arreglado (design.md@3)` o `R2-01: rechazado: <razón>`. Un rechazo se apoya en los
  requisitos, en una decisión ya tomada o en evidencia.
- Tras una revisión, la ronda siguiente es un fichero nuevo con el número de ronda siguiente.
- Un desacuerdo que sobreviva a una revisión, o rondas que dejen de converger, van al usuario
  por el registro de decisiones de la feature.

### Fuente de verdad

- Este fichero es el registro canónico de lo que encontró esta ronda y de su veredicto.
- El fichero de respuestas registra cómo se resolvió cada hallazgo.
- El objetivo y sus fuentes son los artefactos revisados; este fichero nunca repite su
  contenido.
