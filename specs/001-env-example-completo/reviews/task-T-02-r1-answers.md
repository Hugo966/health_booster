# Respuestas a `task-T-02-r1.md`

La revisión dio **APPROVE** con 0 bloqueantes y 2 menores. Los dos se comprobaron contra el
código antes de aceptarlos, y los dos se arreglan.

- **R1-01: arreglado.** La leyenda del bloque 0 prometía sin excepciones que una `[=]` va con
  su valor escrito y que su comentario dice cuál es el default. `JARVIS_SESION` lleva `[=]`,
  va vacía y no dice el default, porque D-08 lo prohíbe: ese default es un nombre de pila y el
  repositorio es público. Que la excepción esté autorizada no arregla que **la leyenda afirme
  algo falso**, y una plantilla que miente en su propia leyenda es exactamente el fallo que
  esta feature existe para cerrar. Se arregla por el lado de la leyenda —que admita la
  excepción— y **no** reproduciendo el valor. Toca texto que entregó T-01, que ya está
  integrada: entra igualmente, porque lo que lo hizo falso fue T-02 al declarar esa clave.

- **R1-02: arreglado en la plantilla; la causa de raíz se escala al usuario.** El hallazgo es
  cierto y está medido: `escucha.py:57-59` remite a `SESION_FIJA` de `chat.ts`, **que ya no
  existe**. Hoy el navegador usa `idSesion()` → `SESION_BASE + hoyISO()` (`chat.ts:78-85`), o
  sea una sesión **con la fecha pegada**, que cambia cada día; el default del escuchador es un
  nombre fijo sin fecha, así que **no puede coincidir nunca**. T-02 había copiado a la
  plantilla esa afirmación caducada, y seguir la pista que da produce justo el síntoma del que
  el comentario avisa. Se quita de la plantilla.
  **Lo que NO se arregla aquí: el comentario de `escucha.py`.** NFR-03 prohíbe que esta feature
  toque ningún `.py` o `.ts`, y con razón: es un arreglo de otro fichero, de otra pieza y de
  otro alcance. **Queda escalado al usuario en el informe de Build** y apuntado como candidato
  del inbox del roadmap. Es un hallazgo que vale por sí solo: `escucha.py` lleva quién sabe
  cuánto remitiendo a una constante que se borró, y nadie lo había visto.
