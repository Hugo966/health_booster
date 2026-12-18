# Respuestas a `reviews/design-1.md` (ronda 1)

Una línea por hallazgo. Un rechazo se apoya en los requisitos, en una decisión ya tomada o en
evidencia. Las diez se comprobaron contra el repositorio antes de contestarlas: **las diez
eran ciertas, ninguna se rechaza.**

## Bloqueantes

- **R1-01: arreglado** (`design.md@2`, §5.2). `KEEP_TXT` pasa de «con default `./keep.txt`» a
  «opcional que degrada, **sin default en el código**», y la fila dice expresamente que el
  `./keep.txt` es el valor de ejemplo de la plantilla y no un default, para que el comentario
  que escriba Build no lo afirme. Verificado: `status_pipeline.py:46` la lee sin segundo
  argumento y `entreno_pipeline.py:370` con `""`.
- **R1-02: arreglado** (`design.md@2`, §5.4 nueva, IF-01 «Compatibilidad», §5.2, §8 y ASM-06).
  **ASM-06 pasa a `Rejected`**: medido, `os.getenv("X","6")` con `X=` vacía devuelve `""`, no
  `"6"`, así que `int("")` lanza `ValueError`. Son **ocho** lecturas envueltas en
  `int`/`float` —cuatro de ellas a nivel de módulo en `servidor_voz.py` y
  `servidor_xtts.py`, o sea que el servicio **ni arranca**— y cinco de texto que cambian en
  silencio. §5.4 las lista y obliga a C-01 a escribir esas claves **con su valor, nunca
  vacías**, con dos aclaraciones para que no choque con AC-05.1 ni con D-08. Es la corrección
  más importante de la ronda: sin ella la feature introducía un fallo silencioso nuevo
  mientras arreglaba el viejo.
- **R1-03: arreglado** (`design.md@2`, C-02 punto 1, §2 y §8). El script **se excluye de su
  propia lista de ficheros**, y queda escrito en C-02, en el diagrama de §2, en la cabecera
  que la tarea tiene que escribir y como fila de §8. El hallazgo era exacto: sus textos de
  mentira tienen por fuerza la forma `os.getenv("ALGO")`, y sin la exclusión el script
  fallaría contra un repositorio sano, que es lo contrario de AC-07.1.
- **R1-04: arreglado** (`design.md@2`, §11 y §12). AC-02.1, AC-05.2 y AC-05.3 pasan a estar
  también en T-02 (y AC-05.3 en las tres), y §12 deja de exigir un reparto «sin repetir
  ninguno»: la metodología pide «al menos una tarea» por criterio. Se añadió el párrafo que
  dice **por qué** se repiten, para que nadie lo «limpie» después. **No** se añadió AC-05.1 a
  T-02: ese criterio nombra diez claves y ninguna está en el bloque 6.

## Menores

- **R1-05: arreglado** (`design.md@2`, §1.1 y ASM-01). 53 lecturas y 71 líneas, las dos
  recontadas. La conclusión de ASM-01 no se mueve.
- **R1-06: arreglado** (`design.md@2`, D-01). El literal se captura como identificador
  cualquiera (`[A-Za-z_][A-Za-z0-9_]*`) en los dos lados, no solo en mayúsculas. El hallazgo
  tenía razón en el fondo: acotar a mayúsculas rompía el único argumento con el que D-01 se
  prefiere a `ast` (que se equivoca hacia el rojo).
- **R1-07: arreglado** (`design.md@2`, IF-02). Se dice cuál de las dos lecturas es: **no hay
  segunda operación**, el script no acepta la ruta de otra plantilla, y AC-07.3 se demuestra
  **una sola vez** a mano contra la plantilla del histórico, guardando la salida como
  evidencia. No se convierte en `assert` permanente, precisamente por lo que el hallazgo
  señala: anclado a `HEAD` deja de significar nada en cuanto se commitea.
- **R1-08: arreglado** (`design.md@2`, §1.1). El diseño cita ahora `architecture.md` §3.1 y
  §8.3 para las piezas abandonadas, y §9.2 para el hueco. Las citas erróneas de `brief.md@2`
  REF-03 y `requirements.md@2` REQ-04 **no se tocan** —están aprobadas y la errata no cambia
  ninguna conclusión—; quedan apuntadas en `decisions.md` §4 para Document.
- **R1-09: nada que arreglar en el diseño**, como dice el propio hallazgo. Queda anotado en
  `decisions.md` §4 para que Document corrija la base de ASM-05 en los requisitos y para que
  nadie vuelva a apoyarse en la vieja.
- **R1-10: arreglado** (`design.md@2`, C-02 puntos 2 y 3, y §8). Era el hallazgo más fino de
  la ronda: el diseño cerraba el verde falso que llega por `except` y dejaba abierto el que
  llega **sin excepción**. Medido: `git ls-files '*.py'` lanzado desde `dashboard/` devuelve
  22 ficheros y se deja fuera los tres de la raíz. Se cierra anclando las rutas a la carpeta
  del script y con un `assert` de cordura de que la lista no viene vacía.

## Nota de registro

El aviso de los límites de la revisión («`state.yaml` dice D-01 a D-08 y el diseño solo trae
D-01 a D-04») era correcto: D-05 a D-08 estaban en `decisions.md` §3 y no en el diseño.
Arreglado en `design.md@2` §9.1, que ahora las lista con su razón en una línea cada una.
