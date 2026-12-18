---
artifact: architecture
version: 1.1.0
status: active
owner: el autor del proyecto (desarrollador único)
---

# Arquitectura: Jarvis — Dashboard de bienestar y fuerza

> Cómo está construido el sistema: sus fronteras, sus componentes, cómo se hablan, por
> dónde pasan los datos y qué decisiones lo tienen con esta forma.
> Levantado en la fase ONBOARD de SDD (2026-12-17) leyendo el código, los scripts de
> despliegue y `HANDOFF.md`. Donde algo no se ha verificado, se dice.
>
> Repositorio público: aquí no hay credenciales, ni valores de salud, ni qué equipo de
> desarrollo es cuál.

---

## 1. Visión general

### 1.1 Resumen

Es un sistema de **tres tramos con una hoja de cálculo en medio**:

1. **Pipelines Python** que leen las fuentes (Intervals.icu, el plan del entrenador en
   Drive, el keep del usuario, los formularios) y **reescriben** las pestañas derivadas de
   una hoja de Google que hace de hub.
2. Un **backend FastAPI** que lee esa hoja en solo lectura (con caché), sirve el JSON al
   frontend, escribe los formularios cuando el usuario los manda, y aloja al asistente.
3. Una **SPA de React** que pide los datos una vez y calcula todos los paneles en el cliente.

Lo que define la arquitectura no es la pila, es la **dirección del flujo y el desacople por
la hoja**: los pipelines nunca hablan con el backend ni al revés, y la hoja es el único
punto de encuentro. Eso es lo que permite que el pipeline corra por cron, que el usuario
abra la hoja y corrija a mano, y que el backend se pueda reiniciar sin perder nada.

Alrededor hay dos servicios opcionales: el **servicio de voz** (solo en el portátil, que es
donde hay GPU) y un **escuchador local** que posee el micrófono. Ninguno de los dos es
necesario para que el sistema funcione.

### 1.2 Lo que condiciona el diseño

- **Un usuario, para siempre** (PR-008). No hay autenticación, ni cuentas, ni aislamiento
  por usuario, y eso está decidido.
- **Las fuentes las controlan otros.** El plan lo escribe un entrenador, el keep lo escribe
  una persona cansada, y la pulsera sube cuando quiere. El sistema tiene que tolerar formato
  sucio y datos que llegan tarde, y tiene que **hacer visible** cuando no los entiende.
- **Un número equivocado es peor que un error** (PR-001). Es el criterio que ha movido más
  decisiones de diseño que ningún requisito funcional.
- **1 GB de RAM y presupuesto cero.** El backend mide ~121 MB porque tiene que caber en una
  e2-micro compartida con otro proyecto; el frontend se compila fuera porque `npm run build`
  no cabe; no hay base de datos servidor porque la hoja ya estaba.
- **Latencia conversacional.** ≤4-5 s hasta oír la voz, y cero huecos. Es lo que obliga al
  streaming por frases, al enrutado con un modelo pequeño delante y a las muletillas.
- **Dos equipos de desarrollo** sincronizados por git, con estado fuera de git.

### 1.3 Estilo y patrones

- **Monolito modular por módulos planos**, sin capas ni inyección: el backend son 16 ficheros
  Python en un directorio, cada uno con una responsabilidad y sin jerarquía. Es deliberado
  (PR-008).
- **Pipeline de lotes + lectura cacheada**, desacoplados por la hoja.
- **Fuente única por concepto**: `formularios.ESQUEMA` para los campos, `sheets.TABS` para
  las pestañas, `entreno_pipeline.ALIAS` para los nombres de ejercicio,
  `personalidad.PERSONAJE`/`OPERACION` para el prompt. El patrón se repite: cuando una
  constante se duplicó, se produjo un número equivocado.
- **Cadenas de degradación** para todo lo externo (PR-004).
- **Herramientas del asistente partidas por quién las ejecuta**: las de lectura y escritura
  corren en el servidor; las de UI se devuelven al navegador como una lista de acciones. Una
  sola respuesta `{texto, acciones}`, así que un tour guiado no necesita maquinaria aparte.

---

## 2. Contexto y fronteras

### 2.1 Frontera del sistema

El sistema es dueño de: la consolidación de los datos, las pestañas **derivadas** de la hoja
(`derived_diario`, `entreno_sets`, `entreno_sesion`, `rm1`, `objetivo`), la API HTTP, el
cálculo de los paneles, el asistente y su memoria.

No es dueño de: la pulsera y lo que Intervals haga con sus datos; el Excel del plan; el
contenido del keep; las pestañas **origen** de los formularios (las llenan los Google Forms
y el usuario, y el pipeline no las toca nunca, NC-007); los modelos de lenguaje y de voz.

### 2.2 Actores y sistemas externos

| Nombre | Papel | Interacción | Frontera |
|---|---|---|---|
| El usuario | Único usuario y dueño de los datos | Navegador (y voz), Google Forms, el documento del keep | Suyo es el dato; del sistema, interpretarlo sin inventar |
| El entrenador | Escribe el plan | Ninguna: solo edita su Excel en Drive | Suyo el formato; del sistema, enrutar lo que pueda y avisar de lo que no |
| Intervals.icu | HRV, sueño, despertares, pasos | API REST desde el pipeline, con reintentos | Suyo cuándo llegan los datos. Campos a `None` = el reloj aún no subió, NO un fallo |
| Google Sheets | El hub | gspread: lectura (backend, SOLO lectura) y escritura (pipelines y formularios) | Escribir gasta cuota de LECTURA; no es una base de datos multiusuario |
| Google Drive / Docs | El keep y el plan | Descarga desde el pipeline | Google Docs convierte guiones en rayas y comillas en tipográficas: hay que normalizar al leer |
| Anthropic | Enrutado (modelo pequeño) y respuestas | HTTPS desde el backend | Las conversaciones salen de la máquina: riesgo asumido |
| Groq | Las muletillas | HTTP (API de OpenAI), con plazo duro | Su catálogo caduca; totalmente opcional |
| ElevenLabs | La voz | HTTPS desde el servicio de voz | Sin IPv6 |
| Open-Meteo / Nominatim | Tiempo y geocodificación | HTTP sin clave | Falla a ratos desde la VM; `User-Agent` con el nombre de la app y NUNCA datos de nadie |
| GCP / Tailscale | Dónde vive y cómo se llega | VM, buckets, red privada | Solo salen coordenadas hacia fuera |

### 2.3 Diagrama de contexto

```
   ┌── Pulsera ──► Intervals.icu ──┐
   │                               │            (cron, cada hora)
   │   Google Forms (AM/PM/peso) ──┤                  │
   │                               ├──► status_pipeline.py ──┐
   │   Documento del keep (Drive) ─┤    entreno_pipeline.py ─┤
   │   Excel del plan (Drive) ─────┘                         │
   │                                                         ▼
   │                                      Google Sheet "hub"  ──► (origen + derivadas)
   │                                                         │
   │                                         (gspread RO, caché 300 s)
   │                                                         ▼
   └──► Navegador (React SPA) ◄──── FastAPI :8099 ◄───────────┘
             │  ▲                        │
         audio│  │orbe                   ├──► Anthropic (enrutado + respuesta)
             ▼  │                        ├──► Groq (muletillas, opcional)
        Servicio de voz :8123            └──► Open-Meteo / Nominatim
             └──► ElevenLabs → XTTS local → voz del navegador
```

---

## 3. Componentes

### 3.1 Inventario

**`status_pipeline.py`** (raíz, ~31 KB)
- **Propósito:** consolidar salud + entreno en las pestañas derivadas.
- **Responsabilidades:** leer Intervals (con reintentos si falta el HRV de ayer), leer las
  pestañas origen de los formularios, llamar a `entreno_pipeline`, calcular readiness, sRPE,
  lags, tiempo en cama, eficiencia y latencia de sueño, la cafeína de ayer (desplazada por
  **fecha natural**, no por filas) y el ACWR; y reescribir `objetivo`, `entreno_sets`,
  `entreno_sesion`, `rm1` y `derived_diario`.
- **Interfaces:** CLI (`--since`); escribe en la hoja.
- **Estado:** Implementado.

**`entreno_pipeline.py`** (raíz, ~44 KB)
- **Propósito:** entender lo que el usuario escribe y cruzarlo con el plan.
- **Responsabilidades:** bajar y normalizar el keep; parsearlo a fila-serie; bajar el plan de
  Drive y enrutar cada pestaña a (plan, bloque, semana); resolver los nombres de ejercicio
  (`ALIAS`, exacta y ganada a mano); quitar el calentamiento; apuntar en `plan_pestanas` las
  pestañas que no supo enrutar.
- **Interfaces:** funciones que consume `status_pipeline`; CLI suelta que escribe un CSV.
- **Estado:** Implementado. Es el componente con más reglas de dominio del sistema.

**`dashboard/backend/`** (16 módulos, ~4.700 líneas)

| Módulo | Responsabilidad |
|---|---|
| `main.py` | La app FastAPI y todos los endpoints. Además, el hilo que mantiene calientes la caché de la hoja y la del tiempo. |
| `sheets.py` | Cliente gspread cacheado, **solo lectura**. `TABS` declara qué pestañas se leen. Un fallo sirve lo último bueno durante 30 s antes de reintentar. |
| `formularios.py` | `ESQUEMA` (la fuente única de campos, rangos y pasos), validación, sugerencias, precarga y el guardado por **upsert de fecha**. Es lo único del backend que ESCRIBE en la hoja. |
| `huecos.py` | El semáforo: qué falta por fuente en los últimos días, contra las pestañas ORIGEN. |
| `plan_pestanas.py` | Las pestañas del plan pendientes de enrutar y la sugerencia de plan/bloque/semana. |
| `briefing.py` | El parte de estado que se le da al asistente en cada mensaje. Corto a propósito. |
| `panorama.py` | "Todo lo que enseñan los paneles", ~460 tokens, solo bajo petición. |
| `personalidad.py` | El prompt, en dos constantes: `PERSONAJE` (quién es) y `OPERACION` (el manual). |
| `chat.py` | El turno de conversación: enrutado, herramientas, ejecución y streaming. |
| `proveedor.py` | Anthropic, Ollama y un proveedor falso tras una interfaz común. |
| `rapido.py` | El modelo rápido que escribe la muletilla. Cualquier fallo devuelve `None`. |
| `memoria.py` | SQLite: hilo de conversación, hechos duraderos y última visita. |
| `vocabulario.py` | Traduce lo que se dice en voz alta al nombre que está en la hoja (`difflib`, umbral 0,78). |
| `meteo.py` | El tiempo (ahora y las próximas 6 h). Devuelve `None` si falla. |
| `ajustes.py` | Clave/valor en la pestaña `ajustes` (hoy, la ubicación). Escribe todas las claves de una pasada. |
| `comparar.py` | Arnés para comparar modelos con el mismo guion. Herramienta de desarrollo. |

- **Estado:** Implementado.

**`dashboard/frontend/`** (React + TypeScript)
- **Propósito:** pintar los paneles y ser la interfaz de voz.
- **Responsabilidades:** `App.tsx` carga `/data` una vez, construye las series de cada panel
  y gobierna el rango, el hash-routing y el overlay de ampliar; cada componente de panel hace
  **sus propios cálculos** (percentiles, agregados, correlaciones); `lib/voz.ts` y
  `lib/vad.ts` llevan la escucha y la máquina de estados de la voz; `lib/acciones.ts`
  ejecuta lo que devuelve el asistente; `Presencia.tsx` es el orbe (Canvas 2D, sin
  librerías).
- **Estado:** Implementado.

**`dashboard/tts/servidor_voz.py`** (:8123)
- **Propósito:** convertir texto en audio.
- **Responsabilidades:** ElevenLabs, con XTTS local de respaldo cargado perezosamente, y
  filtrado de las etiquetas de intención para los motores que las leerían en alto.
- **Estado:** Implementado, **solo en el portátil** (hace falta GPU). `servidor.py` y
  `servidor_xtts.py` quedan como piezas sueltas de intentos anteriores.

**`dashboard/escucha/escucha.py`**
- **Propósito:** poseer el micrófono fuera del navegador (Chrome suspende la Web Speech API
  al dejar de ver la pestaña).
- **Estado:** Implementado, **sin mantener**: sigue con dos defectos conocidos y el usuario
  hoy usa el orbe del navegador.

**`respaldar_memoria.py`** — sube `jarvis.db` al bucket y **verifica** que llegó. Implementado.

**`desplegar.sh`** — empaqueta, sube por scp y reinicia el servicio; imprime el commit
desplegado. Implementado.

### 3.2 Relaciones

La dirección de dependencia es estricta y no se rompe:

```
frontend ──► backend ──► sheets ──► Google Sheet ◄── pipelines ──► fuentes externas
```

- **Los pipelines no importan nada del backend**, y el backend solo importa de los pipelines
  en dos sitios y para leer: `entreno_pipeline.nombre_etapa()` (desde `briefing.py`) y el
  parser del keep (desde `huecos.py` y `formularios.precarga`). Esos imports ajustan
  `sys.path` explícitamente y van arriba, **sin `try`**: un `except` ancho ahí hizo
  desaparecer el nombre de la etapa en silencio.
- **El frontend no habla con Google**, nunca. Solo con el backend.
- **El servicio de voz no sabe nada del backend**: el navegador es quien le manda el texto.
- `formularios.py` es el único módulo del backend con permiso de escritura en la hoja; los
  demás leen por `sheets.py`.

### 3.3 Diagrama de componentes

```
                    ┌─────────────── FastAPI :8099 ────────────────┐
  React SPA ───────►│ /data  /formulario/*  /ubicacion  /plan/*    │
   (Vite :5173)     │ /chat  /chat/stream  /chat/cancelar  /hilo   │
      │ ▲           └──┬────────┬────────┬────────┬───────┬────────┘
      │ │              │        │        │        │       │
      │ │        sheets.py  formularios  chat.py  memoria  meteo
      │ │         (RO,caché)  (upsert)      │    (SQLite)
      │ │              │        │           ├── briefing / panorama / personalidad
      │ │              └────┬───┘           ├── proveedor ──► Anthropic
      │ │                   ▼               └── rapido ─────► Groq
      │ │            Google Sheet "hub"
      │ │                   ▲
      │ │        status_pipeline + entreno_pipeline  (cron en la VM)
      │ │
      └─┴─ audio ──► servicio de voz :8123 ──► ElevenLabs → XTTS → navegador
```

---

## 4. Interacciones y flujos

### 4.1 Modelo de interacción

Tres mecanismos y nada más: **HTTP síncrono** (datos y formularios), **SSE** (la respuesta
del asistente, frase a frase) y **ejecución programada** (el cron del pipeline). Dentro del
proceso del backend hay dos hilos de fondo: el que mantiene calientes las cachés y el que
atiende cada petición.

No hay colas, ni workers, ni eventos. El acoplamiento entre el lote y la lectura lo resuelve
la hoja.

### 4.2 Flujos principales

**F-1 — Actualizar los datos**
- **Disparo:** el cron de la VM (00:00 y cada hora de 06:00 a 23:00) o `./run.sh`.
- **Participantes:** `status_pipeline`, `entreno_pipeline`, Intervals, Drive, la hoja.
- **Secuencia:** leer Intervals (reintentando si falta el HRV de ayer) → leer las pestañas
  origen → bajar y normalizar el keep → bajar el plan (27 peticiones, 58,5 s) → parsear y
  cruzar → consolidar → **reescribir de cero** las cinco pestañas derivadas.
- **Resultado:** la hoja refleja exactamente lo que el usuario tiene escrito ahora mismo.
- **Fallos:** si Intervals devuelve campos a `None`, no es un fallo: el reloj aún no subió, y
  reejecutar más tarde lo alinea. Una pestaña del plan que no se pueda enrutar se apunta a
  medias en `plan_pestanas` y la luz del semáforo se pone en ámbar ese mismo día.
- **Nota de diseño:** reparsear el keep ENTERO cada hora está medido y decidido: parsear
  cuesta 0,07 s y bajar el plan 58,5 s. Lo caro es hablar con Google. Y reescribir de cero es
  justo lo que permite apuntar sucio y limpiar dos días después, sin series fantasma.

**F-2 — Cargar el dashboard**
- **Disparo:** abrir la página.
- **Secuencia:** `GET /data` → `sheets.fetch_all()` (caché de 300 s) → un JSON con todas las
  pestañas → el frontend calcula cada panel en cliente.
- **Fallos:** una pestaña que falle al leerse sale como lista vacía y no rompe el resto. Tras
  un fallo se sirve lo último bueno durante 30 s antes de reintentar: reintentar en cada
  petición con la cuota agotada solo echaría leña al fuego.

**F-3 — Un turno de conversación**
- **Disparo:** `POST /chat/stream` (desde el navegador o desde el escuchador).
- **Secuencia:** se abre el turno (cancelable) → **enrutado** con el modelo pequeño sobre el
  mensaje SUELTO → si contesta él y la conversación NO está caliente, se cierra el turno ahí
  → si no, se monta el sistema (personaje + manual + parte de estado + memoria + hora) y se
  llama al modelo con las herramientas → las de backend se ejecutan en el servidor y su
  resultado se inyecta como **texto plano** en el hilo (no como bloques de resultado: cada
  proveedor los formatea distinto y ahí estaba la parte frágil) → el texto sale por SSE según
  se genera → el navegador manda **cada frase terminada** al servicio de voz → las
  herramientas de UI vuelven como lista de acciones.
- **Resultado:** `{texto, acciones}`, el mensaje guardado en el hilo, y audio.
- **Fallos:** el atajo del enrutado se descarta si la conversación está caliente (a mitad de
  un formulario produjo un "no tengo memoria de mensajes anteriores" siendo falso). Al
  cancelar se guarda lo ya emitido, marcado: no guardar nada le borraba la pregunta del hilo.
  Si la muletilla tarda más del plazo, se usa una pregrabada.

**F-4 — Guardar un formulario**
- **Disparo:** el panel de Formularios, o el asistente con `guardar_am` / `guardar_pm` /
  `guardar_peso`.
- **Secuencia:** validar contra `ESQUEMA` → localizar la fila de esa fecha → **upsert sobre
  la ÚLTIMA fila que coincida** (que es la que gana al consolidar) → devolver qué se guardó,
  qué se borró y cómo queda.
- **Reglas que gobiernan esto:** lo no enviado no se toca; el borrado viaja en una lista
  aparte y no crea la fila si no existe; una sugerencia de rueda no se guarda si no se toca,
  pero una **precarga** sí (porque no es una suposición: es una frase que él escribió sobre
  ese mismo día).
- **Fallos:** una zona de dolor desconocida se guardaba como celda vacía; ahora se ofrece la
  más parecida en vez de tragársela.

**F-5 — La primera vez que se abre la app**
- **Disparo:** no hay ubicación en la pestaña `ajustes`.
- **Secuencia:** la app pregunta la ubicación (dirección, ciudad o código postal) →
  Nominatim la resuelve → se guardan dos nombres: la dirección entera y una etiqueta corta,
  que es la que se enseña. Se puede cambiar después desde los ajustes.
- **Nota de diseño:** esto NO va en el `.env` a propósito: lo contesta quien USA la app, no
  quien la instala, y así vale desde el móvil, el portátil y la VM.

### 4.3 Diagramas de flujo

No hay diagramas de secuencia mantenidos. Las capturas de `docs/*.png` documentan la UI, no
los flujos.

---

## 5. Datos

### 5.1 Organización y propiedad

| Categoría | Dónde vive | Quién manda |
|---|---|---|
| Datos de salud declarados (AM/PM/peso) | Pestañas `wellness_am`, `wellness_pm`, `peso` | **Origen.** Los llenan los Forms y la app. El pipeline no las toca. |
| Log de entreno | El documento del keep en Drive (respaldo: `keep.txt`) | El usuario, a mano |
| Plan de entreno | El Excel del entrenador en Drive | El entrenador |
| Datos de la pulsera | Intervals.icu | Intervals |
| Derivados | `derived_diario`, `entreno_sets`, `entreno_sesion`, `rm1`, `objetivo` | **El pipeline**, que los reescribe enteros cada hora |
| Preguntas al usuario | `plan_pestanas` | A medias: el pipeline añade filas, el usuario las contesta |
| Ajustes | `ajustes` (clave/valor) | Quien usa la app |
| Conversación y hechos | `jarvis.db` (SQLite), **de cada máquina** | El asistente y el usuario. La que cuenta es la de la VM |

Hay **fechas duplicadas** en las pestañas origen de antes del upsert, así que la regla de
"gana la última fila que coincida" no es teórica.

### 5.2 Persistencia y acceso

- **Nadie accede a la hoja por su cuenta**: el backend va por `sheets.py` (lectura) y
  `formularios.py` / `ajustes.py` (escritura).
- **En la hoja, las fechas y las horas son valores NUMÉRICOS**, no texto: se ven bien por el
  formato de la columna. Por eso se escriben con `USER_ENTERED`. El texto libre va aparte con
  `RAW`, o una nota que empiece por `=` se convertiría en fórmula.
- **Escribir gasta cuota de lectura** (metadatos + leer la columna + escribir), así que las
  claves se escriben todas de una pasada: guardarlas de una en una saltaba el límite.
- `jarvis.db` no se borra nunca; hay un hilo huérfano de una sesión antigua del navegador que
  nadie ha migrado.

### 5.3 Flujos y transformaciones

El dato entra crudo (texto del keep, JSON de Intervals, filas de los Forms), se normaliza
(tipográficos del keep, alias de ejercicio, zonas de dolor, escalas), se agrega por serie →
sesión → día, y se escribe como derivado. **Las cuentas de presentación no están en el
backend**: los percentiles, los agregados por ejercicio, las medias móviles y las
correlaciones las hace el frontend sobre el histórico completo.

Eso tiene una consecuencia que hay que tener presente al tocar cualquier panel:
`panorama.py` y `briefing.py` **replican** esas cuentas para que el asistente vea lo mismo
(PR-003). Si se cambia una fórmula en un panel, hay que cambiarla también ahí.

### 5.4 Consistencia y ciclo de vida

- **Consistencia eventual, de una hora.** Entre que el usuario escribe algo y el dashboard lo
  refleja pasa hasta una hora (el cron) más cinco minutos (la caché). Se asume: el dato que
  se corrige no es urgente.
- **La caché se puede tirar a mano**: la herramienta `refrescar` del asistente existe
  exactamente para cuando el usuario le lleva la contraria con un número que tiene en
  pantalla, y está dicho en el prompt que la use **en vez de decir "puede ser"**.
- **Idempotencia:** los derivados se reescriben enteros, así que el pipeline es idempotente
  por construcción. El guardado de formularios es un upsert, también idempotente.
- **Retención:** no se borra nada. El bucket de respaldo está versionado y escribe siempre el
  mismo objeto, así que el histórico y la rotación salen gratis.

---

## 6. Aspectos transversales

### 6.1 Seguridad

- **No hay autenticación ni autorización.** Es monousuario y está decidido (PR-008). La única
  frontera de confianza es la **red**: el backend escucha en localhost y se llega desde fuera
  por la red privada de Tailscale, con HTTPS. Abrirlo a la wifi con `--host 0.0.0.0` se
  **descartó explícitamente**: expondría a cualquiera de la red unos endpoints que ESCRIBEN
  en los datos de salud.
- **El CORS está abierto.** Coherente con lo anterior, pero conviene saberlo.
- **Las credenciales van en el `.env` y en el JSON del service account**, ninguno versionado
  (NC-001), y en la VM el `.env` es `600` de su dueño. Al tocarlo hay que **reescribir el
  mismo inodo**, no `mv`: dejarlo de root deja al servicio sin claves.
- **El service account tiene permisos de hoja, no de máquina**, y la VM tiene scope
  `devstorage.read_only` (los scopes de la instancia mandan sobre el IAM).
- **Datos que salen fuera:** las conversaciones de salud van a Anthropic y el texto de las
  respuestas a ElevenLabs. Riesgo asumido y escrito. Hacia Open-Meteo solo salen unas
  coordenadas; a Nominatim, la dirección que el usuario teclea, con un `User-Agent` que
  identifica a la app y **nunca** a nadie.
- **Entradas no confiables:** el keep y el plan los escriben personas y el parser está hecho
  a prueba de fallos; el texto libre se escribe con `RAW` para que no se vuelva fórmula.

### 6.2 Errores y fallos

La regla es una y es la de PR-001: **nunca un valor en vez de un error**.

- Los `except` van acotados al error concreto. El caso de referencia: siendo ancho, un 429 de
  cuota se disfrazaba de "la pestaña no existe" e intentaba crear una pestaña que ya estaba,
  con lo que el log enseñaba el segundo error y no el de verdad.
- Los scripts verifican el **resultado**, no el código de salida.
- Lo que falta se propaga como ausencia y se marca con su antigüedad; `informe_frescura()`
  avisa de retraso por fuente, y el parte de estado lleva la antigüedad de cada métrica.
- Las series que el parser no entiende llevan **flag propio** y se distinguen entre sí: una
  serie cuyo esfuerzo no se pudo valorar no es lo mismo que un token basura, ni un intento
  fallado lo mismo que un ejercicio que no se hizo.
- Lo opcional degrada (PR-004); lo que no puede degradar, falla fuerte.

### 6.3 Observabilidad

Hay poca y es consciente:

- **`logs/backend.log`**, con rotación a 5 MB. Existe porque un fallo pasajero solo se puede
  diagnosticar si estabas mirando.
- **El semáforo de huecos** es la observabilidad que de verdad se mira, y es de DATOS, no de
  sistema: dice qué falta, de qué fuente, y distingue "falta volcar el keep" de "no ha
  entrenado". El consejo que da depende de dónde se haya leído el keep.
- **La traza de voz** (`?vozdebug=1`), en pantalla y copiable, porque en el móvil no hay
  consola. Se apaga con un botón del propio cuadro: en la app añadida a la pantalla de inicio
  no hay barra de direcciones donde escribir el parámetro, así que se podía encender sin
  poder apagar.
- **El uso de tokens por llamada**, para medir el coste.
- No hay métricas, ni trazas, ni alertas, ni correlación de peticiones.

### 6.4 Fiabilidad

- Cadenas de degradación en todo lo externo.
- Reintentos acotados contra Intervals, con espera, para cubrir el rato que tarda la
  sincronización en aterrizar.
- Caché con ventana de gracia tras un fallo de lectura.
- Hilo de fondo que mantiene calientes las cachés: Google Sheets en frío tarda ~6 s y el
  chat lee la hoja en cada mensaje; y el tiempo se pide desde ese hilo y no desde el turno
  porque desde la VM falla a ratos, y pedirlo en el turno le mete el plazo entero de espera a
  un mensaje.
- Respaldo diario de lo único que no se puede reconstruir (`jarvis.db`), a un bucket que
  sobrevive a la VM.
- **Sin snapshots de la VM, por decisión**: los datos no viven ahí, y rehacerla está escrito
  paso a paso.

### 6.5 Configuración y secretos

Todo por variables de entorno en un `.env` de la raíz, leído también por el backend. Tres
cosas que importan:

1. **El `.env` NO viaja con el despliegue** ni por git: cada máquina tiene el suyo, y una
   variable nueva que falte **no da error**.
2. Lo que se apaga vaciando su variable (las muletillas, el proveedor de voz rápido) se apaga
   sin tocar código.
3. Lo que contesta el USUARIO y no quien instala (la ubicación) **no va en el `.env`**: va en
   la pestaña `ajustes`, para que valga desde cualquier dispositivo.

### 6.6 Otros

- **Caché:** 300 s la hoja, 20 min el tiempo, 30 s la ventana de gracia tras un fallo. Y
  caché de prompt en el proveedor.
- **Concurrencia:** mínima y explícita. Un turno de chat por sesión, cancelable con un
  `Event`; dos hilos de fondo; ningún bloqueo compartido.
- **Accesibilidad / movimiento:** se respeta `prefers-reduced-motion`, y como Recharts anima
  con JS no basta la regla CSS: se apaga desde `lib/theme.ts`.
- **Táctil:** es un requisito de primera clase (EP-007), no una adaptación.

---

## 7. Ejecución y despliegue

### 7.1 Modelo de ejecución

Cuatro cosas que corren, y solo la primera es obligatoria:

1. **El backend** (uvicorn, un proceso), con sus dos hilos de fondo.
2. **El frontend**, que en producción son ficheros estáticos y en desarrollo es Vite.
3. **El pipeline**, por cron, fuera del proceso del backend.
4. **El servicio de voz y el escuchador**, procesos aparte, solo en el portátil.

El orden importa en desarrollo: `run.sh` pasa el pipeline **primero** y arranca el backend
**después**, para que no sirva caché vieja, y espera a que `/data` responda antes de levantar
el frontend.

### 7.2 Unidades de despliegue

| Unidad | Dónde | Cómo llega |
|---|---|---|
| Backend + pipelines | La VM, en `/opt/health_booster`, como servicio systemd | `desplegar.sh` (tar + scp + reinicio) |
| Frontend | La misma VM, servido estático | Se **compila fuera** y se sube el `dist/`: `npm run build` no cabe en 1 GB |
| Servicio de voz | Solo el portátil (necesita GPU) | A mano |
| Escuchador | Solo el portátil | A mano |

En la VM hay dos detalles que cuestan tiempo si no se saben: los ficheros son de un usuario
distinto del que entra por SSH, así que **todo necesita `sudo -u <dueño> -H`** (sin el `-H`,
git busca la configuración SSH en el home equivocado); y el puerto es el **8443** porque el
443 lo ocupa otro proyecto, mientras que el frontend pide rutas absolutas y colgarlo de un
subdirectorio lo rompería.

### 7.3 Entornos

Solo hay dos y la diferencia es real, no de configuración:

- **Portátil:** todo, voz local incluida, con GPU y con Ollama.
- **VM:** sin GPU, sin modelo local, sin voz local; a cambio siempre encendida y alcanzable
  desde el móvil. El `.env` es suyo y distinto.
- No hay staging, ni pruebas, ni nada entre medias.

---

## 8. Decisiones y compromisos

### 8.1 Decisiones clave

El proyecto **no tiene ADRs** (`docs/adr/` no existe todavía). Esto es un índice de las
decisiones que más condicionan la arquitectura; las nuevas se registrarán como ADR.

| Decisión | Contexto | Por qué | Alternativas | Consecuencias | Estado |
|---|---|---|---|---|---|
| La hoja de Google como hub | Los datos ya estaban ahí y el usuario los edita a mano | Desacopla el lote de la lectura y deja la corrección manual gratis | Una base de datos propia | Cuota de lectura al escribir; inservible para multiusuario; consistencia de una hora | Aceptada |
| sRPE en vez de tonelaje/ACWR para la carga | El tonelaje premia el volumen; el ACWR se pegaba a su techo de 4.0 por faltar duración | Métrica validada en ciencia del deporte y calculable con lo que hay | Tonelaje, ACWR | Depende del RPE de sesión, que el usuario a veces no rellena | Aceptada |
| Los cálculos de panel en el cliente | Todo cabe en un JSON y el frontend ya los necesitaba | Backend diminuto; cero endpoints por panel | Calcularlos en el backend | Las cuentas hay que **duplicarlas** en `panorama`/`briefing` para que el asistente no vea menos | Aceptada, con el coste medido |
| Modelo en la nube para conversar | El 3B local no llama a `recordar`, o sea que la memoria no funciona | Medido con el mismo guion contra tres modelos | Local (privado, gratis) | Las conversaciones de salud salen de casa | Aceptada |
| Voz en la nube con etiquetas inline | ≤4-5 s hasta hablar, y que se oiga la ironía | 1,4 s contra 6,3 s del mejor local | XTTS local, Qwen3-TTS | Única dependencia sin IPv6 → IPv4 de pago | Aceptada |
| Modelo pequeño enrutando delante | Un saludo no debe pagar el modelo caro | Medido | En paralelo (4× más lento: compiten en el mismo proceso) | Lo que contesta el atajo, el modelo grande NO lo ve: cualquier camino rápido nuevo tiene que pasar por la misma puerta | Aceptada |
| El micrófono fuera del navegador | Chrome suspende la Web Speech API al ocultar la pestaña | Un proceso propio no se suspende | Solo navegador | Un componente más que mantener, y hoy está sin mantener | Aceptada |
| Reparsear el keep entero cada hora | ¿Merece la pena un parseo incremental? | Medido: 0,07 s el parser, 58,5 s Google | Incremental con estado | Si molestan los 58 s, se toca la lectura del plan, no el parser | Aceptada |
| El prompt en dos constantes | Había crecido a nueve secciones, solo tres del personaje | Iterar el tono no debe arriesgar el manejo de herramientas | Un bloque único | Hay que recordar cuál toca | Aceptada |
| Deducir el enrutado de una etapa nueva | El entrenador bautiza como quiere y los números son del usuario | Es lo que ha pasado en las cinco etapas del histórico, **y si falla se ve** (ámbar el mismo día) | Darla de alta a mano siempre | Si no acaba en número no se adivina: lo pregunta el asistente | Aceptada |
| Una API HTTP para los formularios | El móvil y el PC necesitan lo mismo | Un solo sitio que valida y escribe | Que cada cliente hable con la hoja | Es lo que deja la app móvil casi gratis | Aceptada |

### 8.2 Restricciones arquitectónicas

- Monousuario, sin autenticación: está decidido y no se diseña contra ello.
- 1 GB de RAM, sin GPU y presupuesto cercano a cero en la VM.
- Google Sheets como almacén, con su cuota.
- Recharts: siete paneles con sus trampas ya pagadas (`stack.yaml`).
- Los formatos de entrada los deciden otros.

### 8.3 Compromisos y límites conocidos

- **Cálculos duplicados entre frontend y backend**, a propósito, para que el asistente no vea
  menos que la pantalla. El coste es que se pueden desincronizar; la red es
  `test_panorama.py` y la práctica EP-004.
- **El dolor de sesión está duplicado a propósito** en dos columnas, y nunca se pasan las dos
  a la vez.
- **Dos cifras de "carga de 7 días", las dos correctas** (una cierra la ventana hoy, la otra
  en el último entreno). Se decidió **no** igualarlas: se llevan las dos y se dice cuál es
  cuál.
- **El escuchador local está abandonado** mientras el usuario use el orbe.
- **`servidor.py` y `servidor_xtts.py`** son restos de intentos anteriores que siguen en el
  repositorio.
- **`roadmap.md` de la raíz y el `README.md`** siguen diciendo que la Fase 3 está pendiente
  cuando el cron lleva meses corriendo.

---

## 9. Estado y evolución

### 9.1 Arquitectura actual

Lo descrito arriba es lo que existe y está desplegado, verificado leyendo el código, los
scripts y la configuración de la VM documentada. **Lo que NO se ha verificado en esta
pasada:** que la VM esté hoy exactamente como `HANDOFF.md` §0-bis y `docs/reconstruir_vm.md`
la describen (no se ha entrado en ella), y el comportamiento en vivo de la voz en Android.

### 9.2 Huecos y deuda arquitectónica

- **Gap:** el ACWR y el panel de Correlaciones usan el sRPE **por duración** mientras el
  panel de Carga usa el de series.
  **Impacto:** dos paneles enseñan "carga" con dos fórmulas distintas; el de duración depende
  de una duración que a veces llega a cero. El comentario del propio heatmap dice que son por
  series, y no lo son.
  **Estado:** conocido desde el 2026-08-18, verificado el 2026-11-11, abierto. Son pocas
  líneas, pero recalcular el ACWR le mueve el número y el nuevo no será comparable con el
  que el usuario lleva viendo.
  **Referencia:** `status_pipeline.py` (cálculo del ACWR), `CorrelationHeatmap.tsx` (los
  pares).

- **Gap:** sin CI, sin lint y sin comprobador de tipos en Python.
  **Impacto:** nada obliga a pasar la suite antes de subir; depende de que alguien la lance.
  **Estado:** conocido. **El lanzador ya NO es parte de este hueco**: `probar.sh` lo cerró el
  2026-12-18 (RM-02) y pasa las nueve pruebas más el build en ~10 s. Lo que falta es CI,
  que es RM-07.

- ~~**Gap:** `.env.example` no documenta `ELEVENLABS_*`, `KEEP_DOC_ID` ni las variables del
  escuchador y del servicio de voz.~~
  **CERRADO el 2026-12-18** por F001 (RM-01): la plantilla declara las 38 que el código lee,
  y `test_entorno.py` falla si se añade una lectura sin documentarla.

- ~~**Gap:** `hrv_ayer` y `sueno_horas_ayer` se desplazan con `shift(1)` (por filas) en vez
  de por fecha natural, como sí se arregló para la cafeína.~~
  **CERRADO el 2026-12-18** (RM-03): el desplazamiento vive en `status_pipeline.de_ayer()` y
  lo usan las tres columnas. No queda ningún `shift(1)` en el pipeline.

- **Gap:** el reconocedor de Android se reinicia solo y se come las primeras palabras.
  **Impacto:** la voz en el móvil pierde palabras, que es justo donde más se usa.
  **Estado:** en investigación. Hay que **medirlo** antes de tocar nada: ya se falló dos
  veces adivinando la causa. La salida candidata (grabar el audio y transcribir con el
  proveedor que ya está pagado) se llevaría por delante de una vez todos los problemas de
  Android acumulados.

- **Gap:** el umbral del detector de voz pensado para el coche está puesto **de estimación**,
  no de medida.
  **Impacto:** o le interrumpe el ruido de la carretera, o no se le puede cortar. Ya pasaron
  las dos cosas.
  **Estado:** conocido; la medición la tiene que hacer el usuario, y los pasos están escritos.

- **Gap:** el escuchador local sigue con dos defectos conocidos y sin mantener.
  **Estado:** aparcado a propósito.

- **Gap:** sin detección de anomalías de sesión. Las señales llegan al parte, pero nadie
  compara una sesión contra la línea base.
  **Estado:** conocido; quedó pendiente de decidir el umbral.

### 9.3 Arquitectura prevista

- **Aprobado y sin implementar:** la app móvil nativa, que consume la misma API (los
  formularios y el cliente de chat se reaprovechan enteros; la voz, los gráficos y el orbe
  hay que rehacerlos).
- **Propuesto:** mover los hechos de la memoria de SQLite a Markdown editable a mano (el hilo
  se queda en SQLite); acotado a un módulo.
- **En el aire:** cambiar de proveedor de voz por uno con IPv6 para quitar el último gasto.
  No es solo cambiar la URL: lo que este proveedor tiene de propio es que la intención va
  **dentro del texto**, que es lo que encaja con que el asistente la escriba mientras genera;
  con los demás habría que extraerla y mandarla aparte. La forma de decidirlo es la misma con
  la que se eligió el modelo del chat: un arnés que sintetice las MISMAS frases con cada uno
  y las ponga una detrás de otra.
- **Nada de esto es arquitectura establecida.**

### 9.4 Invariantes

1. **La dirección del flujo no se invierte.** Los pipelines escriben la hoja; el backend la
   lee. Un pipeline no llama al backend, y el backend no llama a un pipeline (solo importa
   funciones puras de lectura, sin `try`).
2. **El frontend no habla con Google.** Solo con el backend.
3. **El pipeline no escribe en las pestañas de entrada** (NC-007).
4. **Una sola fuente por concepto**: campos y rangos en `formularios.ESQUEMA`, pestañas en
   `sheets.TABS`, nombres de ejercicio en `ALIAS`, prompt en `personalidad`.
5. **Lo que se ve en pantalla, el asistente lo puede ver** (PR-003).
6. **Toda dependencia externa tiene un camino de degradación** (PR-004).
7. **El origen manda sobre lo derivado, también cuando está vacío** (PR-002).

Se comprueban por revisión, salvo la 4 y la 5, que tienen pruebas parciales
(`test_formularios.py`, `test_panorama.py`).

---

## 10. El código

### 10.1 Estructura

```
/
├── status_pipeline.py        pipeline de salud + orquestación de la consolidación
├── entreno_pipeline.py       parser del keep y cruce con el plan (el dominio)
├── respaldar_memoria.py      respaldo de jarvis.db al bucket
├── run.sh / desplegar.sh     ejecutar en local / desplegar a la VM
├── test_*.py, test_vad.cjs   las comprobaciones, una por área
├── dashboard/
│   ├── backend/              16 módulos planos: API, datos, asistente
│   ├── frontend/src/
│   │   ├── App.tsx           raíz: carga /data, rango, rutas por hash, overlay
│   │   ├── components/       un fichero por panel, más orbe, chat, formularios, traza
│   │   └── lib/              api, chat, voz, vad, acciones, theme, stats, exercises
│   ├── tts/                  servicio de voz (solo portátil) + restos de intentos previos
│   └── escucha/              el escuchador local (sin mantener)
├── docs/                     documentación interna y capturas
└── .sdd/                     los ficheros fundacionales de SDD
```

### 10.2 Dónde vive cada componente

| Componente | Dónde |
|---|---|
| Consolidación de salud | `status_pipeline.py` |
| Dominio del entreno (parser, alias, enrutado de pestañas) | `entreno_pipeline.py` |
| API y endpoints | `dashboard/backend/main.py` |
| Lectura de la hoja | `dashboard/backend/sheets.py` |
| Escritura de formularios y fuente de campos | `dashboard/backend/formularios.py` |
| El asistente | `chat.py` + `personalidad.py` + `proveedor.py` + `memoria.py` |
| Lo que ve el asistente | `briefing.py` (corto) y `panorama.py` (completo) |
| Los paneles | `dashboard/frontend/src/components/*.tsx` |
| Las cuentas de los paneles | dentro de cada componente, más `lib/stats.ts` y `lib/exercises.ts` |
| La voz, en el navegador | `lib/voz.ts` + `lib/vad.ts` + `components/Presencia.tsx` |
| La voz, el servicio | `dashboard/tts/servidor_voz.py` |

**Discrepancias entre lo documentado y el código**, encontradas en esta pasada:

- El docstring de `status_pipeline.py` dice que el backend "NUNCA toca" las pestañas de
  formulario. Es cierto **para el pipeline**, pero el backend sí escribe en
  `wellness_am`/`wellness_pm`/`peso` desde `formularios.py`.
- El comentario del heatmap de correlaciones dice que sus pares de carga son por series, y
  usa los de duración.
- `roadmap.md` y el `README.md` dan la Fase 3 por pendiente cuando el cron corre.
- `HANDOFF.md` §0 está fechado antes de la mudanza de máquina y lo advierte, pero sigue
  siendo lo primero que se lee.

### 10.3 Puntos de entrada

| Entrada | Qué arranca |
|---|---|
| `./run.sh` | Pipeline → backend (:8099) → frontend (:5173), en ese orden |
| `status_pipeline.py` (CLI o cron) | Una pasada de consolidación |
| `entreno_pipeline.py <keep>` | El parser suelto, escribe un CSV |
| `GET /data` | El JSON de todas las pestañas |
| `POST /chat/stream` | Un turno de conversación (SSE) |
| `POST /formulario/{tipo}` | El guardado de un formulario |
| `POST /plan/enrutar` | La respuesta a una pestaña del plan pendiente |
| `POST /ubicacion` | La ubicación, la primera vez o al cambiarla |
| `servidor_voz.py` (:8123) | El servicio de voz |
| `escucha.py` | El escuchador local |

---

## 11. Referencias

- `HANDOFF.md` — el registro narrativo, con el porqué de casi todo lo de aquí. Secciones
  especialmente densas: §0-bis (la VM), §13 (la voz conversacional y sus perillas), §14 y §16
  (Android), §17 (el reconocedor que se reinicia), §19 (lo que el usuario escribe).
- `CLAUDE.md` — las reglas operativas, con la lista de "cosas que cuesta redescubrir".
- `docs/reconstruir_vm.md` — cómo se vuelve a montar la VM, con los comandos reales.
- `docs/app_movil.md` — la app móvil y el análisis de comercialización.
- `docs/fase2_plan.md` — el plan del asistente.
- `.sdd/constitution.md`, `.sdd/stack.yaml`, `.sdd/product.md`, `.sdd/roadmap.md`.
- `docs/adr/` — **no existe aún**. Se crea con el primer ADR.

---

## 12. Mantenimiento

Este fichero se actualiza cuando cambien las fronteras, los componentes principales, la
dirección de las dependencias, un flujo importante, la propiedad de los datos, un mecanismo
transversal, el despliegue, una decisión arquitectónica o un invariante. **No** hace falta
tocarlo porque se modifique código.

Tres cambios que SIEMPRE obligan a volver aquí: tocar una fórmula de panel (por el
duplicado con `panorama`/`briefing`), añadir una dependencia externa (por su cadena de
degradación) y tocar quién escribe en la hoja.

### Fuente de verdad

- Este fichero: el conocimiento arquitectónico duradero.
- `constitution.md`: principios, restricciones y prácticas.
- `stack.yaml`: las tecnologías y los comandos.
- `product.md`: el producto, sus usuarios, capacidades y reglas de negocio.
- Las especificaciones de cada feature: el detalle.
- `HANDOFF.md`: el histórico de cómo se llegó aquí; no es normativo.

Donde el código y este documento difieran, **manda el código** y la diferencia se reporta.
