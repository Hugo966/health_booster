---
artifact: roadmap
version: 1.3.0
status: active
owner: el autor del proyecto
---

# Roadmap: Jarvis — Dashboard de bienestar y fuerza

> Cómo crece el producto: los incrementos pequeños y entregables por separado que vienen
> ahora, en el orden que decide el usuario, y los que ya se entregaron, se partieron o se
> descartaron.
> Planifica el orden del cambio, no el producto: las capacidades están en `product.md` y se
> referencian por ID (CAP-nn).
>
> **De dónde sale este roadmap.** Se levantó en la fase ONBOARD de SDD (2026-12-17) a partir
> de lo que el repositorio ya dice que está pendiente: `HANDOFF.md` (§0, §9 "Deuda técnica
> abierta", §13, §17, §18.5, §19.7), la memoria de proyecto de Claude Code, y los huecos
> encontrados al leer el código. **No hay aquí ni un item inventado.** El orden es una
> RECOMENDACIÓN: ordenar, decidir el tipo y mover items del inbox a la secuencia es decisión
> del usuario.
>
> **Qué cambió el 2026-12-17 (v1.0.0 → v1.2.0, en dos pasadas del mismo día).**
> En la **v1.1.0**: entran cuatro items nuevos en la secuencia (RM-21 a RM-24) y uno en el
> inbox (RM-25), y se cierra RM-17. Los cinco nuevos NO salen del repositorio como los veinte
> primeros: salen del **cambio de enfoque que decidió el usuario** ese día (sección 1) y de las
> mediciones que se hicieron contra sus datos reales para sostenerlo.
> En la **v1.2.0**, con sus respuestas: se cierra **RM-04** como decidido y RM-05 pasa a
> `ready`; **RM-23 se parte** en RM-26 (decision) y RM-27 (change); **RM-06 baja al final** de
> la secuencia porque la medición la tiene que hacer él y la deja para otro momento; queda
> escrita la precedencia de RM-21 (**gana siempre el Excel**); y RM-25 se queda aparcado en el
> inbox por decisión suya.
> Donde hay una cifra, está medida ese día y lleva escrito contra qué.
>
> El `roadmap.md` de la raíz (las "Fases 1-4" de julio de 2026) queda como histórico. Este
> es el vivo. Los pendientes **ya no se apuntan en `HANDOFF.md`**: se apuntan aquí (RM-17,
> decidido el 2026-12-17).

---

## 1. Foco

Lo inmediato no es producto nuevo: es **cerrar los huecos que hacen que el sistema pueda
mentir en silencio**, que es el principio rector del proyecto (PR-001). Los cuatro primeros
items son de eso: una plantilla de configuración incompleta que desincroniza una máquina sin
dar error, un desplazamiento de datos por filas en vez de por fecha, y los dos paneles que
enseñan "carga" con dos fórmulas distintas (RM-04 ya está decidido, queda aplicarlo en
RM-05). Sirven sobre todo a **CAP-02** (carga de entreno) y a la fiabilidad de **CAP-01**, y
el otro es un habilitador: que la suite se pueda pasar de una vez.

Detrás de esos cuatro, y decidido por el usuario el **2026-12-17**, viene un **cambio de
enfoque**: que el sistema deje de apoyarse en los formularios diarios. No es una preferencia,
es una medición — últimos 28 días contra los 60 anteriores: la pulsera sigue llegando al
93-97 % (HRV, FC de reposo, horas de sueño, sleep score, pasos) y los formularios se han
caído al 34 % el AM y al 28 % el PM, con lo que `readiness` ha pasado del 100 % al 38 % y la
carga del 53 % al 14 %. El usuario lleva tres semanas sin rellenarlos, quemado, y dice que
va a seguir así. La salida no es insistirle: es apoyarse en lo automático (la pulsera) y en
lo que YA escribe para su entrenador (el Excel de Drive, que el pipeline baja cada hora y
del que solo lee la columna A), y dejar los formularios como un extra que se rellena una vez
al mes o nunca, sin que nada se rompa. Eso son los items **RM-21, RM-22, RM-26, RM-27 y
RM-24**, que sirven a **CAP-02**, **CAP-01** y **CAP-08**.

**Cierra la cola RM-06**, la medición del umbral de voz en el coche: sigue siendo trabajo
real, pero **la tiene que hacer el usuario** y él decidió el 2026-12-17 dejarla para otro
momento, así que baja al final de la secuencia para que no bloquee a nadie.

Más atrás, lo que el producto tiene por delante es **CAP-07** (que la voz deje de perder
palabras en el móvil, que es donde más se usa), **CAP-10** (los avisos proactivos, nunca
empezados) y **CAP-11** (la app móvil, decidida y sin una línea escrita). Los tres son
grandes y están sin refinar a propósito.

---

## 2. Secuencia

### RM-01: Completar `.env.example`

- **Status:** done — entregado por F001 el 2026-12-18 (rama `feature/001-env-example-completo`)
- **Resultado medido:** la plantilla pasa de **19 claves a 38**, que son exactamente las que
  el código lee, cada una con su carácter (obligatoria / con default / opcional que degrada)
  y con qué pasa si falta. `test_entorno.py` falla si alguien añade una lectura de entorno y
  no la documenta: contra la plantilla vieja habría nombrado las 19 que faltaban.
- **Lo que costó de verdad:** cuatro rondas de verificación, cuatro bloqueantes, **todos de
  la misma clase**: una frase que la plantilla afirmaba y que un criterio daba por buena sin
  comprobar si era cierta. Los encontró la revisión independiente, no la comprobación
  mecánica. Detalle en `specs/001-env-example-completo/decisions.md` (H-05 a H-09).
- **Lo que encontró de paso, y no estaba en ningún roadmap:** con `JARVIS_PROVEEDOR=ollama`
  y sin `ANTHROPIC_API_KEY`, el enrutado falla en cada mensaje y un `except` se lo traga, así
  que no suena ninguna muletilla y se pierde el atajo de las respuestas cortas, en silencio.
  Decisión del dueño: no se toca el código (la clave está puesta en la VM); lo que se
  arregló fue que la plantilla mandaba a no ponerla.
- **Kind:** change
- **Outcome:** Quien monte el proyecto en una máquina nueva ve en la plantilla todas las
  variables que el código lee, con qué pasa si falta cada una.
- **Capability:** enabler — desbloquea cualquier trabajo en otra máquina y quita un fallo
  silencioso que afecta a todas las capacidades que dependen del keep.
- **Why:** Hoy faltan `ELEVENLABS_*`, `KEEP_DOC_ID` y las variables del escuchador y del
  servicio de voz. Una máquina sin `KEEP_DOC_ID` lee su keep LOCAL y se desincroniza **sin
  dar error**: es exactamente el fallo que PR-001 prohíbe, cometido en la plantilla de
  configuración. Va primero porque es el item más pequeño del roadmap y el único que puede
  estropear el trabajo de todos los demás.
- **Depends on:** ninguno
- **Boundaries:** In: documentar las variables que el código ya lee, con su comentario de qué
  pasa si falta. / Not in: cambiar código, cambiar valores por defecto, tocar el `.env` de
  ninguna máquina.
- **Origin:** onboarding (hueco encontrado comparando `.env.example` con los `getenv` del
  código)
- **Notes:** Comprobación trivial: la lista de claves de la plantilla contiene la de los
  `getenv` del código. Podría dejarse como comprobación ejecutable, que la haría no volver a
  pasar.

### RM-02: Un solo comando pasa toda la suite

- **Status:** done — 2026-12-18, `probar.sh`
- **Resultado:** un comando pasa las 9 pruebas de Python, la del VAD y el build. **Descubre
  los `test_*.py` solos**, así que no hay lista que mantener: listarlos a mano fue justo
  como `test_entorno.py` se quedó fuera de la suite el mismo día que se añadió. No se para
  en el primero que falla (interesa la lista entera) y sale con 1 si falla cualquiera,
  comprobado metiendo una prueba rota a propósito. `stack.yaml` y `constitution.md` §4
  apuntan ya al lanzador en vez de enumerar.
- **Kind:** change
- **Outcome:** El desarrollador pasa todas las comprobaciones del proyecto con un comando y
  ve si alguna falla.
- **Capability:** enabler — es lo que hace verificable cada feature posterior de SDD.
- **Why:** Hoy la suite son siete scripts sueltos más `node test_vad.cjs` más
  `npm run build`, sin lanzador: pasarlos depende de acordarse de los ocho. En un proyecto
  cuyo fallo característico no lanza excepción, eso es el hueco de verificación principal
  (`constitution.md` §4). Va segundo porque SDD exige pasar la suite completa al integrar
  cada tarea.
- **Depends on:** ninguno
- **Boundaries:** In: un lanzador (un script o un objetivo de `run.sh`) que ejecute todos los
  `test_*.py`, la prueba del VAD y el build, y falle si falla cualquiera. / Not in: meter un
  framework de pruebas (contradiría PR-008), reescribir las pruebas que hay, ni montar CI
  (eso es RM-07).
- **Origin:** onboarding
- **Notes:** `stack.yaml` ya lleva el bucle en una línea, que sirve de punto de partida. Ojo:
  `test_formularios.py` y `test_memoria.py` tienen que seguir sin tocar ni la hoja real ni
  `jarvis.db` (PR-007).

### RM-03: Arrastrar el HRV y el sueño de ayer por fecha, no por filas

- **Status:** done — 2026-12-18
- **Resultado:** el desplazamiento por fecha se extrajo a `status_pipeline.de_ayer()`, que
  usan ya las tres columnas (`cafeina_ayer_mg`, `hrv_ayer`, `sueno_horas_ayer`) en vez de
  estar escrito una vez y copiado cero. No queda ningún `shift(1)` en el pipeline.
- **Cómo se sabe que arregla algo:** `test_de_ayer.py` se pasó contra la implementación
  vieja y **falla** («el hueco de dos días se rellenó con 60.0»). Una prueba que pasa antes
  y después no demuestra nada.
- **Cuánto se mueven los valores que ya se han visto en el panel: NADA, medido.** De las
  188 filas de `derived_diario` (2026-06-08 → 2026-12-18) solo **3** tienen el día anterior
  ausente, que son las únicas donde las dos formas de desplazar difieren — y en esas tres el
  HRV y el sueño están vacíos de todas formas, así que el `shift(1)` tampoco sacaba de ahí
  ningún número. **Cambian 0 filas de 188**, y ni un par del heatmap pierde `n`. O sea que
  esto es **preventivo**: evita el valor falso el día que un hueco caiga entre dos días CON
  datos, que con un histórico donde los formularios van al 28-34 % es cuestión de tiempo.
- **Sin migración:** el pipeline reconstruye `derived_diario` entero en cada pasada, así
  que las dos columnas se recalculan solas en la siguiente hora.
- **Lo que salió de la revisión independiente** (`specs/revisiones/rm-02-rm-03.md`): el
  arreglo cambiaba el modo de fallo de «número mal alineado, visible» a «columna vacía,
  invisible», que es la dirección contraria a la que pide PR-006. `de_ayer` avisa ahora
  cuando hay fechas ilegibles. Lo que el aviso NO caza queda escrito en el código: un serial
  de hoja sin normalizar (46258) **no** es ilegible —pandas lo manda a 1970— y vacía la
  columna en silencio; por eso la normalización de `consolidate` no es cosmética.
- **Kind:** change
- **Outcome:** `hrv_ayer` y `sueno_horas_ayer` traen el dato del día natural anterior, y con
  un hueco de días no cuelgan el dato de un día a la noche de otro.
- **Capability:** CAP-01, y la fiabilidad de CAP-05 (las correlaciones que los usan).
- **Why:** `derived_diario` solo tiene los días con datos, así que un `shift(1)` sobre filas
  salta huecos: el dato del martes se le cuelga al jueves. Esto ya se arregló para la
  cafeína (`cafeina_de_ayer()`, con su prueba en `test_cafeina.py`) y las otras dos columnas
  **arrastran el mismo defecto, sin arreglar**. No da error: da una correlación falsa. El
  patrón del arreglo y el de la prueba ya existen, así que es pequeño.
- **Depends on:** ninguno
- **Boundaries:** In: las dos columnas, su desplazamiento por fecha natural y su comprobación
  ejecutable. / Not in: recalcular el histórico a mano, tocar otras columnas derivadas.
- **Origin:** onboarding (`CLAUDE.md` lo deja escrito como "sin arreglar")
- **Notes:** El arreglo cambia valores que ya se han visto en el panel de Correlaciones; hay
  que decir cuánto se mueven.

### RM-05: Aplicar la fórmula de carga decidida

- **Status:** done — 2026-12-18
- **Resultado medido:** el ACWR y los cuatro pares de carga del panel de Correlaciones salen
  ya del sRPE por series. **El valor casi no se mueve** (mediana 1,06 → 1,05; último día
  0,36 → 0,39) **pero la cobertura sube de 101 a 159 días de 188**. Los 7 días pegados al
  techo 4.0 siguen ahí y no son el defecto que se arreglaba: son los primeros del histórico,
  cuando la ventana de 28 días aún está medio vacía.
- **Lo que apareció de paso y no estaba en el item:** `sRPE_7d` y `sRPE_28d` hacían
  `rolling(7)` y `rolling(28)` **por filas**. `derived_diario` solo tiene los días con
  datos, así que la "ventana de 28 días" se tragaba sesiones de hace dos meses — el mismo
  defecto que RM-03 acababa de quitar de los lags. Las dos ventanas van ahora en días
  naturales.
- **La fórmula vieja se conserva** en `sRPE_duracion` y `sRPE_duracion_7d`, como decidió
  RM-04. Se llamaba `sRPE` a secas, y ese nombre era el problema: había dos cargas distintas
  con el mismo nombre, una en la hoja y otra en el panel.
- **Y una comprobación nueva que faltaba:** `test_panorama.py` compara ahora los pares del
  heatmap con los de `panorama.py` leyendo el `.tsx`. EP-004 lo exigía y nada lo impedía —
  se desincronizaron hoy mismo, y Jarvis habría contestado correlaciones de una carga
  distinta a la de la pantalla sin dar error. Verificado que la prueba falla al
  desincronizarlos.
- **Kind:** change
- **Outcome:** El panel de Correlaciones y el ACWR calculan la carga con el sRPE por series,
  igual que el panel de Carga, y el asistente dice lo mismo que la pantalla.
- **Capability:** CAP-02, CAP-05
- **Why:** Cerrar la deuda, que ya solo es trabajo: **RM-04 quedó decidido el 2026-12-17**
  (todo al sRPE por series, histórico recalculado hacia atrás, el viejo en su propia columna).
  Medido como pequeño: cuatro líneas en el heatmap y dos en el pipeline, y la fórmula no se
  duplica en el frontend.
- **Depends on:** RM-04, **cerrado como decidido el 2026-12-17** (ver la sección 4). No espera
  a nada más.
- **Boundaries:** In: el pipeline, el heatmap, la columna donde se conserva el viejo, y
  repasar que `panorama.py` y `briefing.py` digan lo mismo (EP-004). / Not in: rediseñar el
  panel.
- **Origin:** split de la deuda de `HANDOFF.md` §9
- **Notes:**
  - **No hay migración que escribir.** `status_pipeline.consolidate()` reconstruye
    `derived_diario` entero en cada pasada del pipeline (cada hora), así que "recalcular el
    histórico" no es una operación de una vez: pasa sola en la pasada siguiente. Lo que sí hay
    que escribir es la columna donde se conserva el viejo.
  - **El número se va a mover OTRA VEZ cuando entre RM-21**, y no es un fallo: RM-21 sube la
    cobertura de `rpd_sesion` del 14 % al ~93 %, y ese es el dato de entrada del sRPE por
    series. O sea que el ACWR cambiará dos veces — una por la fórmula y otra por los datos.
    Queda escrito aquí para que nadie lo lea como una regresión cuando pase.
  - Al tocar un panel hay que tocar `panorama.py`; `test_panorama.py` fija los umbrales.

### RM-21: La carga vuelve sin formulario

- **Status:** done — 2026-12-18
- **Resultado medido** (de las sesiones entrenadas y apuntadas en el keep, que son las que
  pueden tener carga): últimos 28 días **2/11 → 8/11** (18 % → 73 %); últimos 60 días
  21/30 → 27/30 (70 % → 90 %); histórico entero 81/100 → 96/100 (81 % → 96 %). Se leen 93
  filas de RPE del Excel, de las que **88 cruzan** con una sesión fechada.
- **Y la lectura del plan pasó de 58,5 s a 4,9 s**, que era el pendiente que `CLAUDE.md`
  dejaba apuntado: una llamada a `values_batch_get` con las columnas A-D de las 40
  pestañas, en vez de `col_values(1)` pestaña por pestaña. Dos cosas que hubo que cuidar:
  filtrar las pestañas que no son de REJILLA (una de gráfico no tiene celdas y hace fallar
  la petición entera) y comprobar que vuelven tantos rangos como pestañas se pidieron.
- **Lo que faltaba no era un fallo de cruce, y se comprobó**: las 12 sesiones fechadas que
  siguen sin RPE no están en el Excel tampoco. El join funciona; esos días no los rellenó
  en ningún sitio.
- **Dos consumidores había que tocarlos, y no estaban en el item.** Los dos por la misma
  razón: con dos fuentes, **un formulario en blanco ya no significa "no hay dato"**.
  1. `chat._tool_dia` deja que el formulario mande sobre lo derivado incluso cuando está
     vacío (para que un campo recién borrado no conserve el valor viejo). Con el Excel
     entrando, un PM relleno a medias **borraba** su valor: Jarvis contestaba que no había
     carga mientras el panel la pintaba. Ahora el vacío de un formulario solo borra lo que
     ese formulario es dueño de decir.
  2. El semáforo de RPE de `huecos.py` miraba solo `wellness_pm`, así que reclamaba días
     que ya tenían carga y decía de ellos "no cuentan para la carga" teniéndola. Esto NO es
     adelantar RM-22: RM-22 decide qué reclama la app; esto solo deja de afirmar algo falso.
- **Un cero que vigilar**: el Excel trae `0` en 4 sesiones (una de ellas cruzada, la del
  2026-06-11, con 21 series y 6190 kg). Un 0 es un valor legítimo en la escala 0-10 —"un
  entreno que existió y salió fatal"—, así que no se descarta; pero si ese cero fuera "no lo
  rellené", esa sesión tendría carga 0 teniendo volumen. No pisa ningún dato del formulario.
- **Kind:** change
- **Outcome:** El usuario ve la carga de una sesión sin haber rellenado el formulario PM,
  porque el RPE de sesión lo trae el Excel del entrenador.
- **Capability:** CAP-02 (carga de entreno); sirve también al objetivo "que apuntar los datos
  cueste lo mínimo" (`product.md` §6).
- **Why:** El dato existe, el pipeline ya se baja ese fichero cada hora, y no lo lee. Medido
  el 2026-12-17 (28 días contra los 60 anteriores): el `rpd_sesion` del formulario PM ha caído
  del 55 % al 14 % y la carga con él (del 53 % al 14 %), mientras el MISMO número está puesto
  en el Excel en **92 sesiones** — en la última etapa, 26 de 28 sesiones entrenadas, el 93 %.
  Es el item que más cobertura recupera por línea tocada de todo el roadmap. Y va **antes que
  RM-22** a propósito: RM-22 apaga la luz que hoy reclama ese formulario, y apagarla antes de
  tener la otra fuente sería callar un hueco de verdad.
- **Depends on:** ninguno
- **Boundaries:** In: leer el Excel **ancho** —hoy `status_pipeline.py` (~línea 258) hace
  `ws.col_values(1)`, solo la columna A, con una petición por pestaña— y llevar el RPE de la
  fila `RPE EN LA SESIÓN (0-10)`, cuyo valor está en la **columna D** (las A-C van
  combinadas), hasta el `rpd_sesion` del que sale el sRPE. / Not in: el comentario del atleta
  de la columna G (RM-25), el cuestionario semanal (RM-24), y cambiar la FÓRMULA de la carga
  (eso es RM-04 y RM-05).
- **Origin:** el usuario (2026-12-17), a partir del cambio de enfoque y de la medición
- **Notes:**
  - **Las dos cosas van juntas a propósito.** Leer el Excel ancho por sí solo no entrega nada
    observable (sería una capa, no una rebanada), y la lectura por rango único no es un extra:
    con `col_values` por columna, añadir la D multiplicaría las 32 peticiones de hoy, que ya
    cuestan **58,5 s medidos** (`CLAUDE.md` lo deja escrito, y dice que el arreglo es
    exactamente `values_batch_get`). Verificado el 2026-12-17: las 32 pestañas caben en UNA
    petición.
  - **La precedencia ya está decidida: GANA SIEMPRE EL EXCEL** (el usuario, 2026-12-17). Hoy
    `rpd_sesion` entra en `derived_diario` desde `wellness_pm`, en el merge de `consolidate()`
    (`status_pipeline.py` ~425 y ~444); con el Excel entrando también, habría dos fuentes del
    mismo campo en el mismo merge, y la regla es que no se arbitra por día: **una sola fuente,
    el Excel, sin ambigüedad**. El Design lo recoge en el ADR, pero no vuelve a abrirlo.
  - **Ojo, esto se APARTA del precedente de BR-08**, donde manda el formulario y el keep solo
    cubre la ventana intermedia. Y se aparta por una razón concreta, que conviene no olvidar:
    allí el formulario era la versión repasada de un borrador, y aquí **el formulario es
    justamente el que abandonó** (14 % de cobertura) mientras el Excel es el que rellena de
    verdad (93 % en la última etapa). La regla no es "el formulario manda"; es "manda la fuente
    que de verdad se rellena", y eso da resultados distintos en los dos sitios.
  - **El Excel no trae fecha: se la pone el keep,** y eso está verificado, no asumido. Su RPE
    está indexado por (plan, bloque, semana, sesión), y la fecha sale del keep
    (`entreno_pipeline`, `cur_fecha`). Comprobado contra la hoja el 2026-12-17: desde el 15/11
    hay **14 sesiones en `entreno_sesion`, las 14 con fecha, la última el 2026-12-16**. O sea
    que el keep se sigue volcando con normalidad — lo que abandonó son los formularios, no su
    log de entreno— y el techo de cobertura de la carga no es el problema que parecía (era la
    asunción A-05 de `product.md`, ahora cerrada como verificada).
  - `entreno_pipeline.RPE_ROW_RE` (línea 323) ya existe, y hoy se usa en la ~441 para
    **saltarse** esa fila a propósito: el reconocedor está, lo que falta es leer su valor.
  - EP-003: deja comprobación ejecutable del parseo de esa fila y de la precedencia.

### RM-22: La app deja de reclamar formularios

- **Status:** done — 2026-12-18
- **Decidido por el usuario** al entregarlo: los formularios AM/PM **se siguen viendo, sin
  alarma** (estado nuevo `opcional`, gris, "Último hace N días"), no desaparecen; y **la luz
  del peso sigue avisando** igual que antes, porque es el único dato que no mide ningún
  aparato y sin pesadas el panel de peso se queda sin sus cuatro ventanas de ritmo.
- **Eran CUATRO sitios, no tres.** El item nombraba `huecos.estado()`, el parte y el panel;
  faltaba el **prompt** (`personalidad.py`), que le decía a Jarvis "si ves que le falta algún
  formulario, suéltaselo cuando venga a cuento". Sin tocarlo, Jarvis habría seguido
  reclamándolos aunque el parte ya no los nombrara. El panel, en cambio, **no hizo falta
  tocarlo apenas**: pinta una luz por cada fuente que le manda el backend, así que solo
  necesitó la entrada del color nuevo (sin ella el punto se quedaba sin color).
- **El estado `opcional` no tiñe el semáforo porque `_color` y `flojas` solo miran
  falta/pendiente/aviso**, así que no hubo que tocar ninguna de las dos. `test_formularios.py`
  fija esa invariante: si alguien añadiera `opcional` a `_color`, la app volvería a abrirse
  en ámbar permanente por no haber rellenado un extra. Verificado que la prueba falla al
  hacerlo.
- **Se quitó también el `pendiente` del AM de hoy** ("todavía no es la hora"): existía solo
  para pedirlo, y pedirlo es lo que se deja de hacer.
- **Queda una luz en rojo, y es de otra cosa:** la del RPE de sesión, por el 2026-12-15, que
  no tiene RPE **en ninguna de las dos fuentes**. Eso sí es un dato que falta de verdad —esa
  sesión tiene 16 series y no suma carga—, así que se deja encendida. **Lo que sí conviene
  revisar es el NIVEL**: hoy es `falta`, o sea rojo, el mismo nivel que el keep sin volcar o
  una pestaña del plan sin enrutar, y esos dos pierden datos de forma irrecuperable mientras
  que un RPE se puede escribir después. Con 3 de cada 11 sesiones sin RPE en las dos fuentes,
  esa luz se encenderá a menudo. Apuntado como **RM-31**.
- **Kind:** change
- **Outcome:** El usuario abre la app y solo se le avisa de lo que de verdad está roto: un
  formulario sin rellenar deja de contar como hueco.
- **Capability:** CAP-08 (registro de datos y semáforo de huecos)
- **Why:** Lo señaló el usuario como la causa real del quemazón: lo primero que hace la app al
  abrirla es decirle lo que no ha hecho. Y está construido para eso: `huecos.estado()` trata
  `am` y `pm` como fuentes que pueden "faltar" día a día, y `briefing.py` mete un bloque
  `LE FALTAN FORMULARIOS POR RELLENAR` en el parte de **cada** mensaje. Con los formularios en
  opcional eso no es información, es reproche: deja el panel en ámbar permanente y gasta el
  aviso que debería estar reservado a lo que sí está roto — que la pulsera no haya
  sincronizado, que falte volcar el keep, que haya una pestaña del plan sin enrutar.
- **Depends on:** RM-21
- **Boundaries:** In: qué cuenta como hueco y qué no, en los tres sitios que hoy lo dicen —
  `huecos.estado()`, el bloque del parte en `briefing.py` y el panel que lo pinta—, dejando
  encendido lo que sigue siendo un fallo. / Not in: quitar los formularios, quitar el panel ni
  tocar `formularios.ESQUEMA` (NC-005): siguen estando y siguen guardándose igual.
- **Origin:** el usuario (2026-12-17)
- **Notes:**
  - Cuidado con PR-001 **en la dirección contraria**: apagar una luz es quitarle al sistema
    una forma de avisar. Lo que se apague tiene que ser lo que ya NO es un fallo, no lo que
    molesta. El precedente de cómo se distingue está dentro del propio `huecos.py`: tres
    estados en vez de dos (`pendiente` para "todavía no es la hora") y `VENTANA_RECUPERABLE_D`
    para "esto ya no tiene arreglo, no se pide".
  - Al entregarse cambia el **alcance de CAP-08** en `product.md` (un semáforo que "dice qué
    falta" deja de incluir los formularios). Eso lo hace la fase Document de esta feature, no
    este fichero.
  - La luz del RPE de sesión (`fuentes["rpe"]`) es la que RM-21 deja sin motivo: hoy avisa de
    entrenos que no cuentan para la carga, y después de RM-21 contarán.

### RM-26: Decidir la fórmula del readiness objetivo

- **Status:** done — 2026-12-18
- **LA DECISIÓN: no es un número, son DOS.** Lo decidió el usuario tras ver la medición, y la
  razón es medible: **las señales de sueño y las autonómicas no están correlacionadas entre sí
  (r = +0,15)**, así que promediarlas en una sola puntuación las cancela. Eso fue literalmente
  lo que pasó en el primer intento: la media de las cuatro señales daba r = 0,27 con cómo se
  sentía, PEOR que el sueño solo (0,44).
  1. **`descanso`** — del SUEÑO. Predice cómo se va a encontrar hoy: **r = +0,50** con
     `sensacion_am`.
  2. **`recuperacion`** — de HRV + FC de reposo. Mide el estado autonómico: **r = −0,38** con
     el alcohol, y **−0,06** con cómo se siente.
- **La fórmula, exacta:**
  - Cada señal se convierte en **z robusto contra su propia línea base**: mediana y MAD
    móviles de **60 días** (`min_periods=14`), z = (x − mediana) / (1,4826 × MAD).
  - `descanso` = z(horas de sueño). `recuperacion` = media de z(HRV) y **−**z(FC reposo)
    (menos pulso es mejor), **exigiendo las dos** — ser estricto no cuesta ni un día (173 → 173).
  - A 0-100: **50 + 50 × tanh(z / 2)**, centrado en 50 = su propia normalidad. No divide entre
    9 como el viejo (NC-005): no es una escala de formulario, es desviación de su línea base.
  - **En CRUDO, sin suavizar** (decisión del usuario). Salta ~18 puntos de un día a otro y eso
    no es ruido: su sueño varía de verdad. Suavizar a 7 días lo dejaba tan plano como el viejo
    pero bajaba la correlación de 0,41 a 0,30.
  - **Señal ausente = puntuación ausente**, no se rellena con las demás (PR-001).
  - El HRV se **recorta a 15-150** antes de nada: el 2026-09-14 marca 255, que no es
    fisiológico. Sin recorte, un artefacto así tuerce la línea base durante 60 días.
- **Lo que la medición DESMINTIÓ, y conviene no volver a suponerlo:** el item daba por hecho
  que entraban las cuatro señales en una fórmula. Y de paso, lo contrario también era falso:
  **el HRV NO es ruido**. Detecta el alcohol con r = −0,42 y la FC de reposo con +0,49, que es
  fisiología de manual, con n ≈ 147. El sensor funciona y el pipeline está bien alineado
  (comprobado desplazando ±2 días: el sueño pica en el día 0 con 0,53 y cae a ~0 en ±1).
  Lo que NO hace el HRV es predecir cómo se siente, y eso es un hallazgo sobre ÉL, no sobre el
  aparato: su estado autonómico y su sensación subjetiva son cosas distintas.
- **Descartado con números, para no volver a mirarlo:** `sleepScore` dice lo mismo que las
  horas de sueño (r = 0,83 entre sí) y añadirlo empeora un poco (0,41 → 0,38), así que no
  entra. `sleepQuality` —el campo que el item señalaba como desaprovechado— solo toma **3
  valores** (2, 3 y 4) en 121 días: es una escala gruesa, no un score. `atlLoad` y `ctlLoad`
  siguen descartados (11 y 1 día de cada 28).
- **Cobertura, que era el problema:** las dos puntuaciones salen **28/28 días** de los últimos
  28, frente a los **9/28** del readiness de formularios.
- Sigue en pie lo decidido el 2026-12-17: se recalcula el histórico hacia atrás, el viejo se
  conserva en su columna, y en el panel va el nuevo grande con el viejo al lado. Eso lo
  ESCRIBE RM-27.
- **Kind:** decision
- **Outcome:** Queda fijada la fórmula del readiness que sale de la pulsera: qué señales
  entran, contra qué línea base se comparan, cómo se normaliza a 0-100 y qué pasa cuando falta
  una de las señales.
- **Capability:** CAP-01 (estado diario)
- **Why:** La fórmula de hoy (`status_pipeline.py` ~línea 470) son **seis campos y los seis
  son de formulario** (`sueno_calidad`, `sensacion_am`, `animo` y `energia` directas; `estres`
  y `molestias_nivel` invertidas): de la pulsera no entra ni uno. Medido el 2026-12-17: el
  readiness ha pasado del 100 % al 38 % de los días mientras el HRV, la FC de reposo, las
  horas de sueño y el sleep score siguen llegando al 93-97 %. O sea que el panel principal se
  queda en blanco con los datos encima de la mesa. Y hay un campo más sin usar: Intervals
  manda `sleepQuality` **32 de 33 días** y `_wellness_once` no lo recoge (coge `hrv`,
  `restingHR`, `sleepSecs`, `sleepScore` y `steps`, y nada más). **Va antes de RM-27 porque la
  fórmula son cuatro umbrales**, y PR-006 dice que un umbral se mide, no se estima: un
  readiness compuesto a ojo es exactamente el fallo que RM-06 está esperando arreglar en el
  detector de voz, con otra cara.
- **Depends on:** ninguno — es independiente de RM-21 y RM-22, y puede ir en paralelo
- **Boundaries:** In: las señales (HRV, FC de reposo, horas de sueño, y el score /
  `sleepQuality` del reloj), la línea base contra la que se comparan (qué ventana, mediana o
  media, qué dispersión), la normalización a 0-100, y qué se hace con una señal ausente. /
  Not in: escribirlo (es RM-27); el modelo de carga propio de Intervals, que **no sirve** —
  `atlLoad` llega 13 días de 33 y `ctlLoad` 1 de 33— y queda descartado aquí para no volver a
  mirarlo; y **no es RM-04**, que era la fórmula de la CARGA: son dos cosas distintas y no se
  funden.
- **Origin:** split de RM-23 (el usuario aceptó partirlo el 2026-12-17)
- **Notes:**
  - **Lo que esta decisión NO vuelve a abrir, porque ya está decidido y es dato de entrada:**
    que el readiness nuevo se **recalcula hacia atrás sobre todo el histórico**, que el viejo
    **se conserva en su propia columna**, y que en el panel va **el nuevo grande y el viejo al
    lado**. Eso lo decidió el usuario el 2026-12-17 y entra aquí como restricción, no como
    pregunta.
  - PR-001 acota la respuesta por un lado: una señal que falta se propaga como ausencia, **no
    se rellena con la media de las demás**. Decidir "qué pasa si falta una" es decidir a partir
    de cuántas señales la puntuación todavía significa algo, no cómo rellenarlas.
  - La escala vieja divide entre 9 (NC-005) y la nueva no tiene por qué. Las dos columnas se
    van a llamar "readiness" y se van a comparar en la misma pantalla, así que parte de esta
    decisión es **en qué se diferencian y cómo se dice**, o el número nuevo se leerá como el
    viejo.

### RM-27: El readiness de la pulsera, en el panel

- **Status:** done — 2026-12-18
- **Entregado:** `descanso` y `recuperacion` se calculan en `status_pipeline.consolidate()`
  con la fórmula de RM-26, el panel pinta `descanso` en el gauge grande con las otras dos
  puntuaciones al lado, y el parte de Jarvis lleva las tres diciendo qué mide cada una.
- **Hubo que añadir una banda de color nueva, y no es cosmético.** Los cortes del readiness
  viejo son 40/65, calibrados para una serie de mediana 72. Las puntuaciones de la pulsera
  tienen **mediana 50 por construcción** (50 = su normalidad), así que con esos cortes el
  22 % de sus días saldría en ROJO y el 47 % en ámbar siendo días corrientes — y Jarvis
  diría que está tocado un día normal, contradiciendo al panel. `bandaPulsera` (30/70, que
  es z ≈ ∓0,6) deja 15 % bajo, 62 % normal, 23 % alto. EP-004: el espejo está en
  `briefing._banda_pulsera`, y si se mueve uno se mueve el otro.
- **Dos fallos que encontró la prueba al escribirla, los dos mudos:**
  1. Poniéndole `min_periods` a la mediana Y al MAD, la serie de desviaciones heredaba el
     calentamiento de la primera y `minimo=14` acababa exigiendo **27 días**: la puntuación
     tardaba el doble en aparecer de lo que decía el parámetro. Ahora el mínimo se aplica al
     final, sobre los días que de verdad hay en la ventana.
  2. Una señal que la hoja no tiene tiraba el consolidado ENTERO (`pd.to_numeric(None)`
     devuelve un escalar, no una serie), o sea que una columna que Intervals dejara de
     mandar se llevaba por delante `derived_diario` completo.
- **`sleepQuality` NO se lee, al contrario de lo que pedían los boundaries**: RM-26 lo midió
  y solo toma 3 valores (2, 3 y 4) en 121 días. Añadir una columna a la hoja para un campo
  descartado con números es trabajo que habría que deshacer.
- **Ojo con "recalcular el histórico hacia atrás": la hoja no tiene con qué.** Medido al
  entregarlo: `derived_diario` no tiene datos de pulsera **antes del 2026-08-20** (faltan
  junio, julio y medio agosto), porque el pipeline solo pide 120 días. Las puntuaciones
  nuevas salen 108/188 días por eso, no por la fórmula. Para recalcular de verdad todo el
  histórico hay que correr el pipeline con `--since` más atrás **una vez**. Apuntado como
  RM-32.
- **Lo que de verdad se arregla:** las dos puntuaciones salen **28/28 y 27/28** de los
  últimos 28 días, frente a los **9/28** del readiness de formularios.
- **Ojo, el outcome cambia:** RM-26 decidió que **no es un número, son DOS** (`descanso` y
  `recuperacion`), porque miden cosas que no están correlacionadas (r = +0,15) y promediarlas
  las cancela. Lo que se pinta son dos puntuaciones, no una. La fórmula exacta, los umbrales
  y lo que se descartó están cerrados en RM-26: **aquí no se vuelve a decidir nada de eso**.
- **Y hay que decir qué es cada una, o se leerán mal**: `descanso` predice cómo se encontrará
  hoy; `recuperacion` detecta alcohol y carga, cosas que él no nota. Un usuario que vea
  "recuperación 30" un día que se siente bien tiene que poder entender que no es un fallo.
- **Kind:** change
- **Outcome:** El usuario ve su readiness todos los días que la pulsera haya subido datos,
  con el nuevo en grande y el viejo al lado para poder compararlos.
- **Capability:** CAP-01 (estado diario)
- **Why:** Es lo que entrega de verdad el cambio de enfoque en CAP-01: hoy el panel principal
  se queda en blanco el 62 % de los días con los datos de la pulsera encima de la mesa. Una
  vez decidida la fórmula (RM-26), esto es trabajo.
- **Depends on:** RM-26
- **Boundaries:** In: leer `sleepQuality`; calcular el readiness nuevo con la fórmula decidida;
  conservar el viejo en su propia columna; y pintarlos en el panel, el nuevo grande y el viejo
  al lado. / Not in: volver a discutir la fórmula (eso es RM-26) ni mezclar los campos de
  formulario en la puntuación nueva.
- **Origin:** split de RM-23 (el usuario aceptó partirlo el 2026-12-17)
- **Notes:**
  - **Decidido por el usuario el 2026-12-17, para que el Design lo recoja en el ADR:** el
    histórico se **recalcula hacia atrás** con la fórmula nueva Y el viejo **se conserva en su
    propia columna**. Las dos series conviven; no se sustituye una por otra. En el panel manda
    la vista el de la pulsera y el subjetivo se pinta en segundo plano o más tenue, para poder
    comparar los días que haya los dos (A-06, cerrada).
  - **No hay migración que escribir**, igual que en RM-05: `status_pipeline.consolidate()`
    reconstruye `derived_diario` entero en cada pasada del pipeline, así que recalcular el
    histórico pasa solo en la pasada siguiente. Lo que hay que escribir es la columna del
    viejo.
  - "El subjetivo aparte" quiere decir que los campos de formulario **no se mezclan** en la
    puntuación nueva: cuando los haya, viven en la serie vieja.
  - EP-004 y PR-003: al moverse el número hay que repasar `briefing.py` y
    `panorama.completo()`, y pasar `test_panorama.py`.

### RM-24: La capa subjetiva de los días de entreno

- **Status:** done — 2026-12-18
- **Entregado:** `dolor_pico`, `estres_previo` y `motivacion` entran en `derived_diario`
  desde el cuestionario del Excel. **39 días** del 2026-06-15 al 2026-09-30 (dolor 1–7,5;
  estrés 1–6; motivación 3–8,5). Jarvis los ve y el prompt le dice en qué escala van (0-10,
  distinta de las de `ESQUEMA`) y que el dolor se escribe DESPUÉS de entrenar y los otros
  dos ANTES.
- **El guardarraíl de la plantilla funciona, y se detecta por lo que lo delata de verdad:**
  que la respuesta se REPITA idéntica semana tras semana, no por sus valores concretos (hoy
  son `estrés 1` / `motivación 8`; mañana serán otros). Umbral: 3 pestañas. Cazó
  exactamente las cinco de Build II que avisaba el item, ni una más.
- **Y apareció una segunda trampa que NO estaba prevista, de la misma familia.** En
  `Offseason S4`, fila 57, la misma columna G lleva el comentario del atleta
  `Dolor abdomen, agujetas XXL`, y a su lado los números de unas series. Casando la etiqueta
  por el principio, ese comentario entraba como **cuatro días de dolor con valores 4, 0, 4 y
  0**: datos de salud inventados, sin ningún error. Se vio porque el total salía 59 en vez de
  39 y había una fecha **en el futuro** (2026-12-20). Dos cierres, que cazan cosas distintas:
  la etiqueta se exige ENTERA, y por debajo de la primera cabecera `Sesión N` ya no se mira
  —ahí no está el cuadro, están las series—.
- **El fechado está comprobado, no supuesto.** El Excel no trae fechas: el cuadro va por día
  de la semana y la fecha sale del lunes de esa semana de plan, deducido del keep. Eso solo
  vale si una semana de plan cabe en una natural, y **0 de las 26 de su histórico se salen**
  (medido). La que se saliera se deja fuera con un aviso en vez de colgar sus días del lunes
  equivocado.
- **Va en una tabla propia, no en `entreno_sesion`**, porque **2 de los 39 días no son días
  de entreno** (2026-07-09 y 2026-07-20). Colgándolo de las sesiones se habrían perdido, y
  son datos que él escribió. Por eso `bienestar` entra también en la `base` de
  `consolidate`, no solo en el merge: sin eso no tendrían fila donde aterrizar.
- **`HORAS DE SUEÑO` se ignora a propósito**, como decían los boundaries: la mide el reloj y
  mucho mejor, y dos columnas de sueño con nombres parecidos acaban en que se grafica la
  mala.
- **Kind:** change
- **Outcome:** El usuario puede ver, y el asistente decir, el dolor pico, el estrés previo y
  la motivación de un día de entreno sin haber rellenado ningún formulario.
- **Capability:** CAP-08 (y alimenta CAP-01)
- **Why:** Arriba de cada pestaña semanal, el entrenador tiene un "CUESTIONARIO DE BIENESTAR
  SEMANAL" con las etiquetas en la columna G (filas ~1-8) y los siete días de lunes a domingo
  en las columnas **H a N**. Cuatro filas: DOLOR, NIVEL DE ESTRÉS, HORAS DE SUEÑO y
  MOTIVACIÓN. Hay **43 días rellenos entre junio y septiembre** y el usuario puede retomarlo.
  Es la única medida subjetiva que él escribe sin que se la pida esta app. Va después de RM-21
  porque la lectura ancha del Excel la entrega ese item.
- **Depends on:** RM-21
- **Boundaries:** In: tres columnas nuevas (dolor pico de la sesión, estrés previo, motivación
  previa), el mapeo día-de-la-semana → fecha, y el guardarraíl contra la plantilla copiada. /
  Not in: **HORAS DE SUEÑO**, que se ignora a propósito; el comentario del atleta de la
  columna G (RM-25); y pares nuevos en el panel de Correlaciones.
- **Origin:** el usuario (2026-12-17)
- **Notes:**
  - **El guardarraíl, medido el 2026-12-17:** cinco pestañas de la última etapa (S2 a S6)
    traen el cuestionario con `estrés 1` y `motivación 8` idénticos y **nada más**. Es la
    plantilla copiada al duplicar la pestaña, no datos: tragarla metería **cinco días falsos**.
    Es PR-001 en estado puro — no daría error, daría cinco días de estrés 1.
  - **Las HORAS DE SUEÑO se ignoran, y está decidido** (el usuario, 2026-12-17): las copia a
    mano de la app de la pulsera, así que arrastran el error del reloj MÁS el de teclearlas, y
    el bueno lo da Intervals. No volver a plantearlo.
  - **El DOLOR del cuestionario no se funde con `molestias_nivel`.** Aquél es el **pico
    durante la sesión** y se apunta DESPUÉS de entrenar; `molestias_nivel` del formulario AM
    son las molestias generales al levantarse. Son medidas distintas en momentos distintos:
    juntarlas es el fallo de NC-004 con otra cara.
  - **Lo que dijo el usuario de cada campo es la fuente.** DOLOR: el **máximo** de la sesión
    (si todo va bien menos el hombro en banca a 4/10, pone 4), rellenado después de entrenar.
    ESTRÉS y MOTIVACIÓN: justo antes de entrenar. Las tres escalas son **0-10 y admiten
    medios** (en el histórico hay respuestas acabadas en `,5`), con el 0 = "nada" en estrés y
    en dolor.
  - **Esa escala NO es la de `formularios.ESQUEMA`** (BR-03: bipolares 1-9, unipolares 0-9).
    Es otra, y hay que decirlo donde se enseñe, o un 4 de dolor del Excel y un 4 de molestias
    del formulario se leerán como lo mismo. NC-005 no se rompe: estos campos no son de
    formulario, así que no salen de `ESQUEMA`, pero necesitan su propia fuente única.
  - Solo lo rellena **los días que entrena, ~4 de 7**: la ausencia en un día de descanso no es
    un hueco, y por eso este item no vuelve a encender lo que apaga RM-22.
  - La fecha sale del keep, igual que en RM-21 (ver A-05 en `product.md` §8.2).

### RM-06: Fijar el umbral del detector de voz con una medición real

- **Status:** ready
- **Kind:** decision
- **Outcome:** Queda fijado el valor de `TECHO_HABLANDO` a partir de una traza medida en
  marcha, en vez de la estimación que hay hoy.
- **Capability:** CAP-07
- **Why:** Está puesto a 0.10 **de estimación, no de medida**, y es el número que decide si
  el ruido de la carretera le interrumpe o si no se le puede cortar: ya han pasado las dos
  cosas, una después de arreglar la otra. PR-006 dice que un umbral se mide.
- **Por qué está AQUÍ y no arriba:** está `ready` desde hace tiempo y no depende de nada, pero
  **la medición la tiene que hacer el usuario en persona** (entrar con la traza encendida,
  pedirle algo largo en marcha, callarse y copiar los números) y el 2026-12-17 decidió dejarla
  para otro momento. Baja al final de la secuencia para que **no bloquee a nadie**: no está
  descartado, es trabajo real, y se puede coger en cuanto él tenga el rato. Lleva pendiente
  desde noviembre de 2026.
- **Depends on:** ninguno — y nada depende de él
- **Boundaries:** In: la medición, el valor, y pasar `node test_vad.cjs` si se mueve alguna
  perilla (EP-006). / Not in: rehacer el detector, ni el problema del reconocedor de Android
  (eso es otro item).
- **Origin:** onboarding (`HANDOFF.md` §13, "El coche (2026-11-11)"; los pasos exactos y qué
  mirar están ahí)
- **Notes:** La traza se apaga después con su propio botón, o se queda encendida también al
  entrar en la VM.
---

## 3. Inbox

Candidatos sin colocar. **Aquí es donde entran los items nuevos**: se añaden con la
estructura de la sección 2 y `status: candidate`, bastan un `Outcome` y un `Origin`, y solo
el usuario los mueve a la secuencia o los descarta (ver sección 6). Un item nuevo acordado
con el usuario se puede añadir directamente a la secuencia, con su tipo y su sitio en el
orden decididos por él.

### RM-07: Verificación automática al guardar o al publicar

- **Status:** candidate
- **Kind:** decision
- **Outcome:** Queda decidido si el proyecto tiene CI, dónde corre y qué comprueba — o si se
  queda con el comando manual de RM-02 a propósito.
- **Origin:** onboarding
- **Notes:** No es obvio que haga falta: desarrollador único, repositorio sin ramas, y PR-008
  dice que no se añade maquinaria especulativa. Pero la contrapartida es que pasar las
  pruebas depende de acordarse. Decisión suya. Relacionado: si entra, también se decide si
  hay linter y comprobador de tipos en Python (`stack.yaml`, concerns `integracion-continua`
  y `lint-y-tipos-python`).

### RM-08: Que la voz deje de perder palabras en el móvil

- **Status:** candidate
- **Kind:** TBD
- **Outcome:** Hablarle desde el móvil no se come las primeras palabras de lo que se dice.
- **Origin:** onboarding (`HANDOFF.md` §17, cerrado como pendiente el 2026-09-12)
- **Notes:** **Grande y con una puerta de un solo sentido dentro**: la salida candidata es
  dejar de usar la Web Speech API del navegador y grabar el audio para transcribirlo con el
  proveedor que ya está pagado, lo que se llevaría por delante de una vez todos los problemas
  de Android acumulados (§14 y §16) — y también cambiaría la arquitectura de la escucha. Dos
  cosas antes de refinarlo: **medirlo primero** (cuántos reinicios por minuto y de cuánto es
  el hueco), porque ya se falló dos veces adivinando la causa; y que al partirlo, la medición
  salga como item propio. Posible solapamiento con RM-11.

### RM-09: Detectar que una sesión de entreno se torció

- **Status:** candidate
- **Kind:** TBD
- **Outcome:** El sistema señala una sesión que se sale de la línea base del usuario, en vez
  de solo registrar sus señales.
- **Origin:** onboarding (idea original del 2026-08-18; `HANDOFF.md` §11)
- **Notes:** Las señales ya existen y ya llegan al parte (series falladas, ejercicios no
  hechos, esfuerzo no valorado), pero **nadie compara contra la línea base**. Quedó pendiente
  de decidir el umbral; se propuso volumen o series >40 % por debajo de la mediana de cuatro
  semanas, o cualquier flag. Ese umbral es una decisión y probablemente deba salir como item
  propio. Es el primer paso real hacia CAP-10.

### RM-10: Avisos proactivos (CAP-10)

- **Status:** candidate
- **Kind:** TBD
- **Outcome:** El sistema habla primero cuando pasa algo que merece saberse.
- **Origin:** onboarding (la "Fase 4" del roadmap antiguo)
- **Notes:** Sin definir: no hay ni alcance ni canal ni criterio. Hay que refinarlo y casi
  seguro partirlo. Depende de RM-09 para tener algo que avisar.

### RM-11: App móvil nativa, v1 (CAP-11)

- **Status:** candidate
- **Kind:** TBD
- **Outcome:** El usuario rellena los formularios y habla con el asistente desde una app
  nativa en su móvil.
- **Origin:** onboarding (`docs/app_movil.md`, decidido y sin empezar)
- **Notes:** **Demasiado grande: hay que partirlo.** Lo decidido y cerrado está en
  `docs/app_movil.md` y no se vuelve a plantear (Expo/React Native, Android primero,
  Tailscale). Se reaprovechan enteros la API de formularios, el cliente de chat y las
  acciones; hay que rehacer la voz, los gráficos y el orbe. Trampas ya conocidas: el wake word
  necesita una compilación propia (no vale Expo Go) y una clave gratuita, y su palabra de
  fábrica es inglesa.

### RM-12: Decidir si se cambia de proveedor de voz

- **Status:** candidate
- **Kind:** decision
- **Outcome:** Queda decidido si la voz se queda donde está o se mueve a un proveedor con
  IPv6, con lo que el gasto de la VM bajaría a cero.
- **Origin:** onboarding (`HANDOFF.md` §0-bis, investigado el 2026-10-02 y sin hacer)
- **Notes:** Es la única dependencia del sistema sin IPv6, y por ella la VM paga ~3,65
  USD/mes de IPv4, que es el único gasto que queda. **No es cambiar una URL**: lo propio de
  este proveedor es que la intención del tono va en etiquetas DENTRO del texto, que es lo que
  encaja con que el asistente las escriba mientras genera; con los demás habría que extraerla
  y mandarla aparte. La forma de decidirlo ya está escrita: un arnés que sintetice las MISMAS
  frases con cada candidato y las ponga una detrás de otra, con la ironía como requisito. Y
  está escrito también cuándo no hace falta decidir nada: `dig AAAA` contra el proveedor
  actual, por si ya ha añadido IPv6.

### RM-13: Los hechos de la memoria, en Markdown editable

- **Status:** candidate
- **Kind:** change
- **Outcome:** El usuario puede leer y corregir a mano lo que el asistente ha aprendido de su
  vida.
- **Origin:** onboarding (pedido por el usuario, `HANDOFF.md` §9)
- **Notes:** El hilo de conversación se queda en SQLite; solo se mueven los hechos. Acotado a
  un módulo. Ojo con el respaldo: hoy sube `jarvis.db` al bucket, y los hechos dejarían de
  estar ahí dentro.

### RM-14: El asistente, sin puerto en la dirección

- **Status:** candidate
- **Kind:** change
- **Outcome:** Se entra al dashboard sin escribir el puerto.
- **Origin:** onboarding (idea del usuario, aplazada por él; `HANDOFF.md` §0-bis)
- **Notes:** Hoy el 443 de esa máquina es de otro proyecto. Dos salidas: intercambiar los
  puertos (dos comandos, pero el marcador del otro proyecto pasa a llevar puerto) o un
  segundo nodo de red en la misma máquina (bastante más lío). En esa red una máquina tiene
  **un solo nombre**, así que no hay alias sin el segundo nodo.

### RM-15: Que "no he tomado cafeína" se guarde como 0

- **Status:** candidate
- **Kind:** change
- **Outcome:** Decirle que no ha tomado cafeína apunta un 0, en vez de dejar el campo sin
  tocar.
- **Origin:** onboarding (`HANDOFF.md` §13, "qué queda suelto")
- **Notes:** El modelo omite el campo en vez de mandar 0. Sería una línea en el prompt. Es
  pequeño pero no es cosmético: un campo sin tocar significa "no he contestado" (NC-006), así
  que hoy un "no he tomado nada" no se registra.

### RM-16: Reconciliar la documentación con lo que ya está hecho

- **Status:** candidate
- **Kind:** change
- **Outcome:** Ningún documento del repositorio público dice que algo está pendiente cuando
  lleva meses funcionando.
- **Origin:** onboarding
- **Notes:** Tres discrepancias encontradas: `roadmap.md` y el `README.md` dan la "Fase 3 —
  automatizar el pipeline" por pendiente cuando el cron lleva meses corriendo; el docstring
  de `status_pipeline.py` dice que el backend "NUNCA toca" las pestañas de formulario, cuando
  sí las escribe (como upsert, desde `formularios.py`); y el comentario del heatmap dice que
  sus pares de carga son por series y usa los de duración (eso lo cierra RM-05). Afecta a un
  repositorio público, que es la carta de presentación del autor.

### RM-18: Investigar si el HRV puede llegar sin tocar la app a mano

- **Status:** candidate
- **Kind:** decision
- **Outcome:** Queda establecido si el pipeline puede ver el HRV sin que nadie refresque la
  interfaz del proveedor, o si eso es un límite del sistema que se asume y se documenta.
- **Origin:** onboarding (`HANDOFF.md` §0, punto 3; investigado desde el 2026-08-21)
- **Notes:** Es lo que deja **CAP-09 a medias** por mucho cron que haya. Lo único demostrado
  es que el bucle de reintentos aguanta el rato que tarda la sincronización en aterrizar, **no
  que la dispare**. Para saberlo hace falta un día en que el usuario NO lo toque. Un intento
  anterior pareció confirmarlo y resultó no ser evidencia de nada, porque él lo había
  refrescado esa mañana.

### RM-19: Escribir los ADR de las decisiones grandes que ya se tomaron

- **Status:** candidate
- **Kind:** change
- **Outcome:** Las decisiones arquitectónicas del proyecto tienen cada una su registro, en
  vez de vivir como una fila de tabla y un párrafo de histórico.
- **Origin:** onboarding
- **Notes:** `docs/adr/` no existe. `architecture.md` §8.1 tiene la decena de decisiones con
  su contexto y sus alternativas, así que el trabajo es de forma, no de arqueología. Pequeño
  y partible. Opcional: SDD solo exige ADR para las decisiones NUEVAS.

### RM-20: Comprobaciones pendientes con el usuario delante

- **Status:** candidate
- **Kind:** TBD
- **Outcome:** Tres comportamientos que solo se pueden dar por buenos probándolos quedan
  comprobados.
- **Origin:** onboarding (`HANDOFF.md` §18.5, §19.7 y §13)
- **Notes:** Son: (1) que rellene un formulario ENTERO hablando, que es el único criterio que
  importa de esa feature y lo único que quedó abierto de aquella tanda; (2) que al hablar de
  un día en que no hizo un ejercicio diga "no hiciste X" en vez de preguntar por una serie
  fallada; y (3) que solo le calle SU voz, no la tele ni otra persona ni una respiración
  fuerte — este último tiene guion de prueba escrito, y su fallo sería invisible (parecería
  que el asistente "se corta solo"). **No son features**: son verificaciones de trabajo ya
  hecho. Si alguna falla, lo que salga de ahí sí es un item.

### RM-25: El comentario del atleta de cada sesión

- **Status:** candidate
- **Kind:** TBD
- **Outcome:** El contexto que el usuario escribe de cada sesión en el Excel —qué le dolió,
  qué pasó— está donde se lee el resto de esa sesión, sin tener que copiarlo a un formulario.
- **Origin:** el usuario / la medición del 2026-12-17.
- **Por qué sigue sin colocar:** quedó fuera del alcance de RM-21 a RM-24, y **el usuario
  decidió el 2026-12-17 dejarlo aparcado aquí**, no meterlo en la secuencia, precisamente por
  el choque con BR-08 que se explica abajo. No está descartado: está esperando.
- **Notes:** Son **294 comentarios** en la columna G de las pestañas del plan, hoy sin leer. La
  lectura ancha de RM-21 lo deja casi servido, así que depende de ella. Pero antes de colocarlo
  hay que decidir cómo convive con el dolor de la sesión, que **ya vive en dos columnas**
  (BR-08: `dolor_sesion_keep` del keep y `dolor_sesion_nota` del formulario PM, el mismo
  párrafo en los dos sitios, y nunca se le pasan los dos a la vez al asistente porque los
  leería como dos episodios). Una tercera fuente del mismo texto es justo lo que esa regla
  evita, así que esto no es "leer una columna más".

---

## 4. Cerrados

### RM-04: Decidir con qué sRPE se calculan el ACWR y las Correlaciones

- **Kind:** decision
- **Outcome:** Queda decidido si el ACWR y el panel de Correlaciones pasan a usar el sRPE por
  series o se quedan con el de duración, y qué se hace con el histórico ya visto.
- **Capability:** CAP-02 (y CAP-05, que es donde se ven las correlaciones de carga)
- **Origin:** onboarding (`HANDOFF.md` §9 "Deuda técnica abierta", abierta desde el 2026-08-18
  y verificada el 2026-11-11)
- **Dropped:** la pregunta ya no está abierta — **el usuario la decidió el 2026-12-17**. No se
  descarta el problema: se descarta el item, porque lo que iba a producir ya está escrito, y lo
  que queda es aplicarlo (RM-05, que pasa a `ready`).
- **La decisión:** **todo pasa al sRPE por series**, se **recalcula el histórico hacia atrás**,
  y el viejo (el de duración) **se conserva en su propia columna**. Es el mismo criterio que
  eligió para el readiness el mismo día: la serie nueva manda, la vieja no se tira.
- **Por qué:** el de duración depende de una duración que Intervals a veces da a cero, que es
  de donde salía que el ACWR se pegase a su techo de 4.0; el de series no depende de nadie más
  que del RPE y del número de series. Y el comentario del propio heatmap ya decía que sus pares
  eran por series cuando no lo eran, así que la fórmula buena era además la que la
  documentación daba por hecha.
- **Dos cosas que matizan la decisión y hay que leer antes de aplicarla:**
  - **No hay migración.** `status_pipeline.consolidate()` reconstruye `derived_diario` entero
    en cada pasada del pipeline (cada hora), así que "recalcular el histórico" no es una
    operación de una vez: ocurre sola en la pasada siguiente.
  - **El número se moverá OTRA VEZ cuando entre RM-21**, porque la cobertura de `rpd_sesion`
    pasa del 14 % al ~93 % y ese es el dato de entrada del sRPE por series. No es un problema
    —se recalcula solo— pero queda escrito para que nadie lo lea como un fallo cuando pase.
- **Cómo se tomó, dicho sin adornos:** la decidió **él directamente, en conversación, el
  2026-12-17**, después de que se le explicara el problema. **NO pasó por la fase Decide**: no
  hay comparación formal de las opciones, ni informe de investigación, ni revisión de
  imparcialidad. Es una decisión del dueño del producto, que es suficiente para que valga
  (PR del proyecto: el usuario es el dueño), pero el registro no debe aparentar un rigor que no
  tuvo. Si alguna vez hay que rebatirla, se rebate contra los datos, no contra un ADR.

### RM-23: Readiness desde la pulsera, con el subjetivo aparte

- **Kind:** change
- **Outcome:** El usuario ve su readiness todos los días que la pulsera haya subido datos,
  calculado de lo que mide el reloj, y el readiness viejo sigue existiendo en su propia
  columna.
- **Capability:** CAP-01
- **Origin:** el usuario (2026-12-17)
- **Split:** en **RM-26** (decision: la fórmula) y **RM-27** (change: calcularla y pintarla),
  aceptado por el usuario el 2026-12-17. **La razón:** llevaba dentro cuatro umbrales —qué
  señales entran, contra qué línea base, cómo se normaliza a 0-100 y qué pasa si falta una
  señal— y PR-006 dice que un umbral se mide, no se estima. Mezclar esa decisión con la
  implementación es cómo se acaba con un `TECHO_HABLANDO=0.10` puesto a ojo, que es justo lo
  que RM-06 lleva desde noviembre esperando arreglar.
- **Lo que NO se volvió a abrir al partirlo:** que el histórico se recalcula hacia atrás, que
  el viejo se conserva en su propia columna, y que en el panel va el nuevo grande y el viejo al
  lado. Eso estaba decidido antes del split y entra en las dos piezas como dato de entrada.

### RM-17: Decidir qué pasa con `HANDOFF.md` ahora que existe `.sdd/`

- **Kind:** decision
- **Outcome:** Queda decidido qué papel tiene cada documento y dónde se escribe cada cosa a
  partir de ahora.
- **Origin:** onboarding
- **Dropped:** la pregunta ya no está abierta — **el usuario la decidió el 2026-12-17**, el
  mismo día que se abrió el item y sin necesidad de una feature de tipo `decision`. No se
  descarta el problema: se descarta el item, porque lo que iba a producir ya está escrito.
- **La decisión:** `HANDOFF.md` se queda como **histórico narrativo al que solo se añade** —
  qué pasó, qué se midió y por qué se descartó un camino. Las **reglas** nuevas van a
  `.sdd/constitution.md` y los **pendientes** a `.sdd/roadmap.md`, que es este fichero. El §0
  de `HANDOFF.md` deja de llevar su propia lista de pendientes y apunta aquí (hecho el
  2026-12-17). Queda recogida en `constitution.md` §6.1 (Autoridad), que es donde se dice qué
  manda sobre qué, y en la entrada de `HANDOFF.md` de `documentation.yaml`, que es donde se
  dice cuándo se actualiza.
- **Lo que esto NO cierra:** `docs/fase2_plan.md` sigue solapándose en pequeño con
  `product.md` (CAP-06, CAP-07). Se queda como está: es histórico y no le hace daño a nadie.

Aparte de eso, nada entregado todavía **bajo SDD**: el proyecto adoptó la metodología el
2026-12-17, con el dashboard y el asistente ya construidos. Lo entregado antes de esa fecha está descrito como
capacidades en `product.md` (CAP-01 a CAP-09) y narrado en `HANDOFF.md`; no se reconstruyen
items de roadmap hacia atrás para ello.

El roadmap antiguo (`roadmap.md` de la raíz) se da por superado:

- **Fase 1 — Dashboard core:** entregada (CAP-01 a CAP-05).
- **Fase 2 — Chat "Jarvis":** entregada en lo esencial (CAP-06, CAP-07), con la voz en el
  móvil abierta (RM-08).
- **Fase 3 — Automatizar el pipeline:** entregada de hecho (cron en la VM desde octubre de
  2026), aunque `roadmap.md` y el `README.md` sigan diciendo lo contrario (RM-16). Lo que
  queda abierto no es la automatización, es RM-18.
- **Fase 4 — Insights proactivos:** no empezada (RM-09, RM-10).

---

## 5. Preparación

Un item está `ready`, y se puede elegir como la siguiente feature, cuando:

- El usuario ha decidido su tipo.
- Su resultado cabe en una frase y alguien puede decir cómo se verá que está hecho.
- Todo lo de lo que depende está entregado.
- No le aplica ninguna señal de tamaño de la metodología.

Y, según el tipo:

- **Change:** lo observa un grupo (el usuario, el desarrollador, quien opera el sistema), por
  un camino principal, y se puede enseñar funcionando por su cuenta; es un corte a través de
  lo que ese grupo ve, no una capa del sistema; si el trabajo parara ahí, el producto seguiría
  funcionando; y como mucho una puerta de un solo sentido.
- **Decision:** una sola pregunta, con lo que decide y qué significa "contestada"; y se
  contesta sin más código que un experimento desechable.

Un item que no está preparado se refina primero, y se parte si es demasiado grande.

---

## 6. Mantenimiento

Este documento tiene que seguir cuadrando con `product.md`, con lo entregado y con las
prioridades del usuario.

- **Son decisiones del usuario, y solo suyas:** el tipo de un item, el orden de la secuencia,
  mover un item del inbox a la secuencia, y descartar un item.
- **Cómo se añade un item nuevo:** con la estructura de la sección 2 y un ID nuevo
  (`RM-nn`, correlativo, nunca reutilizado). Si todavía no está acordado su sitio, va al
  **inbox** con `status: candidate`, y bastan `Outcome` y `Origin`. Si el usuario ya ha
  acordado qué es y dónde va, entra directamente en la **secuencia**, con su tipo y los
  campos que pueda rellenar; lo que no se sepa va como `TBD`. Los items que ya están aquí no
  se renumeran al insertar uno nuevo: el orden lo da la posición, no el número.
- Una feature que estreche o parta su item añade el resto al inbox.
- La fase Document de cada feature cierra el item que entregó y mete sus derivados en el
  inbox.
- Si un item está en curso no se apunta aquí: lo dice el registro de estado de su feature.
- Subir `version` en cada cambio.

### Fuente de verdad

- Este documento: qué incrementos vienen, en qué orden, y cuáles se entregaron, partieron o
  descartaron.
- `product.md`: el producto y sus capacidades. Un item NOMBRA la capacidad que sirve; no la
  describe.
- La especificación aprobada de cada feature: qué acaba significando el item en detalle.
- `architecture.md`: la deuda técnica conocida. Un item que pague parte de ella apunta allí.
- `HANDOFF.md`: de dónde salieron casi todos estos items, y por qué se descartaron los
  caminos que se descartaron.

---

## Salidos de F001 (2026-12-18)

### RM-28: Criterios de aceptación que no se cumplan con una frase falsa

- **Status:** candidate · **Kind:** change
- **Qué pasa:** `AC-02.1`, `AC-02.2` y `AC-08.1` de F001 están redactados como «que la
  plantilla **diga** X». Eso se cumple igual si X es mentira, y por ahí entraron los
  **cuatro** bloqueantes de las cuatro rondas de verificación.
- **Qué hacer:** redactarlos como «lo que el documento dice sobre X es **cierto**,
  comprobado contra el código». Es trabajo de Define, no un parche.
- **Por qué importa más allá de F001:** cualquier feature cuyo entregable sea prosa técnica
  tiene este agujero. La regla general que dejó escrita: **si una comprobación se conforma
  con que una frase exista, no comprueba nada.**

### RM-29: La referencia muerta de `rapido.py`

- **Status:** candidate · **Kind:** change
- **Qué pasa:** `dashboard/backend/rapido.py:18` y `:182` mandan a `scratchpad/elegir_modelo.py`,
  que no está en el repositorio ni puede estar (`scratchpad/` no va a git). La plantilla ya
  no lo dice; el código sí.
- **Qué hacer:** reescribir las dos líneas, o recuperar el script al repositorio si se
  quiere que exista.

### RM-30: El `except` que se traga el fallo del enrutado

- **Status:** candidate · **Kind:** change
- **Qué pasa:** `chat.py:626` captura cualquier excepción del enrutado y devuelve muletilla
  vacía, sin dejar rastro. Es lo que hace que la falta de `ANTHROPIC_API_KEY` con el
  proveedor local sea invisible: no hay nada en el log ni en pantalla.
- **Qué hacer:** que el `except` registre el fallo aunque siga degradando. Degradar está
  bien; degradar en silencio es lo que costó cuatro rondas descubrir.
- **Nota:** el dueño decidió el 2026-12-18 no tocarlo entonces, porque su VM tiene la clave
  puesta y el sistema funciona. Esto es para cuando toque, no urgente.

### RM-32: Traerse el histórico de pulsera que falta

- **Kind:** change
- **Qué pasa:** `derived_diario` no tiene HRV, FC de reposo ni sueño **antes del
  2026-08-20** — faltan junio, julio y medio agosto. El pipeline pide 120 días por defecto,
  así que esos meses nunca se rellenaron y cada pasada los deja igual.
- **Por qué importa ahora:** RM-26 decidió recalcular el readiness hacia atrás sobre todo el
  histórico, y hacia atrás no hay nada que recalcular. Las puntuaciones nuevas salen 108 de
  188 días por esto, no por la fórmula. Y como la línea base es móvil de 60 días, el hueco
  también retrasa el arranque de las puntuaciones después de él.
- **Status:** done — 2026-12-18
- **Correr el pipeline una vez NO servía, y esa nota estaba mal.** `write_tab` hace
  `ws.clear()` antes de escribir, así que `objetivo` **es** la ventana: el siguiente cron,
  con sus 120 días por defecto, habría vuelto a borrar junio-agosto una hora después. Lo que
  había que cambiar era el plazo por defecto, no hacer una pasada especial.
- **Lo entregado:** `DIAS_INTERVALS = 730` (antes 120). Medido: pedir dos años cuesta
  **0,1 s más** —es una sola petición por rango, no una por día— y pasa de **119 días con
  HRV a 344**. De paso se vio que su histórico de Intervals empieza el **2025-12-25**, casi
  un año antes de lo que tenía la hoja.
- **La lección, que es la que vale para la próxima:** una tabla que se reescribe entera cada
  pasada no tiene "ventana de consulta" — el plazo que se pide ES lo que existe. Queda dicho
  en el comentario de `DIAS_INTERVALS` para que nadie lo baje pensando que solo ahorra una
  llamada.
- **Origin:** salió al entregar RM-27 (2026-12-18).
