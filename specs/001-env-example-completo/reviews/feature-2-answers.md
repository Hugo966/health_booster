# Respuestas a `feature-2.md`

La revisión de la feature (ronda 2, sobre `e452c1d`) dio **changes-required**: 1 bloqueante y
4 menores. Los cinco se comprobaron contra el código y los ficheros **antes** de contestarlos,
ejecutando lo que se podía ejecutar. **Ninguno se rechaza por falso**; uno se acepta como
cierto pero no genera tarea, y se dice por qué. Verify no arregla nada: lo aceptado que
necesita arreglo sale como fallo en `evidence/run-2.md` §4, que es de donde Design saca las
tareas.

- **R2-01 (bloqueante): aceptado, y reproducido entero.** La cadena es la que dice la
  revisión y se recorrió entera: `main.py:267` llama a `chat_mod.enrutar(m.mensaje)` como
  primera línea de `/chat/stream`, **sin mirar `JARVIS_PROVEEDOR`**; `chat.enrutar`
  (`chat.py:596-627`) usa el cliente de `chat.py:587-593`, que es
  `anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])`; y `chat.py:626` es un
  `except Exception: pass` que devuelve `{"respuesta": "", "muletilla": ""}`. Comprobado
  además el caso exacto que la plantilla propone —la clave **declarada y vacía**, no
  ausente—: `anthropic.Anthropic(api_key='')` **no lanza al construir**, así que no hay
  `KeyError` que avise; falla al pedir y el `except` se lo traga igual. Y comprobado que la
  pérdida es real y no solo del atajo: `main.py:331` (`if ruta["muletilla"]:`) es lo único
  que encola una muletilla, así que con la ruta vacía **no suena ninguna, ni la generada ni
  la pregrabada**. La rama de `main.py:276-278`, que conserva la muletilla con la
  conversación caliente, no lo salva: solo entra si `enrutar` devolvió una respuesta.
  Por lo tanto «con el proveedor "ollama" no hace falta para nada» (`.env.example:125`) es
  falso. Se podría defender el rechazo —AC-02.2 pide literalmente que diga que solo es
  obligatoria con `JARVIS_PROVEEDOR=anthropic`, y eso lo dice—, y por eso se deja escrito que
  **AC-02.2 pasa a la letra**. No se rechaza por la misma razón que no se rechazó R1-01: el
  criterio no agota el requisito. REQ-02 pide **la consecuencia observable de dejarla sin
  valor**, y «no hace falta para nada» niega que haya ninguna. Es, otra vez, un fallo que
  degrada en silencio descrito como que no pasa nada, dentro del fichero cuya razón de ser es
  no mentir sobre la configuración (PR-001). Va a `evidence/run-2.md` §4 como **Fallo 1**.
  Arrastra `design.md@5` §5.2 (la fila de esa variable) y **ASM-03** en `requirements.md@3`
  §5, que está `Confirmed` afirmando lo mismo: eso último vive en un documento aprobado, así
  que lo decide el dueño → **H-06**.

- **R2-02 (menor): aceptado como cierto, y NO genera tarea por sí solo.** La revisión tiene
  razón en el hecho, y esta verificación lo había medido por su cuenta antes de recibir el
  informe: está en `evidence/run-2.md` I-18 y E-04, con la medición que lo prueba
  (`loadEnv('production', …)` con un `.env.local` presente devuelve las tres variables, o sea
  que `.env.production` **sí** se lee al compilar). Dos razones para no convertirlo en fallo.
  La primera: ningún criterio ni requisito se incumple — REQ-08 pide nombrar **dónde se
  configura**, y la plantilla lo nombra bien (`.env.local` o exportada antes de `npm run dev`),
  las dos vías comprobadas funcionando en E-04. La frase laxa es el remate de una guía
  correcta, no una dirección falsa, que es lo que sí era R1-01. La segunda: esa redacción
  exacta es la que el dueño aprobó en **H-05** hace unas horas, y la misma frase está en
  `requirements.md@3`. Cambiar dos veces en un día un texto que él acaba de aprobar, sin que
  ningún criterio lo exija, es gasto. Queda como pregunta **H-07**: si se retoca, que se
  retoque a la vez que el Fallo 1, que está en el mismo fichero y a cuatro pantallas.

- **R2-03 (menor): aceptado, y corregido ya.** Los dos recuentos se volvieron a medir con su
  comando y la revisión tiene razón en los dos. «172 líneas de comentario hoy» era el número
  de líneas **distintas**, comparado contra las **43 totales** del fichero viejo: el script
  usaba un `set` a un lado y una `list` al otro. Los buenos son 43 → **194** totales (42 → 172
  distintas). Y `VITE_` aparece **3** veces, no 4; la cuarta es la palabra «Vite» suelta.
  **Ningún veredicto cambia**: el Pass de I-09 lo sostiene que 12 de las 43 viejas no están
  hoy literalmente —comparación que no depende de cómo se cuenten las de hoy— y el de I-18,
  que las tres están en comentario y ninguna `VITE_*` es clave. Corregido en
  `evidence/run-2.md` y dicho en su §6, con la lección concreta, porque es la segunda ronda
  seguida con un hallazgo de esta familia y la §6 de la primera redacción ya presumía de
  haberla aprendido. **No genera tarea de arreglo**: es un fallo de este informe, no del
  producto.

- **R2-04 (menor): aceptado.** Comprobado: `servidor_voz.py:312-317`, el endpoint `/voz`,
  envuelve `_de_elevenlabs` en un `except Exception as e:` que imprime «ElevenLabs falló …;
  tiro del respaldo local» y devuelve `_de_xtts(texto)`. O sea que el `RuntimeError` que la
  plantilla nombra es real pero no es el final del camino: donde hay XTTS, el sistema degrada
  a la voz local en vez de quedarse mudo. La plantilla la clasifica `[!]` y dice «no sale
  audio», que es cierto en la VM y corto en la máquina con XTTS. Ningún criterio falla a la
  letra, pero es el mismo tipo de inexactitud que el Fallo 1 y está en el mismo fichero, así
  que se arregla con él. Va a `evidence/run-2.md` §4 como **Fallo 2**.

- **R2-05 (menor): aceptado.** Comprobado: `plan.md@4` lleva `upstream: [design.md@4,
  requirements.md@2]` y las dos quedaron superadas en `e452c1d`; `state.yaml:47` dice
  `stale: []`. La regla la escribe el propio `design.md@5` §13. Revisado el contenido del
  plan, **no contradice** a las versiones nuevas —lo que cambió fueron dos justificaciones y
  una fila de hechos, no un requisito ni una tarea—, así que es poner al día la cabecera, no
  rehacer el plan. Va a `evidence/run-2.md` §4 como **Fallo 3**, en el registro y no en el
  producto.

## Sobre la convergencia

La revisión avisa de que converge «con reserva»: el bloqueante de la ronda 1 está cerrado,
pero el de esta es de la **misma clase** —una frase cierta como criterio y falsa como hecho— y
el número de bloqueantes no bajó. Se acepta el aviso tal cual y se pasa al dueño en **H-08**,
con el dato que lo hace accionable: los dos bloqueantes salieron del mismo método fallando,
que es verificar un comentario contra el fichero donde la variable obviamente vive en vez de
contra **todos** sus usos. Queda escrito como límite en `evidence/run-2.md` §5, con el
comando que lo habría cazado (`git grep -n <NOMBRE>`, sin acotar a un fichero). Si la ronda 3
encontrara otro igual, lo que falla no es la frase: es el método, y eso lo decide el dueño.

---

## Fuente de verdad

- `feature-2.md` es el registro canónico de los hallazgos; este fichero, el de qué se hizo con
  cada uno. Ninguno de los dos se edita una vez cerrada la ronda.
- Lo aceptado que necesita arreglo está en `evidence/run-2.md` §4, que es de donde Design saca
  las tareas.
