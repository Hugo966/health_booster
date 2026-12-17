# Respuestas a `task-T-03-r1.md`

La revisión dio **APPROVE** con 0 bloqueantes y 3 menores. Los tres se comprobaron en el
fichero antes de aceptarlos y los tres se arreglan. Ninguno frenaba la integración.

- **R1-01: arreglado.** `capture_output=True` se tragaba el `stderr` de `git`, así que fuera de
  un repositorio el usuario veía `CalledProcessError … exit 128` y nunca el
  `fatal: not a git repository` que le dice qué hacer. `design.md@4` C-02 promete lo contrario
  —«falla con su propio error: se ve, no se traga»—, así que es el diseño incumplido, no una
  preferencia de estilo. **No hay verde falso**: el script seguía fallando, solo perdía el
  diagnóstico. Se arregla dejando pasar el `stderr`, **sin** meter ningún `try/except`, que el
  diseño prohíbe.

- **R1-02: arreglado.** Dos cosas, las dos de texto. El `assert` de cordura no cubre el caso
  que su propia cabecera cita: desde `dashboard/` salen 22 ficheros, que pasan el umbral de 10.
  Lo que cierra ese caso es el **anclaje** de rutas, no el umbral, y el anclaje está puesto y
  verificado ejecutando. Lo que había que corregir es que la cabecera lo contaba **en presente**
  («lista 22 ficheros e imprime OK») describiendo algo que el código, tal como está, ya no hace.
  Se redacta en condicional. El umbral se queda: su trabajo es que una lista vacía o ridícula no
  pueda decir `OK`, y eso sí lo hace.

- **R1-03: arreglado.** El fichero de evidencia nombra «las funciones puras `leidas` y
  `declaradas`» cuando la función se llama `nombres_leidos` (`leidas` es el conjunto a nivel de
  módulo). Los números de la evidencia son correctos y están reproducidos por la revisión; lo
  que estaba mal era el nombre, y una evidencia que nombra algo que no existe no se puede
  reproducir dentro de seis meses, que es justo para lo que se guarda.

## Lo que la revisión dio por bueno y conviene que conste

Las cuatro desviaciones de T-03 respecto a la letra del plan (el orden de los dos `assert`
sobre textos de mentira, la exclusión por ruta resuelta en vez de por nombre, el `assert` extra
del sangrado y la ausencia de `main()`) **no son hallazgos**: estaban registradas en
`decisions.md` antes de la revisión, ninguna cambia lo que la tarea entrega, y la del sangrado
aprieta la definición de «declarada» de IF-01 en vez de aflojarla.

Y los dos verdes falsos que el diseño quería cerrar quedan **demostrados cerrados ejecutando**,
no por inspección: el anclaje de rutas (lanzado desde `dashboard/` sigue mirando los 32 ficheros
de la raíz) y el `check=True` (fuera de un repositorio, salida 1, nunca `OK`).
