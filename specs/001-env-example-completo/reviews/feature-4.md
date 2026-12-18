---
artifact: review
feature: F001
kind: feature
target: espacio de trabajo de la feature, rama `feature/001-env-example-completo` @ 6e5b80729bfd01d479149dc9f52a6fb9a784996b
sources: [requirements.md@5, design.md@6, plan.md@5, evidence/run-4.md, brief.md@2]
round: 4
verdict: changes-required
---

# Review: la feature F001 entera (6e5b807), ronda 4

> Registra una ronda de revisión independiente: los hallazgos sobre el objetivo, juzgado contra
> las fuentes de las que salió, y el veredicto.
> La revisión juzga el trabajo, nunca la explicación de quien lo hizo, y nunca edita lo revisado.
> Un fichero de revisión no se cambia una vez escrito. Las respuestas a sus hallazgos van en un
> fichero aparte, y la ronda siguiente es un fichero nuevo.

**Independencia:** esta revisión no produjo el trabajo ni tuvo delante el razonamiento de su
autor. Todo lo que afirma sale de abrir los ficheros y de ejecutar las comprobaciones del
proyecto; nada se da por bueno porque `evidence/run-4.md` lo diga.

**Regla de seguridad respetada:** no se abrió `.env`, ni `.env.bak.*`, ni ningún
`health-boost-*.json`. Los únicos ficheros de configuración leídos fueron `.env.example`,
`dashboard/frontend/.env.production` y `git show 665e2fb:.env.example`, los tres trackeados.
El árbol de trabajo no se modificó (`git status --short` solo muestra el `run-4.md` sin añadir,
igual que al empezar).

---

## 1. Hallazgos anteriores

Comprobados uno a uno contra los ficheros, no contra `feature-3-answers.md`.

| Hallazgo | Respuesta | Estado | Nota |
|---|---|---|---|
| R3-01 (bloqueante) | Fixed (`d722553`) | **Resuelto a medias** | La plantilla ya dice lo cierto: `.env.example:201-206` afirma que el servicio crea la carpeta y genera las que falten, que lo dice por el log y que `/salud` publica cuántas hay. Verificado punto por punto en `servidor_voz.py:257-274` (`mkdir(parents=True, exist_ok=True)`, `write_bytes(_de_elevenlabs(frase))`, `print("[muletillas] generada …")`, `print("[muletillas] falló …")`), `:283-285` (`@app.on_event("startup")`) y `:291` (`/salud`). **Lo que el arreglo recomendado pedía además —la fila de `design.md` §5.2— sigue sin hacer:** R4-04 |
| R3-02 (bloqueante) | Fixed (`d722553`) | **Resuelto a medias** | `design.md@6:299` y `plan.md@5:96-98` ya dicen que `ANTHROPIC_API_KEY` hace falta **siempre**: resuelto. Las otras dos piezas del mismo hallazgo no: la fila de `ELEVENLABS_API_KEY` (hoy `design.md@6:306`, no `:303`) sigue sin el respaldo, y los `upstream` de los dos artefactos no se tocaron al subir de versión. R4-04 y R4-06 |
| R3-03 (menor) | Fixed (`d722553`) | **No resuelto: la corrección introduce una afirmación falsa nueva** | La frase nueva (`.env.example:196-199`) dice que con `eleven_v3` la variable «solo» toca «la de las muletillas, que van por el modelo rápido». Las muletillas pregrabadas —las únicas que existen con los valores que la plantilla entrega— se generan con `ELEVENLABS_MODELO`, no con el rápido. R4-01 |
| R3-04 (menor) | Fixed (`requirements.md@5`) | **Resuelto** | `requirements.md@5:327` ya no dice «el único sitio donde no surte efecto»; dice que `.env.production` «no se lee con `npm run dev`, que es justo cuando haría falta». Coincide con `.env.example:24-27` y con lo medido |
| R3-05 (menor) | Aceptado, «para Design» | **No resuelto** | `design.md@6:9` → `upstream: [brief.md@2, requirements.md@3]` (hoy va por la @5); `plan.md@5:7` → `upstream: [design.md@4, requirements.md@2]` (hoy @6 y @5). `state.yaml` sigue en `phase: design` / `status: blocked` con los cinco `blocked-by` de la ejecución 3 y un `stale` que nombra `design.md@5` y `plan.md@4`, versiones que ya no existen. R4-06 |
| R3-06 (menor) | Fixed (`decisions.md` §4) | **Resuelto** | `decisions.md` §4 tiene la fila del 2026-12-18 con `rapido.py:18` y `:182`, marcada como candidato del inbox y no arreglo de esta feature (NFR-03) |

---

## 2. Hallazgos

### R4-01: La corrección de `ELEVENLABS_SPEED` cambia una frase incompleta por una falsa, y el barrido de la evidencia la certifica como cierta

- **Severidad:** Bloqueante
- **Dónde:** `.env.example:196-199` (comentario de `ELEVENLABS_SPEED`); `evidence/run-4.md` §2.3,
  viñeta «`ELEVENLABS_SPEED` … Cierto»
- **Qué está mal:** el comentario cierra con «Con el `ELEVENLABS_MODELO` que entrega esta
  plantilla (`eleven_v3`), esto NO toca la voz de las respuestas: **solo la de las muletillas,
  que van por el modelo rápido**». La segunda mitad no es cierta. Las muletillas pregrabadas
  —las únicas que existen con los valores que la plantilla entrega— **no** van por el modelo
  rápido: las genera `_preparar_muletillas()` llamando a `_de_elevenlabs(frase)` **sin**
  `rapido`, así que usan `ELEVENLABS_MODELO` (`eleven_v3`) y la velocidad no se manda nunca.
  El único camino que llega a `MODELO_RAPIDO` es `/voz` con `rapido: true`, y el frontend solo
  lo pide para la muletilla **a medida**, que exige `GROQ_API_KEY` y `GROQ_MODELO`; la plantilla
  entrega `GROQ_API_KEY=` vacía. O sea: con la configuración que la propia plantilla propone,
  tocar `ELEVENLABS_SPEED` no cambia **nada**, ni las respuestas ni las muletillas, y el
  comentario promete que cambia las muletillas. Es exactamente la familia de defecto de las tres
  rondas anteriores, esta vez **introducida por el arreglo** de R3-03, cuyo texto recomendado ya
  la traía.
- **Evidencia:**
  - `dashboard/tts/servidor_voz.py:62` → `VELOCIDAD = float(os.environ.get("ELEVENLABS_SPEED", "1.0"))`;
    `:98` → `modelo = MODELO_RAPIDO if rapido else MODELO_11`; `:99` → `es_v3 = modelo.startswith("eleven_v3")`;
    `:101-103` → `if not es_v3: ajustes["speed"] = VELOCIDAD`.
  - `servidor_voz.py:270` → `destino.write_bytes(_de_elevenlabs(frase))`, sin `rapido=True`, dentro de
    `_preparar_muletillas()`; y `servidor_voz.py:294` (`@app.get("/muletilla")`) solo sirve esos
    ficheros ya hechos. Ninguna otra llamada genera muletillas.
  - `dashboard/frontend/src/lib/voz.ts:1245` → `b = await generar(tipo, turno, true)` es la **única**
    llamada con `rapido: true`, y está dentro de `if (escrita)` (`:1244`); `escrita` solo llega cuando
    `main.py:332-338` emite `muletilla_texto`, lo que exige `rapido.disponible()`
    (`dashboard/backend/rapido.py:113-115`: `bool(API_KEY and MODELO)`).
  - `.env.example:147` → `GROQ_API_KEY=` (vacía) y `.env.example:187` → `ELEVENLABS_MODELO=eleven_v3`:
    los dos valores que la plantilla entrega.
  - Fuente contra la que choca: `requirements.md@5` REQ-02 («la plantilla DEBE decir su carácter
    y la **consecuencia observable** de dejarla sin valor») y NFR-05 (se tiene que poder montar
    el proyecto sin abrir un `.py`: quien lea esto no puede contrastarlo).
  - Agravante: `evidence/run-4.md` §2.3 da esta frase por verificada («La vía de las muletillas
    usa `MODELO_RAPIDO` (`eleven_flash_v2_5`), que no es v3, así que ahí sí se manda. Cierto»).
    El barrido que H-09 fija como **criterio de parada** certificó como cierta una frase falsa,
    así que el criterio no se puede dar por cumplido sobre esta variable.
- **Arreglo recomendado:** decir lo que ocurre con lo que la plantilla entrega: con
  `ELEVENLABS_MODELO=eleven_v3` y sin Groq configurado, esta variable **no surte ningún efecto**;
  solo llega a la API en la muletilla escrita a medida (que necesita `GROQ_API_KEY` y
  `GROQ_MODELO`) o si se cambia `ELEVENLABS_MODELO` a un modelo v2/Flash. Es una frase de
  `.env.example`: no roza NFR-03.

---

### R4-02: `.env.example:178-181` afirma que sin XTTS te quedas sin audio, y el frontend cae a la voz del navegador

- **Severidad:** Bloqueante
- **Dónde:** `.env.example:178-181` (comentario de `ELEVENLABS_API_KEY`)
- **Qué está mal:** el comentario dice «No se queda mudo del todo: `/voz` recoge ese fallo y tira
  del respaldo local (XTTS), **así que sin audio te quedas solo donde XTTS no esté montado**». La
  parte final es falsa: donde XTTS no está montado **sí hay audio**, el del navegador. El
  servicio devuelve 500, `generar()` lanza y el `catch` llama a `decirNavegador`. El resultado es
  peor voz, no silencio. Es el mismo texto que la ronda 3 dio por «resuelto en la plantilla» al
  contestar R2-04: la frase que entonces se escribió es la que ahora resulta falsa.
  Secundario y del mismo bloque: esta variable va marcada `[!]` («OBLIGATORIA. Sin ella, el
  proceso que la usa falla al intentar usarla», leyenda de `.env.example:9-10`) mientras su
  propio comentario describe dos escalones de degradación; por el reparto de AC-02.1 encaja mejor
  en `[~]`.
- **Evidencia:**
  - `dashboard/tts/servidor_voz.py:93-94` → `if not API_KEY: raise RuntimeError("sin ELEVENLABS_API_KEY")`;
    `:312-317` → `/voz` captura y devuelve `_de_xtts(texto)`.
  - `servidor_voz.py:132` → `_de_xtts` empieza por `import librosa`: sin XTTS montado revienta ahí
    y `/voz` responde 500.
  - `dashboard/frontend/src/lib/voz.ts:1090` → `if (!r.ok) throw new Error(String(r.status))`;
    `:1151-1157` → el `catch` llama a `decirNavegador(limpio)`; `:1289-1292` → la otra vía llama a
    `decirNavegadorTrozo`.
  - Fuente contra la que choca: `requirements.md@5` REQ-02 y AC-02.1 (una degradación debe decir
    «qué deja de funcionar y **qué se usa en su lugar**»): aquí se nombra el primer respaldo y se
    afirma un final —el silencio— que el segundo respaldo desmiente.
  - Coincide con el **Fallo 2** de `evidence/run-4.md` §4; esta revisión lo reprodujo abriendo los
    cuatro ficheros antes de darlo por bueno.
- **Arreglo recomendado:** cerrar la cadena entera: sin clave se pasa a XTTS, y si XTTS tampoco
  está, el navegador lo dice con su propia voz; mudo no se queda nunca. Y revisar si la marca
  debe ser `[~]` en vez de `[!]`.

---

### R4-03: `brief.md@2` §7 sigue dando ASM-03 por **Confirmed** y manda escribir en la plantilla lo contrario de lo que la plantilla dice

- **Severidad:** Bloqueante
- **Dónde:** `brief.md@2:234-241` (ASM-03)
- **Qué está mal:** ASM-03 sigue escrita así: «**Base:** `ANTHROPIC_API_KEY` … solo se ejecuta
  cuando el proveedor es `anthropic`. **Con `ollama` no hace falta**. **Default:** la plantilla
  dice “obligatoria **si** `JARVIS_PROVEEDOR=anthropic`”, no “obligatoria” a secas. **Estado:**
  Confirmed». Las tres frases son hoy falsas o prohibidas: `requirements.md@5` §5 marca ASM-03
  **REFUTADA por medición**, AC-02.2 obliga a decir que hace falta «en todos los casos», y
  `.env.example:124-134` dice justo eso. El brief es la fuente **canónica** de esa asunción —
  `requirements.md@5` §5 dice literalmente que ASM-01..ASM-04 «están en el brief §7 y §8 y **no
  se duplican aquí**»—, así que quien vaya a la asunción no encuentra la refutación, encuentra la
  afirmación refutada con el sello `Confirmed` y una instrucción explícita de cómo redactar el
  comentario. Es el mismo mecanismo por el que el defecto se reinyectó en las rondas 2 y 3 desde
  `design.md` §5.2, y la ronda 2 ya había pedido por escrito arreglar «la redacción de ASM-03»
  (`reviews/feature-2.md` R2-01). `evidence/run-4.md` §4 no lo recoge: su Fallo 1 solo nombra
  `design.md` y `plan.md`.
- **Evidencia:**
  - `brief.md@2:234-241`, citado arriba; `brief.md@2` sigue en `version: 2`, `status: approved`.
  - `requirements.md@5:461-465` («REFUTADA por medición el 2026-12-18 (H-06)») y
    `requirements.md@5:112-118` (AC-02.2).
  - `.env.example:124-134`, verificado contra `dashboard/backend/chat.py:586-592` (`os.environ["ANTHROPIC_API_KEY"]`
    dentro de `_cliente()`), `chat.py:623-624` (`except Exception: pass` → `{"respuesta": "", "muletilla": ""}`),
    `dashboard/backend/main.py:331` (`if ruta["muletilla"]:` envuelve las dos vías de muletilla) y
    `dashboard/backend/proveedor.py:178` (`__init__` sin proteger).
  - `sdd-methodology` («Make the implicit explicit» y versiones/obsolescencia): una asunción
    refutada no puede quedarse en `Confirmed` en el artefacto donde vive.
- **Arreglo recomendado:** corregir ASM-03 en `brief.md` (base, default y estado → `Refuted`,
  con la fecha y la medición), subiendo el brief a `@3`, y repasar el `upstream` de
  `requirements.md`. Es un artefacto aprobado: el cambio necesita el visto bueno del dueño, igual
  que el Fallo 4 de la ejecución 3.

---

### R4-04: La tabla de la que Build copia sigue con dos filas que el entregable ya corrigió por falsas

- **Severidad:** Bloqueante
- **Dónde:** `design.md@6:312` (fila `JARVIS_MULETILLAS`) y `design.md@6:306` (fila
  `ELEVENLABS_API_KEY`)
- **Qué está mal:** `:312` dice «Busca las muletillas donde dice el default; **si no están, no
  suenan**», que es la afirmación que `d722553` acaba de quitar de la plantilla por falsa: el
  servicio las genera al arrancar. `:306` dice «El servicio arranca, pero al sintetizar lanza
  `RuntimeError(…)`» y omite los dos respaldos (XTTS y la voz del navegador), que es lo que R2-04
  obligó a decir en la plantilla y lo que R3-02 pedía arrastrar aquí. No es papeleo: el
  encabezado de §5.2 (`design.md@6:280-281`) dice de sí mismo que «Build escribe los comentarios
  **desde esta tabla**, sin volver a deducirlos», que es exactamente el argumento por el que la
  fila de `ANTHROPIC_API_KEY` sí se arregló en `@6`. Mientras estén así, cualquier tarea de
  arreglo que arranque de la tabla reintroduce R3-01 y R4-02.
- **Evidencia:**
  - `design.md@6:306` y `:312`, citadas; `design.md@6:280-281` (el encabezado que las hace
    vinculantes).
  - El código que las desmiente: `servidor_voz.py:257-274` y `:283-285` (generación automática) y
    `servidor_voz.py:312-317` + `voz.ts:1090,1156` (los dos respaldos).
  - `.env.example:201-206` y `:178-181`, que ya dicen otra cosa: entregable y fuente se
    contradicen.
  - `reviews/feature-3.md` R3-01 (arreglo recomendado: «tiene que alcanzar también la fila de esa
    variable en `design.md` §5.2») y R3-02, aceptados sin reservas en `feature-3-answers.md`.
  - Coincide con los puntos 1 y 2 del **Fallo 1** de `evidence/run-4.md` §4, salvo en la línea:
    la fila de `ELEVENLABS_API_KEY` está hoy en `:306`, no en `:303` (el frontmatter de `@6`
    creció tres líneas).
- **Arreglo recomendado:** corregir las dos filas subiendo `design.md` a `@7`, o —si no se quiere
  tocar un diseño aprobado sin pasar por Design— dejar escrito en §5.2 que esas dos filas ya no
  son la fuente de sus comentarios, porque hoy su encabezado dice que sí lo son.

---

### R4-05: «y nada lo avisa» de `KEEP_DOC_ID` es más ancho que la verdad, en la plantilla y en el diseño

- **Severidad:** Menor
- **Dónde:** `.env.example:69` y `design.md@6:290`
- **Qué está mal:** el comentario cierra con «…que puede estar atrasado respecto a lo que se haya
  apuntado desde otro sitio, **y nada lo avisa**», y la fila del diseño clasifica la variable como
  «Opcional que degrada **en silencio**» con un «**No hay error.**». Hay un sitio donde sí se
  avisa: cuando la última sesión del keep va por detrás de la de la hoja, la luz «Entreno (keep)»
  se pone en `aviso` y su detalle nombra la variable que falta. El diseño además ya lista
  `huecos.py` como lectora de `KEEP_DOC_ID` en esa misma fila, así que la lectura estaba
  identificada y su efecto no. Es menor porque el error va del lado prudente —hace creer que no
  hay ninguna señal cuando hay una— y porque AC-02.3 pide tres cosas y las tres están y son
  ciertas; la cuarta frase es añadida.
- **Evidencia:**
  - `dashboard/backend/huecos.py:244-261`: rama `elif ultimo_keep and ultimo_hoja and ultimo_keep < ultimo_hoja`,
    `"estado": "aviso"`, y el detalle que incluye «esta máquina lee el keep LOCAL (le falta
    KEEP_DOC_ID en su `.env`), así que va por su cuenta» cuando `os.getenv("KEEP_DOC_ID", "").strip()`
    es falso.
  - `entreno_pipeline.py:367-389` (`leer_keep`), que sí es silenciosa: de ahí sale la mitad cierta
    de la frase.
  - `requirements.md@5` REQ-02 (enunciado) y NFR-05.
  - Coincide con el **Fallo 3** de `evidence/run-4.md` §4, que no menciona la fila del diseño.
- **Arreglo recomendado:** acotar la frase en los dos sitios: al leerlo no salta ningún error; el
  único sitio donde se nota es la luz de entreno del panel, y solo cuando el keep se queda por
  detrás de la hoja.

---

### R4-06: El registro no acompaña a los arreglos: `upstream` atrasados y `state.yaml` describiendo la ejecución anterior

- **Severidad:** Menor
- **Dónde:** `design.md@6:9`, `plan.md@5:7`, `state.yaml` (`phase`, `status`, `step`, `next`,
  `blocked-by`, `stale`)
- **Qué está mal:** `design.md` y `plan.md` subieron de versión en `d722553` **sin tocar su
  `upstream`**: el diseño `@6` sigue apuntando a `requirements.md@3` y el plan `@5` a
  `[design.md@4, requirements.md@2]`, cuando hoy van por `@6` y `@5`. `state.yaml` sigue en
  `phase: design` / `status: blocked` con los cinco `blocked-by` de la ejecución 3, y su lista
  `stale` nombra `design.md@5` y `plan.md@4`, versiones que ya no existen. El fichero que
  `sdd-methodology` define como «el primer fichero que se lee al retomarla» describe un estado
  anterior a los dos últimos commits. Es la tercera ronda seguida con este hallazgo (R2-05,
  R3-05) y sigue sin arreglarse.
- **Evidencia:** los cuatro frontmatter y `state.yaml:44-66`, citados; `git log --oneline main..HEAD`
  (`d722553`, `6e5b807`, ninguno toca `state.yaml`); `sdd-methodology`, «Running records» y
  versiones/obsolescencia.
- **Arreglo recomendado:** poner al día los dos `upstream` y `state.yaml` en la misma pasada que
  cierre esta ronda, sea cual sea la decisión del dueño sobre el cierre de la feature.

---

### R4-07: `stack.yaml` no lista la comprobación que entrega la feature

- **Severidad:** Menor
- **Dónde:** `.sdd/stack.yaml:418` (`commands.test`)
- **Qué está mal:** el bucle sigue siendo `for t in test_cafeina test_entreno test_formularios
  test_memoria test_meteo test_panorama test_vocabulario`, siete scripts; `test_entorno.py`, que
  es el entregable de T-03 y la comprobación de REQ-07, no está. Quien corra la suite por el
  comando que el stack declara **no corre la comprobación de esta feature**, que es justo la que
  evita que la plantilla vuelva a quedarse atrás. `decisions.md` §4 ya lo tiene apuntado como
  trabajo de **Document**, así que no es un descuido sino un pendiente abierto; se registra aquí
  porque la feature se va a cerrar y, sin él, REQ-07 queda entregado pero no enganchado a nada.
- **Evidencia:** `.sdd/stack.yaml:415-419`; `decisions.md` §4, fila «`.sdd/stack.yaml`,
  `commands.test`»; `requirements.md@5` REQ-07 y `evidence/run-4.md` §4, Fallo 4.
- **Arreglo recomendado:** añadir `test_entorno` al bucle al pasar por Document, y dejar dicho en
  `decisions.md` que esa fila sigue pendiente si la feature se cierra antes.

---

### R4-08: Dos cifras de `evidence/run-4.md` no se reproducen

- **Severidad:** Menor
- **Dónde:** `evidence/run-4.md` §2.3 («54 lecturas en 17 ficheros») y §2.1 E-05 («no los 32 de la
  raíz»)
- **Qué está mal:** recontadas con el mismo patrón que usa `test_entorno.py` sobre los `.py` que
  `git ls-files` lleva, sin contar `test_entorno.py`, salen **53** ocurrencias, no 54 (los 17
  ficheros y los 38 nombres sí cuadran). La cifra buena es además la que ya traían
  `decisions.md` H-09 («38 variables, 53 lecturas») y `reviews/feature-3.md` §1, donde se recontó
  y se dio por reproducida. Y E-05 dice que desde la raíz `git ls-files '*.py'` devuelve «los 32»
  cuando devuelve **33**; el 32 es el total menos el propio script, que es la convención que §2.3
  declara para el barrido pero no lo que ese comando imprime.
  Importa poco por sí solo; importa porque §6 afirma que todas las cifras «se recontaron al
  escribir esta sección» y una de las seis que nombra no aguanta el recuento.
- **Evidencia:** recuento propio con el patrón `LECTURA` de `test_entorno.py:60` sobre
  `git ls-files '*.py'` → 33 ficheros, 17 con lecturas, 53 ocurrencias, 38 nombres;
  `git ls-files '*.py' | wc -l` desde la raíz → 33, desde `dashboard/` → 22;
  `decisions.md` H-09; `reviews/feature-3.md` §1, fila R2-03.
- **Arreglo recomendado:** corregir las dos cifras. No cambia ningún criterio ni ningún
  resultado: los conjuntos (38 leídas, 38 declaradas, las dos diferencias vacías) sí se
  reproducen.

---

## 3. Verdict

- **Veredicto:** Changes required
- **Hallazgos bloqueantes:** 4 — R4-01 (la corrección de `ELEVENLABS_SPEED` introduce una frase
  falsa nueva, y el barrido de la evidencia la certifica como cierta), R4-02
  (`ELEVENLABS_API_KEY` afirma un silencio que el frontend desmiente), R4-03 (`brief.md@2`
  mantiene ASM-03 como `Confirmed` y prescribe la redacción que AC-02.2 prohíbe), R4-04 (la tabla
  de `design.md` §5.2 de la que Build copia conserva dos filas falsas)
- **Hallazgos menores:** 4 — R4-05, R4-06, R4-07, R4-08
- **Converge: no.** Cuarta ronda seguida con un bloqueante de la misma clase —una frase que un
  criterio da por buena sin comprobar si lo que afirma es verdad: R1-01 las `VITE_*`, R2-01
  `ANTHROPIC_API_KEY`, R3-01 `JARVIS_MULETILLAS`, y ahora R4-01 y R4-02—. Y esta vez con un
  agravante que no estaba en las anteriores: **R4-01 la introdujo el arreglo de R3-03**, cuyo
  texto recomendado ya traía el error, y el barrido por comportamiento de `evidence/run-4.md`
  §2.3 —el que H-09 fija como criterio de parada— la dio por verificada. El criterio de parada de
  H-09 no se puede dar por cumplido: el barrido se hizo, y aun así dejó pasar una afirmación
  falsa en una de las dos variables que él mismo venía a arreglar. Lo que esto sugiere no es otra
  ronda igual, sino que el dueño decida con el dato delante: el límite no es la diligencia del
  barrido, es que REQ-02 pide verificar prosa y ningún criterio ejecutable lo hace
  (`requirements.md@5` §4 lo decidió así a propósito).
- **Qué cambia para la decisión del dueño (H-09):** de los cuatro bloqueantes, **dos están en el
  entregable** (`.env.example`: R4-01 y R4-02) y se arreglan con dos frases sin tocar ningún
  `.py` ni `.ts`; los otros dos están en el registro (`brief.md`, `design.md`) y son el mecanismo
  por el que los defectos se reinyectan, no un defecto que vea quien use la plantilla. Ninguno de
  los ocho hallazgos toca el funcionamiento del sistema: NFR-03 se cumple (fuera de `specs/`, los
  únicos ficheros que difieren de `main` son `.env.example` y `test_entorno.py`, verificado).
- **Límites de esta revisión:**
  - **No se abrió** `.env`, `.env.bak.*` ni ningún `health-boost-*.json` (regla de seguridad del
    repositorio público), así que lo que haya en el `.env` de cada máquina queda sin comprobar.
    Está fuera del alcance a propósito (brief RISK-02).
  - **Nada se ejecutó contra servicios reales**: ni pipeline, ni backend, ni servicio de voz, ni
    llamadas a Intervals, Google, Anthropic, Groq, ElevenLabs u Open-Meteo. Todas las
    afirmaciones sobre el comportamiento de esos procesos salen de **leer el código**.
  - **Sí se ejecutaron** las 10 comprobaciones del proyecto sobre `6e5b807`, y pasan las 10:
    los 8 `./venv/bin/python test_*.py` (`rc=0`), `node test_vad.cjs` (`rc=0`, `OK`) y
    `cd dashboard/frontend && npm run build` (`rc=0`, `built in 2.95s`; el aviso de chunk >500 kB
    es anterior a la feature).
  - **Recuentos rehechos** con script propio: 33 `.py` trackeados, 17 con lecturas, **53**
    ocurrencias, 38 nombres leídos, 38 claves declaradas, 19 antes (`665e2fb`), las tres
    diferencias de conjuntos vacías, las 19 nuevas idénticas a la lista de AC-01.2, 6 `[!]` +
    24 `[=]` + 8 `[~]` = 38, 11 vacías / 27 con valor (las 10 de AC-05.1 entre las vacías),
    `load_dotenv` en exactamente 5 `.py`, 0 `VITE_*` declaradas y 3 mencionadas en comentarios,
    `.env.production` trackeado con **2** claves, `test_entorno.py` con 104 líneas, 14 commits en
    la rama todos con asunto en inglés. Todo se reproduce **salvo** las dos cifras de R4-08.
  - **Barrido de comportamiento rehecho por cuenta propia** sobre las 38 variables: para cada una
    se abrieron sus lecturas y se contrastó cada afirmación de su comentario contra lo que el
    código hace con el valor, incluidas las tres cadenas que salen de Python (`voz.ts`,
    `chat.ts`, Vite). De ahí salen R4-01, R4-02 y R4-05. **No se reprodujeron** los experimentos
    E-01 a E-05 de la evidencia (los tres que tocan ficheros se dejaron sin repetir para no
    ensuciar el árbol), ni los recuentos de caracteres de R-3, ni los contadores del
    `sys.addaudithook` de E-03; de esos cuatro se juzga solo su coherencia interna, no su
    reproducción.
  - **No se revisó** la fase Document ni el roadmap: no son objeto de esta ronda.

### 3.1 Lo que conviene conservar

- **El entregable cumple lo que se le pidió medir.** Los 24 criterios tienen prueba, las 38
  variables están declaradas, ninguna de las 19 anteriores desapareció, ninguna clave de AC-05.1
  lleva valor y `test_entorno.py` falla de verdad cuando tiene que fallar. Lo que falla son
  frases, no la estructura.
- **`test_entorno.py` es sobrio y honesto**: 104 líneas, solo `re`, `subprocess` y `pathlib`,
  sin dependencias nuevas, con su cabecera diciendo qué se rompe si falla, qué **no** comprueba
  y por qué se salta a sí mismo. El anclaje a `Path(__file__).resolve().parent` y el `assert` de
  cordura cubren dos verdes falsos distintos y los dos están explicados: no se quiten pensando
  que uno sobra.
- **La organización de la plantilla por «qué hay que hacer» y no por servicio**, con la leyenda
  `[!]` / `[=]` / `[~]` al principio de cada comentario y el bloque 6 diciendo que no hay que
  rellenarlo, es lo que hace que AC-04.2 y NFR-05 se puedan juzgar de un vistazo. Cualquier
  revisión futura debería tocar frases, no esa estructura.
- **Las correcciones de `JARVIS_MULETILLAS` y `JARVIS_PROVEEDOR` de `d722553` son exactas**,
  comprobadas punto por punto contra `servidor_voz.py` y `proveedor.py:343-355`.

---

## 4. Guía de mantenimiento

Este fichero no se cambia una vez escrito.

- Las respuestas van en `feature-4-answers.md`, una línea por hallazgo:
  `R4-03: fixed (brief.md@3)` o `R4-03: rejected: <motivo>`. Un rechazo se apoya en los
  requisitos, en una decisión ya tomada o en evidencia.
- Tras una revisión, la ronda siguiente es un fichero nuevo con el número siguiente. Si el dueño
  cierra la feature en esta ejecución (H-09), lo que no se arregle sale al roadmap y se dice en
  las respuestas cuál de los ocho hallazgos va a cada sitio.
- Un desacuerdo que sobreviva a una revisión, o unas rondas que dejen de converger, van al dueño
  por `decisions.md`. La no convergencia de esta ronda ya está declarada arriba.

### Fuente de verdad

- Este fichero es el registro canónico de lo que encontró esta ronda y de su veredicto.
- `feature-4-answers.md` registrará cómo se resuelve cada hallazgo.
- `requirements.md@5`, `design.md@6`, `plan.md@5`, `brief.md@2` y `evidence/run-4.md` son el
  objetivo y sus fuentes; esta revisión nunca repite su contenido ni los edita.
