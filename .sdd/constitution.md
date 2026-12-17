---
artifact: constitution
version: 1.1.0
status: active
owner: el autor del proyecto (desarrollador único)
---

# Constitución del proyecto

> Recoge los principios de ingeniería, las restricciones innegociables y las prácticas que
> gobiernan la evolución de este sistema. Toda especificación, diseño, implementación y
> verificación DEBE respetar las reglas aplicables de aquí.
>
> Origen: se ha destilado de `CLAUDE.md`, `HANDOFF.md` y del código existente (fase ONBOARD
> de SDD, 2026-12-17). Casi todas las reglas vienen de un fallo concreto que ya pasó; donde
> se cita una fecha es la del fallo o la de la decisión, no la de la regla.

---

## 1. Principios

### PR-001 — Un número equivocado es peor que un error

**Declaración**
Ninguna ruta de código puede convertir un fallo en un valor plausible. Un `except` que se
traga el motivo, un valor por defecto que sustituye a un dato que no se pudo leer, o una
agregación que mezcla cosas distintas, DEBEN tratarse como defectos de la misma gravedad
que una excepción sin capturar.

**Justificación**
Es la familia de fallos que más tiempo ha costado en este proyecto y la única que no se
detecta mirando: devuelve una cifra sobre la salud del usuario que se cree. Ejemplos
reales: una mejor marca de banca que no era de ningún ejercicio (búsqueda por subcadena
que fundía tres variantes); 21 de 67 ejercicios con un máximo imposible (clave de lookup
sin el plan); un `grep || echo` que confundió "no hay coincidencias" con "no puedo leer el
fichero"; un `gcloud storage cp` que imprimía el error y salía con 0.

**Implicaciones**
Los `except` van acotados al error concreto (`gspread.WorksheetNotFound`, no `Exception`).
Los scripts verifican el resultado, no el código de salida. Una ausencia de dato se
propaga como ausencia, nunca como cero ni como el valor de ayer. Al revisar código, la
pregunta es "¿de dónde sale esta cifra?", no "¿compila?".

**Nivel normativo**
MUST

### PR-002 — El origen manda sobre lo derivado, también cuando está vacío

**Declaración**
Cuando existe una tabla origen y una derivada del mismo dato, la origen decide: tanto el
valor como su ausencia. Lo derivado solo se usa donde no hay origen.

**Justificación**
`derived_diario` solo lo regenera el pipeline (cada hora), así que justo después de borrar
un dato el derivado está caducado. Pisando el derivado solo cuando el origen trae valor,
un campo recién vaciado conservaba el viejo y el asistente le discutía al panel un dato que
el usuario acababa de quitar (2026-11-11).

**Implicaciones**
Los huecos se detectan contra las pestañas ORIGEN (`wellness_am`, `wellness_pm`, `peso`),
nunca contra `derived_diario`, que no tiene fila para los días vacíos — que son justo los
que hay que encontrar. Si existe fila del formulario de ese día, el origen decide también
la ausencia; sin fila, no se afirma nada.

**Nivel normativo**
MUST

### PR-003 — El asistente ve lo mismo que los paneles, nunca menos

**Declaración**
Cualquier cifra que el usuario pueda tener en pantalla tiene que estar disponible para el
asistente, con la misma fórmula o diciendo explícitamente en qué se diferencia.

**Justificación**
Principio del usuario (2026-11-11). Dos sitios donde no se cumplía daban números que le
contradecían en pantalla: la carga (el parte cerraba la ventana en HOY y el panel en el
último entreno) y el peso (el panel enseña cuatro ventanas de ritmo y el parte daba una).
Un asistente que da una cifra distinta a la del panel es peor que uno que calla.

**Implicaciones**
Al tocar un panel hay que mirar si `briefing.py` y `panorama.completo()` dicen lo mismo.
Cuando dos cifras son distintas y las dos correctas, se llevan LAS DOS y se dice cuál es
cuál. Una pregunta que se contesta con algo que está en el parte no puede salir por el
atajo del enrutado.

**Nivel normativo**
MUST

### PR-004 — Degradar, nunca enmudecer

**Declaración**
Un servicio auxiliar que falla (voz, muletillas, tiempo, modelo local) DEBE degradar a la
alternativa siguiente y seguir sirviendo. Ninguno puede dejar la aplicación muda, colgada
ni sin contestar.

**Justificación**
Está construido así en toda la capa de voz (ElevenLabs → XTTS local → voz del navegador),
en las muletillas (Groq → pregrabadas) y en el tiempo (`meteo.frase()` devuelve `None`):
un asistente que no sabe si llueve sirve, uno mudo no.

**Implicaciones**
Toda dependencia externa nueva entra con su camino de degradación definido y con un plazo
duro. Una muletilla tarde es el silencio MÁS la muletilla: peor que no tenerla. Apagar una
pieza opcional se hace vaciando su variable del `.env`, sin tocar código.

**Nivel normativo**
MUST

### PR-005 — Lo que caduca sale de los datos, no del texto

**Declaración**
Ningún hecho con fecha de caducidad (en qué etapa entrena, qué le duele, qué pasó ayer)
vive en el prompt, en la documentación ni en una constante. Se deriva de los datos en el
momento de usarlo.

**Justificación**
Principio del usuario. `QUÉ SABES DE ÉL` llevaba desde julio diciendo "entra en offseason"
y el asistente lo afirmaba en septiembre estando en otra etapa.

**Implicaciones**
En el prompt solo va lo permanente. El nombre del usuario sale de `JARVIS_USUARIO`, la
etapa de `entreno_pipeline.nombre_etapa()`, la ubicación de la pestaña `ajustes`.

**Nivel normativo**
MUST

### PR-006 — Medir antes de adivinar, y adivinar solo donde el error se ve

**Declaración**
Las decisiones sobre latencia, coste, umbrales y capacidad se toman con una medición, no
con una estimación. Donde se admite una deducción automática, tiene que haber una señal
visible cuando falle.

**Justificación**
Las elecciones que han aguantado son las medidas: el proveedor de voz (113 s / 30 s /
6,3 s / 1,4 s sobre la MISMA respuesta), el modelo del chat (arnés `comparar.py`), el
modelo local (lo que cabe en 6 GB de VRAM menos los 2 que usa el escritorio), el coste del
reparseo (0,07 s de parser contra 58,5 s de Google). Y `rutas_automaticas()` adivina el
bloque de una etapa nueva PORQUE si falla, la luz del semáforo se pone en ámbar ese mismo
día.

**Implicaciones**
Un umbral puesto "de estimación" se marca como tal (hoy: `TECHO_HABLANDO=0.10` del VAD).
Antes de tocar algo que ya falló dos veces por adivinar la causa, se mide primero.

**Nivel normativo**
MUST

### PR-007 — Los datos reales del usuario no se ensucian para probar

**Declaración**
Ninguna prueba, ni manual ni automática, puede escribir en la hoja de salud real ni en la
base de datos de conversaciones.

**Justificación**
Ha pasado dos veces: probando con el modelo real, el asistente llamó a `guardar_pm` y
escribió una fila inventada en los datos de salud (2026-09-12); y probando la rueda con el
dedo, un Guardar de verdad machacó la pesada real (2026-10-14). Redirigir `memoria.DB`
aísla la base de datos pero NO la hoja.

**Implicaciones**
Para probar algo que roce un formulario: sustituir `formularios.guardar` por un espía y
comprobar al final que no se escribió nada; en el navegador, interceptar el `fetch` del
POST y mirar el cuerpo. Las pruebas de memoria van contra una base temporal.

**Nivel normativo**
MUST

### PR-008 — Proporción: es la herramienta de una persona

**Declaración**
No se añaden abstracciones, capas ni configuración para necesidades que no existen hoy.
El sistema es monousuario a propósito y puede seguir siéndolo.

**Justificación**
El sistema es monousuario "hasta el tuétano" (una hoja, un service account, la sesión
cableada, sin autenticación) y esa decisión está tomada y documentada en
`docs/app_movil.md`. Multiusuario es otro producto, no una fase más.

**Implicaciones**
Una interfaz con una sola implementación, una configuración para un valor que no cambia o
un framework de pruebas para siete scripts son complejidad, no calidad. La excepción son
los seams que ya se ganaron por una razón medida (`proveedor.py`, la API HTTP de
formularios que consumen por igual el PC y el móvil).

**Nivel normativo**
SHOULD

### PR-009 — El porqué se escribe donde se va a volver a buscar

**Declaración**
Las decisiones costosas de redescubrir se escriben con su razón y su evidencia, en el
fichero que las vaya a necesitar. Los comentarios explican el porqué, no el qué.

**Justificación**
Es lo que hace que el proyecto se pueda retomar en otra máquina y meses después; la
sección "Cosas que cuesta redescubrir" de `CLAUDE.md` existe por eso.

**Implicaciones**
Una regla sin su fallo detrás se borra en la siguiente limpieza porque parece arbitraria.
Al cerrar algo grande, contarlo en el `README.md` con las cifras medidas.

**Nivel normativo**
SHOULD

---

## 2. Restricciones innegociables

### NC-001 — Secretos y datos crudos nunca entran al repositorio

**Regla**
`.env` (y cualquier variante: `.env.*`, `env*`), `health-boost-*.json`, `keep.txt` y
`jarvis.db` NO DEBEN versionarse. El `.gitignore` DEBE ignorar el patrón, no el nombre
exacto.

**Justificación**
El repositorio es público desde el 2026-11-19: lo que entre se publica. El 2026-11-12
llegó del otro equipo un fichero `env2` —sin punto— que el patrón `.env` no cubría: estuvo
a un `git add -A` de publicar las claves de tres proveedores.

### NC-002 — Nada personal en ficheros versionados

**Regla**
Los ficheros versionados NO DEBEN contener valores de salud concretos del usuario, notas
reales de los formularios, nombres de terceros, ni información que identifique cuál de los
dos equipos de desarrollo es cuál.

**Justificación**
Repositorio público. El histórico se reescribió con `filter-repo` el 2026-11-19 para sacar
justo eso; ya no hay una limpieza pendiente detrás que lo arregle. Que hay dos equipos y se
sincronizan por git sí es información necesaria; cuál es cuál, no.

### NC-003 — En el código se habla de "el usuario"

**Regla**
El código, los comentarios, los nombres de variables, la UI y los mensajes de commit NO
DEBEN nombrar al dueño. El nombre sale de `JARVIS_USUARIO` (`.env`) a través del hueco
`{usuario}` / `{Usuario}`. La documentación interna (`CLAUDE.md`, `HANDOFF.md`, `docs/`,
`.sdd/`) SÍ puede nombrarle: son notas de desarrollo, no producto.

**Justificación**
La aplicación tiene que poder adoptarla cualquiera; un comentario que dice "aquí apunta el
entreno <nombre>" se lee como que la app es de una persona. Barrido el 2026-11-11 (209
menciones). La autoría se queda: firma los commits y el repo cuelga de su cuenta.

### NC-004 — Las variantes de ejercicio no se fusionan nunca

**Regla**
Dos variantes del mismo movimiento (banca competición, banca 3 ct, banca mid grip) DEBEN
seguir siendo ejercicios distintos en todo el sistema. Fundir dos nombres que SÍ son el
mismo ejercicio se hace solo en `ALIAS`, a mano, y tras un barrido de parecidos con los
dudosos preguntados al usuario.

**Justificación**
Son estímulos distintos y el error no da error: juntarlas produce una "mejor marca" que no
es de ningún ejercicio. En la dirección contraria cuesta igual de caro: no fundir dos
nombres del mismo movimiento hizo que su sentadilla naciera de cero y la progresión se
midiera contra un suelo falso.

### NC-005 — Las escalas de los formularios tienen una sola fuente

**Regla**
Los rangos, tipos y pasos de los campos de formulario DEBEN salir de
`dashboard/backend/formularios.ESQUEMA`. Ni la UI ni las herramientas del asistente pueden
declarar los suyos.

**Justificación**
Las escalas NO son 1-10: bipolares 1-9, unipolares 0-9, alcohol 0-27, `rpd_sesion` 0-10.
`readiness` divide entre 9, así que un 10 colado en una bipolar da readiness > 100 sin
avisar.

### NC-006 — "Vacío" y "bórralo" viajan por separado

**Regla**
Un campo sin rellenar significa "no lo he contestado, deja lo que hubiera". El borrado
DEBE viajar como una lista explícita de campos (`borrar`). Si un campo llega en `valores`
y en `borrar`, gana el borrado y DEBE decirse en el informe. Un borrado NO DEBE crear la
fila del día si no existe.

**Justificación**
Sin esto, abrir el formulario y darle a Guardar vaciaría todo lo no rellenado. Y
`formularios.guardar` llegó a quitar el valor de la celda y seguir devolviéndolo en
`guardado`, con lo que el asistente daba por puesto un número recién vaciado.

### NC-007 — El pipeline no escribe en las pestañas de entrada

**Regla**
`status_pipeline.py` NO DEBE escribir en `wellness_am`, `wellness_pm` ni `peso`. A
`plan_pestanas` solo puede hacerle `append_row`, nunca `write_tab`.

**Justificación**
Son las pestañas que rellena el usuario (por Google Forms o por la app). `write_tab` limpia
la pestaña entera antes de escribir: pasársela a `plan_pestanas` borraría sus respuestas.
El backend sí escribe en las tres primeras, pero como upsert por fecha desde `formularios.py`
y a petición del usuario.

### NC-008 — Las alturas de panel van en píxeles fijos

**Regla**
Un `ResponsiveContainer height="100%"` NO DEBE colgar de un `flex-1` sin altura definida.

**Justificación**
Provoca un bucle de ResizeObserver y los paneles crecen sin fin en el eje Y.

---

## 3. Prácticas

### EP-001 — Control de versiones

**Práctica**
Git, con `origin` en GitHub (repositorio público). Cómo se cubre cada capacidad que la
metodología necesita:

| Capacidad | Cómo se cubre hoy |
|---|---|
| El registro | El repositorio git, más `HANDOFF.md` (estado y porqués) y `CLAUDE.md` (reglas). |
| La línea base | `main`. Es la única rama: hoy el trabajo se hace y se integra directamente ahí. |
| Espacio de la feature | **Una rama `feature/NNN-slug` desde `main`, y nada más** (decidido por el usuario el 2026-12-17). |
| Espacio de la tarea | **No lo hay.** Las tareas de una feature se construyen en la rama de esa feature. Sin rama por tarea y **sin worktrees** (decidido por el usuario el 2026-12-17). |
| Guardar una versión | `git commit`. El mensaje va en **inglés**, en imperativo, y nombra el RESULTADO observable, no el fichero tocado ("Stop the form saving a weight he never stepped on"). Un commit de tarea DEBE poder rastrearse a su feature y su tarea: la feature la da la rama, y la tarea va nombrada como **`F<NNN>/T<nn>` en el CUERPO** del mensaje. |
| Integrar | `git merge` de la rama de la feature a `main` cuando el usuario la acepta. Dentro de la feature no hay nada que integrar: las tareas ya están en su rama. |
| Actualizar desde la base | `git pull` al empezar la sesión, siempre, antes de tocar nada. |
| La entrega | No hay pull requests hoy (desarrollador único, sin revisores). El traspaso es el push a `origin/main` más el aviso de qué hace falta a mano. |
| La aceptación | La da el usuario probándolo en su máquina o en la VM. |
| Limpieza | Borrar la rama de la feature tras integrarla. |

Dos reglas que no se negocian, porque el proyecto se desarrolla en **dos equipos** y git es
el único canal: `git pull` al EMPEZAR, y **commit + push al CERRAR la sesión** (agrupando
el trabajo de la sesión, no un commit por cada cambio suelto). Lo que no está en
`origin/main` no le llega al otro equipo.

**Por qué una rama por feature y ninguna por tarea** (razón del usuario, 2026-12-17): la rama
de la feature es lo que hace que `main` siga siendo desplegable mientras algo está a medias,
que es lo único que la práctica anterior —92 commits directos a `main`— no daba. Una rama por
tarea no añade nada a eso con un desarrollador único, y un worktree por tarea multiplica los
ficheros que NO viajan por git (`.env`, `health-boost-*.json`, `jarvis.db`), que es el coste
real de este proyecto. La trazabilidad de la tarea no necesita rama: la da el `F<NNN>/T<nn>`
del cuerpo del commit.

**Nivel normativo**
MUST (el pull y el push de cierre; el idioma de los mensajes; la rama por feature y el
`F<NNN>/T<nn>` en el cuerpo del commit de tarea).

**Aplicabilidad**
Siempre.

### EP-002 — Avisar de lo que no viaja por git al cerrar

**Práctica**
Al cerrar la sesión, decir explícitamente qué ficheros FUERA de git han cambiado y si el
otro equipo los necesita de verdad: `.env`, `health-boost-*.json`, `jarvis.db`. Del `.env`,
lo que se olvida son las variables NUEVAS: una máquina sin `JARVIS_USUARIO` llama "el
usuario" al dueño y una sin `KEEP_DOC_ID` lee su keep local y se desincroniza — ninguna de
las dos da error. `keep.txt` ya no hace falta llevarlo: el keep vive en un documento de
Drive.

**Nivel normativo**
MUST

**Aplicabilidad**
Al cerrar sesión o cambiar de equipo.

### EP-003 — Una comprobación ejecutable por cada lógica no trivial

**Práctica**
Toda lógica que pueda devolver un número equivocado sin dar error deja detrás un script
`test_*.py` en la raíz, con `assert` y sin framework, ejecutable con
`./venv/bin/python test_X.py`. El VAD tiene el suyo en Node (`node test_vad.cjs`). La
cabecera del script dice QUÉ se rompe si eso falla y por qué no se vería.

**Nivel normativo**
MUST para parsers, agregaciones, guardados y umbrales; MAY para el resto.

**Aplicabilidad**
Siempre que se toque lógica de datos, de formularios o de voz.

### EP-004 — Al tocar un panel, repasar lo que ve el asistente

**Práctica**
`panorama.completo()` y `briefing.py` replican cuentas que viven en el frontend. Si se
cambia un panel, hay que mirar si esos dos siguen diciendo lo mismo, y pasar
`test_panorama.py`, que fija los umbrales.

**Nivel normativo**
MUST

**Aplicabilidad**
Cambios en `dashboard/frontend/src/components/` que alteren una métrica.

### EP-005 — Al tocar el prompt, reiniciar el backend

**Práctica**
`personalidad.py` se lee al importar, no en cada mensaje: tras tocarlo hay que reiniciar
(`systemctl restart jarvis` en la VM).

**Nivel normativo**
MUST

**Aplicabilidad**
Cambios en `personalidad.py`.

### EP-006 — Al tocar el VAD, pasar su prueba

**Práctica**
`node test_vad.cjs` transpila `vad.ts` y prueba las tres decisiones puras. Los umbrales se
afinaban de oído; esta prueba es lo único que impide cambiar un fallo por su contrario.

**Nivel normativo**
MUST

**Aplicabilidad**
Cualquier perilla del VAD.

### EP-007 — Toda interacción nueva tiene que poder hacerse con un dedo

**Práctica**
Antes de dar por buena una interacción, preguntarse cómo se hace en táctil. Van tres
fallos del mismo tipo: un gesto atado a `wheel` (que en táctil no existe), un botón que
solo aparecía con `group-hover`, y el hover en general.

**Nivel normativo**
MUST

**Aplicabilidad**
Frontend.

### EP-008 — Capturas de verificación con las animaciones apagadas

**Práctica**
`google-chrome --headless=new --force-prefers-reduced-motion`. Sin ese flag las
animaciones de Recharts no avanzan y los gráficos salen vacíos.

**Nivel normativo**
SHOULD

**Aplicabilidad**
Verificación visual del frontend.

### EP-009 — Contar lo grande en el README, con las cifras

**Práctica**
Al terminar algo grande, contarlo en el `README.md` (en inglés) con las cifras medidas. Es
la carta de presentación del repositorio público y es lo que de verdad se lee.

**Nivel normativo**
SHOULD

**Aplicabilidad**
Al cerrar una capacidad.

### EP-010 — Dar de alta una etapa de entreno nueva

**Práctica**
Al aparecer una pestaña nueva en el plan de Drive: pasar un barrido de parecidos por los
nombres de ejercicio y preguntar los dudosos. El enrutado de la pestaña lo deduce
`rutas_automaticas()`, pero el NOMBRE de la etapa (`nombre_etapa`) sigue siendo una línea a
mano.

**Nivel normativo**
MUST

**Aplicabilidad**
Alta de etapa en el plan.

---

## 4. Calidad y verificación

La suite completa del proyecto, hoy, son siete scripts y una compilación:

```
./venv/bin/python test_cafeina.py test_entreno.py test_formularios.py \
    test_memoria.py test_meteo.py test_panorama.py test_vocabulario.py   # uno a uno
node test_vad.cjs
cd dashboard/frontend && npm run build            # tsc -b && vite build
```

- Las restricciones de la sección 2 tienen método de verificación identificable:
  NC-001 por `.gitignore` y revisión del diff; NC-004 por `test_vocabulario.py`; NC-005 y
  NC-006 por `test_formularios.py`; NC-003 por revisión; NC-007 y NC-008 solo por revisión.
- **Hueco conocido y aceptado**: no hay CI, no hay lint ni comprobador de tipos en Python,
  y los scripts de prueba no tienen lanzador único, así que pasarlos depende de acordarse.
  Es el principal hueco de verificación del proyecto (ver `architecture.md` §9.2). No
  bloquea el inicio de SDD; se resuelve con un item de roadmap.
- La verificación es proporcionada al riesgo: lo que toca datos de salud, formularios o
  dinero (coste de API) se prueba; lo cosmético se verifica mirando.
- Donde no hay comprobación automática posible —si una voz suena irónica, si una muletilla
  a medida gusta más que una pregrabada— decide el usuario probándolo, y eso cuenta como
  evidencia.

---

## 5. Resolución de conflictos y excepciones

### 5.1 Resolución de conflictos

1. Las restricciones de la sección 2 se satisfacen siempre, salvo excepción autorizada.
2. Cuando dos principios chocan, mandan las restricciones aplicables y el riesgo material,
   evitando complejidad innecesaria (PR-008).
3. Requisitos y diseños se reconcilian con esta constitución ANTES de implementar.
4. Un conflicto material sin resolver se escala al usuario, que es el dueño del producto.
5. Una decisión que siente precedente se registra en un ADR (`docs/adr/`).

### 5.2 Excepciones

Toda excepción a una restricción DEBE documentar: regla afectada, alcance exacto,
justificación, riesgo y controles compensatorios, quién la aprueba (aquí, el usuario), y
cuándo caduca o qué la revisa.

Excepción viva hoy:

- **Regla afectada:** PR-001, en su aplicación a `ELEVENLABS_*` y `KEEP_DOC_ID`.
  **Alcance:** `.env.example` no documenta esas variables aunque el código las lee.
  **Justificación:** se añadieron sin actualizar la plantilla. **Riesgo:** una máquina sin
  `KEEP_DOC_ID` lee su keep local y se desincroniza sin dar error — es exactamente el fallo
  que PR-001 prohíbe. **Remediación:** completar `.env.example` (item de roadmap).

Las prácticas de la sección 3 no exigen excepción formal, pero saltárselas se justifica
cuando afecte al riesgo o al mantenimiento. Un patrón que ya existe en el código NO es por
eso una norma deseable.

---

## 6. Gobierno y evolución

### 6.1 Autoridad

Esta constitución es la fuente autoritativa de los principios y restricciones de
ingeniería del proyecto. `CLAUDE.md` y `HANDOFF.md` siguen existiendo y siendo útiles —el
primero como instrucciones operativas para los agentes, el segundo como registro narrativo
de por qué cada cosa está donde está—, pero donde contradigan a este fichero, manda este.

**Qué se escribe en cada sitio** (decidido por el usuario el 2026-12-17, cerrando el item
RM-17 del roadmap). `HANDOFF.md` es **histórico narrativo y SOLO SE AÑADE**: qué pasó, qué se
midió, y por qué se descartó un camino — que es lo único de sus 2.200 líneas que no tiene otro
sitio, y es lo más valioso que tiene el proyecto. A partir de ahora:

| Lo que se escribe | Dónde va |
|---|---|
| Una regla nueva, o el cambio de una | `.sdd/constitution.md` |
| Un pendiente, una idea, un item | `.sdd/roadmap.md` |
| Cómo está construido algo, o su deuda | `.sdd/architecture.md` |
| Qué pasó, qué se midió, qué se descartó y por qué | `HANDOFF.md` (añadiendo, nunca reescribiendo) |

El §0 de `HANDOFF.md` **ya no lleva su propia lista de pendientes**: apunta a
`.sdd/roadmap.md` (cambiado el 2026-12-17). Lo que quede escrito como pendiente en las
secciones viejas de `HANDOFF.md` es historia de cuándo se abrió, no la lista viva. Sin esto,
el proyecto mantenía dos registros de pendientes en paralelo y se desincronizaban, que es
exactamente lo que RM-17 señalaba.
Las especificaciones, los diseños y el código pueden refinar CÓMO se cumplen estas reglas;
no pueden saltárselas en silencio.

### 6.2 Enmiendas

Un cambio aquí DEBE traer su motivo, decir a qué principios, restricciones y prácticas
afecta, valorar qué especificaciones e implementaciones quedan tocadas, y aprobarlo el
usuario. Los cambios en obligaciones (MUST) se identifican explícitamente.

### 6.3 Versionado

- **Mayor:** cambia o reinterpreta una obligación existente.
- **Menor:** añade o afina una expectativa sin debilitar las que había.
- **Parche:** correcciones editoriales.

### 6.4 Revisión

Se revisa cuando un cambio de arquitectura, de proveedor externo o de alcance (por
ejemplo, dejar de ser monousuario) indique que algún principio ya no encaja. Las
excepciones repetidas y las reglas que nadie cumple son motivo de reconsiderar la regla.
