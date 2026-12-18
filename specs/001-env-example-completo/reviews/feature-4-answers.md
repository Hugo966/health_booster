# Respuestas a `feature-4.md`

La revisión de la feature (ronda 4, sobre `6e5b807`) dio **changes-required**: 4 bloqueantes y
4 menores. Los ocho se comprobaron contra el código y los ficheros **antes** de contestarlos.
**Ninguno se rechaza por falso: los ocho se aceptan.** Verify no arregla nada; lo aceptado sale
como fallo en `evidence/run-4.md` §4.

Tres de los ocho (R4-01, R4-03 y R4-07) son **hallazgos que esta ejecución de Verify no había
encontrado**, y uno de ellos (R4-01) **contradice directamente algo que la evidencia daba por
cierto**. Eso se dice aquí sin suavizarlo, porque es el dato que de verdad importa para la
decisión de cierre.

- **R4-01 (bloqueante): aceptado, y es el hallazgo más grave de la ronda.** Reproducido entero
  al contestarlo: `_preparar_muletillas()` llama a `_de_elevenlabs(frase)` **sin el argumento
  `rapido`** (`servidor_voz.py:270`), así que las pregrabadas se sintetizan con `MODELO_11` =
  `eleven_v3` —lo dice también el comentario del propio módulo, `:176-177`, «Se generan con v3
  … a propósito»— y por tanto `speed` **no se manda** (`:99-103`). El único punto del sistema
  que pide `rapido: true` es `voz.ts:1245`, dentro de `if (escrita)`, y `escrita` solo llega
  cuando el backend manda `muletilla_texto`, que exige `rapido.disponible()`
  (`main.py:331-337`), o sea `GROQ_API_KEY` **y** `GROQ_MODELO`. La plantilla entrega
  `GROQ_API_KEY=` vacía. **Conclusión: con los valores que la propia plantilla entrega,
  `ELEVENLABS_SPEED` no interviene en ningún audio.**
  La frase que la ronda 3 metió para arreglar R3-03 («solo la de las muletillas, que van por el
  modelo rápido») es por tanto falsa, y `evidence/run-4.md` §2.3 la certificó como «Cierto».
  **Ese error es de esta ejecución de Verify, no de la revisión**: el barrido siguió la cadena
  hasta `MODELO_RAPIDO` y se paró ahí, sin preguntar quién pide el modo rápido. Entra como
  **Fallo 6** y §2.3 queda corregida.
  De paso, la revisión deja al descubierto que `design.md@6:309` tiene el mismo defecto («Se
  usa Flash para las muletillas»); se acumula al Fallo 1.

- **R4-02 (bloqueante): aceptado.** Coincide con el **Fallo 2 de `evidence/run-4.md`**, que
  esta ejecución ya había encontrado y registrado antes de la revisión; la cadena que describe
  (`servidor_voz.py` → 500 → `voz.ts:1090` → `decirNavegador`) es la misma que la evidencia
  documenta, con una sola diferencia de forma: la revisión sitúa `import librosa` en `:132` y
  está en `:134`. La nota secundaria —que la variable va marcada `[!]` y describe dos escalones
  de degradación— se acepta como matiz y queda dentro del mismo fallo; no cambia su veredicto.

- **R4-03 (bloqueante): aceptado, hallazgo nuevo.** Verificado abriendo el fichero:
  `brief.md@2:234-241` conserva ASM-03 con «solo se ejecuta cuando el proveedor es `anthropic`.
  Con `ollama` no hace falta», **Estado: Confirmed**, y un «Default» que manda escribir en la
  plantilla «obligatoria **si** `JARVIS_PROVEEDOR=anthropic`». `requirements.md@5` §5 la marca
  **REFUTADA** y remite explícitamente al brief como fuente («están en el brief §7 y §8 y no se
  duplican aquí»), así que la fuente canónica de ASM-03 afirma hoy lo contrario del entregable
  y de AC-02.2. Es el mismo mecanismo que reinyectó el defecto en las rondas 2 y 3, un escalón
  más arriba: en las rondas anteriores se persiguió en `design.md` y en `plan.md` y nadie subió
  al brief. Verify no lo había visto. Entra como **Fallo 7**. **Toca un artefacto aprobado**,
  así que el arreglo necesita el visto bueno del dueño, como H-05 y H-06.

- **R4-04 (bloqueante): aceptado.** Es el **Fallo 1 de `evidence/run-4.md`**. La corrección de
  numeración que trae es cierta y se acepta: la fila de `ELEVENLABS_API_KEY` está en
  `design.md@6:306`, no en `:303` —la evidencia arrastraba el número del `blocked-by` de la
  ejecución 3, escrito sobre `design.md@5`, cuyo frontmatter tenía tres líneas menos—. La fila
  de `JARVIS_MULETILLAS` sí está en `:312`, como decía la evidencia. Corregido en §4.

- **R4-05 (menor): aceptado.** Es el **Fallo 3 de `evidence/run-4.md`**, con un añadido que se
  acepta: además de la plantilla, `design.md@6:290` califica la degradación de `KEEP_DOC_ID` de
  «**en silencio**», y esa misma fila lista `huecos.py` como una de sus lectoras. La evidencia
  solo señalaba la plantilla y decía que el diseño no afirmaba nada sobre avisos; eso era
  **inexacto por mi parte** y queda corregido en el Fallo 3. (La diferencia de líneas —la
  revisión cita `huecos.py:244-261` y la evidencia `:226-261`— es de encuadre: el bloque de la
  luz del keep empieza en `:226` y la rama concreta en `:245`. Ninguna de las dos es falsa.)

- **R4-06 (menor): aceptado.** Es el **Fallo 4 de `evidence/run-4.md`**, en sus dos mitades
  (los `upstream` atrasados y el `state.yaml` sin poner al día). La observación de que es la
  tercera ronda seguida con este hallazgo es cierta y pesa en la decisión de cierre.

- **R4-07 (menor): aceptado, hallazgo nuevo para la revisión y ya recogido aquí.**
  `.sdd/stack.yaml:418` sigue con los siete `test_*.py` de antes de la feature y sin
  `test_entorno.py`. Esta ejecución lo había detectado por su cuenta y está en §1 y en el
  Fallo 4 de `evidence/run-4.md`, así que no se añade nada: se confirma. Consecuencia real:
  quien corra la suite por el comando que declara el stack **no** corre la comprobación de
  REQ-07, que es justo lo que esta feature entrega para que no vuelva a caducar.

- **R4-08 (menor): aceptado en las dos cifras.**
  - «54 lecturas» → son **53**. El error estaba en contar a ojo las líneas de un `grep -n` en
    vez de sumar un `grep -c`; 53 es además lo que ya decían `decisions.md` H-09 y
    `feature-3.md`. **Ya corregido en `run-4.md` antes de recibir la revisión** (la revisión
    leyó la primera versión del fichero), y dicho en su §6.
  - «los 32 de la raíz» → `git ls-files '*.py'` desde la raíz devuelve **33**. Los 32 son los
    que el script *lee*, porque se salta a sí mismo. La frase mezclaba las dos cosas y se
    corrige.
  Las demás cifras que la revisión recontó (38 claves, 38 nombres, 19 antes, 19 nuevas, 6+24+8,
  11 vacías / 27 con valor, 5 `load_dotenv`, 0 `VITE_*` declaradas y 3 en comentarios, 2 claves
  en `.env.production`, 104 líneas, 14 commits, 10 de 10 en verde) **se reproducen todas**.

## Qué sale de aquí

`evidence/run-4.md` pasa a registrar **siete** fallos (los cinco que traía más el Fallo 6 de
R4-01 y el Fallo 7 de R4-03) y mantiene `result: fail`.

Esta es la cuarta ronda seguida con un bloqueante de la misma clase, **y la primera en la que
el defecto lo introdujo el arreglo de la ronda anterior**. El criterio de parada que el dueño
fijó en H-09 —el barrido por comportamiento— se ejecutó entero y aun así dejó pasar R4-01. Eso
es lo que hay que ponerle delante: no pide otra ronda igual, pide decidir con el dato.
