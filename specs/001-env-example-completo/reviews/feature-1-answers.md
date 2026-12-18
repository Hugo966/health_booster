# Respuestas a `feature-1.md`

La revisión de la feature dio **changes-required**: 1 bloqueante y 4 menores. Los cinco se
comprobaron contra el código y los ficheros antes de contestarlos. **Ninguno se rechaza.**
Verify no arregla nada: lo que aquí se acepta sale como fallo en `evidence/run-1.md` §4 y
tiene que volver a Design a convertirse en tarea de arreglo.

- **R1-01 (bloqueante): aceptado, y reproducido.** `dashboard/frontend/.env.production`
  declara dos claves, `VITE_API_BASE=` y `VITE_TTS_URL=/tts`. `VITE_JARVIS_PROVEEDOR` no está
  ahí, y `git grep VITE_` confirma que el frontend sí la lee (`chat.ts:29`), como override de
  desarrollo (`chat.ts:27`). La cabecera del propio `.env.production` dice que `npm run dev`
  no lo lee, así que la plantilla manda a escribir esa variable al único sitio donde **no
  surte efecto y nada avisa**.
  Se podría defender el rechazo —AC-08.1 se cumple a la letra y REQ-08 es *Should*—, y la
  propia revisión lo dice. No se rechaza por dos razones. La primera es que el criterio no
  agota el requisito: REQ-08 pide nombrar **dónde se configuran**, y una dirección falsa no
  es nombrar dónde. La segunda es la que pesa: es el mismo fallo silencioso que REQ-03
  previene dos líneas más abajo, cometido en el fichero cuya única razón de ser es no mentir
  sobre la configuración. Dejarlo sería entregar la feature con un ejemplar vivo de lo que
  viene a cerrar.
  El arreglo es una frase de `.env.example` y no toca ningún `.py` ni `.ts`, así que no roza
  NFR-03. Va a `evidence/run-1.md` §4 como Fallo 1.

- **R1-02 (menor): aceptado.** La fila de `JARVIS_SESION` en `design.md@4` §5.2 dice «default:
  un nombre de sesión **fijo**», y desde `1033957` el código lo usa como **base** más la fecha
  (`escucha.py:61,64-71`). La plantilla dice lo correcto porque T-02 se apartó del diseño para
  seguir al código, que es el orden bueno; pero §5.2 se anuncia como la tabla de la que Build
  escribe «sin volver a deducir», así que quien la lea hoy escribiría la afirmación vieja. Va
  a `evidence/run-1.md` §4 como Fallo 2. La feature vuelve a Design de todas formas, que es
  donde se corrige y se sube la versión.

- **R1-03 (menor): aceptado, y corregido ya.** Los cuatro recuentos se volvieron a medir con
  su comando y la revisión tiene razón en los cuatro: 8 `[~]` y 24 `[=]` (no 7 y 25), 7
  coincidencias del `grep` de I-09 (no 6), 22 de los 27 valores no vacíos son el default
  literal de su variable (no 25; los otros cinco son el marcador falso, `./keep.txt` y los
  tres que AC-06.2 bendice por llevar la diferencia explicada), y las 58 aperturas de E-03 son
  32 `.py` trackeados más `.env.example` más las del intérprete (no 57 `.py`). **Ningún
  veredicto cambia**: los `Pass` de I-03, I-09, I-13 y E-03 se sostienen con los números
  buenos. Corregido en `evidence/run-1.md` y dicho en su §6, porque el fichero es el registro
  de lo observado y una cifra que no cuadra al recontarla no sirve para lo que existe.
  Esto **no** genera tarea de arreglo: es un fallo de este informe, no del producto.

- **R1-04 (menor): aceptado, y se escala al usuario.** La justificación de REQ-08 en
  `requirements.md@2` arrastra la misma frase falsa que R1-01. Verify no toca los requisitos,
  y además están **aprobados**: cambiarlos es de Define y lo aprueba el usuario. Queda dicho
  en `evidence/run-1.md` §4 (Fallo 1, último punto): arreglar solo la plantilla dejaría el
  requisito mintiendo, así que o se corrigen los dos o se decide a conciencia dejar el
  requisito como está.

- **R1-05 (menor): aceptado como candidato de roadmap, no como arreglo de aquí.**
  `.env.example:142` manda ejecutar `scratchpad/elegir_modelo.py`, y `git ls-files scratchpad`
  está vacío: el repositorio no lo lleva. Es texto **anterior** a esta feature, conservado a
  propósito por AC-02.4 (que prohíbe empobrecer lo que ya estaba explicado). Arreglarlo aquí
  es alcance nuevo. Va al inbox del roadmap en Document, junto con el resto de lo que esta
  feature ha destapado y no le toca.

---

## Fuente de verdad

- `feature-1.md` es el registro canónico de los hallazgos; este fichero, el de qué se hizo con
  cada uno. Ninguno de los dos se edita una vez cerrada la ronda.
- Lo aceptado que necesita arreglo está en `evidence/run-1.md` §4, que es de donde Design saca
  las tareas.
