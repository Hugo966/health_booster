---
artifact: review
feature: F001
kind: task
target: "T-01 — el cambio sin commitear de `.env.example` en la rama feature/001-env-example-completo (árbol de trabajo, 2026-12-17)"
sources: [plan.md@4, design.md@4, requirements.md@2, .sdd/constitution.md, .sdd/stack.yaml, el código `.py` trackeado del repositorio]
round: 1
verdict: approve
---

# Revisión: T-01, ronda 1

> Registra una ronda independiente de revisión: los hallazgos sobre el objetivo, juzgado
> contra las fuentes de las que salió, y el veredicto.
> La revisión juzga el trabajo, nunca la explicación de su autor, y nunca edita lo que revisa.
> Un fichero de revisión no se cambia una vez escrito. Las respuestas a sus hallazgos van en
> un fichero de respuestas aparte, y la ronda siguiente es un fichero nuevo.

---

## 1. Hallazgos anteriores

No aplica: es la ronda 1 de la revisión de esta tarea. Las tres rondas de `reviews/design-*`
son de otro objetivo (el diseño) y no se repasan aquí.

---

## 2. Hallazgos

### R1-01: El comentario de `GOOGLE_SA_JSON` se deja fuera a su tercer lector, el respaldo de la memoria

- **Severidad:** Menor
- **Dónde:** `.env.example:42-44` (bloque 1), y por omisión también el bloque 5
  (`.env.example:193-202`)
- **Qué está mal:** el comentario dice que sin ella «el pipeline sale nombrándola, y el
  backend revienta con KeyError en el primer acceso a la hoja», pero `respaldar_memoria.py`
  —que es el proceso del bloque 5— también la lee, y con `os.environ[...]`. Quien monte solo
  el respaldo (el cron de las 3:30) lee el bloque 5, ve que lo único que necesita es
  `JARVIS_BUCKET`, y se encuentra un `KeyError` que la plantilla no anuncia. Es justo lo que
  NFR-05 pide evitar («montar el proyecto sin abrir ningún fichero `.py`») y lo que REQ-02
  pide decir (la consecuencia observable).
- **Evidencia:** `design.md@4` §5.2, fila `GOOGLE_SA_JSON`, columna «Quién la lee»:
  «pipeline, backend, **respaldo**». En el código, `respaldar_memoria.py:44`
  `os.environ["GOOGLE_SA_JSON"]` dentro de `_sesion()`, que se llama después de comprobar
  `BUCKET`; y `entreno_pipeline.py:375` igual. La columna «Qué pasa si falta» de §5.2
  tampoco lo nombra, así que el hueco viene heredado de la tabla, no inventado por la tarea.
- **Arreglo recomendado:** una frase en el comentario de `GOOGLE_SA_JSON` («el respaldo de
  `jarvis.db` del bloque 5 también la necesita»), o la remisión inversa en la cabecera del
  bloque 5. No hace falta tocar `design.md`: el dato ya está en su §5.2.

### R1-02: La plantilla conserva el modelo concreto del portátil, que NC-002 no permite nombrar

- **Severidad:** Menor
- **Dónde:** `.env.example:107` («La RTX 3060 del **Nitro 5** es la variante Laptop…»), en el
  comentario de `OLLAMA_MODELO`
- **Qué está mal:** `NC-002` prohíbe en ficheros versionados «información que identifique
  cuál de los dos equipos de desarrollo es cuál», y el repositorio es público. Nombrar la
  marca y el modelo del portátil es exactamente eso. El dato que la medición necesita son los
  6 GB de VRAM, no de qué máquina son.
- **Evidencia:** `.sdd/constitution.md` NC-002 («Nada personal en ficheros versionados»,
  nivel innegociable) frente a `.env.example:107`. **La línea es anterior a esta tarea**
  (`git show HEAD:.env.example` la trae en su línea 31) y está publicada desde el
  2026-11-19, así que T-01 no la introduce: la mueve de bloque. AC-02.4 protege esas
  explicaciones de que se borren o se acorten *perdiendo información*, pero dice
  literalmente que «puede reorganizarse o **corregirse**», así que generalizar «el Nitro 5»
  a «el portátil» no habría chocado con el criterio.
- **Arreglo recomendado:** no es de T-01 arreglarlo por su cuenta —quitar texto publicado de
  un bloque que AC-02.4 protege es una decisión que no le toca a Build—, pero conviene
  decidirlo: o se generaliza la línea aquí (coste: una palabra), o se apunta como item de
  deuda en Document. Decidir no hacer nada también vale, porque el texto ya está publicado,
  pero entonces que quede escrito.

---

## 3. Veredicto

- **Veredicto:** Approve
- **Hallazgos bloqueantes:** 0
- **Hallazgos menores:** 2 (R1-01, R1-02)
- **Convergencia:** no aplica (ronda 1)
- **Límites de esta revisión:**
  - **AC-05.3** («durante el trabajo no se abrió ningún fichero con valores») **no se puede
    verificar directamente**: no tengo el registro de qué ficheros abrió quien implementó.
    Lo que sí se comprobó es la prueba indirecta fuerte: **los 17 valores de ejemplo no
    vacíos de la plantilla aparecen todos como default literal en el código** o son
    genéricos, así que ninguno puede venir de un `.env`. Yo tampoco abrí `.env`,
    `.env.bak.20261112` ni ningún `health-boost-*.json`.
  - **No se ejecutó la suite de pruebas.** T-01 no toca ningún fichero ejecutable
    (`git diff --name-only` da solo `.env.example` fuera de `specs/`), así que no hay ruta de
    ejecución que pueda haber roto. `test_entorno.py` todavía no existe: es T-03, y
    `design.md@4` D-07 lo pone ahí a propósito.
  - **NFR-05 se juzgó, no se midió**: el propio requisito dice que es un juicio y que no hay
    forma barata de medirlo. Leída de arriba abajo sin el código delante, la plantilla
    contesta a AC-04.2 en sus primeras 48 líneas.
  - Los ficheros de `specs/` que el árbol de trabajo trae modificados (`decisions.md`,
    `state.yaml`) **no son el objeto de la revisión**: son el registro de la feature. Se
    leyeron solo para las decisiones ya tomadas, como manda la independencia.

### 3.1 Lo que conviene conservar

Lo comprobado, para que una revisión futura no lo rehaga:

- **Las 31 claves están y son las 31 correctas.** `grep -cE '^[A-Za-z_][A-Za-z0-9_]*='`
  devuelve **31**, que es lo que `plan.md@4` exige al acabar T-01; y las **19 de antes siguen
  todas**, con el mismo nombre (`comm` entre la lista de `HEAD` y la de hoy: cero bajas).
  Las 12 nuevas son exactamente las 19 que faltaban menos las 7 del bloque 6. **AC-01.3 y
  AC-08.1 cumplidos** (cero `VITE_*` al principio de línea; la remisión a
  `dashboard/frontend/.env.production` está en la cabecera, y ese fichero sí está trackeado,
  con esos tres nombres y no otros).
- **Las 31 llevan su carácter, y el carácter coincide con `design.md@4` §5.2 en las 31.** Se
  comprobaron una a una. **AC-02.1 cumplido.**
- **Los hechos que la plantilla afirma son ciertos en el código**, incluidos los que no venían
  literales en §5.2 y hubo que mirar: el mensaje `(aviso) DRIVE_EXCEL_ID no definido en .env;
  los sets saldrán sin nombres.` (`status_pipeline.py:298-299`); la comprobación de las cuatro
  obligatorias antes de hacer nada (`status_pipeline.py:573-576`); el
  `RuntimeError("sin ELEVENLABS_API_KEY")` (`servidor_voz.py:93-94`); el aviso de
  `JARVIS_BUCKET` con `return 0` (`respaldar_memoria.py:52-53`); la ruta
  `/athlete/<ID>/wellness`; el `ValueError: JARVIS_PROVEEDOR desconocido: ''` y la rama muda
  de `main.py:75`. **Y el único que podía estar de más**: `GROQ_TIMEOUT_MS` vacía sí tumba el
  arranque del backend entero, porque `main.py:22` hace `import rapido` y el `float(...)` de
  `rapido.py:59` es de nivel de módulo.
- **AC-06.1 y AC-06.2:** `INTERVALS_REINTENTOS=6`, `INTERVALS_ESPERA_S=60` e
  `INTERVALS_ESPERA_MAX_S=300` coinciden con `status_pipeline.py:74-76`. De las variables con
  default en el código y ejemplo en la plantilla, las tres que **no** coinciden
  (`OLLAMA_MODELO`, `GROQ_MODELO`, `GROQ_ESFUERZO`) llevan su explicación, que es la segunda
  vía que el criterio permite.
- **REQ-05:** las diez claves de AC-05.1 van vacías, las diez. Los valores no vacíos salen
  del código tal cual (`wtCLyr4fALNxeekzlMyQ` = `servidor_voz.py:50`; `eleven_v3`,
  `eleven_flash_v2_5`, `0.0`, `1.0`, las tres rutas `E:/jarvis_tts/…`, `claude-sonnet-5`,
  `http://localhost:11434`, `https://api.groq.com/openai/v1`) o son genéricos
  (`./keep.txt`, `./health-boost-XXXXXX.json`). Una búsqueda de patrones de credencial
  (`gsk_`, `sk-ant`, `AIza`, cualquier cadena de 30+ caracteres) sale **vacía** salvo la
  mención didáctica del prefijo `gsk_`, que ya estaba.
- **La regla de §5.4 («vaciar no es quitar») está bien resuelta, aunque la frase vaya una sola
  vez.** `decisions.md` la señala como el punto más discutible de la tarea; se comprobó
  aparte y **se sostiene**: dentro de las 31 claves de T-01, las «24 que no se pueden vaciar»
  son **exactamente** las 17 marcadas `[=]` —las otras 7 de las 24 son del bloque 6, que es
  T-02—, así que ponerla en la definición del carácter `[=]` las cubre a las 17 por
  pertenencia, no por repetición. Y las **siete de T-01 que revientan** lo dicen además en su
  propio comentario: las tres de Intervals y las dos de ElevenLabs en un comentario compartido
  («una clave declarada y VACÍA lanza ValueError al importar»), y `GROQ_TIMEOUT_MS` y
  `JARVIS_PROVEEDOR` cada una en el suyo. Ninguna de las 17 queda vacía. Ninguna clave vacía
  de la plantilla está fuera de la lista de las 14.
- **AC-02.4:** las tres explicaciones buenas se movieron sin perder una palabra. El diff lo
  enseña: en los bloques de Groq, Ollama y `JARVIS_USUARIO` todas las líneas de texto son
  contexto sin tocar salvo las que ganan el carácter al principio; lo único que se añade es
  texto nuevo. Los tres comentarios que iban al lado de su clave (`GOOGLE_SA_JSON`,
  `SHEET_ID`, `DRIVE_EXCEL_ID`) pasan a línea propia con su contenido entero y ampliado.
- **AC-03.2 y AC-03.3:** la aclaración de `JARVIS_XTTS_DIR` / `JARVIS_REF_AUDIO` dice lo que
  pide AC-03.2 y **no** está redactada como advertencia de exportación; la línea del bloque 2
  sobre `status_pipeline.py` es la precisión que `design.md@4` §5.3 encarga, tampoco una
  advertencia. Verificado contra el código quién llama a `load_dotenv`: son los cinco que
  dice el diseño, ni uno más.
- **NFR-03 y NFR-04:** fuera de `specs/` el único fichero tocado es `.env.example`; ni un
  `.py` ni un `.ts`. Todo el texto nuevo está en español.

---

## 4. Guía de mantenimiento

Este fichero no se cambia una vez escrito.

- Las respuestas van en `task-T-01-r1-answers.md`, una línea por hallazgo:
  `R1-01: fixed (…)` o `R1-01: rejected: <razón>`. Un rechazo se apoya en los requisitos, en
  una decisión ya tomada o en evidencia.
- Tras una revisión, la ronda siguiente es un fichero nuevo con el número siguiente.
- Un desacuerdo que sobreviva a una revisión, o rondas que dejen de converger, van al usuario
  a través del registro de decisiones de la feature.

### Fuente de verdad

- Este fichero es el registro canónico de lo que encontró esta ronda y de su veredicto.
- El fichero de respuestas registra cómo se resolvió cada hallazgo.
- El objetivo y sus fuentes son los artefactos revisados; este fichero nunca repite su
  contenido.
