# Respuestas a `feature-3.md`

La revisión de la feature (ronda 3, sobre `d568e67`) dio **changes-required**: 2 bloqueantes y
4 menores. Los seis se comprobaron contra el código y los ficheros **antes** de contestarlos.
**Ninguno se rechaza por falso.** Verify no arregla nada: lo aceptado que necesita arreglo sale
como fallo en `evidence/run-3.md` §4, que es de donde Design saca las tareas.

Dos de los seis (R3-04 y R3-06) son **hallazgos que esta ejecución de Verify no había
encontrado**; los otros cuatro coinciden con fallos u observaciones que la propia evidencia ya
traía, y eso se dice en cada uno para que no parezca mérito de la revisión ni de Verify.

- **R3-01 (bloqueante): aceptado.** Es el **Fallo 1 de `evidence/run-3.md`**, que esta
  ejecución encontró en el barrido de §2.3 y registró antes de la revisión. Comprobado otra
  vez al contestar: `_preparar_muletillas()` (`servidor_voz.py:257-274`) corre desde
  `@app.on_event("startup")` (`:283-285`), hace `MULETILLAS_DIR.mkdir(parents=True,
  exist_ok=True)` y genera con `_de_elevenlabs` las que falten, imprimiendo `[muletillas]
  generada …`; si no puede crear la carpeta imprime `[muletillas] no puedo crear …` (`:263`) y
  si la síntesis falla, `[muletillas] falló …` (`:273`). La revisión añade un sitio más que
  Verify no había mirado: `/salud` (`:291`) publica `"muletillas": len(_muletillas_hechas())`,
  o sea que el número también se puede consultar. **Se acepta ese añadido y refuerza el
  fallo.** Queda apuntada la lectura que defendería la frase —`/muletilla` devuelve 204 sin
  decir nada, así que al USUARIO no se le avisa— y no basta para rechazarla: la frase llama
  «pregrabadas» a unos ficheros que el servicio fabrica solo, y eso manda a quien monte el
  proyecto a buscar unos MP3 que no tiene que conseguir. REQ-02 pide la consecuencia
  observable, y la que dice no es la que ocurre.

- **R3-02 (bloqueante): aceptado.** Es el **Fallo 3 de `evidence/run-3.md`**. Verificado
  abriendo los ficheros: `design.md@5:296` sigue con «Obligatoria **si**
  `JARVIS_PROVEEDOR=anthropic` … Con `ollama` no hace falta (ASM-03)» y `plan.md@4:95-96`
  manda escribirlo así, mientras `requirements.md@4` §5 marca ASM-03 **refutada** y AC-02.2
  pide lo contrario. El agravante que la revisión subraya es correcto y es lo que lo hace
  bloqueante y no de registro: el encabezado de §5.2 dice que Build escribe **desde esa
  tabla** «sin volver a deducir», así que la tarea de arreglo que salga de aquí reintroduciría
  el bloqueante de la ronda 2 si arranca de ella. La fila de `ELEVENLABS_API_KEY` (`:303`)
  arrastra lo mismo en menor grado.

- **R3-03 (menor): aceptado.** Es el **Fallo 2 de `evidence/run-3.md`**. `VELOCIDAD`
  (`servidor_voz.py:62`) se usa en un solo sitio, `:103`, dentro de `if not es_v3:`; la
  plantilla declara `ELEVENLABS_MODELO=eleven_v3`, así que con lo que ella misma entrega la
  variable no toca la voz de Jarvis, solo las muletillas (Flash). `HANDOFF.md:944` ya lo decía.

- **R3-04 (menor): aceptado, y es un hallazgo NUEVO.** Verify no lo vio: barrió la plantilla
  contra el código, no los requisitos contra la plantilla. Comprobado:
  `requirements.md@4:324-326` sigue diciendo de `VITE_JARVIS_PROVEEDOR` «ese fichero solo se
  lee al compilar, así que sería **el único sitio donde no surte efecto**», que es exactamente
  la frase que H-07 corrigió en `.env.example` el mismo día (`e452c1d` → `d568e67`). Es cierta
  como guía y laxa como afirmación —`.env.production` sí se lee al compilar; lo que pasa es
  que `npm run dev` no lo lee—. Mismo patrón que H-05 y H-06: el documento aprobado se queda
  diciendo lo que la plantilla ya no dice. Va a `evidence/run-3.md` §4 como **Fallo 4**.

- **R3-05 (menor): aceptado.** Está dentro del **Fallo 3** de la evidencia, y la revisión lo
  detalla mejor, así que se adopta su detalle: `upstream` de `design.md@5`
  (`requirements.md@3`) y de `plan.md@4` (`design.md@4, requirements.md@2`) atrasados, `stale`
  de `state.yaml` incompleto (solo nombra `plan.md`, no `design.md`), `state.yaml` describiendo
  todavía la ejecución 2, y `d568e67` atribuido a `F001/T-01, F001/T-02` sin tarea de arreglo
  propia. Lo de `state.yaml` lo cierra este mismo cierre de Verify; lo demás es para Design.

- **R3-06 (menor): aceptado, y es medio hallazgo nuevo.** La referencia muerta a
  `scratchpad/elegir_modelo.py` que queda en el código SÍ estaba en `evidence/run-3.md` §5.2
  como **Observación 3** (con `rapido.py:182`); lo que Verify no hizo fue **llevarla a
  `decisions.md` §4**, que es de donde Document saca el inbox del roadmap, y la revisión añade
  una segunda aparición que Verify no había encontrado: `rapido.py:18`, en el docstring del
  módulo. Se acepta entero. No lo arregla esta feature: NFR-03 prohíbe tocar un `.py` del
  producto, igual que con el comentario caducado de `escucha.py` que escaló T-02.

## El aviso de convergencia

La revisión declara la convergencia **rota**: tercera ronda seguida con un bloqueante de la
misma clase (R1-01 las `VITE_*`, R2-01 `ANTHROPIC_API_KEY`, R3-01 `JARVIS_MULETILLAS`), que es
el criterio que la ronda 2 dejó escrito para darla por rota. **Se acepta tal cual**, y no se
discute, pero se registran dos hechos de esta ronda que el dueño necesita para decidir, porque
cambian el pronóstico sin cambiar el veredicto:

1. **Los dos defectos de la plantilla los encontró la ejecución de Verify, no la revisión.**
   `evidence/run-3.md` salió con `result: fail` y con los Fallos 1 y 2 escritos antes de que la
   revisión arrancara. En las rondas 1 y 2 fue al revés. Y la revisión, buscando esa misma
   familia, **no encontró ninguno más**.
2. **El hueco del barrido de `d568e67` está acotado y se puede decir en una línea:** comprobó
   que el **valor** por defecto de las 24 `[=]` coincide con el del código (coincide,
   verificado dos veces), no **qué hace el código con la variable**. R3-01 y R3-03 son
   exactamente los dos casos que caen por ahí, y son los dos únicos.

Eso va al dueño como **H-09** en `decisions.md`, con la recomendación de que la próxima tarea
de arreglo barra las 38 por lo que el código HACE con cada una, no por su default, y que el
criterio de parada sea ese barrido y no «hasta que una ronda salga limpia».
