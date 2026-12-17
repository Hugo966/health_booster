---
artifact: product
version: 1.2.0
status: active
owner: el autor del proyecto (es también su único usuario)
---

# Jarvis — Dashboard de bienestar y fuerza

> Qué es el producto, para quién, qué sabe hacer y dónde están sus límites.
> Levantado en la fase ONBOARD de SDD (2026-12-17) a partir de `README.md`, `HANDOFF.md`,
> `CLAUDE.md`, `roadmap.md`, `docs/` y el código. Lo que aquí se dice "Actual" está
> verificado en el repositorio; lo que está "Planificado" no.
>
> El repositorio es público: en este fichero no hay valores de salud concretos ni notas
> reales del usuario.

---

## 1. Visión general

### 1.1 Propósito

Es la cabina de mando personal de un powerlifter que compite. Junta en un solo sitio los
datos de salud que recoge su pulsera (HRV, sueño, pasos), lo que él apunta de su
descanso y su estado de ánimo, y lo que levanta en cada sesión de entreno — y los pone
delante de él de forma que se lean de un vistazo: readiness, HRV, sueño, carga, progresión
de fuerza, peso corporal y las correlaciones entre unos y otros.

Encima de eso vive **Jarvis**, un asistente conversacional con memoria y con voz: se le
habla, contesta en alto, maneja los paneles y rellena los formularios del día dictándoselos.

El problema que resuelve: los datos existían, pero repartidos entre la app de la pulsera,
un Excel que escribe su entrenador, un documento donde apunta los entrenos a mano y unos
formularios de Google. Nadie los cruzaba, así que la pregunta útil —si la carga de esta
semana cuadra con cómo está durmiendo— no se podía contestar.

### 1.2 Propuesta de valor

- **Un vistazo en vez de una hoja de cálculo.** Siete paneles, tema oscuro, cada métrica
  contra la referencia que importa (el propio histórico del usuario, no una tabla general).
- **Cifras que significan algo.** La carga se mide con sRPE, no con tonelaje; los
  percentiles se calculan sobre su propia historia; las correlaciones vienen con una
  lectura en lenguaje llano.
- **Un asistente que no inventa.** Jarvis contesta con los datos que hay y dice cuando
  faltan, y lo que ve es lo mismo que enseñan los paneles.
- **Que apuntar los datos cueste poco.** Formularios con ruedas pensadas para el dedo, un
  semáforo que dice qué falta, y la opción de rellenarlos hablando.

### 1.3 Visión de producto

Seguir siendo la herramienta personal de una persona, cada vez más completa y cada vez
menos dependiente de que su dueño esté delante de un ordenador: el dashboard ya vive en una
VM a la que se llega desde el móvil, y el siguiente salto es una app nativa que use la
misma API. Comercializarlo **no está en la visión**: sería otro producto (ver §7.2).

---

## 2. Contexto

### 2.1 Dominio y entorno

Powerlifting de competición. El usuario entrena siguiendo un plan que le escribe un
entrenador en un Excel de Drive, organizado en **planes**, **bloques** y **semanas**; apunta
lo que hace en un documento de texto (el "keep") con una notación propia y abreviada; y
responde unos formularios de bienestar por la mañana y por la tarde. Su pulsera sube HRV,
sueño y pasos a Intervals.icu.

Nada de eso lo controla el proyecto: el entrenador bautiza las pestañas como le sale, la
pulsera sube cuando quiere, y el keep lo escribe una persona cansada después de entrenar.
Buena parte de la complejidad del sistema sale de ahí.

### 2.2 Problema y oportunidad

Tres datos sueltos:

1. Los datos estaban repartidos y nadie los cruzaba.
2. Las métricas de carga habituales (tonelaje) premian el volumen y engañan: suben en
   sesiones ligeras de muchas series.
3. Rellenar los formularios a diario cansa, y cuando se deja de hacer, las métricas que
   dependen de ellos se quedan sin fuente sin que nada avise.

### 2.3 Soluciones previas

Lo que el producto sustituye: mirar la app de la pulsera, el Excel del entrenador y los
formularios por separado, y no cruzarlos. Lo que **no** sustituye y sigue vivo: el Excel
del entrenador (es de él), el keep escrito a mano (es lo que permite apuntar sucio y limpiar
dos días después) y los Google Forms, que siguen llenando las mismas pestañas que la app.

---

## 3. Usuarios y partes interesadas

### 3.1 Grupos de usuario

- **Nombre:** El atleta (hoy, el autor del proyecto: un solo usuario).
  **Rol:** Usuario único. Aporta los datos y los consume.
  **Objetivos:** Ver su estado de un vistazo; saber si la carga de la semana cuadra con su
  descanso; seguir su progresión y su peso; que apuntar los datos le cueste lo mínimo.
  **Contexto relevante:** Entra desde el móvil y desde el ordenador; a veces habla con el
  asistente conduciendo; rellena los formularios a ratos y con huecos de semanas.

- **Nombre:** El desarrollador (es la misma persona, en otro papel).
  **Rol:** Mantiene el sistema en dos equipos distintos, con agentes de Claude Code.
  **Objetivos:** Poder retomar el proyecto meses después sin redescubrir las decisiones;
  no romper lo que ya funciona; no publicar nada personal en un repositorio público.
  **Contexto relevante:** Dos máquinas, sincronizadas solo por git, y ficheros que no
  viajan por git.

Se distinguen los dos papeles porque buena parte de las reglas del proyecto (el idioma del
código, el `HANDOFF.md`, el semáforo de huecos) existen para el segundo, no para el primero.

### 3.2 Otras partes interesadas

- **El entrenador:** no usa el sistema ni sabe de él, pero su Excel es una entrada. Cómo
  nombre las pestañas y los ejercicios condiciona el parser.
- **Quien lea el repositorio:** desde el 2026-11-19 es público, y el `README.md` en inglés
  está escrito para que lo lean empresas. Eso convierte el repositorio en una parte
  interesada de verdad: lo que se escribe, se publica.

---

## 4. Capacidades del producto

### CAP-01: Estado diario (readiness, HRV, sueño)

- **Propósito:** Decir de un vistazo cómo está hoy, contra su propio normal.
- **Alcance:** Readiness 0-100 con bandas y umbrales; HRV coloreado por zona con rachas y
  "tu rango normal"; sueño contra un objetivo de 7,5 h, separando *tiempo en cama* de
  *tiempo dormido* (la diferencia es la latencia, y rellenar uno con el otro inflaría el
  sueño).
- **Estado:** Actual.

### CAP-02: Carga de entreno

- **Propósito:** Medir cuánto le está costando la semana, con una métrica que no engañe.
- **Alcance:** sRPE (RPE de sesión × nº de series, suma de 7 días) como métrica principal,
  con bandas de percentil sobre su propio histórico, y detalle de fatiga en tres vistas
  (básicos / accesorios / combinado). El tonelaje queda como secundario.
- **Estado:** Actual. Dos limitaciones vivas: sin RPE de sesión no hay carga (§9.2), y el
  ACWR y el panel de Correlaciones siguen usando el sRPE *por duración*, que es el frágil.

### CAP-03: Progresión de fuerza

- **Propósito:** Ver qué levanta cada semana en cada ejercicio, y cuándo bate un récord.
- **Alcance:** Peso del top set por semana y por ejercicio (no el e1RM: quiere ver lo que
  sube, la proyección va en otra vista); estrellas ★ de récord histórico; accesorios
  agrupados por patrón muscular con drill-down. Las variantes nunca se fusionan.
- **Estado:** Actual.

### CAP-04: Peso corporal

- **Propósito:** Saber hacia dónde va el peso y cuándo llegaría a su meta.
- **Alcance:** Ritmo en kg/semana sobre cuatro ventanas (4, 6, 12 pesadas e histórico),
  tres medias móviles, puntos coloreados contra la tendencia, y una estimación de llegada a
  la meta con los cuatro ritmos ponderados.
- **Estado:** Actual.

### CAP-05: Correlaciones entre estilo de vida y entreno

- **Propósito:** Contestar si una cosa va con la otra, sin que haya que mirar dos gráficos.
- **Alcance:** Ocho pares (Spearman, mínimo 14 datos), agrupados en estilo de vida y
  entreno, con etiqueta de fuerza por celda y una lectura en lenguaje llano **determinista**
  (plantilla, sin modelo de lenguaje). Una celda sin datos suficientes dice "n insuf" en vez
  de inventar.
- **Estado:** Actual.

### CAP-06: Asistente conversacional con memoria

- **Propósito:** Poder preguntar en vez de buscar, y que el asistente conozca su vida.
- **Alcance:** Chat con respuestas en streaming; memoria de dos tipos (hilo de conversación
  y hechos duraderos que él mismo decide guardar); parte de estado reconstruido en cada
  mensaje con la hora, el tiempo que hace, la etapa de entreno y cuánto hace que no hablan;
  herramientas de lectura (un día, un ejercicio, el panorama completo) y de UI (abrir un
  panel, resaltar). Un personaje con tono propio y con frenos: el prompt dedica más palabras
  a cuándo dejar de bromear que a bromear.
- **Estado:** Actual.

### CAP-07: Voz

- **Propósito:** Hablarle y que conteste en alto, sin tocar nada.
- **Alcance:** Síntesis con etiquetas de intención que el propio asistente escribe, con
  cadena de degradación de tres eslabones; escucha desde el navegador (con detector de voz
  propio, interrupción y espera a que termine la frase) y desde un proceso local que posee
  el micrófono; un orbe que es la interfaz en vez de una caja de chat.
- **Estado:** Actual, **con reservas**. En Android el reconocedor se reinicia solo y se come
  las primeras palabras (§9.2); el umbral del detector pensado para el coche está puesto de
  estimación, sin medir.

### CAP-08: Registro de datos y semáforo de huecos

- **Propósito:** Que apuntar cueste poco, y que se vea lo que falta.
- **Alcance:** Formularios propios (AM, PM y peso) servidos por una API HTTP, con ruedas
  para el dedo, upsert por fecha para poder corregir, borrado explícito por campo, y
  precarga del dolor de la sesión desde el keep. Semáforo que compara las pestañas origen
  con lo que debería haber y dice qué falta y de qué fuente. Se puede rellenar hablando.
  Incluye contestar a qué plan, bloque y semana corresponde una pestaña nueva del Excel.
- **Estado:** Actual.

### CAP-09: Que los datos se actualicen solos

- **Propósito:** Que el dashboard esté al día sin que nadie encienda un ordenador.
- **Alcance:** El pipeline corre por cron en la VM (a las 00:00 y cada hora de 06:00 a
  23:00); la memoria del asistente se respalda a diario a un bucket; el dashboard se alcanza
  desde el móvil por la red privada.
- **Estado:** Actual, **parcial**. Lo que falta no es la automatización: es que Intervals no
  trae el HRV salvo que alguien refresque su interfaz a mano, y con la máquina sola no hay
  quien pulse ese botón (§8.2).

### CAP-10: Avisos proactivos

- **Propósito:** Que el sistema hable primero cuando pase algo que merece saberse (un bajón
  sostenido de HRV, una sesión que se torció, una correlación nueva).
- **Alcance:** Sin definir. Las señales automáticas de que una sesión se torció ya existen y
  llegan al parte (series falladas, ejercicios no hechos, esfuerzo no valorado), pero nadie
  compara una sesión contra su línea base.
- **Estado:** Planificado. Es la "Fase 4" del roadmap antiguo.

### CAP-11: App móvil nativa

- **Propósito:** Usar los formularios y la voz desde el móvil como una app de verdad.
- **Alcance:** Expo / React Native, Android primero, reaprovechando entera la API de
  formularios y el cliente de chat. Hay que rehacer la voz, los gráficos y el orbe.
- **Estado:** Planificado, sin empezar. Decisiones cerradas en `docs/app_movil.md`.

---

## 5. Dominio y reglas de negocio

### 5.1 Conceptos

- **keep** — El log de entreno que el usuario escribe a mano, hoy en un documento de Drive.
  Notación propia, por líneas de serie. Es la fuente de las series, el volumen y los
  nombres de ejercicio tal y como él los apunta.
- **Plan / bloque / semana / sesión** — La estructura del programa de entreno. El plan y el
  bloque son números que el usuario escribe en el keep y **reinicia con cada plan**; la
  semana es el número final del título de la pestaña del Excel. La clave de cruce entre el
  keep y el plan lleva el plan, no solo el bloque.
- **Etapa** — El nombre con el que el entrenador bautiza un tramo del programa (Offseason,
  Build, Peaking…). No está en los números; se deduce, salvo el nombre, que es manual.
- **sRPE** — RPE de sesión × número de series, sumado sobre 7 días. La métrica de carga.
- **e1RM** — Máximo estimado a una repetición. Existe, pero nunca es la métrica principal
  de progresión.
- **Series duras** — Series con RIR ≤ 2 o RPE ≥ 8. La métrica de volumen por grupo muscular,
  porque cambiando de ejercicios el tonelaje no deja medir progresión.
- **Readiness** — Puntuación 0-100 derivada de las respuestas del formulario AM y del HRV.
- **Variante** — Una versión distinta del mismo movimiento (banca competición vs. banca 3 ct).
  Es un ejercicio **distinto**, siempre.
- **Semáforo de huecos** — El estado por fuente de qué datos faltan en los últimos días.
- **Parte de estado (briefing)** — El resumen de datos que se le da al asistente en cada
  mensaje. Corto a propósito; el completo se pide con una herramienta.

### 5.2 Reglas de negocio

- **BR-01 — Las variantes no se fusionan nunca.** Ver NC-004 de la constitución.
- **BR-02 — El peso muerto del usuario es el SUMO.** Es con el que compite: "peso muerto",
  "muerto", "deadlift", "dl" y "pm" resuelven al sumo; el convencional se pide por su nombre.
  Dicho por él el 2026-11-11.
- **BR-03 — Las escalas de los formularios no son 1-10.** Bipolares (sueño, sensación,
  ánimo, energía) 1-9 con 5 = normal; unipolares (estrés, molestias) 0-9 con 0 = nada;
  alcohol 0-27; RPE de sesión 0-10. Fuente: la pestaña "Léeme" de la hoja.
- **BR-04 — El alcohol del formulario AM es del día ANTERIOR.** El formulario se rellena al
  levantarse. La cafeína, en cambio, se apunta UNA vez, en el PM, el día que se toma.
- **BR-05 — Un ejercicio que no hizo no es un fallo.** `200x0@10` es un intento fallado (y
  pesa en la carga); `0x0` a secas es que no hizo el ejercicio (cero series, cero carga).
  `@?` y `RIR?` significan que no pudo valorar el esfuerzo: el peso y las repes son reales,
  pero esa serie no genera e1RM y no puede optar a un récord.
- **BR-06 — El volumen de un unilateral es el de UN lado.** Las repes de un rango se
  promedian. Contar los dos lados no sería más generoso, sería falso.
- **BR-07 — El calentamiento del plan no va al keep.** Desde una etapa concreta el Excel
  empieza cada día con una cabecera de calentamiento, y el usuario no apunta esos ejercicios:
  si contaran, los nombres se correrían un puesto.
- **BR-08 — El dolor de una sesión vive en dos sitios y solo uno es el bueno.** Lo escribe
  en el keep al acabar y más tarde copia el mismo párrafo al formulario PM. La fuente buena
  es la del formulario; la del keep solo cubre la ventana entre entrenar y rellenarlo, y
  nunca se le pasan las dos a la vez al asistente (las leería como dos episodios).
- **BR-09 — El RPE de sesión del PM es la señal fiable de "ese día entrenó".** Lo rellena
  cuando ha entrenado y lo deja vacío cuando no, independientemente de si ha volcado el keep.
- **BR-10 — Las bandas, percentiles y colores se calculan sobre TODO el histórico.** El
  rango seleccionado solo recorta lo que se dibuja; si no, "alto para él" cambiaría al pasar
  de 90 a 30 días, y una variante cambiaría de color al mover el rango.

---

## 6. Objetivos y criterios de éxito

- **Objetivo:** Que el estado del usuario se lea de un vistazo, sin interpretar.
  **Justificación:** Es el motivo del producto.
  **Criterio:** Los siete paneles están y cada métrica se compara con su propia referencia.
  **Medición:** Hecho (fase 1 cerrada).

- **Objetivo:** Que hablar con el asistente se parezca a hablar con alguien.
  **Justificación:** Un asistente con latencia de diez segundos no se usa.
  **Criterio:** ≤4-5 s hasta empezar a hablar, y cero huecos entre frases (criterio del
  usuario).
  **Medición:** Medido: 1,4 s con el proveedor en uso, contra 113 s del primer intento local.

- **Objetivo:** Que el asistente nunca contradiga a la pantalla.
  **Justificación:** Principio del usuario; una cifra distinta destruye la confianza en las
  demás.
  **Criterio:** Toda cifra visible está en el parte o en el panorama, y las que legítimamente
  difieren se dan las dos, diciendo cuál es cuál.
  **Medición:** `test_panorama.py` fija los umbrales; el resto es revisión.

- **Objetivo:** Que apuntar los datos cueste lo mínimo.
  **Justificación:** Es el cuello de botella real del sistema: lo que no se apunta, no se
  mide.
  **Criterio:** (decidido por el usuario el 2026-12-17) El **porcentaje de días en que
  `readiness` Y la carga salen calculados sin que él haya rellenado ningún formulario**. Se
  eligió ese criterio y no "cuánto tarda en rellenar un formulario" porque el fallo real no es
  que rellenarlo sea lento —los formularios están bien optimizados y él lo dice— sino que deja
  de hacerlo: lo que hay que medir es si el sistema sigue dando sus dos cifras principales
  cuando nadie apunta nada. **Objetivo: la cobertura que da la pulsera, ~97 %.**
  **Medición:** Línea base medida el 2026-12-17 sobre los últimos 28 días: **readiness 38 %,
  carga 14 %**. Para comparar: en los 60 días anteriores las dos estaban al 100 % y al 53 %, y
  la pulsera no se ha enterado de nada (HRV 93 %, FC de reposo 97 %, horas de sueño 97 %, sleep
  score 97 %, pasos 97 %). Los items que mueven este número son RM-21 (la carga) y RM-27
  (el readiness, la pieza que lo calcula tras decidirse la fórmula en RM-26). El techo de la
  carga se comprobó el 2026-12-17 y no lo pone el keep: ver A-05.

- **Objetivo:** Que el coste mensual sea despreciable.
  **Justificación:** Es una herramienta personal.
  **Criterio:** Del orden de $6-12/mes de API más ~3,65 USD/mes de IP, con el prepago de la
  voz como tope duro.
  **Medición:** Medido; la IPv4 es el único gasto evitable identificado, y evitarlo exige
  cambiar de proveedor de voz.

---

## 7. Alcance y límites

### 7.1 Dentro del alcance

Consolidar los datos de salud y entreno de **un** usuario; presentarlos en paneles;
contestar preguntas sobre ellos por texto y por voz; dejarle apuntar los datos que no vienen
de la pulsera; y avisar de lo que falta por apuntar.

### 7.2 Fuera del alcance

- **Multiusuario, autenticación y cuentas.** El sistema es monousuario hasta el tuétano: una
  hoja, un service account, la sesión del chat cableada, sin autenticación. Está dicho y
  decidido.
- **Comercializarlo.** Vender esto significa multiusuario con autenticación, almacenamiento
  por usuario (Sheets no sirve de base de datos multiusuario) y datos de salud, que en el
  RGPD son **categoría especial** (art. 9) con obligaciones propias. Es otro producto sobre
  las mismas ideas, no una fase más. Lo que sí se ha hecho es dejarlo encaminado: los
  formularios están detrás de una API HTTP limpia que consumen por igual el PC y el móvil.
- **Prescribir entrenamiento o dar consejo médico.** El sistema describe y correlaciona; el
  plan lo escribe un entrenador humano.
- **Sustituir el Excel del entrenador o los Google Forms.** Son entradas, se quedan.

### 7.3 Dependencias externas y fronteras de responsabilidad

| Externo | Qué aporta | Dónde está la frontera |
|---|---|---|
| Intervals.icu | HRV, sueño dormido, despertares, pasos | Suyos son los datos y cuándo llegan: con retraso de días, y solo si alguien refresca su interfaz. El proyecto reintenta y marca la antigüedad; no puede dispararlo. |
| Google Sheets / Drive / Forms | El hub de datos, el keep y el plan | El usuario y su entrenador editan a mano; el proyecto reescribe solo las pestañas derivadas. |
| Anthropic | El modelo que conversa | Las conversaciones de salud salen de la máquina: riesgo asumido explícitamente. |
| ElevenLabs | La voz | Única dependencia sin IPv6, lo que ata la VM a una IP de pago. |
| Groq | Las muletillas | Totalmente opcional: su catálogo caduca y el sistema degrada sin avisar al usuario. |
| Open-Meteo / Nominatim | El tiempo y la geocodificación | Sin clave; se usan con moderación y sin mandar datos de nadie. Falla a ratos desde la VM. |
| GCP + Tailscale | Dónde vive y cómo se llega | La capa gratuita se cuenta por cuenta de facturación, no por proyecto. |

---

## 8. Restricciones, asunciones y dependencias

### 8.1 Restricciones

- **Repositorio público** desde el 2026-11-19: nada personal en ficheros versionados
  (NC-001, NC-002). No hay una limpieza pendiente detrás.
- **Capa gratuita de GCP:** 1 GB de RAM (el build del frontend no cabe: se compila fuera),
  720 h de e2-micro y 30 GB de disco en TOTAL por cuenta de facturación, y 1 GB de egress al
  mes.
- **Dos equipos de desarrollo** sincronizados solo por git, con ficheros que no viajan por
  él.
- **Datos de salud:** aunque hoy no haya obligación de RGPD por ser monousuario y de uso
  personal, cualquier paso hacia terceros cae en el art. 9. Eso condiciona el límite de §7.2.
- **El plan y el keep los escriben personas**, no el sistema: el formato puede cambiar sin
  avisar y el parser tiene que fallar de forma visible cuando pase.

### 8.2 Asunciones y preguntas abiertas

- **A-01 — Cómo se cubren los espacios de trabajo de SDD en un repositorio sin ramas.**
  **RESUELTA el 2026-12-17**, por decisión del usuario: una rama `feature/NNN-slug` por
  feature, sin rama por tarea y sin worktrees; el commit de tarea nombra `F<NNN>/T<nn>` en el
  cuerpo. Escrita en `constitution.md` EP-001, con el porqué.

- **A-02 — Qué significa "que apuntar cueste poco", medible.** **RESUELTA el 2026-12-17**, por
  decisión del usuario: el porcentaje de días en que `readiness` Y la carga salen calculados
  sin que él haya rellenado ningún formulario. Criterio y línea base medida, en §6.

- **A-03 — Si el HRV puede llegar sin intervención manual.** Estado: en investigación desde
  el 2026-08-21. Impacto: sin resolverlo, CAP-09 queda a medias por mucho cron que haya. Lo
  demostrado es que el bucle de reintentos aguanta el rato que tarda la sincronización en
  aterrizar, no que la dispare. Siguiente paso: un día en que el usuario NO abra la app y
  comprobar si el pipeline ve el HRV.

- **A-04 — Si la Fase 3 del roadmap antiguo está cerrada.** Estado: sin verificar con el
  usuario. El cron lleva meses corriendo en la VM, pero `roadmap.md` y el `README.md` siguen
  listando "Fase 3 — Automatizar el pipeline" como pendiente. Asunción tomada aquí: CAP-09
  es "Actual, parcial", y lo que queda abierto es A-03, no la automatización.

- **A-05 — Hasta dónde puede llegar la cobertura de la carga sin formulario. VERIFICADA el
  2026-12-17, ya no es asunción.** El RPE que el Excel del entrenador trae en **92 sesiones** no
  lleva fecha (está indexado por plan, bloque, semana y sesión): la fecha se la pone el
  **keep**, así que si el keep se hubiera abandonado también, la carga no tendría dónde
  colgarse y el objetivo de §6 sería inalcanzable por ese lado. **Comprobado contra la hoja:
  desde el 15/11 hay 14 sesiones en `entreno_sesion`, las 14 con fecha, la última el
  2026-12-16.** El keep se sigue volcando con normalidad — lo que el usuario abandonó son los
  formularios, no su log de entreno—, así que el techo de la carga queda donde esté la
  cobertura del Excel (93 % en la última etapa), no limitado por el keep. Lo único que queda es
  medir la cobertura real al entregar RM-21, que es la comprobación de esa feature, no una
  asunción abierta.

- **A-06 — Si el panel enseña una serie de readiness o las dos. RESUELTA el 2026-12-17**, por
  decisión del usuario: **el nuevo grande y el viejo al lado**. El readiness de la pulsera manda
  la vista; el subjetivo se pinta en segundo plano o más tenue, para poder compararlos los días
  que haya los dos. Recogido en el item RM-27 del roadmap (la pieza `change` del split de
  RM-23).

### 8.3 Dependencias de negocio

El entrenador: si cambia de formato de Excel o de forma de nombrar los ejercicios, el
enrutado y el cruce de nombres se resienten, y la señal de que ha pasado es el semáforo en
ámbar, no un error.

---

## 9. Estado y dirección

### 9.1 Estado actual

En uso real y desplegado. El dashboard (CAP-01 a CAP-05) está terminado; el asistente
(CAP-06) está construido y usado a diario; la voz (CAP-07) funciona en escritorio y a
medias en Android; el registro de datos (CAP-08) está terminado y es lo último que se ha
tocado. Corre en una VM siempre encendida, con los datos actualizados por cron y con
respaldo diario de la memoria. 92 commits, siete scripts de prueba, sin CI.

### 9.2 Huecos y limitaciones conocidas

- **Sin RPE de sesión no hay carga.** El sRPE lo necesita, viene del formulario PM, y el
  usuario tarda días en rellenarlo (o semanas). Mientras falta, una sesión reciente y dura no
  entra en la ventana y el parte diría "carga baja" el día después de ella. Hoy está
  mitigado avisando explícitamente de los entrenos sin RPE, no resuelto.
- **Dos paneles enseñan "carga" con dos fórmulas distintas.** Correlaciones y el ACWR siguen
  sobre el sRPE por duración (que depende de una duración que Intervals a veces da a cero);
  el panel de Carga ya usa el de series. Son pocas líneas, pero recalcular el ACWR le mueve
  el número y el nuevo no será comparable con el que el usuario lleva viendo.
- **La voz en Android pierde palabras.** El reconocedor del sistema se reinicia solo (no
  respeta `continuous`), y cada reinicio deja un hueco sordo. Diagnóstico reciente, sin
  arreglar; la salida candidata se lleva por delante de una vez todos los problemas de
  Android acumulados.
- **El HRV depende de que alguien refresque la app de la pulsera** (A-03).
- **Histórico incompleto por diseño:** las fechas anteriores a que existiera el formulario
  PM no tienen RPE de sesión, y 12 filas de un plan antiguo no cruzan con el Excel por una
  notación que el parser no entiende. Decidido dejarlo como histórico.
- **`.env.example` no documenta todas las variables que el código lee** (`ELEVENLABS_*`,
  `KEEP_DOC_ID` y las del escuchador). Una máquina sin `KEEP_DOC_ID` se desincroniza sin dar
  error.
- **No hay CI ni comprobación estática en Python** (ver `constitution.md` §4).
- **La detección de anomalías de sesión sigue sin hacer**, aunque las señales ya existen.

### 9.3 Evolución prevista

Lo comprometido y ya decidido: la app móvil nativa (CAP-11), con las decisiones cerradas.
Lo propuesto pero sin diseñar: los avisos proactivos (CAP-10). Lo que está en el aire:
sustituir el proveedor de voz por uno con IPv6, que quitaría el único gasto que queda pero
cambia cómo se transmite la intención del tono (de una etiqueta dentro del texto a un campo
aparte); y mover los hechos de la memoria de SQLite a Markdown editable a mano, que el
usuario pidió.

El orden en que se hace todo eso está en `roadmap.md`, no aquí.

---

## 10. Referencias

- `README.md` — la carta de presentación, en inglés, con las cifras medidas.
- `HANDOFF.md` — el registro narrativo: qué se cerró cada sesión, por qué, y qué sigue
  abierto. Es largo y es la fuente de casi todo lo de aquí.
- `CLAUDE.md` — las reglas operativas para quien (o lo que) trabaje en el repositorio.
- `docs/app_movil.md` — las decisiones de la app móvil y el análisis de qué haría falta para
  comercializar (multiusuario, autenticación, RGPD art. 9).
- `docs/fase2_plan.md` — el plan aprobado del asistente.
- `docs/reconstruir_vm.md` — cómo se vuelve a montar la VM, con los comandos que se
  ejecutaron de verdad.
- `roadmap.md` (en la raíz) — el roadmap ANTIGUO, por fases. Queda como histórico; el vivo
  es `.sdd/roadmap.md`.

---

## 11. Mantenimiento

Este fichero se actualiza cuando cambie el propósito, los usuarios, las capacidades, los
límites, los conceptos del dominio o las reglas de negocio. Un cambio que afecte a una sola
feature se documenta en su especificación, no aquí.

### Fuente de verdad

- Este fichero: el contexto de producto.
- `constitution.md`: los principios, restricciones y prácticas de ingeniería.
- `stack.yaml`: las tecnologías y las herramientas.
- `architecture.md`: cómo está construido el sistema y su deuda técnica.
- `roadmap.md`: en qué orden crece.
- Las especificaciones de cada feature: el detalle de requisitos y criterios de aceptación.

Donde algo cambie, se actualiza su fuente, no una copia. Ni una capacidad planificada ni una
asunción sin verificar se presentan aquí como hechos.
