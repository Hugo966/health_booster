---
artifact: review
feature: F001
kind: task
target: "T-02 — el cambio sin commitear de `.env.example` en la rama feature/001-env-example-completo (árbol de trabajo, 2026-12-17), frente a `9955c52`"
sources: [plan.md@4, design.md@4, requirements.md@2, .sdd/constitution.md, .sdd/stack.yaml, el código `.py` trackeado del repositorio]
round: 1
verdict: approve
---

# Revisión: T-02, ronda 1

> Registra una ronda independiente de revisión: los hallazgos sobre el objetivo, juzgado
> contra las fuentes de las que salió, y el veredicto.
> La revisión juzga el trabajo, nunca la explicación de su autor, y nunca edita lo que revisa.
> Un fichero de revisión no se cambia una vez escrito. Las respuestas a sus hallazgos van en
> un fichero de respuestas aparte, y la ronda siguiente es un fichero nuevo.

---

## 1. Hallazgos anteriores

No aplica: es la ronda 1 de este objetivo.

Lo que sí se ha tenido en cuenta para no reabrirlo: **R1-02 de la revisión de T-01**
(el comentario de Ollama nombra el modelo del portátil, contra NC-002) está **rechazado a
propósito** para esta feature y escalado al usuario
(`reviews/task-T-01-r1-answers.md`). No es contenido de T-02 y no se vuelve a levantar.

---

## 2. Hallazgos

### R1-01: La leyenda de la cabecera afirma de toda `[=]` dos cosas que `JARVIS_SESION` incumple

- **Severidad:** Minor
- **Dónde:** `.env.example`, bloque 0 (líneas 12-16) frente a la línea `JARVIS_SESION=`
  del bloque 6.
- **Qué está mal:** la leyenda que T-01 dejó escrita dice, sin excepción, que una `[=]` es
  «CON VALOR POR DEFECTO. El comentario dice cuál es el default DEL CÓDIGO. Va escrita aquí
  con su valor y NO se deja vacía». T-02 introduce la primera clave que lleva `[=]`, va
  **vacía** y cuyo comentario **no** dice cuál es el default. La leyenda queda siendo una
  afirmación categórica falsa para una de las 38, en un fichero cuyo objetivo declarado
  (NFR-05) es poder leerse de arriba abajo sin abrir código.
- **Evidencia:** `.env.example:12-16` («Va escrita aquí con su valor y NO se deja vacía») y
  `.env.example:JARVIS_SESION=` (vacía, con el comentario «AQUÍ NO SE REPRODUCE EL DEFAULT a
  propósito»). La excepción está **autorizada** por `design.md@4` §5.4 («`JARVIS_SESION` es
  la única excepción deliberada, y va vacía») y por D-08 (REQ-05 Must sobre NFR-05 Should),
  y el implementador la dejó registrada en `decisions.md`. Lo que no está resuelto es la
  contradicción con el texto de la leyenda, que es de T-01 y nadie ha tocado.
- **Por qué no es bloqueante:** quien llega a la línea lee la excepción en el mismo sitio y
  en el mismo momento («Por eso es la única de este bloque sin valor escrito: no es que
  falte un dato»), así que no se le induce a ningún error. AC-02.1 se cumple en lo que pide:
  queda claro que la variable tiene default. Y el arreglo cae fuera del entregable de T-02
  (toca la cabecera, que entregó T-01).
- **Arreglo recomendado:** media línea en la leyenda del bloque 0 — que `[=]` va con su
  valor escrito **salvo una excepción, que lo dice en su propio comentario**. Si se prefiere
  no reabrir la cabecera en Build, sirve igual dejarlo para Document.

### R1-02: El comentario de `JARVIS_SESION` apoya en una referencia del código que ya no existe

- **Severidad:** Minor
- **Dónde:** `.env.example`, comentario de `JARVIS_SESION` («Tiene que ser la MISMA que usa
  el navegador, o lo dicho en voz no sale en el chat»).
- **Qué está mal:** la frase sale del comentario de `dashboard/escucha/escucha.py:57-59`,
  que remite a `SESION_FIJA` en `chat.ts`. **Esa constante ya no existe**: hoy el navegador
  construye la sesión con fecha (`idSesion()` → `` `${SESION_BASE}-${hoyISO()}` ``), así que
  cambia cada día y el default del escuchador —un nombre fijo sin fecha— **no puede
  coincidir nunca** con la del navegador. La plantilla transmite por implicación que el
  default es el que hay que usar («el escuchador guardaría en la sesión "" en vez de en la
  de siempre»), cuando seguir esa pista produce justo el síntoma del que avisa la frase.
- **Evidencia:** `dashboard/escucha/escucha.py:57-60` («La MISMA sesión que usa el navegador
  (ver `SESION_FIJA` en chat.ts)», `SESION = os.environ.get("JARVIS_SESION", "hugo")`)
  frente a `dashboard/frontend/src/lib/chat.ts:78-85`, donde no hay `SESION_FIJA` y la
  sesión es `SESION_BASE` + fecha ISO. El estándar que el propio plan se fija —«Todo lo que
  la plantilla afirma sale del código, y ya está medido en `design.md` §5.2»— es el que
  queda incumplido: ese dato no está en §5.2 y la fuente que se usó en su lugar está
  caducada. `decisions.md` registra la adición citando `escucha.py:57-59`.
- **Por qué no es bloqueante:** la frase como **restricción** sigue siendo cierta (si las
  dos sesiones no coinciden, lo hablado por micro no aparece en el chat), y está en el
  bloque 6, el que la propia cabecera dice que **no hace falta rellenar**. Ninguna ruta viva
  del producto depende de ello. Arreglar la causa de raíz —el comentario de `escucha.py`—
  está prohibido por NFR-03, que no deja tocar ningún `.py` del producto.
- **Arreglo recomendado:** o quitar la cláusula del «navegador» y quedarse con lo que el
  diseño sí tiene medido (`design.md@4` §5.2: «un nombre de sesión fijo, el que está en
  `escucha.py`»), o dejarla y añadir que el escuchador está sin mantener y su default **no**
  coincide hoy con la sesión del navegador, que lleva la fecha. Lo segundo informa más y no
  cuesta más.

---

## 3. Veredicto

- **Veredicto:** Approve
- **Hallazgos bloqueantes:** 0
- **Hallazgos menores:** 2 (R1-01, R1-02)
- **Convergencia:** no aplica (ronda 1)
- **Límites de esta revisión:**
  - **No se abrió `.env`, ni `.env.bak.20261112`, ni ningún `health-boost-*.json`**
    (CON-01, AC-05.3). Que no se hayan abierto es parte de lo que se revisa, no una laguna.
  - **No se ejecutó la suite de pruebas** del proyecto: T-02 solo añade texto a un fichero
    que ningún programa lee (C-01, «Posee: nada en ejecución»), y `git status` confirma que
    no se tocó ningún `.py` ni `.ts`. `test_entorno.py` todavía no existe, a propósito
    (`design.md` D-07): la comprobación automática de REQ-07 es T-03.
  - **No se volvió a revisar el contenido integrado de T-01** salvo donde T-02 se apoya en
    él (la leyenda del bloque 0 y el estilo de los bloques 4 y 5, para medir coherencia).
  - **R1-02 de la revisión de T-01 no se reabre**: está rechazado a sabiendas y escalado al
    usuario.
  - **Independencia:** sí. Quien revisa no produjo el cambio y no ha recibido el informe del
    implementador, ni un resumen, ni la opinión de nadie sobre el trabajo. Se leyó
    `decisions.md` porque la metodología lo autoriza expresamente como registro de
    decisiones de la feature (sdd-review §3.1), no como explicación del autor.

**Lo que se comprobó, y con qué resultado:**

| Criterio | Cómo | Resultado |
|---|---|---|
| AC-01.1 (`leídas − declaradas` = ∅) | se extrajeron los nombres de `os.getenv` / `os.environ.get` / `os.environ[` sobre `git ls-files '*.py'` y se restaron las claves `^NOMBRE=` de la plantilla | **vacío**. Además `declaradas − leídas` también sale vacío: 38 = 38, sin sobrantes ni duplicados |
| AC-01.2 (los 19 nombres) | se buscó cada uno como clave al principio de línea | **los 19 están** |
| AC-01.3 (las 19 anteriores siguen) | `git diff 9955c52 -- .env.example` | el diff **solo añade** al final; ni una línea de T-01 cambia |
| AC-02.1 (carácter de las siete) | inspección | las siete llevan `[=]`; seis dicen cuál es su default; `JARVIS_SESION` no, por D-08 (ver R1-01) |
| AC-03.1 (marca de exportación) | inspección de la cabecera del bloque | está, en mayúsculas y con el «hay que EXPORTARLA en el entorno del proceso». Verificado contra el código: `escucha.py`, `servidor.py` y `servidor_xtts.py` **no** llaman a `load_dotenv` (solo lo hacen cinco ficheros, ninguno de esos tres) |
| AC-04.1 (bloque aparte y «no hace falta rellenarlo») | inspección | encabezado propio, al final de todo lo vivo, con «NO HACE FALTA RELLENAR NADA DE AQUÍ» y el porqué (escuchador sin mantener + dos TTS que son restos), coherente con `architecture.md` §5 y §9.2 |
| AC-05.2 (los valores de ejemplo salen del código) | se buscó cada valor no vacío en el código | **coinciden al carácter**: `http://localhost:8099` y `http://localhost:8123` (`escucha.py:55-56`), `small` (`escucha.py:81`), `E:/jarvis_tts/models/qwen3-base` (`servidor.py:36`), `1.15` y `0.65` (`servidor_xtts.py:37,39`). Ningún valor real, ninguna credencial, ningún dato identificable |
| AC-05.3 | se revisó qué se abrió | ni `.env`, ni `.env.bak.*`, ni `health-boost-*.json` |
| `design.md` §5.4 (vacía ≠ ausente) | inspección | las seis que no están en las 14 van **con su número/URL escrito**; la nota de «vaciar no es quitar» está en la cabecera del bloque, una vez, y repetida para las dos del `float(...)`. `JARVIS_SESION` es la excepción que §5.4 autoriza, y su comentario dice qué pasa con la cadena vacía, como exige |
| Orden y pertenencia al bloque 6 | contra `design.md` §C-01, fila 6 | las siete, en el mismo orden que el diseño |
| NFR-03 (no cambia el producto) | `git status --short` | solo `.env.example` y los registros de la feature (`decisions.md`, `state.yaml`). Ningún `.py`, ningún `.ts`, `requirements.txt` intacto |
| NFR-04 (español) | inspección | todo en español |
| AC-08.1 (ninguna `VITE_*` como clave) | `grep -nE '^VITE' .env.example` | ninguna |
| Higiene | `git diff --check`, longitud de línea | sin espacios finales ni conflictos; el bloque nuevo respeta el ancho del resto del fichero y acaba en salto de línea |

### 3.1 Lo que conviene no perder

- **La nota de «vaciar no es quitar» está reescrita sobre *exportar*, no sobre el `.env`.**
  Es lo correcto: la cabecera del bloque acaba de decir que lo que se escriba ahí no surte
  efecto, así que hablar de «una clave vacía aquí» se habría contradicho con ella. Si alguien
  «armoniza» este bloque con el estilo de los bloques 2 y 4, esa distinción es lo primero que
  se pierde.
- **El comentario de `JARVIS_SESION` dice que el hueco es deliberado** («no es que falte un
  dato»). Es justo la línea que impide que la próxima persona lo «complete» copiando el
  default del código a un fichero público.
- **El bloque 6 reproduce el estilo de T-01 sin inventarse uno nuevo**: `[=]` al principio
  del comentario, «Default del código: …», y el aviso del `float(...)` en línea propia antes
  de las dos claves que afecta, igual que `ELEVENLABS_STABILITY` / `ELEVENLABS_SPEED` en el
  bloque 4.
- **La justificación de cada default sale del comentario del código, no de la imaginación**
  (`base` confunde la palabra de llamada, `medium` no cabe en 6 GB; XTTS a 1.0 va lento; una
  temperatura más alta se enrolla). Verificado línea a línea: no hay ni una afirmación
  inventada en los seis comentarios con valor.

---

## 4. Guía de mantenimiento

Este fichero no se cambia una vez escrito.

- Las respuestas van en `task-T-02-r1-answers.md`, una línea por hallazgo:
  `R1-01: arreglado (…)` o `R1-01: rechazado: <razón>`. Un rechazo se apoya en los
  requisitos, en una decisión ya tomada o en una medición.
- Tras una revisión, la ronda siguiente es un fichero nuevo con el número siguiente.
- Un desacuerdo que sobreviva a una revisión, o rondas que dejen de converger, van al
  usuario a través de `decisions.md`.

### Fuente de verdad

- Este fichero es el registro canónico de lo que encontró esta ronda y de su veredicto.
- El fichero de respuestas registra cómo se resolvió cada hallazgo.
- El objetivo y sus fuentes son los artefactos revisados; este fichero nunca repite su
  contenido.
