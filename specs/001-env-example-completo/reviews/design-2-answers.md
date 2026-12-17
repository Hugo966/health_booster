# Respuestas a `reviews/design-2.md` (ronda 2)

Una línea por hallazgo. Las cinco se comprobaron contra el código antes de contestarlas:
**las cinco eran ciertas, ninguna se rechaza.**

- **R2-01 (bloqueante): arreglado** (`design.md@3`, §5.4 reescrita, IF-01 y ASM-06). El
  hallazgo acierta en el fondo y, sobre todo, en la **forma**: una regla definida por
  pertenencia a una lista de «las malas» deja sin obligación todo lo que se olvide, y se
  habían olvidado once claves. Se adopta la inversión que recomienda: §5.4 enumera ahora las
  **14** para las que vaciar equivale a quitar, y la regla pasa a ser «**toda clave que no esté
  en las 14 va con su valor escrito**», que es cerrada y hace que una variable nueva sin
  clasificar caiga del lado seguro. Las 24 restantes quedan partidas en las **nueve que
  revientan** (las ocho de `int`/`float` más `JARVIS_PROVEEDOR`, verificado:
  `proveedor.py:343-354` da `ValueError: JARVIS_PROVEEDOR desconocido: ''` y `main.py:75` coge
  además la rama de «no es ollama» sin decir nada) y las **quince que cambian en silencio**.
  Dos recuentos independientes dan los mismos 14 y 24. Y el choque con AC-05.1 sigue
  descartado, ahora con mejor razón: **las diez de AC-05.1 están dentro de las 14**.
- **R2-02: arreglado** (`design.md@3`, ASM-06). Quedaba un «45 lecturas» en §10 después de
  haber corregido §1.1 y §1.3. Son 53. El hallazgo tiene razón en por qué importa: era la cifra
  que sostenía ASM-01, y el diseño se quedaba con dos recuentos del mismo hecho.
- **R2-03: arreglado** (`design.md@3` C-02 punto 1, y `plan.md@3` T-03). Es una consecuencia
  directa de la autoexclusión que arregló R1-03 y no estaba escrita: la prueba de AC-07.2
  (`os.getenv("ZZZ_PRUEBA")`) **tiene que hacerse en otro fichero `.py` trackeado**, nunca
  dentro del propio script, o pasaría en verde. Queda dicho en el diseño, en el plan y en la
  cabecera que la tarea tiene que escribir.
- **R2-04: arreglado** (`design.md@3`, ASM-06 e IF-01). Eran «cuatro a nivel de módulo» y son
  las **ocho**: `status_pipeline.py:74-76` y `rapido.py:59` también lo son, así que con
  `GROQ_TIMEOUT_MS=` vacía lo que no arranca es **el backend**, no solo el servicio de voz. El
  texto contradecía la tabla del propio diseño; ahora las dos dicen ocho.
- **R2-05: arreglado** (`decisions.md` §3, fila nueva). `decisions.md` es append-only, así que
  no se reescribe la fila vieja: se añade una que dice a cuál corrige y por qué, con las dos
  rondas citadas. El hallazgo acierta en que importaba: §9.1 del diseño manda a `decisions.md`
  a buscar el porqué, así que dejar ahí una asunción que el diseño mide como falsa es
  exactamente el fallo que PR-009 quiere evitar.

## Nota

Los límites de la ronda 2 avisan de que `plan.md` no se revisó y de que habría que repasarlo
contra la versión nueva del diseño. Hecho: `plan.md` va ya en `@3` con `upstream: design.md@3`,
y los cambios de R2-01 y R2-03 están dentro (la lista cerrada de las 14 en las reglas comunes,
y el fichero distinto para la prueba de AC-07.2 en T-03).
