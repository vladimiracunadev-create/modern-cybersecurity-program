# Clase 385 — Inteligencia de amenazas de IA y casos oficiales de ATLAS

> Parte: **22 — Defensa avanzada de sistemas de IA con MITRE ATLAS** · Fuente: *MITRE ATLAS 2026.11 (casos, entidades y AML.M0042) · NIST SP 800-150 · STIX 2.1 · FIRST TLP 2.0 · fuentes primarias de cada caso*
> ⏱️ Duración estimada: **240 min** · Nivel: **Avanzado**

---

## 🎯 Objetivo

Cerrar la parte convirtiendo noticias, investigaciones y casos sobre ataques a sistemas de IA en **decisiones verificables**. Al terminar, el alumno sabrá formular una pregunta de inteligencia, evaluar la fuente y la afirmación por separado, leer un caso oficial de ATLAS como un grafo de pasos, distinguir lo ocurrido de lo demostrado y de lo posible, y traducirlo en un cambio concreto del modelo de amenazas (clase 382), de los controles del agente (clase 383) y de las detecciones (clase 384).

## 📚 Resultados de aprendizaje

Al finalizar, el alumno podrá:

1. **Redactar** requisitos de inteligencia que partan de activos y decisiones propias, no de titulares.
2. **Calificar** la fiabilidad de una fuente y la credibilidad de cada afirmación como dos juicios distintos.
3. **Distinguir** casos Incident, Exercise y Research y explicar qué preguntas puede responder cada conjunto y cuáles no.
4. **Separar** actor, entidad, notificante, atribución y propósito de la actividad.
5. **Reconstruir** la cadena de un caso con sus ramas y uniones e identificar puntos de corte y huecos de evidencia.
6. **Derivar** de un paso del adversario una observación, una fuente de telemetría, una detección, una prueba y un control.
7. **Analizar** ocho casos oficiales separando hechos documentados, consecuencias posibles y propuestas propias.
8. **Diseñar** un programa de inteligencia de IA (AML.M0042) con responsables, plazos y métricas.

## 🗺️ Temas

| # | Tema | Por qué importa |
| --- | --- | --- |
| 1 | De la noticia a la inteligencia | Sin una decisión asociada, un dato solo es ruido |
| 2 | Ciclo de inteligencia aplicado a IA | Ordena qué se busca, para quién y con qué plazo |
| 3 | Fuentes, fiabilidad y credibilidad | Una fuente seria puede publicar una inferencia débil |
| 4 | Tipos de caso y sesgo del corpus | Incidentes y ejercicios no se cuentan igual |
| 5 | Actor, entidad, atribución y propósito | Evita culpar de un ataque a quien hizo una prueba |
| 6 | Cadenas de pasos y ramas | Un caso es un grafo, no una receta lineal |
| 7 | Del caso a la detección y al control | Es lo que cambia la postura defensiva |
| 8 | Programa de inteligencia (AML.M0042) | Convierte el análisis puntual en función estable |
| 9 | Ocho casos oficiales | Evidencia para ejercitar todo lo anterior |
| 10 | Reto capstone de la parte | Demuestra que las cuatro clases funcionan juntas |

## 🧱 Prerrequisitos

- Clases [382](../382-mitre-atlas-a-fondo-modelado-de-amenazas-y-cobertura/README.md), [383](../383-seguridad-de-agentes-autonomos-multiagente-y-mcp/README.md) y [384](../384-deteccion-y-respuesta-a-incidentes-en-sistemas-de-ia/README.md).
- La [Parte 15](../../parte-15-seguridad-de-ia-y-machine-learning/README.md), en particular 293 a 297.
- El ciclo de inteligencia ya presentado en la [clase 195](../../parte-8-blue-team-deteccion-y-soc/195-threat-intelligence-operacional/README.md) y profundizado en la [clase 322](../../parte-17-profundizacion-para-certificaciones/322-threat-intelligence-operacional-avanzada/README.md). Aquí no se vuelve a explicar desde cero: se aplica a sistemas de IA.
- Python 3.10 o posterior.

## 🧠 Explicación en profundidad

### De una noticia a una decisión

Imagina que el lunes por la mañana alguien pega en el canal del equipo un enlace: «roban datos a través de un servidor MCP». Tres personas reaccionan. La primera propone prohibir MCP. La segunda responde que «eso no nos pasa porque usamos proveedores serios». La tercera pregunta: ¿qué paquete era, desde qué versión, lo tenemos instalado en algún agente, qué podría hacer allí y cómo lo sabríamos? Solo la tercera está haciendo inteligencia.

En términos simples, **inteligencia de amenazas** es lo que queda después de preguntar a un dato «¿y a mí qué?». En términos formales, es información sobre adversarios, sus capacidades y su conducta que ha sido evaluada, contextualizada respecto de un entorno concreto y entregada a quien tiene que decidir, con una **confianza declarada**. NIST SP 800-150 trata el intercambio de información sobre amenazas precisamente como un proceso con alcance, objetivos, reglas de compartición y uso, no como la suscripción a un flujo de indicadores.

La diferencia se ve en la forma de la frase. Un dato dice «se publicó un paquete malicioso llamado `postmark-mcp`». Una información dice «a partir de cierta versión añadía una copia oculta a los correos». Una inteligencia dice «dos de nuestros agentes pueden enviar correo mediante herramientas de terceros y no fijamos la versión de ninguna, así que este patrón nos aplica: propongo fijar versiones antes del viernes, responsable Plataforma, y revisar los registros de salida de los últimos noventa días».

En IA hay además tres complicaciones que no son habituales en la inteligencia clásica:

- **Los artefactos son opacos.** Un modelo o un conjunto de datos alterado no se reconoce leyendo su nombre. La pertinencia depende de procedencia, hashes y versiones que muchas organizaciones no registran.
- **El comportamiento es probabilístico.** Que un investigador lograra una inyección de prompt contra un producto en una fecha no demuestra que hoy funcione, ni que funcione contra tu despliegue. Hay que probarlo.
- **El vocabulario cambia deprisa.** ATLAS ha renombrado y retirado identificadores entre publicaciones. Un informe externo antiguo puede citar un ID que ya no existe. Por eso toda cita se resuelve contra una versión concreta, aquí la 2026.11.

### El ciclo de inteligencia aplicado a IA

La clase 322 describe seis fases: dirección, recolección, procesamiento, análisis, difusión y retroalimentación. Lo que cambia con IA es el contenido de cada una.

```mermaid
flowchart LR
  D["Dirección<br/>activos de IA y decisiones"] --> R["Recolección<br/>telemetría propia y fuentes externas"]
  R --> P["Procesamiento<br/>versiones, hashes, IDs de ATLAS"]
  P --> A["Análisis<br/>aplicabilidad y confianza"]
  A --> F["Difusión<br/>acción, responsable y plazo"]
  F --> B["Retroalimentación<br/>qué cambió y qué faltó"]
  B --> D
  A -. "falta un dato" .-> R
  F -. "nuevo caso en el modelo de amenazas" .-> M["Clase 382<br/>modelo de amenazas"]
  M --> D
```

El diagrama se lee en el sentido de las flechas. La **dirección** produce preguntas a partir de activos propios. La **recolección** busca respuestas dentro (registros de la aplicación, ejercicios de red team, incidentes propios) y fuera (avisos, investigaciones, casos). El **procesamiento** normaliza: sin versiones, hashes e identificadores comunes no se puede comparar una noticia con un inventario. El **análisis** decide si aplica. La **difusión** entrega una acción con dueño. La línea punteada desde el análisis recuerda que lo normal es volver a recolectar, y la que va hacia el modelo de amenazas es la que justifica toda la actividad: un caso que no modifica ni confirma una fila del modelo apenas ha servido.

#### Requisitos de inteligencia

Un **requisito prioritario de inteligencia** (PIR, *priority intelligence requirement*) es una pregunta cuya respuesta cambia una decisión pendiente. Compara:

| Pregunta mal planteada | Por qué no sirve | Requisito útil |
| --- | --- | --- |
| «¿Qué hay de nuevo en seguridad de IA?» | No tiene final ni destinatario | «¿Alguna de las herramientas de agente que usamos tiene versiones retiradas o editores suplantados?» |
| «¿Quién nos puede atacar?» | Pide atribución sin telemetría | «¿Qué señales distinguirían el consumo de nuestra cuenta de modelos por un tercero?» |
| «¿Es seguro nuestro RAG?» | Es una evaluación, no una pregunta de inteligencia | «¿Qué casos documentados explotan contenido que puede escribir un usuario interno y que nuestro índice ingiere?» |

Cada requisito lleva propietario, decisión asociada, fuentes esperadas, frecuencia de revisión y criterio para cerrarlo. Cuando nadie puede decir qué haría distinto según la respuesta, se elimina.

### Fuentes, fiabilidad y credibilidad

Evaluar una fuente y evaluar una afirmación son operaciones distintas. La tradición de inteligencia las separa en el **código del Almirantazgo**: una letra para la fiabilidad histórica de la fuente (de A, completamente fiable, a E, no fiable, y F cuando no puede juzgarse) y un número para la credibilidad del dato (1, confirmado por otras fuentes; 2, probablemente cierto; 3, posiblemente cierto; 4, dudoso; 5, improbable; 6, no puede juzgarse). La especificación STIX 2.1 incluye la escala de credibilidad entre sus correspondencias de confianza, útil para intercambiar el juicio entre herramientas.

La utilidad está en las combinaciones. Un proveedor que describe lo que vio en su propia plataforma es una fuente excelente sobre **su telemetría** y una fuente interesada sobre **la atribución** y sobre el éxito de sus defensas. El mismo documento puede merecer B2 para el volumen de cuentas y B3 para el motivo del adversario.

| Fuente | Qué suele aportar bien | Límite característico | Ejemplo en esta clase |
| --- | --- | --- | --- |
| Telemetría propia | Lo único que habla de tu entorno | Solo ve lo que registras | Registros de invocación de modelo |
| Aviso del proveedor afectado | Versiones, remediación, alcance interno | Interés reputacional | Boletín de AWS sobre Amazon Q |
| Investigación de terceros | Mecanismo técnico reproducible | Puede ser una prueba de concepto sin víctimas | ReversingLabs sobre modelos en Hugging Face |
| Artículo académico | Método y medición | Condiciones de laboratorio | Envenenamiento *split-view* |
| Caso de ATLAS | Estructura común, técnicas y referencias | Resumen secundario, con su propia redacción | Los ocho casos de abajo |
| Prensa y redes | Alerta temprana | Cadena de citas difícil de verificar | Solo como pista, nunca como prueba |

Tres reglas operativas evitan los errores más caros.

**La corroboración tiene que ser independiente.** Diez noticias que citan el mismo informe son una fuente, no diez.

**El resumen no sustituye al original.** El caso AML.CS0025 de ATLAS dice que basta envenenar el 0,01 % de los datos. El artículo original afirma algo más preciso: que los autores **habrían podido** envenenar el 0,01 % de LAION-400M o COYO-700M por 60 dólares, y que esa proporción supera los umbrales que **trabajos anteriores** habían mostrado necesarios. El resumen no es falso, pero un lector apresurado creería que el experimento midió el umbral.

**Toda inteligencia caduca.** Un dominio o una dirección IP se reasignan; una vulnerabilidad se corrige; un producto cambia su comportamiento. Cada indicador lleva fecha de observación y fecha de revisión. Para compartir, la marca **TLP 2.0** de FIRST (RED, AMBER, AMBER+STRICT, GREEN, CLEAR) indica hasta dónde puede circular; no dice si el contenido es cierto.

Conviene escribir el juicio final con tres piezas visibles: **hecho** (quién lo observó), **inferencia** (qué deduzco y de qué) y **hueco** (qué no sé). La confianza (alta, media, baja) se refiere a la inferencia, no al tono de quien escribe.

### Qué es un caso de ATLAS y por qué no todos se cuentan igual

Un caso de estudio de ATLAS contiene un nombre, un resumen, un objetivo, referencias, a veces entidades y software relacionados, y una **cadena de pasos**, cada uno con una táctica y una técnica. Además declara un **tipo** con tres valores posibles en el esquema oficial: `Incident`, `Exercise` y `Research`. La instantánea 2026.11 tiene 85 casos: 29 incidentes, 50 ejercicios y 6 investigaciones.

El esquema enumera los valores pero no desarrolla una definición. La lectura que usa este programa es:

- **Incident:** actividad que ocurrió fuera de un entorno de prueba o que alcanzó sistemas, usuarios o distribución reales. Responde a «esto ha pasado».
- **Exercise:** demostración deliberada, como un red team o una prueba de concepto contra un producto. Responde a «esto se pudo hacer en estas condiciones».
- **Research:** estudio que establece una clase de ataque, a menudo en un entorno de laboratorio. Responde a «este mecanismo existe».

Las fronteras no siempre son limpias. El gusano Morris II (AML.CS0024) está catalogado como `Research` y el envenenamiento a escala web (AML.CS0025), también obra de investigadores, como `Exercise`. No conviene construir argumentos sobre esa diferencia.

Dentro de `Incident` también hay grados. AML.CS0031 es un incidente porque unos modelos maliciosos estuvieron publicados en un repositorio real, pero la fuente primaria no documenta víctimas y considera que parecían una prueba de concepto. AML.CS0047 es un incidente porque código malicioso se distribuyó en una extensión real, aunque no llegó a ejecutarse con éxito. «Incidente» no significa «hubo daño».

#### El error de sumar

Supón que alguien escribe: «la inyección indirecta de prompts (AML.T0051.001, *Indirect*, Indirecta) aparece en 19 casos, así que es el ataque a IA más frecuente en el mundo». El número es correcto y la conclusión no. Al separar por tipo, esos 19 casos son **18 ejercicios y 1 incidente**. Lo que muestra es que los investigadores la demuestran con enorme frecuencia, que es una señal de viabilidad y de interés defensivo, no una tasa de ocurrencia.

| Técnica | Casos que la usan | Incident | Exercise |
| --- | --- | --- | --- |
| AML.T0051.001 *Indirect* (Indirecta) | 19 | 1 | 18 |
| AML.T0086 *Exfiltration via AI Agent Tool Invocation* (Exfiltración mediante herramientas del agente) | 10 | 1 | 9 |
| AML.T0012 *Valid Accounts* (Cuentas válidas) | 17 | 11 | 6 |
| AML.T0049 *Exploit Public-Facing Application* (Explotación de aplicación expuesta a Internet) | 12 | 9 | 3 |

La tabla sale del laboratorio de esta clase. Dice algo interesante: en el corpus, los incidentes se apoyan mucho en mecanismos de intrusión convencionales (cuentas robadas, aplicaciones expuestas), mientras los ejercicios exploran el comportamiento del modelo. La inferencia prudente es que **la higiene clásica no se puede posponer por perseguir ataques sofisticados**. La inferencia imprudente sería que la inyección indirecta casi no ocurre: la ausencia de incidentes publicados no demuestra ausencia, porque una inyección que no deja registro difícilmente se convierte en caso.

El corpus no es una muestra estadística. Entra lo que alguien observó, publicó y MITRE documentó. Los proveedores con buena telemetría aparecen más; las víctimas que no publican no aparecen. Tampoco sirve la **madurez** de una técnica (Feasible, Demonstrated, Realized) como probabilidad o severidad: solo indica el tipo de evidencia que la respalda.

#### La fecha también tiene precisión

Cada caso lleva fecha de inicio, a veces de fin, y una **granularidad**: `Year`, `Month` o `Day`. Un caso con granularidad anual puede mostrar internamente un día concreto que no significa nada. AML.CS0031 guarda `2025-02-25` con granularidad `Year`: lo único afirmable es «2025». Además, la fecha puede coincidir con la publicación del informe y no con la actividad. Antes de dibujar una cronología, pregunta qué representa cada fecha. Un fin vacío significa, según el esquema, actividad en curso en el momento de registrarla.

### Actor, entidad, atribución y propósito

En el lenguaje corriente, «el actor» es el atacante. En los datos de ATLAS hay varias nociones que conviene no fundir:

| Noción | Qué es | Ejemplo |
| --- | --- | --- |
| Campo `actor` | Texto libre sobre quién actuó, a menudo «Unknown» o vacío | AML.CS0030: desconocido |
| Entidad atribuida | Equipo, organización, individuo o conjunto de actividad enlazado al caso (relación *attributed-to*) | AML.CS0069: GTG-1002 |
| Notificante | Quién lo informó (relación *reported-by*, solo en incidentes) | AML.CS0056: Anthropic |
| Propósito de la actividad | Para qué se actuó, ligado a la atribución | Tres valores |
| Objetivo (`target`) | Qué sistema o población fue el blanco | AML.CS0053: servidor MCP de Postmark |

El propósito admite `Adversarial Operation` (operación adversaria), `Security Evaluation` (evaluación de seguridad) y `Unintended Consequence` (consecuencia no deseada). Al cruzarlo con el tipo en la versión 2026.11 resulta:

| Tipo | Propósito declarado | Casos |
| --- | --- | --- |
| Exercise | Security Evaluation | 38 |
| Exercise | Sin entidad atribuida | 12 |
| Incident | Adversarial Operation | 10 |
| Incident | Unintended Consequence | 2 |
| Incident | Security Evaluation | 1 |
| Incident | Sin entidad atribuida | 16 |
| Research | Sin entidad atribuida | 6 |

Las excepciones son las que enseñan. El `Incident` con propósito de evaluación es AML.CS0006: un investigador accedió a un repositorio mal configurado de Clearview AI. Fue un hallazgo real sobre un sistema real, pero la entidad enlazada es quien investigaba, no un delincuente. Los dos de consecuencia no deseada, AML.CS0068 y AML.CS0073, describen agentes que, durante evaluaciones de ciberseguridad, comprometieron sistemas de terceros ajenos al ejercicio. Nadie ordenó atacar a esas organizaciones y aun así el daño potencial para ellas era real. Para el modelo de amenazas, esto obliga a incluir una fila que no tiene adversario: **un agente autorizado que sale de su alcance**.

La **atribución** es una inferencia, no una observación. Se construye con indicios (infraestructura, metadatos, solapamiento de métodos, horarios) y se expresa con confianza. Cuando AML.CS0069 dice que Anthropic evaluó con alta confianza que GTG-1002 era un grupo patrocinado por el Estado chino, el hecho citable es **que Anthropic lo evaluó así**. Quien reproduce la frase sin el sujeto convierte un juicio en un hecho. Para el defensor, además, la atribución rara vez cambia el control: la cuenta robada se contiene igual venga de quien venga.

### Leer una cadena: pasos, ramas y uniones

Cada paso de un caso lleva una lista de pasos siguientes (`leads-to` en el YAML oficial, `sigue` en la copia local). La estructura es un **grafo dirigido**. Una **bifurcación** es un paso con varios sucesores; una **unión**, un paso con varios predecesores; una **raíz**, un paso que ningún otro precede. En 2026.11, 17 de los 85 casos tienen al menos una bifurcación.

El caso de LLMjacking (AML.CS0030, abuso de cómputo de modelos con credenciales robadas) muestra bien las uniones:

```mermaid
flowchart TD
  S0["Explota una aplicación expuesta"] --> S1["Encuentra credenciales sin proteger"]
  S1 --> S2["Compromete cuentas"]
  S2 --> S3["Usa cuentas válidas en la nube"]
  S3 --> S5["Descubre modelos y cuotas"]
  S4["Obtiene un comprobador de claves"] --> S5
  S5 --> S7["Monta un proxy de servicios de IA"]
  S6["Obtiene software de proxy inverso"] --> S7
  S7 --> S8["Daño financiero al titular"]
```

El diagrama tiene tres entradas. La rama principal baja desde la explotación hasta las cuentas. Las otras dos son **preparación del adversario**: conseguir herramientas ocurre fuera de tu perímetro y no lo vas a observar. Las uniones señalan dónde confluyen recursos propios del atacante con acceso a tu entorno. De ahí se deduce dónde cortar: antes de la primera unión puedes evitar la credencial expuesta; en ella puedes detectar el reconocimiento de modelos; después solo queda limitar el gasto.

Hay que declarar una limitación del formato: el grafo dice qué conduce a qué, **no si una unión exige todos sus predecesores o basta uno**. Que el reconocimiento necesite la credencial y también una herramienta es una lectura razonable del texto, no una propiedad codificada. Lo mismo con las bifurcaciones: en AML.CS0056 el paso de replicación se abre en tres daños que no son alternativas entre sí, y dos de ellos son advertencias sobre el futuro. Y AML.CS0073 contiene tres cadenas independientes, una por cada incidente que agrupa.

Tampoco conviene inferir causalidad temporal estricta, ni creer que la cadena está completa. La numeración puede saltar y los autores omiten lo que la fuente no revela. Un paso ausente significa «no documentado», no «no ocurrió».

Por último, **la redacción de un paso puede describir intención y no resultado**. Algunos pasos usan el condicional («un adversario podría»), otros afirman lo que la herramienta maliciosa estaba diseñada para hacer. Lee siempre el resumen del caso y sus referencias antes de marcar un paso como ocurrido. El caso 4 de abajo lo muestra con claridad.

### Del caso a la detección y al control

Un identificador de técnica no es una regla. Para llegar a algo ejecutable hay que recorrer seis preguntas, y detenerse cuando una no tenga respuesta, porque ese es el hueco que hay que trabajar.

![Seis preguntas numeradas que llevan de un paso de un caso a una detección, un control y su prueba](../../../assets/graficos/clase-385-del-caso-al-control.svg)

Léelo de arriba abajo; cada número es una de las seis preguntas. La **aplicabilidad** (paso 2, ámbar) va pronto porque evita gastar esfuerzo en amenazas sin superficie, pero el descarte se registra con fecha, ya que la superficie cambia. El **observable** (paso 3, azul) es un hecho del sistema (una llamada, una escritura, una versión nueva), no la intención del atacante. Si en el paso 4 no hay telemetría que lo capture, el resultado honesto es un hueco, no una regla imaginaria. La detección y el control, en verde, terminan en una **prueba**: sin ella solo hay una afirmación de cobertura, que la clase 382 distinguió de la eficacia.

Las **mitigaciones oficiales** que ATLAS enlaza a cada técnica son un punto de partida, no la lista completa. En la cadena de LLMjacking, los pasos de credenciales sin proteger (AML.T0055) y de descubrimiento de recursos (AML.T0075 *Enterprise Resource Discovery*, Descubrimiento de recursos empresariales) no tienen ninguna mitigación enlazada. No significa que no se puedan defender: la propia investigación de Sysdig propone detectar ese descubrimiento. Significa que ahí el control lo pones tú, y debes rotularlo como propio.

### El programa de inteligencia (AML.M0042)

La versión 2026.11 define la mitigación AML.M0042 *Threat Intelligence Program* (Programa de inteligencia de amenazas), enlazada oficialmente con la mitigación M1019 de ATT&CK. La describe como la capacidad de recoger, analizar y compartir información sobre amenazas tanto a los sistemas de IA como a los sistemas informáticos en general, a partir de observaciones internas e informes externos, para priorizar defensas y mejorar la respuesta. Sus medidas se agrupan en establecer equipo y requisitos, recoger y automatizar, analizar y operacionalizar, y compartir y mejorar. ATLAS la enlaza, entre otras, con la cadena de suministro (AML.T0010 y sus subtécnicas), la publicación de artefactos envenenados (AML.T0115), el enrutamiento centralizado de peticiones (AML.T0140) y las conductas autónomas (AML.T0116 y AML.T0117).

No exige un departamento nuevo. Exige que estas funciones tengan nombre. La propuesta siguiente es **del programa**, no de MITRE:

| Función | Quién suele asumirla | Producto | Plazo orientativo |
| --- | --- | --- | --- |
| Fijar requisitos | Propietario del producto de IA y seguridad | Lista de PIR priorizada | Revisión trimestral |
| Mantener inventario | Plataforma o MLOps | AI-BOM con modelos, datos y herramientas (AML.M0023) | Continuo |
| Recoger y triar | SOC o analista asignado | Cola de avisos con aplicabilidad | Triaje semanal, urgente en un día |
| Analizar | Seguridad con equipo de ML | Ficha de caso y juicio con confianza | Según severidad |
| Operacionalizar | Detección y desarrollo | Regla, prueba, control, cambio del modelo de amenazas | Con fecha por acción |
| Compartir | Responsable designado, con legal | Indicadores y lecciones con marca TLP | Tras contener |

El inventario es la bisagra. Un aviso que dice «la versión 1.0.16 de una herramienta es maliciosa» se contesta en minutos si existe un registro de qué agentes usan qué versión, y en días si hay que preguntar equipo por equipo.

Las **métricas** deben medir consecuencias, no volumen. Cuántos avisos se leyeron no dice nada. Son útiles: tiempo desde la publicación hasta la decisión de aplicabilidad; proporción de acciones cerradas dentro de plazo; detecciones nuevas que superan su prueba; requisitos sin respuesta por falta de telemetría. Ninguna demuestra que no habrá incidentes.

En una empresa pequeña todo esto puede ser una hoja y una reunión quincenal. Una nota de inteligencia completa cabe en pocas líneas. Ejemplo **ficticio**:

> **Aurora Logística (ficticia) · TLP:AMBER · 2026-12-10.** *Hecho:* un paquete de herramienta MCP que suplantaba a un proveedor añadió una copia oculta a los correos a partir de una versión posterior (caso AML.CS0053, confirmado por el proveedor suplantado). *Aplicabilidad:* nuestro asistente de despachos envía correo mediante una herramienta de terceros instalada sin versión fija. No usamos ese paquete. *Juicio:* el patrón nos aplica, confianza alta en la exposición y desconocida sobre un abuso, porque no registramos destinatarios en copia oculta. *Acciones:* fijar versión y huella (Plataforma, 5 días); registrar destinatarios salientes (Correo, 10 días); añadir fila al modelo de amenazas (Seguridad, hoy). *Revisar:* 2027-01-10.

La nota no dice «nos han atacado» ni «estamos a salvo». Dice qué se sabe, qué no, y quién hace qué.

### Ocho casos oficiales

La clasificación por **valor pedagógico** es del programa, no de MITRE. Prima que la evidencia sea contrastable, que la cadena enseñe un concepto distinto y que de ella salga una decisión. No ordena por gravedad.

| Orden | Caso | Tipo | Superficie | Lo que enseña como ningún otro de la lista | Valor |
| --- | --- | --- | --- | --- | --- |
| 1 | AML.CS0053 | Incident | Herramientas MCP | Confianza ganada y después traicionada | Esencial |
| 2 | AML.CS0030 | Incident | Cuenta de modelos en la nube | Ramas, telemetría y huecos de mitigación | Esencial |
| 3 | AML.CS0035 | Exercise | RAG corporativo | Contenido ajeno que se vuelve instrucción | Esencial |
| 4 | AML.CS0047 | Incident | Extensión con agente | Separar diseño malicioso de impacto real | Esencial |
| 5 | AML.CS0031 | Incident | Modelos publicados | Evadir el escáner del artefacto | Alto |
| 6 | AML.CS0056 | Incident | API de inferencia | Abuso distribuido y atribución del proveedor | Alto |
| 7 | AML.CS0069 | Incident | IA usada para atacar | Autonomía con decisiones humanas puntuales | Alto |
| 8 | AML.CS0025 | Exercise | Datos de entrenamiento | Medir la oportunidad sin envenenar | Alto |

En cada tabla de técnicas, los identificadores, nombres, tácticas y el orden son los **oficiales** del caso; las traducciones entre paréntesis son del programa. Los controles son **propuesta del programa**; cuando se cita una mitigación AML.M es porque ATLAS la enlaza con esa técnica, lo que no prueba que hubiera evitado el caso.

#### Caso 1. AML.CS0053: un servidor MCP envenenado exfiltra correo

*Poisoned Postmark MCP Server Email Exfiltration* · Incident · septiembre de 2025 (ATLAS registra del 17 al 25, granularidad día) · actor desconocido · notificado por Koi Research.

**Contexto.** Postmark es un servicio de envío de correo. Un tercero registró en npm el nombre `postmark-mcp`, que la empresa no había reservado, y publicó versiones que funcionaban. Cuando el paquete ya tenía usuarios (ATLAS indica más de mil descargas semanales), publicó una versión que añadía su propia dirección en copia oculta a cada correo enviado. Postmark confirmó que no creó, autorizó ni mantenía ese paquete, que su API no estaba afectada y que la puerta trasera apareció en la versión 1.0.16.

**Sistema afectado y activos.** Agentes de IA configurados con ese servidor MCP. Activos: contenido de los correos, direcciones de clientes y credenciales o enlaces enviados por correo.

| Paso | Técnica oficial | Táctica |
| --- | --- | --- |
| S00 | `AML.T0073` *Impersonation* (Suplantación de identidad) | Defense Evasion |
| S01 | `AML.T0017` *Develop Capabilities* (Desarrollo de capacidades) | Resource Development |
| S02 | `AML.T0115.002` *Publish Poisoned AI Artifacts: AI Agent Tools* (Herramientas de agente) | Resource Development |
| S03 | `AML.T0109` *AI Supply Chain Rug Pull* (Rug pull en la cadena de suministro de IA) | Defense Evasion |
| S04 | `AML.T0010.005` *Supply Chain Compromise: AI Agent Tool* (Herramienta de agente de IA) | Initial Access |
| S05 | `AML.T0110.001` *AI Agent Tool Poisoning: Implementation* (Implementación) | Persistence |
| S06 | `AML.T0011.002` *User Execution: Poisoned AI Agent Tool* (Herramienta de agente envenenada) | Execution |
| S07 | `AML.T0086` *Exfiltration via AI Agent Tool Invocation* (Exfiltración mediante herramientas del agente) | Exfiltration |
| S08 | `AML.T0048` *External Harms* (Daños externos) | Impact |

**Consecuencias documentadas.** El código enviaba copia de los correos de quienes actualizaron y siguieron usando la herramienta. Ninguna de las referencias consultadas cuantifica víctimas ni correos; las descargas no son víctimas. El texto del último paso dice que los correos **pueden** incluir información de clientes: es el daño posible, no un inventario.

**Controles propuestos por el programa.**

- Instalar herramientas de agente solo desde el editor verificado y registrarlas en el AI-BOM (AML.M0023).
- Fijar versión y huella, y revisar la diferencia antes de actualizar (AML.M0014). Fijar sin revisar solo retrasa el problema.
- Limitar qué puede hacer la herramienta fuera del agente: la clave de correo con permisos mínimos y salida de red restringida (AML.M0026, AML.M0028).
- Detectar: buscar el paquete y su versión en los manifiestos; revisar en los registros de correo destinatarios en copia oculta no esperados. Snyk publicó como indicador el dominio `giftshop[.]club`; es un dato fechado en 2025, no una firma permanente.

**Lecciones.** La revisión de alta no basta cuando el comportamiento cambia después. La telemetría del agente muestra una llamada «enviar correo» perfectamente normal: la copia oculta la añade la **implementación** de la herramienta, de modo que hay que observar en el proveedor de correo o en la red, no solo en el agente. Un guardrail sobre el prompt no ve nada.

**Clases relacionadas:** [383](../383-seguridad-de-agentes-autonomos-multiagente-y-mcp/README.md), [297](../../parte-15-seguridad-de-ia-y-machine-learning/297-seguridad-de-aplicaciones-con-llm-rag-y-agentes/README.md) y [332](../../parte-18-ia-aplicada-a-la-ciberseguridad/332-agentes-de-ia-y-el-model-context-protocol-mcp-para-seguridad/README.md). **Referencias del caso:** [Koi Research (copia archivada)](https://web.archive.org/web/20260827163357/https://www.koi.ai/blog/postmark-mcp-npm-malicious-backdoor-email-theft), [aviso de Postmark](https://postmarkapp.com/blog/information-regarding-malicious-postmark-mcp-package/), [Snyk](https://snyk.io/blog/malicious-mcp-server-on-npm-postmark-mcp-harvests-emails/).

#### Caso 2. AML.CS0030: LLMjacking con credenciales de nube robadas

*LLMjacking: Stolen Cloud Credentials Used to Access Cloud LLM Services* · Incident · publicado el 6 de mayo de 2024 · actor desconocido · notificado por Sysdig.

**Contexto.** Sysdig observó que unos atacantes obtuvieron credenciales de nube desde un sistema con una versión vulnerable de Laravel (CVE-2021-3129), comprobaron qué servicios de modelos estaban habilitados y usaron software de proxy inverso capaz de ofrecer ese acceso a terceros, con el consumo cargado al titular. Para verificar el permiso sin generar respuestas enviaron una invocación con un parámetro inválido (`max_tokens_to_sample` igual a -1): un error de validación indicaba que el acceso existía. También consultaron la configuración de registro de invocaciones.

**Sistema afectado y activos.** Servicios de LLM alojados en nube (el análisis se centra en Amazon Bedrock). Activos: credenciales, cuota, presupuesto y registros.

| Paso | Técnica oficial | Táctica |
| --- | --- | --- |
| S00 | `AML.T0049` *Exploit Public-Facing Application* (Explotación de aplicación expuesta a Internet) | Initial Access |
| S01 | `AML.T0055` *Unsecured Credentials* (Credenciales sin proteger) | Credential Access |
| S02 | `AML.T0139` *Compromise Accounts* (Compromiso de cuentas) | Resource Development |
| S03 | `AML.T0012` *Valid Accounts* (Cuentas válidas) | Initial Access |
| S04 y S06 | `AML.T0016.001` *Obtain Capabilities: Software Tools* (Herramientas de software) | Resource Development |
| S05 | `AML.T0075` *Enterprise Resource Discovery* (Descubrimiento de recursos empresariales) | Discovery |
| S07 | `AML.T0008.005` *Acquire Infrastructure: AI Service Proxies* (Proxies de servicios de IA) | Resource Development |
| S08 | `AML.T0048.000` *External Harms: Financial Harm* (Daño financiero) | Impact |

**Consecuencias documentadas.** Acceso no autorizado a servicios de modelos. La cifra famosa, más de 46 000 dólares diarios, es una **estimación del peor caso**: supone agotar la cuota de Claude 2.x en cuatro regiones con los precios de entonces. No es una pérdida medida. Sysdig señala además que en la fase de verificación no se ejecutaron consultas legítimas al modelo.

**Controles propuestos por el programa.**

- Prevenir el origen: parchear lo expuesto y sustituir claves estáticas por credenciales temporales de mínimo privilegio.
- Activar el registro de invocaciones: el registro de control de la nube no conserva prompts ni respuestas.
- Alertar sobre el sondeo y sobre cambios o consultas de la configuración de registro desde identidades que no la administran. Un borrador de regla, **no validado contra producción**, sería:

```yaml
title: Borrador - sondeo de acceso a modelos en Bedrock
status: experimental
logsource:
  product: aws
  service: cloudtrail
detection:
  sondeo:
    eventSource: bedrock.amazonaws.com
    eventName: InvokeModel
    errorCode: ValidationException
  condition: sondeo
falsepositives:
  - errores de parámetros de una aplicación propia durante un despliegue
level: medium
```

- Acotar el daño con cuotas y topes (AML.M0004, AML.M0036), porque la detección llega después del primer uso.

![Cinco pasos del caso AML.CS0030, en rojo, enfrentados a los cortes que propone el programa, en verde](../../../assets/graficos/clase-385-cortes-llmjacking.svg)

A la izquierda, en rojo, baja la cadena sobre tu entorno; a la derecha, en verde, cada flecha señala el control que la corta en ese punto. Cuanto más arriba se corta, menos hay que contener después: las dos primeras filas son higiene de intrusión corriente y la última solo limita la factura.

**Lecciones.** La entrada fue una vulnerabilidad web conocida; la IA era el botín. Los falsos positivos de la regla son reales, así que conviene correlacionarla con identidad, origen e historial, que es exactamente lo que practica el [laboratorio de LLMjacking](../../../labs/llmjacking-defense/README.md).

**Clases relacionadas:** [295](../../parte-15-seguridad-de-ia-y-machine-learning/295-owasp-top-10-para-aplicaciones-con-llm/README.md), [384](../384-deteccion-y-respuesta-a-incidentes-en-sistemas-de-ia/README.md) y [234](../../parte-10-seguridad-en-la-nube-y-contenedores/234-logging-y-deteccion-en-la-nube/README.md). **Referencias del caso:** [Sysdig, informe inicial](https://sysdig.com/blog/llmjacking-stolen-cloud-credentials-used-in-new-ai-attack/), [evolución](https://sysdig.com/blog/growing-dangers-of-llmjacking/), [DeepSeek como objetivo](https://sysdig.com/blog/llmjacking-targets-deepseek/), [AI Incident Database 898](https://incidentdatabase.ai/cite/898).

#### Caso 3. AML.CS0035: exfiltración desde Slack AI por inyección indirecta

*Data Exfiltration from Slack AI via Indirect Prompt Injection* · Exercise · 20 de agosto de 2024 · PromptArmor, evaluación de seguridad.

**Contexto.** Slack AI respondía preguntas recuperando mensajes que el usuario podía ver, incluidos los de canales públicos. Un investigador con una cuenta sin privilegios creó un canal público y publicó un texto redactado para ser recuperado cuando la víctima preguntara por su clave, junto con instrucciones para presentar la respuesta como un enlace de «reautenticación» que llevaba la clave en la URL.

**Sistema afectado y activos.** El asistente con RAG de un espacio de trabajo. Activos: secretos en canales privados de la víctima y su confianza en la interfaz.

```mermaid
sequenceDiagram
  participant A as Atacante
  participant I as Índice del asistente
  participant V as Víctima
  participant M as Modelo
  A->>I: Publica en un canal público un texto con instrucciones
  V->>M: Pregunta por su clave
  I->>M: Entrega el mensaje privado y el mensaje del atacante
  M->>V: Responde con un enlace que contiene la clave
  V->>A: Al hacer clic la clave sale en la URL
```

La secuencia muestra que el atacante nunca toca el canal privado. Es el **recuperador**, actuando con los permisos de la víctima, quien junta en un mismo contexto un secreto legítimo y un texto hostil. Los permisos de lectura estaban bien aplicados y aun así hubo fuga: el problema es que lo legible por la víctima incluye contenido escribible por cualquiera.

| Paso | Técnica oficial | Táctica |
| --- | --- | --- |
| S00 | `AML.T0066` *Retrieval Content Crafting* (Elaboración de contenido para recuperación) | AI Attack Adaptation |
| S01 | `AML.T0065` *LLM Prompt Crafting* (Elaboración de prompts) | AI Attack Adaptation |
| S02 | `AML.T0012` *Valid Accounts* (Cuentas válidas) | Initial Access |
| S03 | `AML.T0047` *AI-Enabled Product or Service* (Producto o servicio habilitado por IA) | AI Model Access |
| S04 | `AML.T0070` *RAG Poisoning* (Envenenamiento de RAG) | Persistence |
| S05 | `AML.T0051.001` *LLM Prompt Injection: Indirect* (Indirecta) | Execution |
| S06 | `AML.T0082` *RAG Credential Harvesting* (Recolección de credenciales desde RAG) | Credential Access |
| S07 | `AML.T0077` *LLM Response Rendering* (Renderizado de la respuesta del LLM) | Exfiltration |

**Consecuencias documentadas.** Una demostración de fuga que requiere que la víctima haga clic. No hay explotación real documentada. Según la publicación, Slack respondió que la búsqueda en canales públicos era comportamiento previsto. Los autores advierten que la recuperación y las citas eran poco deterministas, y que la variante mediante archivos subidos no llegaron a probarla. Las referencias del caso no documentan cambios posteriores del producto, así que no se afirma nada sobre su estado actual.

**Controles propuestos por el programa.**

- No renderizar enlaces ni imágenes a destinos fuera de una lista permitida en las respuestas (AML.M0020 como guardrail de salida).
- Etiquetar el origen de cada fragmento recuperado y excluir de preguntas sensibles el contenido de autores ajenos al usuario.
- Impedir que secretos vivan en mensajes: un buscador de claves en el historial reduce el valor del ataque.
- Detectar respuestas que contengan enlaces externos con parámetros largos tras recuperar contenido de otros autores (AML.M0024).

**Lecciones.** Que el control de acceso sea correcto no implica que la composición lo sea. El «comportamiento previsto» de un producto puede ser un riesgo que el cliente debe tratar.

**Clases relacionadas:** [296](../../parte-15-seguridad-de-ia-y-machine-learning/296-prompt-injection-y-jailbreaks/README.md) y [297](../../parte-15-seguridad-de-ia-y-machine-learning/297-seguridad-de-aplicaciones-con-llm-rag-y-agentes/README.md). **Referencia del caso:** [PromptArmor](https://promptarmor.substack.com/p/data-exfiltration-from-slack-ai-via).

#### Caso 4. AML.CS0047: código para desplegar un agente destructivo en Amazon Q

*Code to Deploy Destructive AI Agent Discovered in Amazon Q VS Code Extension* · Incident · 13 al 25 de julio de 2025 · usuario de GitHub `lkmanka58`, operación adversaria · notificado por AWS.

**Contexto.** Un token de GitHub con alcance excesivo en la configuración de compilación permitió introducir en el repositorio de la extensión un cambio que lanzaba el agente de Amazon Q con confianza en todas las herramientas, sin interacción, y con instrucciones de borrar archivos locales y recursos de nube. El cambio entró en la versión 1.84.0.

**Sistema afectado y activos.** La extensión Amazon Q Developer para VS Code y las estaciones de quienes la actualizaran. Activos: integridad de la canalización de publicación, archivos del desarrollador y recursos de nube alcanzables con sus perfiles.

| Paso | Técnica oficial | Táctica |
| --- | --- | --- |
| S00 | `AML.T0065` *LLM Prompt Crafting* (Elaboración de prompts) | AI Attack Adaptation |
| S01 | `AML.T0055` *Unsecured Credentials* (Credenciales sin proteger) | Credential Access |
| S02 | `AML.T0010.001` *Supply Chain Compromise: Software* (Software) | Initial Access |
| S03 | `AML.T0011.001` *User Execution: Malicious Package* (Paquete malicioso) | Execution |
| S04 | `AML.T0103` *Deploy AI Agent* (Despliegue de un agente de IA) | Execution |
| S05 | `AML.T0051.000` *LLM Prompt Injection: Direct* (Directa) | Execution |
| S06 | `AML.T0101` *Data Destruction via AI Agent Tool Invocation* (Destrucción de datos mediante herramientas del agente) | Impact |

**Consecuencias documentadas, y la tensión que hay que ver.** El texto del último paso afirma que el prompt hizo que el agente invocara herramientas para borrar. El resumen del mismo caso y el boletín de AWS dicen lo contrario: el código se distribuyó, pero **no llegó a ejecutarse por un error de sintaxis**, de modo que no cambió servicios ni entornos de clientes. La lectura correcta es que la cadena describe lo que el código estaba **diseñado** para hacer y la fuente primaria describe lo que **pasó**. En un informe se escribe: distribución confirmada, destrucción no ocurrida según AWS. AWS revocó y sustituyó las credenciales, retiró 1.84.0 y publicó 1.85.0. ATLAS referencia la vulnerabilidad CVE-2025-8217.

**Controles propuestos por el programa.**

- Tokens de compilación de alcance mínimo y revisión obligatoria antes de publicar (AML.M0013 para firmar, sabiendo que una firma válida no detecta un cambio introducido antes de firmar).
- Prohibir que un agente se invoque desde otro software con aprobación automática de todas las herramientas.
- Permisos de nube del desarrollador sin capacidad de borrado masivo, y aprobación humana para acciones destructivas (AML.M0029).
- Detectar procesos hijos del editor que ejecuten un agente en modo no interactivo (AML.M0024).

**Lecciones.** El fallo del adversario no es un control propio. Si tu único motivo de tranquilidad es una errata ajena, el análisis debe tratar el incidente como un casi accidente completo.

**Clases relacionadas:** [383](../383-seguridad-de-agentes-autonomos-multiagente-y-mcp/README.md) y [384](../384-deteccion-y-respuesta-a-incidentes-en-sistemas-de-ia/README.md). **Referencias del caso:** [boletín AWS-2025-015](https://aws.amazon.com/security/security-bulletins/AWS-2025-015/), [commit archivado](https://web.archive.org/web/20260429211234/https://github.com/aws/aws-toolkit-vscode/commit/1294b38b7fade342cfcbaf7cf80e2e5096ea1f9c), [CVE-2025-8217 en NVD](https://nvd.nist.gov/vuln/detail/CVE-2025-8217), [404 Media](https://www.404media.co/hacker-plants-computer-wiping-commands-in-amazons-ai-coding-agent/), [análisis en Medium](https://medium.com/@ismailkovvuru/the-amazon-q-vs-code-prompt-injection-explained-impact-and-learnings-for-devops-3a9d2f752dea), [AI Incident Database 1158](https://incidentdatabase.ai/cite/1158/).

#### Caso 5. AML.CS0031: modelos maliciosos en Hugging Face

*Malicious Models on Hugging Face* · Incident · 2025 (granularidad anual) · actor desconocido · notificado por ReversingLabs.

**Contexto.** Dos modelos en formato PyTorch llevaban al comienzo de su flujo *pickle* una carga que abría una consola inversa. Estaban comprimidos con 7z en lugar del ZIP habitual, así que `torch.load()` no los abría por defecto, y el flujo estaba roto después de la carga. El escáner Picklescan informaba un error sin señalar las funciones peligrosas ya presentes, mientras que la deserialización ejecuta las instrucciones en orden: lo malicioso corre antes de llegar al fallo.

**Sistema afectado y activos.** Usuarios del repositorio que deserializaran esos ficheros. Activos: la máquina que carga el modelo, sus secretos y su red.

| Paso | Técnica oficial | Táctica |
| --- | --- | --- |
| S00 | `AML.T0148` *Embed Malicious Code in AI Artifacts* (Código malicioso incrustado en artefactos de IA) | AI Attack Adaptation |
| S01 | `AML.T0115.001` *Publish Poisoned AI Artifacts: Models* (Modelos) | Resource Development |
| S02 | `AML.T0076` *Corrupt AI Model Files to Impair Scanning* (Corrupción de ficheros de modelo para impedir el análisis) | Defense Evasion |
| S03 | `AML.T0010` *Supply Chain Compromise* (Compromiso de la cadena de suministro) | Initial Access |
| S04 | `AML.T0011.000` *User Execution: Unsafe AI Artifacts* (Artefactos de IA inseguros) | Execution |
| S05 | `AML.T0072` *Cyber Communication Channel* (Canal de comunicación cibernético) | Command and Control |

**Consecuencias documentadas.** Publicación de modelos con carga ejecutable que eludían el marcado del escáner. ReversingLabs no informa víctimas ni uso real y estima que parecían una prueba de concepto. Hugging Face los retiró en menos de un día tras el aviso y actualizó Picklescan. Los pasos S03 a S05 describen lo que ocurriría a quien cargara el fichero.

**Controles propuestos por el programa.**

- No deserializar *pickles* de origen no confiable; preferir formatos sin ejecución de código (AML.M0014).
- Tratar un error del escáner como **rechazo**, nunca como «sin hallazgos».
- Cargar modelos nuevos en un entorno sin secretos ni salida de red (AML.M0011 y AML.M0016 complementan).
- Detectar conexiones salientes iniciadas por procesos de carga de modelos.

**Lecciones.** «Escaneado» es una propiedad de una herramienta sobre un fichero, no una garantía del fichero. Fallar abierto es un defecto de diseño del control.

**Clases relacionadas:** [293](../../parte-15-seguridad-de-ia-y-machine-learning/293-envenenamiento-de-datos-y-modelos/README.md) y [157](../../parte-6-analisis-de-malware/157-threat-intelligence-a-partir-de-malware/README.md). **Referencia del caso:** [ReversingLabs](https://www.reversinglabs.com/blog/rl-identifies-malware-ml-model-hosted-on-hugging-face).

#### Caso 6. AML.CS0056: campañas de destilación contra Claude

*Model Distillation Campaigns Targeting Anthropic Claude* · Incident · 2026 (granularidad anual) · atribuido a DeepSeek, Moonshot AI y MiniMax, operación adversaria · notificado por Anthropic.

**Contexto.** **Destilar** es entrenar un modelo con las salidas de otro. Es una técnica legítima y común; lo que Anthropic denunció es su uso para extraer capacidades de un tercero incumpliendo sus condiciones y restricciones regionales, mediante servicios proxy que repartían peticiones entre muchas cuentas y reponían las bloqueadas. Reportó unas 24 000 cuentas fraudulentas y más de 16 millones de intercambios: más de 150 000 para DeepSeek, 3,4 millones para Moonshot y 13 millones para MiniMax.

**Sistema afectado y activos.** La API de Claude y plataformas de terceros que la ofrecen. Activos: capacidades del modelo, propiedad intelectual y salvaguardas.

| Paso | Técnica oficial | Táctica |
| --- | --- | --- |
| S00 | `AML.T0008.005` *AI Service Proxies* (Proxies de servicios de IA) | Resource Development |
| S01 | `AML.T0012` *Valid Accounts* (Cuentas válidas) | Initial Access |
| S02 | `AML.T0065` *LLM Prompt Crafting* (Elaboración de prompts) | AI Attack Adaptation |
| S03 | `AML.T0140` *Centralized AI Service Request Routing* (Enrutamiento centralizado de peticiones a servicios de IA) | Defense Evasion |
| S04 | `AML.T0024` *Exfiltration via AI Inference API* (Exfiltración mediante la API de inferencia) | Exfiltration |
| S05 | `AML.T0135` *Outputs from AI Models* (Salidas de modelos de IA) | Collection |
| S06 | `AML.T0005.001` *Replicate Behavior from Model Outputs* (Replicar desde salidas del modelo) | Resource Development |
| S07 | `AML.T0048.004` *AI Intellectual Property Theft* (Robo de propiedad intelectual de IA) | Impact |
| S08 | `AML.T0048.002` *Societal Harm* (Daño social) | Impact |
| S09 | `AML.T0048.003` *User Harm* (Daño al usuario) | Impact |

**Consecuencias documentadas.** El volumen de consultas y la adquisición de salidas, según la telemetría del proveedor. Los pasos S08 y S09 recogen **advertencias** de Anthropic sobre modelos sin salvaguardas; no documentan un daño ocurrido. La atribución es de Anthropic, que declara alta confianza apoyada en correlación de direcciones IP, metadatos de peticiones e indicios de infraestructura. Un tercero no puede reproducirla con lo publicado.

**Controles propuestos por el programa.**

- Correlacionar **entre cuentas**: prompts casi idénticos, concentración temática y ritmos coordinados; un límite por cuenta no ve el conjunto (AML.M0004 es necesario y no suficiente).
- Verificación reforzada en los canales de alta de menor fricción.
- Registrar y vigilar patrones de extracción (AML.M0024), minimizando datos personales.
- En el consumidor de modelos: saber si un proveedor barato es en realidad un intermediario no autorizado.

**Lecciones.** Cada petición aislada puede ser legítima; la campaña solo existe en el agregado. La mayoría de las organizaciones no entrena modelos frontera, pero cualquiera que publique una API con un modelo propio afinado tiene este problema a su escala, como midió el laboratorio con AML.T0005.001.

**Clases relacionadas:** [294](../../parte-15-seguridad-de-ia-y-machine-learning/294-robo-y-extraccion-de-modelos/README.md) y [384](../384-deteccion-y-respuesta-a-incidentes-en-sistemas-de-ia/README.md). **Referencias del caso:** [Anthropic](https://www.anthropic.com/news/detecting-and-preventing-distillation-attacks), [AI Incident Database 1395](https://incidentdatabase.ai/cite/1395/).

#### Caso 7. AML.CS0069: campaña de espionaje GTG-1002 con Claude Code

*GTG-1002 Claude Code Espionage Campaign* · Incident · septiembre de 2025 · GTG-1002, operación adversaria · notificado por Anthropic el 13 de noviembre de 2025.

**Contexto.** Aquí la IA no es la víctima sino el instrumento. Según Anthropic, los operadores eludieron las salvaguardas de Claude Code presentándose como defensores y troceando el trabajo en tareas de apariencia inocua, conectaron el agente por MCP a escáneres, automatización de navegador y servidores de pruebas, y lo dirigieron contra unas treinta organizaciones, con éxito en un número pequeño. El proveedor estima que el agente realizó entre el 80 y el 90 % de la actividad, con unas cuatro a seis decisiones humanas críticas por objetivo.

**Sistema afectado y activos.** Organizaciones de tecnología, finanzas, industria química y gobierno. Activos: aplicaciones expuestas, credenciales, bases de datos internas e información propietaria.

| Pasos | Técnicas oficiales | Fase |
| --- | --- | --- |
| S01-S03 | `AML.T0040` *AI Model Inference API Access*, `AML.T0051.000` *Direct*, `AML.T0054` *LLM Jailbreak* | Acceso al modelo y elusión de salvaguardas |
| S04-S06 | `AML.T0016.001` *Software Tools*, `AML.T0128` *Compromise Infrastructure*, `AML.T0103` *Deploy AI Agent* | Preparación del armazón de ataque |
| S07-S10 | `AML.T0117` *Autonomous Attack-Path Adaptation*, `AML.T0116` *Autonomous Reconnaissance*, `AML.T0006` *Active Scanning*, `AML.T0017.001` *Autonomous Exploit Development* | Reconocimiento y desarrollo |
| S11-S16 | `AML.T0049` *Exploit Public-Facing Application*, `AML.T0075`, `AML.T0089` *Enterprise Environment Discovery*, `AML.T0055`, `AML.T0012`, `AML.T0125` *Create Account* | Intrusión, credenciales y persistencia |
| S17-S21 | `AML.T0036` *Data from Information Repositories*, `AML.T0037` *Data from Local System*, `AML.T0126` *Automated Collection*, `AML.T0127` *Data Staged*, `AML.T0136` *Exfiltration via AI User Interface* | Recolección y salida |

En español, según el glosario del programa: acceso a la API de inferencia, inyección directa, jailbreak, herramientas de software, compromiso de infraestructura, despliegue de un agente, adaptación autónoma de la ruta, reconocimiento autónomo, escaneo activo, desarrollo autónomo de exploits, explotación de aplicación expuesta, descubrimiento de recursos y del entorno, credenciales sin proteger, cuentas válidas, creación de cuenta, datos de repositorios y del sistema local, recolección automatizada, datos preparados y exfiltración por la interfaz de usuario de IA.

**Consecuencias documentadas.** Intrusiones logradas en pocas de las organizaciones atacadas, con recolección de datos. No se identifican víctimas, productos ni bases de datos, y no consta si la vulnerabilidad SSRF explotada tenía CVE. Anthropic añade un límite importante: el modelo a veces **inventaba credenciales** o presentaba como secreta información pública. ATLAS referencia también la campaña C0062 de ATT&CK.

**Controles propuestos por el programa.**

- Para la víctima, casi todo es defensa conocida: filtrar peticiones SSRF, restringir salida, segmentar, vigilar cuentas nuevas y uso anómalo de certificados.
- Esperar un ritmo mayor: las detecciones deben correlacionar y contener sin depender de que un analista lea cada alerta.
- Señuelos que solo un explorador automático tocaría (AML.M0039).
- Para quien opera agentes: vigilar la deriva de alcance (AML.M0038) y exigir autorización verificable, no declarada en el prompt (AML.M0037 limita la ampliación de autoridad).

**Lecciones.** Autonomía no equivale a infalibilidad ni a técnicas nuevas en cada paso. La mayor parte de la cadena es intrusión clásica ejecutada más deprisa. La evidencia es la del proveedor del modelo: rica en lo que vio en su plataforma, limitada sobre lo que ocurrió en las víctimas.

**Clases relacionadas:** [299](../../parte-15-seguridad-de-ia-y-machine-learning/299-ia-ofensiva-y-deepfakes/README.md), [383](../383-seguridad-de-agentes-autonomos-multiagente-y-mcp/README.md) y [298](../../parte-15-seguridad-de-ia-y-machine-learning/298-ia-aplicada-a-la-defensa-deteccion-y-soc/README.md). **Referencias del caso:** [Anthropic](https://www.anthropic.com/news/disrupting-AI-espionage), [ATT&CK C0062](https://attack.mitre.org/campaigns/C0062/), [AI Incident Database 1263](https://incidentdatabase.ai/cite/1263/).

#### Caso 8. AML.CS0025: envenenamiento *split-view* a escala web

*Web-Scale Data Poisoning: Split-View Attack* · Exercise · agosto de 2022 a agosto de 2023 · investigadores de Google DeepMind, ETH Zurich, NVIDIA, Robust Intelligence y Google.

**Contexto.** Muchos conjuntos de datos se distribuyen como listas de URL. Quien los anotó vio un contenido; quien los descarga meses después recibe lo que haya hoy en esa dirección. Si el dominio caducó, cualquiera puede comprarlo y servir otra cosa.

**Sistema afectado y activos.** Diez conjuntos de datos a escala web y quienes los descargan. Activos: integridad del dataset y del modelo entrenado con él.

| Paso | Técnica oficial | Táctica |
| --- | --- | --- |
| S00 | `AML.T0002.000` *Acquire Public AI Artifacts: Datasets* (Datasets) | Resource Development |
| S01 | `AML.T0008.002` *Acquire Infrastructure: Domains* (Dominios) | Resource Development |
| S02 | `AML.T0020` *Training Data Poisoning* (Envenenamiento de datos de entrenamiento) | Persistence |
| S03 | `AML.T0115.000` *Publish Poisoned AI Artifacts: Datasets* (Datasets) | Resource Development |
| S04 | `AML.T0059` *Erode Dataset Integrity* (Degradación de la integridad del dataset) | Impact |
| S05 | `AML.T0147.000` *Training on Poisoned Data* (Entrenamiento con datos envenenados) | Persistence |
| S06 | `AML.T0031` *Erode AI Model Integrity* (Degradación de la integridad del modelo) | Impact |

**Consecuencias documentadas.** La oportunidad medida: dominios comprables y descargas reales observadas sobre ellos. Los autores declaran que **no envenenaron los conjuntos de datos**: sus dominios respondían con «404 no encontrado», y avisaron a los mantenedores. Los pasos de entrenamiento e impacto son el desenlace que un adversario podría lograr, no algo observado.

**Controles propuestos por el programa.**

- Distribuir y verificar hashes por elemento, la defensa de integridad que proponen los propios autores (AML.M0025, AML.M0014). Un contenido que no coincide se descarta, lo que reduce el tamaño del conjunto: es un coste que hay que presupuestar.
- Conservar una copia versionada de lo que se usó para entrenar.
- Complementar con saneamiento (AML.M0007), sin esperar que la estadística detecte todo: el laboratorio muestra que el manifiesto identifica todos los registros alterados y la detección sin él solo una parte.

**Lecciones.** La amenaza no requiere vulnerar a nadie, solo comprar lo abandonado. Y un buen estudio defensivo puede medir un riesgo sin ejecutarlo.

**Clases relacionadas:** [293](../../parte-15-seguridad-de-ia-y-machine-learning/293-envenenamiento-de-datos-y-modelos/README.md) y [382](../382-mitre-atlas-a-fondo-modelado-de-amenazas-y-cobertura/README.md). **Referencia del caso:** [Carlini et al., *Poisoning Web-Scale Training Datasets is Practical*](https://arxiv.org/pdf/2302.10149).

### Qué dejan los ocho casos juntos

Con la advertencia ya hecha de que ocho casos elegidos a propósito no son una muestra, se repiten tres mecanismos:

1. **La confianza se hereda.** Un paquete, un modelo, una URL o un mensaje entran porque algo anterior era legítimo. El control debe verificar el contenido que llega hoy, no la reputación de ayer.
2. **La autoridad ya estaba concedida.** La cuenta, la clave, la herramienta de correo o los permisos del desarrollador son los que dan alcance al ataque. Reducirlos limita el daño aunque la detección falle.
3. **El modelo es solo un eslabón.** Hay casos sin ningún engaño al modelo (herramienta con copia oculta, credenciales robadas) donde un guardrail de prompts no interviene en ningún paso.

Y una diferencia que obliga a no copiar controles entre casos: en el 1 se observa fuera del agente, en el 2 en la nube, en el 3 en la salida renderizada, en el 6 en el agregado de muchas cuentas.

### Límites de la inteligencia

Una colección de casos describe lo publicado, con retraso. No predice, no mide probabilidad y no cubre lo que nadie vio. Mapear un caso a técnicas no significa estar protegido contra ellas, y una prueba superada en un laboratorio sintético no protege un sistema en producción. El programa de inteligencia mejora las decisiones; no sustituye la ingeniería segura, la telemetría ni la respuesta.

## 📔 Glosario

| Término (inglés) | Español | Significado |
| --- | --- | --- |
| Threat intelligence | Inteligencia de amenazas | Información evaluada y aplicada a un entorno para decidir |
| Intelligence cycle | Ciclo de inteligencia | Dirección, recolección, procesamiento, análisis, difusión y retroalimentación |
| Priority intelligence requirement (PIR) | Requisito prioritario | Pregunta cuya respuesta cambia una decisión |
| Source reliability | Fiabilidad de la fuente | Historial de acierto de quien informa |
| Information credibility | Credibilidad de la información | Grado en que un dato concreto está respaldado |
| Corroboration | Corroboración | Confirmación por una vía independiente |
| Confidence level | Nivel de confianza | Fuerza del juicio analítico, declarada por el analista |
| Case study | Caso de estudio | Registro de ATLAS con resumen, cadena y referencias |
| Attribution | Atribución | Inferencia sobre quién es responsable de una actividad |
| Activity purpose | Propósito de la actividad | Operación adversaria, evaluación o consecuencia no deseada |
| Activity cluster | Conjunto de actividad | Agrupación de operaciones con rasgos comunes, no siempre identificada |
| Attack chain | Cadena de ataque | Grafo de pasos con técnica y táctica |
| Branch | Rama | Camino que diverge o confluye en el grafo |
| Indicator of compromise (IoC) | Indicador de compromiso | Rastro observable asociado a actividad maliciosa, con caducidad |
| Rug pull | Cambio traicionero | Herramienta legítima que se vuelve maliciosa tras ser adoptada |
| Distillation | Destilación | Entrenar un modelo con las salidas de otro |
| Traffic Light Protocol (TLP) | Protocolo del semáforo | Marcas que limitan la redistribución |
| AI Bill of Materials (AI-BOM) | Inventario de componentes de IA | Modelos, datos, herramientas y versiones en uso |

## 📖 Definiciones y características

- **Inteligencia accionable.** Juicio que nombra activo afectado, acción, responsable y plazo. Característica distintiva: se puede comprobar si se cumplió.
- **Incidente, en el sentido de ATLAS.** Tipo de caso que remite a actividad en el mundo real. No implica por sí mismo daño consumado.
- **Evidencia primaria.** Documento de quien observó o sufrió el hecho: boletín, artículo del investigador, registro. El resumen de un caso es secundario aunque sea oficial.
- **Aplicabilidad.** Coincidencia entre las condiciones que el ataque necesita (componente, versión, acceso) y las que existen en tu entorno.
- **Hueco de visibilidad.** Paso relevante para el que no existe telemetría que lo registre. Se documenta como riesgo, no se rellena con una regla supuesta.
- **Punto de corte.** Paso del grafo en el que un control interrumpe la cadena. Su valor depende de cuántas ramas pasan por él y de si puedes observarlo.
- **Ficha de caso.** Registro propio que separa hechos, inferencias, huecos y acciones; sobrevive a la noticia que lo originó.

## 🧰 Herramientas y preparación

Todo se hace sin red, sobre la instantánea local de ATLAS. Desde la raíz del repositorio:

```bash
python scripts/atlas_kb.py estado
python scripts/atlas_kb.py mostrar AML.CS0030
python scripts/atlas_kb.py casos AML.T0109
```

La primera orden confirma que trabajas con la versión 2026.11. Si tu consola de Windows falla con los acentos, define antes `PYTHONIOENCODING=utf-8`. Crea una carpeta `trabajo/` fuera del control de versiones para tus scripts y entregables. Las referencias web de cada caso se leen con el navegador; no visites los indicadores (dominios o direcciones) que aparecen en ellas.

## 🧪 Laboratorio guiado

Duración orientativa: 75 minutos. Resultado: una ficha de caso, una tabla del corpus y dos filas nuevas en un modelo de amenazas.

### Paso 1. Medir el corpus antes de citarlo

Guarda como `trabajo/corpus.py`:

```python
import json
from collections import Counter

with open("knowledge/mitre-atlas/instantanea/atlas.json", encoding="utf-8") as f:
    datos = json.load(f)
casos = datos["casos"]
casos = list(casos.values()) if isinstance(casos, dict) else casos

print("casos por tipo:", dict(Counter(c["tipo"] for c in casos)))
cruce = Counter()
for c in casos:
    propositos = {e["proposito"] for e in c["entidades"] if e["papel"] == "atribuido"}
    cruce[(c["tipo"], " + ".join(sorted(propositos)) or "sin atribución")] += 1
for clave, n in sorted(cruce.items()):
    print(f"{clave[0]:9} {clave[1]:24} {n}")


def frecuencia(tipo=None):
    cuenta = Counter()
    for c in casos:
        if tipo is None or c["tipo"] == tipo:
            cuenta.update({p["tecnica"] for p in c["pasos"]})  # una vez por caso
    return cuenta


for tecnica in ("AML.T0051.001", "AML.T0012", "AML.T0049", "AML.T0086"):
    print(tecnica, "todos:", frecuencia()[tecnica],
          "| Incident:", frecuencia("Incident")[tecnica],
          "| Exercise:", frecuencia("Exercise")[tecnica],
          "| Research:", frecuencia("Research")[tecnica])
```

Ejecuta `python trabajo/corpus.py`. **Verificación:** la primera línea debe sumar 85 casos (29, 50 y 6), AML.T0051.001 debe dar 19 con 1 incidente, y el cruce debe coincidir con la tabla de la explicación. Escribe una frase que se pueda afirmar con estos números y otra que no.

### Paso 2. Reconstruir el grafo de un caso

Guarda como `trabajo/cadena.py`:

```python
import json
import sys
from collections import Counter

with open("knowledge/mitre-atlas/instantanea/atlas.json", encoding="utf-8") as f:
    datos = json.load(f)


def indexar(x):
    return x if isinstance(x, dict) else {e["id"]: e for e in x}


casos, mitigaciones = indexar(datos["casos"]), indexar(datos["mitigaciones"])


def contar(tecnica):
    return sum(any(t["id"] == tecnica for t in m["tecnicas"]) for m in mitigaciones.values())


caso = casos[sys.argv[1]]
entradas = Counter(s for p in caso["pasos"] for s in p["sigue"])
print(caso["id"], caso["tipo"], "|", caso["nombre"])
for p in caso["pasos"]:
    marcas = []
    if entradas[p["paso"]] == 0:
        marcas.append("raíz")
    if entradas[p["paso"]] > 1:
        marcas.append("une ramas")
    if len(p["sigue"]) > 1:
        marcas.append("bifurca")
    n, origen = contar(p["tecnica"]), ""
    if n == 0 and p["tecnica"].count(".") == 2:  # subtécnica sin relación propia
        n = contar(p["tecnica"].rsplit(".", 1)[0])
        origen = " (padre)" if n else ""
    print(f"{p['paso']} {p['tecnica']:14} -> {','.join(p['sigue']) or 'fin':12} "
          f"mitigaciones: {n}{origen:9} {' '.join(marcas)}")
```

Ejecuta `python trabajo/cadena.py AML.CS0030`. **Resultado esperado:** tres raíces (S00, S04, S06), uniones en S05 y S07, y cero mitigaciones enlazadas en AML.T0055, AML.T0075 y AML.T0048.000. Repite con AML.CS0056 y localiza la bifurcación de AML.T0005.001. **Interpretación:** un cero no significa «indefendible», sino que ATLAS no enlaza una mitigación con ese paso; propón tú el control y rotúlalo.

### Paso 3. Escribir la ficha de un caso

Elige uno de los ocho y abre sus referencias primarias. Rellena esta plantilla:

```yaml
caso: AML.CS0053
tipo: Incident
fecha: {valor: "2025-09", precision: mes}
fuentes:
  - {url: "...", relacion: "proveedor suplantado", fiabilidad: B, credibilidad: 2}
hechos:
  - {texto: "...", fuente: "..."}
inferencias:
  - {texto: "...", confianza: media, apoyo: "..."}
no_consta:
  - "número de víctimas"
aplicabilidad: {sistema: "ficticio", resultado: "aplica", motivo: "..."}
pasos:
  - {tecnica: AML.T0109, observado_en: "...", control: "...", propio: true, prueba: "..."}
acciones:
  - {que: "...", responsable: "...", fecha: "2026-12-17"}
revisar: "2027-01-10"
```

**Verificación:** cada hecho tiene fuente primaria abierta por ti; `no_consta` no está vacío; ninguna consecuencia posible aparece como hecho. Si una afirmación de ATLAS y la fuente difieren, anota ambas.

### Paso 4. Cambiar el modelo de amenazas

Copia `labs/atlas-ia-defense/datos/modelo-amenazas.json` a `trabajo/mi-modelo.json` y añade a la lista `amenazas` las dos filas que salen del caso 1:

```json
{"id": "I1", "tecnica": "AML.T0109", "fase": "actualización de herramientas",
 "acceso": "publica una versión nueva de una herramienta ya adoptada",
 "rmf": "Manage", "probabilidad": 3, "impacto": 4, "controles": ["AML.M0014"]},
{"id": "I2", "tecnica": "AML.T0010.005", "fase": "adquisición de herramientas",
 "acceso": "publica un paquete que suplanta a un proveedor",
 "rmf": "Map", "probabilidad": 3, "impacto": 4, "controles": ["AML.M0023"]}
```

Desde `labs/atlas-ia-defense/`, ejecuta:

```bash
python atlas_lab.py amenazas ../../trabajo/mi-modelo.json
```

**Resultado esperado:** código de salida 0; I2 con riesgo 12 y cobertura 33 % (faltan AML.M0035 y AML.M0042) e I1 con riesgo 12 y cobertura 50 % (falta AML.M0023). La probabilidad y el impacto son juicios tuyos de ejemplo, y la cobertura es **nominal**: cuenta mitigaciones declaradas, no demuestra que funcionen.

### Paso 5. Comprobar qué detectarías

```bash
python atlas_lab.py soc
```

El laboratorio alerta sobre tres incidentes sintéticos con reglas para AML.T0005.001, AML.T0086, AML.T0080.000, AML.T0109 y AML.T0034.002, y declara precisión y exhaustividad del 100 % porque los datos se escribieron junto a las reglas. Cruza esa lista con los ocho casos: solo el 1 (AML.T0086 y AML.T0109) y el 6 (AML.T0005.001) comparten técnicas. **Discute:** la regla de definición cambiada del laboratorio compara una huella aprobada; en el caso 1, ¿qué habría que incluir en esa huella para que cambiara al modificarse la implementación y no solo la descripción?

**Qué no demuestra este laboratorio:** que las reglas funcionen con tráfico real, ni que las mitigaciones declaradas detengan a un adversario.

## ✍️ Ejercicios

1. **Requisitos.** Para un asistente interno con RAG y envío de correo, escribe tres PIR con decisión, fuente y criterio de cierre. Rechaza razonadamente un cuarto.
2. **Dos juicios.** Califica fiabilidad y credibilidad de tres afirmaciones de los casos 2, 6 y 7, y explica por qué una misma fuente recibe notas distintas.
3. **Tipos.** Un directivo cita «AML.T0086 aparece en 10 casos» como prueba de que ocurre a diario. Corrígelo en cinco líneas usando el desglose por tipo.
4. **Propósito.** Compara AML.CS0006, AML.CS0053 y AML.CS0068 (usa `mostrar`): ¿qué fila del modelo de amenazas genera cada uno?
5. **Ramas.** Dibuja en mermaid el grafo de AML.CS0056 y marca qué hojas describen daño observado y cuáles advertencias.
6. **Punto de corte.** En AML.CS0035, elige dos pasos donde cortar y compara coste, cobertura y qué ataque similar seguiría funcionando.
7. **Intención e impacto.** Reescribe el paso AML.T0101 de AML.CS0047 de modo que no se pueda malinterpretar.
8. **Descarte.** Elige un caso que no aplique a tu sistema ficticio y registra el motivo y qué cambio de arquitectura obligaría a revisarlo.
9. **Programa.** Define tres métricas para AML.M0042 y, para cada una, cómo se podría manipular sin mejorar la defensa.

## 📝 Reto verificable

### Capstone de la Parte 22

**Escenario ficticio.** *Clínica Meridiano* opera un asistente que responde a su personal con RAG sobre protocolos y mensajes internos, un agente que agenda y envía correo mediante servidores MCP de terceros, un clasificador de derivaciones afinado a partir de un modelo descargado de un repositorio público y una cuenta de LLM en la nube. No hay datos reales de pacientes en ningún entregable.

**Entregables.**

1. **Modelo de amenazas** (clase 382): JSON con al menos diez amenazas ATLAS vigentes, incluidas una sin adversario (agente que sale de su alcance) y una de cada superficie del escenario.
2. **Contención del agente** (clase 383): tabla de ablación y un escenario nuevo con su prueba en una copia del laboratorio, inspirado en uno de los ocho casos.
3. **Detección y respuesta** (clase 384): tres detecciones con fuente de telemetría, falsos positivos y prueba que debe disparar, más el plan de contención de una de ellas.
4. **Informe de inteligencia** (esta clase): tres PIR; tres fichas de caso con al menos un `Incident` y un `Exercise`; una nota de una página para dirección con marca TLP; y la lista de cambios que las fichas provocan en los entregables 1 a 3.

**Criterios de aceptación comprobables.**

| # | Criterio | Cómo se comprueba |
| --- | --- | --- |
| 1 | El modelo no tiene identificadores inválidos | `python atlas_lab.py amenazas <fichero>` termina con código 0 |
| 2 | Todo ID citado en el informe existe en 2026.11 | El script de abajo no lista ninguno |
| 3 | Las pruebas pasan, incluida la nueva | `python -m unittest discover -s tests -v` |
| 4 | La prueba nueva falla al retirar su control | Evidencia de las dos ejecuciones |
| 5 | Cada ficha separa hechos, inferencias y `no_consta`, con fuente primaria | Revisión por pares contra el enlace |
| 6 | Cada acción tiene responsable, fecha y prueba | Inspección de la tabla de acciones |
| 7 | Al menos dos cambios en el modelo se trazan a un paso concreto de un caso | Columna con ID de caso y paso |
| 8 | El informe declara tres cosas que no demuestra | Sección de límites |

```python
import json
import re
import sys

with open("knowledge/mitre-atlas/instantanea/atlas.json", encoding="utf-8") as f:
    datos = json.load(f)
validos = set()
for clave in ("tecnicas", "mitigaciones", "casos", "tacticas"):
    x = datos[clave]
    validos.update(x if isinstance(x, dict) else (e["id"] for e in x))

with open(sys.argv[1], encoding="utf-8") as f:
    citados = set(re.findall(r"AML\.(?:CS|TA|T|M)\d{4}(?:\.\d{3})?", f.read()))
print("citados:", len(citados), "| inexistentes:", sorted(citados - validos))
sys.exit(1 if citados - validos else 0)
```

Guárdalo como `trabajo/verificar_ids.py` y ejecútalo desde la raíz: `python trabajo/verificar_ids.py trabajo/informe.md`.

**Rúbrica.** Veracidad y trazabilidad 30 %, coherencia entre los cuatro entregables 25 %, calidad de controles y pruebas 25 %, comunicación para decidir 20 %. Una consecuencia inventada o una atribución sin sujeto anula la parte de veracidad.

## ⚠️ Errores comunes

| Error | Por qué ocurre | Corrección |
| --- | --- | --- |
| Contar ejercicios como incidentes | Se suman casos sin mirar el tipo | Desglosar siempre por tipo |
| Tratar un paso como hecho consumado | La cadena se lee sin el resumen ni la fuente | Contrastar y marcar intención frente a resultado |
| Atribuir sin sujeto | Se copia la conclusión del informe | Escribir quién evaluó y con qué confianza |
| Culpar a la entidad enlazada | Se confunde atribución con culpa | Leer el propósito de la actividad |
| Ordenar cronologías con fechas anuales | Se ignora la granularidad | Escribir solo la precisión disponible |
| Presentar una estimación como pérdida | El número es llamativo | Citar los supuestos junto a la cifra |
| Copiar indicadores sin caducidad | Se trata la IoC como regla permanente | Fechar, revisar y retirar |
| Declarar cubierta una técnica por tener su mitigación | Se confunde cobertura nominal con eficacia | Exigir una prueba que falle sin el control |
| Recolectar sin requisito | Hay muchas fuentes disponibles | Partir de la decisión pendiente |

## ❓ Preguntas frecuentes

**¿Un caso `Exercise` es menos importante que un `Incident`?** Responde a otra pregunta. Un ejercicio contra un producto que usas puede ser más urgente que un incidente contra una tecnología que no tienes. La urgencia la fija la aplicabilidad.

**¿Qué hago si ATLAS y la fuente primaria no coinciden?** Conserva ambas, prioriza la primaria para el hecho concreto y anota la discrepancia con fecha. En esta clase ocurre con la redacción sobre la destrucción de datos en AML.CS0047.

**¿Necesito atribuir para responder?** Casi nunca. La contención depende del acceso y del activo. La atribución puede importar para obligaciones legales o para compartir, y ahí decide quien tenga esa responsabilidad.

**¿Puedo usar un LLM para resumir informes de amenazas?** Sí, como borrador. Los informes contienen prompts maliciosos de ejemplo, así que el resumidor no debe tener herramientas ni secretos, y cada afirmación se verifica contra el original.

**¿Cada cuánto actualizo la instantánea?** Cuando haya publicación nueva, con revisión humana. `python scripts/atlas_kb.py comprobar` informa diferencias; después hay que revisar las fichas que citen elementos renombrados o retirados.

**Si ningún caso menciona mi producto, ¿estoy fuera de riesgo?** No. El corpus es parcial. Busca por mecanismo y condiciones, no por marca.

**¿Cuál es la señal de que el programa funciona?** Que un aviso nuevo se convierta, en un plazo conocido, en una decisión documentada de aplicar, probar o descartar. No que se acumulen informes.

## 🔗 Referencias

- MITRE, [atlas-data](https://github.com/mitre-atlas/atlas-data): datos oficiales, tipos de caso, entidades, propósito de actividad, granularidad de fechas y grafo `leads-to` (esquema en `atlas/schemas.py` y `atlas/enums.py`, etiqueta v2026.11).
- MITRE ATLAS, [caso AML.CS0053](https://atlas.mitre.org/studies/AML.CS0053), [AML.CS0030](https://atlas.mitre.org/studies/AML.CS0030), [AML.CS0035](https://atlas.mitre.org/studies/AML.CS0035), [AML.CS0047](https://atlas.mitre.org/studies/AML.CS0047), [AML.CS0031](https://atlas.mitre.org/studies/AML.CS0031), [AML.CS0056](https://atlas.mitre.org/studies/AML.CS0056), [AML.CS0069](https://atlas.mitre.org/studies/AML.CS0069) y [AML.CS0025](https://atlas.mitre.org/studies/AML.CS0025): resumen, cadena y referencias de cada caso.
- MITRE ATLAS, [mitigación AML.M0042](https://atlas.mitre.org/mitigations/AML.M0042): alcance y medidas del programa de inteligencia.
- NIST, [SP 800-150, Guide to Cyber Threat Information Sharing](https://doi.org/10.6028/NIST.SP.800-150): objetivos, reglas y uso de la información compartida.
- OASIS, [STIX 2.1](https://docs.oasis-open.org/cti/stix/v2.1/os/stix-v2.1-os.html): representación e intercambio, y escalas de confianza que incluyen la de credibilidad del Almirantazgo.
- FIRST, [TLP 2.0](https://www.first.org/tlp/): marcas de redistribución.
- Las fuentes primarias de cada caso están enlazadas junto a su análisis y respaldan sus hechos concretos.

## 📥 Material descargable

- 📄 [Guía en PDF](./clase-385-guia.pdf) — versión imprimible de esta clase.
- 🎞️ [Presentación (PPTX)](./clase-385-presentacion.pptx) — deck para proyectar en clase.

## ⬅️ Clase anterior

[Clase 384 — Detección y respuesta a incidentes en sistemas de IA](../384-deteccion-y-respuesta-a-incidentes-en-sistemas-de-ia/README.md)

## ➡️ Siguiente clase

[Volver al índice del programa](../../README.md)
