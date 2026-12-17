# Respuestas a `task-T-01-r1.md`

Una línea por hallazgo, como pide la metodología. La revisión dio **APPROVE** con 0
bloqueantes y 2 menores, así que ninguno de los dos frena la integración de T-01.

- **R1-01: arreglado.** El comentario de `GOOGLE_SA_JSON` no nombraba a `respaldar_memoria.py`,
  que la lee con `os.environ[...]` y revienta con `KeyError` si falta. Comprobado en el
  código antes de aceptarlo: la leen seis sitios en cinco ficheros, y `respaldar_memoria.py:44`
  es uno de ellos. El hallazgo es cierto y el hueco viene heredado de la columna «qué pasa si
  falta» de `design.md@4` §5.2, que tampoco lo dice. **No se toca el diseño**: la tabla de §5.2
  ya nombra al respaldo en la columna «quién la lee», así que la plantilla no afirma nada que
  el diseño no tenga. Arreglado por una implementación en modo fix-review, no por Build.

- **R1-02: rechazado en T-01, y escalado al usuario.** El hallazgo es **cierto**: la línea
  nombra marca y modelo del portátil y NC-002 prohíbe en ficheros versionados lo que
  identifique cuál de los dos equipos es cuál. Y la revisión tiene razón en que AC-02.4 no lo
  protege, porque dice literalmente «puede reorganizarse o **corregirse**». Se rechaza **para
  esta tarea** por tres razones, y ninguna es que el hallazgo esté mal:
  1. **Es anterior a la feature.** Está en `.env.example` desde antes (línea 31 de la plantilla
     de `665e2fb`) y **publicada desde el 2026-11-19**: el histórico se reescribió ese día y
     esta línea se quedó. Quitarla ahora no la despublica, así que el arreglo no es urgente ni
     remedia nada por sí solo.
  2. **No es el entregable de T-01.** T-01 entrega las 31 claves vivas; esta línea solo cambia
     de bloque. Arreglar de paso una infracción heredada dentro de un texto que un criterio
     manda mover sin empobrecer es justo el tipo de cambio que no se cuela en una tarea.
  3. **La decisión es del usuario, y tiene precedente directo.** Hace unas horas decidió
     exactamente esta misma forma de pregunta sobre `escucha.py:60` («Déjalo, ya es público»,
     H-04). Build no decide por él dos veces seguidas en el mismo sentido ni en el contrario.
  **Qué queda por tanto:** la línea se queda **como está**, consta aquí por escrito que se deja
  a sabiendas (que es la tercera salida que la propia revisión ofrecía), queda apuntada como
  impacto de documentación para Document, y **se le pregunta al usuario en el informe de
  Build**. Si dice que se generalice, es una palabra y entra como tarea de arreglo por Design,
  no a escondidas aquí.

## Nota sobre el nombre del fichero

La revisión usó el nombre canónico de la metodología (`task-T-01-r1.md`), distinto del que
usan los de diseño de esta misma carpeta (`design-3.md`, sin la `r`). **Se queda el canónico**:
los de diseño son la desviación, renombrar un fichero de revisión ya escrito no mejora nada y
las futuras tareas seguirán el mismo patrón.
