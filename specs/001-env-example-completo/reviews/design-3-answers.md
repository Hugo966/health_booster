# Respuestas a `reviews/design-3.md` (ronda 3 — veredicto `approve`)

Los dos hallazgos son menores y están arreglados. La ronda 3 aprobó el diseño, así que **no
hay ronda 4**: son frases que no acompañaron a los arreglos de la ronda 2, no desacuerdos, y
corregirlas no cambia el enfoque.

- **R3-01: arreglado** (`design.md@4`, IF-01 y ASM-06, y `decisions.md` §3 con una fila nueva).
  Cierto y verificado: `proveedor.py:343` está dentro de `obtener()` con el `raise` en
  `:352-354`, y `main.py:75` dentro del manejador de arranque, que solo compara. Con
  `JARVIS_PROVEEDOR=` vacía el backend **arranca**, se salta el precalentado del modelo **sin
  decir nada**, y el `ValueError` sale en el primer mensaje. IF-01 había corregido R2-04
  pasándose de frenada: metió a las nueve en «al importar el módulo» cuando son **ocho**. Ahora
  las tres frases del diseño dicen lo mismo, y `decisions.md` lleva la precisión (append-only:
  fila nueva que dice a cuál precisa, la vieja no se toca).
- **R3-02: arreglado** (`design.md@4`, §8). La fila de los modos de fallo se había quedado en la
  redacción de la `@2` —acotada a `int`/`float` y remitiendo a «§5.4 lista las ocho», que es
  justo lo que R2-01 tumbó—. Se reescribió para que hable de «las que no están en las 14», y se
  añadió **la fila que faltaba**: una de las 15 publicada vacía cambia el comportamiento **sin
  dar ningún error**, con el caso concreto (`OLLAMA_MODELO=` en blanco al lado de un comentario
  que dice que el default es `qwen2.5:7b`). El hallazgo tiene razón en que era el modo de fallo
  que más justifica REQ-02 y en que es el único de la familia que no se detecta de ninguna
  forma: la plantilla sería a la vez la causa y la que afirma lo contrario.

## Lo que la ronda 3 confirmó, y que es lo que importa de cara a Build

La verificación **clave por clave** de la lista de las 14 de §5.4 salió limpia: la partición
**14 + 9 + 15 = 38** es exacta, sin solapes ni omisiones, y coincide nombre a nombre con las 38
que leen los `.py` trackeados. En particular, ninguna de las 14 lleva en el código un default
útil que se perdería al publicarla en blanco —que es la dirección peligrosa, la que publicaría
una plantilla capaz de romper una instalación— y las diez claves que AC-05.1 manda vaciar están
las diez dentro de las 14. Esa lista es de donde Build escribe, así que era lo que había que
verificar aparte.
