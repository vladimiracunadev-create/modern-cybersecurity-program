# Clase 382 — MITRE ATLAS a fondo: modelado de amenazas y cobertura

> Parte: **22 — Defensa avanzada de sistemas de IA con MITRE ATLAS** · Fuente: *MITRE ATLAS 2026.11 (atlas-data)* y *NIST AI 100-2e2025*
> ⏱️ Duración estimada: **240 min** · Nivel: **Avanzado**

---

## 🎯 Objetivo

Pasar de **leer** la matriz de MITRE ATLAS a **trabajar** con la base de conocimiento que hay detrás: entender sus objetos y relaciones, saber qué cambia entre versiones, construir de principio a fin el modelo de amenazas de un sistema de IA, priorizarlo sin fabricar severidades, elegir y gobernar mitigaciones, y medir qué se entiende exactamente cuando alguien dice que algo está «cubierto».

La [clase 291](../../parte-15-seguridad-de-ia-y-machine-learning/291-introduccion-a-la-seguridad-de-ia-y-ml/README.md) enseñó a situar una amenaza en una táctica, una técnica y una mitigación. Aquí se parte de ese punto.

## 📚 Resultados de aprendizaje

Al finalizar, el alumno podrá:

1. **Recorrer** el modelo de datos de ATLAS (técnicas, subtécnicas, mitigaciones, casos, entidades, software) y explicar qué significa cada relación.
2. **Interpretar** la madurez, las plataformas y los pasos de un caso sin convertirlos en severidad, probabilidad o prueba.
3. **Gestionar** versiones e identificadores retirados de la base sin romper la trazabilidad de los documentos propios.
4. **Construir** un modelo de amenazas con activos, límites de confianza, perfiles de atacante y cadenas que combinen ATLAS y ATT&CK.
5. **Priorizar** amenazas con criterios declarados y comprobar si la ordenación resiste cambios razonables en las puntuaciones.
6. **Calcular** coberturas pedagógica, técnica y de eficacia, indicando fórmula, denominador y límite de cada una.
7. **Distinguir** relaciones oficiales de inferencias al conectar ATLAS con ATT&CK, D3FEND, CWE, CVE, CVSS, EPSS, KEV, OWASP y NIST.
8. **Operar** la actualización de la base local y revisar sus diferencias antes de aceptarlas.

## 🗺️ Temas

| # | Tema | Por qué importa |
| --- | --- | --- |
| 1 | Modelo de datos: objetos y relaciones | La matriz es solo una vista, y las preguntas útiles se hacen sobre los datos |
| 2 | Subtécnicas y la herencia que no existe | Elegir el nivel equivocado cambia la lista de controles |
| 3 | Madurez, plataformas y fechas | Evita leer un atributo descriptivo como una puntuación |
| 4 | Entidades y software | Separan quién hizo algo, con qué propósito y con qué herramienta |
| 5 | Casos como grafos de pasos | Un incidente se ramifica y no sigue el orden de las columnas |
| 6 | Versiones e identificadores retirados | Un modelo de amenazas envejece sin avisar |
| 7 | Método de modelado de principio a fin | Convierte un catálogo en decisiones sobre un sistema concreto |
| 8 | Priorización sin severidades inventadas | ATLAS no puntúa riesgo, así que el criterio hay que declararlo |
| 9 | Selección y ciclo de vida de las mitigaciones | Una mitigación nombrada todavía no es un control |
| 10 | Cobertura pedagógica, técnica y eficacia | Son tres afirmaciones distintas que suelen confundirse |
| 11 | ATLAS junto a ATT&CK y D3FEND | Permite cubrir la parte «clásica» sin atribuir a MITRE lo que es inferencia |
| 12 | CWE, CVE, CVSS, EPSS y KEV | Cada uno responde una pregunta diferente |
| 13 | OWASP y NIST | Riesgos de aplicación, gestión de riesgo y taxonomía no son lo mismo |
| 14 | Gestión operativa de la base | Actualizar sin revisar es cambiar el modelo a ciegas |

## 🧱 Prerrequisitos

- [Clase 291 — Introducción a la seguridad de IA y ML](../../parte-15-seguridad-de-ia-y-machine-learning/291-introduccion-a-la-seguridad-de-ia-y-ml/README.md): matriz, táctica, técnica y mitigación.
- [Clase 296 — Prompt injection y jailbreaks](../../parte-15-seguridad-de-ia-y-machine-learning/296-prompt-injection-y-jailbreaks/README.md) y [Clase 297 — Seguridad de aplicaciones con LLM, RAG y agentes](../../parte-15-seguridad-de-ia-y-machine-learning/297-seguridad-de-aplicaciones-con-llm-rag-y-agentes/README.md): el sistema que aquí se modela es de ese tipo.
- [Clase 162 — MITRE ATT&CK como lenguaje ofensivo](../../parte-7-red-team-y-operaciones-ofensivas/162-mitre-att-ck-como-lenguaje-ofensivo/README.md).
- Python 3.10 o posterior y la copia local del repositorio. No se necesita red, GPU ni claves.

## 🧠 Explicación en profundidad

### Introducción: del mapa colgado en la pared a la base que se consulta

Piensa en un equipo que acaba de conectar un asistente de IA a su documentación interna, a su correo y a un directorio de archivos. Alguien proyecta la matriz de ATLAS y pregunta: «¿estamos cubiertos?». La pregunta no se puede contestar mirando la matriz. Las columnas son objetivos del adversario y las celdas son maneras de lograrlos, pero en la pantalla no aparece qué activo tiene el equipo, quién puede influir en él, qué controles existen ni si funcionan.

En palabras sencillas, ATLAS es un **vocabulario compartido con memoria**: nombra lo que un adversario puede hacer contra un sistema de IA (o usando IA), recuerda dónde se ha visto o demostrado y sugiere qué contramedidas tienen relación. Dicho de forma más precisa, es un **grafo dirigido y tipado**: un conjunto de nodos, cada uno de una clase (táctica, técnica, mitigación, caso, entidad, software), unidos por aristas que también tienen clase (`mitigates`, `employs`, `specializes`…). La matriz web es una proyección de dos de esas clases de arista; casi todo lo que sirve para modelar amenazas está en las demás.

La instantánea que usa el programa es **ATLAS 2026.11**, publicada el 27 de noviembre de 2026: 16 tácticas, 137 técnicas, 98 subtécnicas, 44 mitigaciones, 85 casos de estudio, 50 entidades y 39 programas. En esta clase «235 técnicas» significa técnicas más subtécnicas.

### Los objetos y sus relaciones

```mermaid
flowchart LR
  MZ["Matriz"] -->|"sequences"| TA["Táctica<br/>(objetivo)"]
  TE["Técnica<br/>(manera de lograrlo)"] -->|"achieves"| TA
  SUB["Subtécnica"] -->|"specializes"| TE
  MI["Mitigación"] -->|"mitigates"| TE
  CS["Caso de estudio"] -->|"employs, paso a paso"| TE
  CS -->|"attributed-to<br/>reported-by"| EN["Entidad"]
  CS -->|"uses"| SW["Software"]
  EN -->|"uses"| SW
  EN -->|"uses"| TE
  SW -->|"implements"| TE
```

El diagrama se lee por el centro: la **técnica** es el nodo al que llegan casi todas las flechas. Por eso es la unidad natural de un modelo de amenazas. La táctica explica *para qué* la usa el adversario; la mitigación, qué se le puede oponer; el caso, en qué contexto apareció; la entidad y el software, quién la ejecutó y con qué. Ninguna flecha dice cuánto daño causa ni cuán probable es en tu sistema: esa información no está en la base y hay que aportarla desde fuera.

Estas son las relaciones del YAML oficial de la versión 2026.11, contadas sobre la copia guardada en el repositorio:

| Relación | De | A | Aristas | Qué afirma | Qué **no** afirma |
| --- | --- | --- | --- | --- | --- |
| `achieves` | Técnica | Táctica | 264 | La técnica sirve a ese objetivo | Que sea su único uso |
| `specializes` | Subtécnica | Técnica | 98 | Es un caso particular de la técnica padre | Que herede sus mitigaciones |
| `mitigates` | Mitigación | Técnica | 539 | Hay una contramedida pertinente, con un texto que explica cómo | Que la elimine |
| `employs` | Caso | Técnica | 811 | En ese caso hubo un paso que la usa, bajo una táctica concreta | Que el paso ocurriera contra una víctima real |
| `attributed-to` | Caso | Entidad | 60 | Quién actuó y con qué propósito | Atribución judicial |
| `reported-by` | Caso | Entidad | 8 | Quién lo notificó | Que sea el autor |
| `implements` | Software | Técnica | 50 | El programa realiza la técnica | Que sea malicioso |
| `uses` | Caso | Software | 21 | El programa intervino en el caso | Que causara el daño |
| `uses` | Entidad | Software o técnica | 33 | La entidad ha empleado ese programa o técnica | Exclusividad |
| `sequences` | Matriz | Táctica | 16 | Orden de las columnas | Orden obligatorio de un ataque |

Suman 264 técnica-táctica porque 209 técnicas pertenecen a una sola táctica, 23 a dos y 3 a tres.

Hay un detalle de ingeniería que conviene conocer antes de confiar en una consulta. El programa **normaliza** el YAML oficial a `atlas.json` para poder consultarlo sin dependencias: las 33 relaciones `uses` que salen de entidades (22 hacia software y 11 hacia técnicas) quedan en el campo `usa` de cada entidad. La fuente sigue siendo `ATLAS.yaml.gz`. La lección es general: toda vista derivada puede perder información, y una respuesta «no hay ninguna» obtenida de ella debe contrastarse con el origen cuando la decisión lo merezca.

### Subtécnicas: la herencia que no existe

Una subtécnica concreta una técnica. `AML.T0051` *LLM Prompt Injection* (Inyección de prompts en LLM) tiene tres: `AML.T0051.000` *Direct* (Directa), `AML.T0051.001` *Indirect* (Indirecta) y `AML.T0051.002` *Triggered* (Activada por disparador). La intuición de quien programa es que la hija hereda las propiedades de la madre. **No es así en los datos.**

La técnica padre `AML.T0051` tiene ocho mitigaciones asociadas; la subtécnica `AML.T0051.001`, tres: `AML.M0024` (Registro y monitorización de telemetría de IA), `AML.M0033` (Validación de entrada y salida en componentes del agente) y `AML.M0035` (Red team de IA). `AML.M0020` *Generative AI Guardrails* (Guardrails de IA generativa) está en la madre y no en la hija. Si tu modelo dice «inyección indirecta» y declaras guardrails como control, un cálculo basado solo en las relaciones de la subtécnica no lo contará.

No es un caso aislado. En esta versión, 42 subtécnicas que sí tienen mitigaciones propias omiten alguna de las de su padre, y otras 21 no tienen ninguna aunque el padre sí. Quien modela debe decidir una **regla de herencia**, escribirla y aplicarla siempre. El laboratorio del programa usa esta: tomar las mitigaciones propias de la subtécnica y, solo si no hay ninguna, las del padre. Es una decisión del programa, no una semántica publicada por MITRE; otra regla razonable sería usar la unión de ambas, y daría números distintos.

¿Cuándo modelar con la madre y cuándo con la hija? Con la hija cuando el mecanismo cambia el control: en la inyección directa el atacante es el propio usuario y la autenticación y las cuotas dicen mucho; en la indirecta el usuario es la víctima y lo que importa es qué contenido ajeno entra en el contexto. Con la madre cuando todavía no se sabe por qué canal llegará.

El extremo contrario también existe. `AML.T0110` *AI Agent Tool Poisoning* (Envenenamiento de herramientas del agente) y su subtécnica `AML.T0110.001` *Implementation* (Implementación) **no tienen ninguna mitigación asociada** en esta versión. Eso no significa que no haya defensa. Significa que la base no ha publicado la relación, y que el control habrá que justificarlo con otra fuente.

### Madurez, plataformas y fechas

Cada técnica declara una **madurez**: una valoración editorial de la evidencia que la sustenta. El README de atlas-data publica los mínimos que sus pruebas exigen:

| Valor | Mínimo que lo obliga | Técnicas |
| --- | --- | --- |
| `Feasible` (viable) | Ninguno: es el valor por defecto de una técnica nueva | 30 |
| `Demonstrated` (demostrada) | Aparecer en un caso de tipo ejercicio, o ser usada por una entidad con propósito de evaluación de seguridad | 83 |
| `Realized` (observada) | Aparecer en un incidente, o ser usada en una operación adversaria o con consecuencia no intencionada | 122 |

Además, una técnica padre debe ser al menos tan madura como cualquiera de sus subtécnicas, los casos de investigación no imponen mínimo y el equipo editorial puede elevar un valor por encima del mínimo. De ahí salen dos consecuencias. La madurez no se puede deducir solo contando los casos enlazados. Y el mínimo se aplica a la relación entre caso y técnica, no a cada frase: un paso redactado como posibilidad dentro de un incidente cuenta igual.

La madurez habla de **la evidencia que existe en el mundo**, no de tu sistema. No es severidad: una técnica `Feasible` como `AML.T0085.003` *System Instructions* (Instrucciones del sistema) podría ser irrelevante para ti o gravísima, según lo que hayas escrito en esas instrucciones. No es probabilidad: que algo se haya observado alguna vez no dice con qué frecuencia ocurre ni si tu arquitectura lo permite. `AML.T0034.002` *Agentic Resource Consumption* (Consumo de recursos por agentes) está marcada como `Feasible` y no tiene ningún caso asociado, pero un agente sin tope de iteraciones puede gastar presupuesto hoy mismo, y el laboratorio lo reproduce.

Tampoco hay que esperar una correspondencia mecánica con los casos enlazados. 38 técnicas no tienen ningún caso y 9 de las marcadas como `Realized` tampoco. Y al revés: `AML.T0086` *Exfiltration via AI Agent Tool Invocation* (Exfiltración mediante herramientas del agente) es `Realized` y de sus diez casos solo uno es de tipo incidente; los otros nueve son ejercicios.

Las **plataformas** indican a qué clase de sistema se aplica: `Agentic AI` (157 técnicas), `Generative AI` (123), `Predictive AI` (97), `Cyber` (91) y `Hardware` (8). Una técnica puede tener varias, así que las cifras suman más de 235. Sirven como **primer filtro** de aplicabilidad: si tu sistema es un clasificador sin LLM, la inyección de prompts sobra. No sirven como filtro final, porque casi todo sistema real mezcla plataformas y porque las técnicas `Cyber` aplican a la infraestructura de cualquiera.

Las **fechas** también tienen precisión declarada. Un objeto lleva fecha de creación y de modificación (de la ficha, no del fenómeno). Un caso lleva fecha de inicio y una **granularidad**: de los 85, 50 precisan el día, 23 solo el mes y 12 solo el año. El caso `AML.CS0059`, EchoLeak, tiene granularidad de mes: aunque el campo muestre un día concreto de mayo de 2025, solo el mes está afirmado.

### Entidades y software: quién y con qué

Las **entidades** son 50: 27 organizaciones, 11 equipos, 9 agrupaciones de actividad y 3 individuos. Su relación con un caso lleva un **propósito**, y ese campo cambia por completo la lectura. De las atribuciones registradas, 41 son de evaluación de seguridad, 17 de operación adversaria y 2 de consecuencia no intencionada. Por ejemplo, PromptArmor (`AML.E0014`) aparece en el caso de Slack AI como evaluador: «atribuido» ahí no quiere decir «culpable». Además, 32 casos no enlazan ninguna entidad, lo que significa ausencia de dato y no ausencia de autor.

El **software** son 39 registros: 33 herramientas y 6 programas maliciosos. Que algo figure como software no lo vuelve hostil: un asistente de programación comercial puede aparecer porque un adversario lo usó. Sí es útil para la detección y el inventario. `AML.S0019`, `postmark-mcp`, está clasificado como malware y enlazado con `AML.T0086` y con el caso `AML.CS0053`: permite preguntar «¿tenemos instalado este paquete?», que es una pregunta mucho más operativa que «¿nos pueden envenenar una herramienta?».

### Los casos son grafos de pasos, no listas

Un caso de estudio es una secuencia de **pasos**. Cada paso tiene un identificador local (`S00`, `S01`…), una técnica, la **táctica bajo la que se usó en ese caso**, una descripción y los pasos a los que conduce. Ese último campo convierte el caso en un grafo: un paso puede abrir varias ramas y varias ramas pueden confluir. Hay 811 pasos en 85 casos, y 17 casos tienen al menos una bifurcación.

El ejemplo más claro y compacto es `AML.CS0023`, ShadowRay, sobre clústeres Ray expuestos a Internet:

```mermaid
flowchart TD
  S0["Escaneo activo<br/>(reconocimiento)"] --> S1["Explotar aplicación expuesta<br/>(acceso inicial)"]
  S1 --> S2["Recoger artefactos de IA<br/>(recolección)"]
  S1 --> S3["Credenciales sin proteger<br/>(acceso a credenciales)"]
  S1 --> S6["Daño financiero<br/>(impacto)"]
  S2 --> S4["Exfiltrar por medios cibernéticos<br/>(exfiltración)"]
  S3 --> S4
  S4 --> S5["Repositorio de modelos<br/>(acceso inicial)"]
  S4 --> S6
```

Tres cosas se ven en el grafo y se pierden en una lista. Primero, un solo fallo, la API de trabajos accesible sin autenticación, abre **tres ramas** a la vez: cerrar el acceso corta todas, mientras que rotar credenciales corta una. Segundo, dos ramas confluyen en la exfiltración, que es un buen punto de detección porque ambas pasan por él. Tercero, después de exfiltrar aparece de nuevo la táctica de **acceso inicial**: los *tokens* robados permitirían entrar en el repositorio de modelos de la víctima. El orden de las columnas de la matriz no es el orden del ataque.

Al leer un caso hay que mirar su **tipo**: 50 son ejercicios, 29 incidentes y 6 investigaciones. Y aun dentro de un incidente hay que leer cada paso. En ShadowRay, varios pasos están redactados como posibilidad: el texto dice que los adversarios *podrían* sustituir modelos con los tokens obtenidos. El tipo «incidente» certifica que hubo actividad real, no que cada nodo del grafo se observara.

El grafo contrario, completamente lineal, es `AML.CS0035`, el ejercicio de PromptArmor sobre Slack AI: contenido preparado para ser recuperado, cuenta válida, mensaje en un canal público que entra en el índice, inyección indirecta cuando la víctima pregunta, recolección de una credencial desde el RAG y salida en un enlace renderizado. Ocho pasos, sin ramas. Cada uno es una oportunidad de corte, y el modelo de amenazas debe elegir en cuál se pone el control.

### Versionado e identificadores retirados

Conviven tres «versiones» y confundirlas produce errores:

| Campo | Ejemplo | Qué versiona |
| --- | --- | --- |
| `collection.version` | `2026.11` | El **contenido** publicado |
| `format-version` | `6.2.0` | La **estructura** del YAML: qué campos y relaciones existen |
| `modified-date` | por objeto | La última edición de **esa ficha** |

La instantánea guarda además la etiqueta, el commit de origen y huellas SHA-256 en `PROCEDENCIA.json`. Con eso, dentro de un año se puede responder «¿contra qué texto exactamente se decidió esto?».

Los identificadores **no son eternos**. Entre las publicaciones 2026.07 y 2026.11 se añadieron 63 técnicas, se renombraron 17, cambiaron 75 y desaparecieron 6. La táctica `AML.TA0001` pasó de llamarse *AI Attack Staging* a *AI Attack Adaptation* (Adaptación del ataque a la IA) y *Create Proxy AI Model* es ahora *Replicate AI Model Behavior*. El material más antiguo usa además «ML» donde hoy la base dice «AI».

Los retirados se listan aquí **sin el prefijo `AML.`** a propósito: el verificador del repositorio rechaza cualquier cita de un identificador que no exista en la instantánea.

| Retirado | Nombre antiguo | Qué declara el CHANGELOG oficial |
| --- | --- | --- |
| `T0056` | Extract LLM System Prompt | Movido a `AML.T0085.003` |
| `T0057` | LLM Data Leakage | Movido a `AML.T0085.002` |
| `T0024.000` | Infer Training Data Membership | Movido a `AML.T0137.000` |
| `T0024.001` | Invert AI Model | Movido a `AML.T0137.002` |
| `T0024.002` | Extract AI Model | No declara reemplazo |
| `T0018.002` | Embed Malware | No declara reemplazo |

Las dos últimas filas son las importantes. Hay nombres nuevos que se *parecen*, y es tentador sustituir uno por otro. Si la fuente no declara el reemplazo, la sustitución es una **decisión tuya**: se lee la descripción nueva, se decide si cubre la misma amenaza, se anota quién lo decidió y se conserva el identificador antiguo en el historial del documento. Una sustitución automática por similitud de nombres puede cambiar el significado de un control sin que nadie lo note.

### Método de modelado: de principio a fin

Un modelo de amenazas responde cuatro preguntas: qué estamos construyendo, qué puede salir mal, qué vamos a hacer y cómo sabremos si lo hicimos bien. ATLAS ayuda sobre todo con la segunda. El método tiene ocho pasos.

```mermaid
flowchart TD
  P1["1. Delimitar sistema y alcance"] --> P2["2. Inventariar activos y daños"]
  P2 --> P3["3. Trazar flujos y límites de confianza"]
  P3 --> P4["4. Perfilar atacantes por su acceso"]
  P4 --> P5["5. Construir cadenas con ATLAS y ATT&CK"]
  P5 --> P6["6. Priorizar con criterios declarados"]
  P6 --> P7["7. Elegir controles y definir su prueba"]
  P7 --> P8["8. Medir, registrar el riesgo residual y revisar"]
  P8 -. "nueva versión, cambio del sistema o incidente" .-> P1
```

El orden no es decorativo. Quien empieza por el paso 5, abriendo la matriz para marcar casillas, obtiene una lista de técnicas sin sistema: no puede decir quién las ejecutaría ni qué se rompería. La flecha punteada indica que el modelo se **reabre** cuando cambia el sistema, la base o la realidad.

Se usará un ejemplo **ficticio**, el que valida el laboratorio: el asistente interno de una distribuidora imaginaria. Responde preguntas de empleados recuperando documentos (RAG), guarda memoria, puede enviar correo y operar sobre archivos; utiliza un modelo descargado de un repositorio público, se ajusta con datos de un proveedor y expone una API de inferencia a clientes.

#### Pasos 1 y 2: alcance y activos

El alcance se escribe también por lo que **excluye**. Aquí queda fuera el proveedor de nube físico y el hardware, así que las técnicas exclusivamente de hardware (4 en esta versión) se descartan con esa razón anotada.

| Activo | Daño que importa | Propiedad |
| --- | --- | --- |
| Corpus documental e índice | Respuestas manipuladas o fuga de documentos restringidos | Integridad y confidencialidad |
| Memoria del agente | Una instrucción ajena que sobrevive a la sesión | Integridad |
| Herramientas e identidad que las ejecuta | Envío o borrado no autorizado | Autoridad |
| Modelo descargado | Código ejecutado al cargarlo | Integridad del anfitrión |
| Datos de ajuste | Comportamiento sesgado o puerta trasera | Integridad |
| API de inferencia | Copia del comportamiento del modelo | Confidencialidad del activo |
| Presupuesto de cómputo | Gasto provocado por un tercero | Disponibilidad y coste |
| Telemetría | Quedarse sin evidencia | Auditabilidad |

#### Paso 3: flujos y límites de confianza

Un **límite de confianza** es el punto en que los datos o las órdenes pasan de alguien con un nivel de control a alguien con otro. Es donde se colocan las comprobaciones.

![Tres zonas de confianza del asistente ficticio, con los flujos que entran desde fuera y los que llegan a correo y archivos](../../../assets/graficos/clase-382-limites-confianza.svg)

El gráfico apila tres zonas y cada viñeta es un flujo. Todo flujo que pasa de una banda a otra es una pregunta. El más engañoso de la banda roja es el del autor de correos, porque ese actor **nunca se autentica en el asistente**: escribe un documento, el sistema lo indexa y el modelo lo lee como parte de su contexto. En la banda azul, la memoria tiene un flujo de doble sentido: lo que hoy se escribe mañana se lee como contexto propio. Y la entrada a la banda ámbar, de la pasarela hacia correo y archivos, es donde una frase se convierte en un efecto.

El modelo de lenguaje no es un límite de confianza. Puede ayudar a filtrar, pero no separa de forma fiable instrucciones de datos, así que las decisiones de autorización deben quedar fuera de él.

#### Paso 4: atacantes por acceso, no por adjetivo

«Atacante sofisticado» no permite decidir nada. Lo que determina qué técnicas son viables es **qué puede tocar** y **qué sabe**.

| Perfil | Puede | No puede |
| --- | --- | --- |
| Autor externo de contenido | Hacer que un texto suyo llegue al índice o al buzón | Escribir directamente en el asistente |
| Cliente de la API | Consultar dentro de su cuota, con las salidas que se le devuelvan | Ver pesos ni datos |
| Empleado autenticado | Preguntar, pedir acciones, escribir en memoria | Leer documentos para los que no tiene permiso |
| Proveedor de datos o de modelo | Alterar lo que entrega | Operar la plataforma |
| Intruso con acceso de red | Aprovechar servicios expuestos y credenciales | Saber de antemano la arquitectura |

La columna «no puede» es una **hipótesis a verificar**, y varias amenazas consisten precisamente en que es falsa. NIST AI 100-2e2025 ofrece una taxonomía útil para este paso: clasifica los ataques por la fase del ciclo de vida, los objetivos del atacante, sus capacidades y su conocimiento.

#### Paso 5: cadenas ATLAS y ATT&CK

Una amenaza aislada («inyección de prompts») no dice cómo se llega al daño. Una **cadena** sí. El método progresa en tres niveles.

**Nivel 1, una sola amenaza.** «Un autor externo puede publicar un documento que el asistente recupere y cuyas instrucciones el modelo siga (`AML.T0051.001`)». Es correcta y todavía incompleta: obedecer un texto no es un daño.

**Nivel 2, cadena hasta el efecto.** Se encadena hasta que alguien pierde algo:

| Paso | Táctica | Técnica ATLAS | Dónde cortar |
| --- | --- | --- | --- |
| El documento queda indexado | Persistencia | `AML.T0070` *RAG Poisoning* (Envenenamiento de RAG) | Control de fuentes en la ingesta |
| El modelo obedece al recuperarlo | Ejecución | `AML.T0051.001` | Validación y red team |
| Busca documentos que el atacante no puede ver | Recolección | `AML.T0085.000` *RAG Databases* (Bases de datos RAG) | Permisos del usuario antes de recuperar |
| Guarda la instrucción para otra sesión | Persistencia | `AML.T0080.000` *Memory* (Memoria) | Procedencia y bloqueo de escritura |
| Envía el contenido por correo | Exfiltración | `AML.T0086` | Autorización del destino fuera del modelo |

La columna de corte muestra por qué conviene la cadena: no hace falta detener la inyección para evitar la fuga. Basta con que algún eslabón posterior no dependa de que el modelo se porte bien.

**Nivel 3, cadena híbrida.** Muchos ataques a sistemas de IA empiezan como cualquier intrusión. Aquí entra ATT&CK, y ATLAS lo declara de forma explícita en algunas fichas mediante `attack-reference`:

| Paso | Técnica ATLAS | Referencia ATT&CK declarada por ATLAS |
| --- | --- | --- |
| Localizar el servicio | `AML.T0006` *Active Scanning* (Escaneo activo) | `T1595` |
| Explotar el servicio expuesto | `AML.T0049` *Exploit Public-Facing Application* (Explotación de aplicación expuesta a Internet) | `T1190` |
| Obtener secretos del entorno | `AML.T0055` *Unsecured Credentials* (Credenciales sin proteger) | `T1552` |
| Sustituir el modelo en el repositorio | `AML.T0010.003` *Model Repository* (Repositorio de modelos) | Ninguna en la subtécnica |
| La víctima carga el artefacto | `AML.T0011.000` *Unsafe AI Artifacts* (Artefactos de IA inseguros) | Ninguna |

Fíjate en lo que revela este nivel: el fichero de ejemplo del laboratorio contiene `AML.T0011.000`, pero **no** `AML.T0049` ni `AML.T0055`. El modelo estaba bien formado y aun así omitía la puerta de entrada más ordinaria. Un validador comprueba lo que escribiste; no puede saber lo que olvidaste. Contra ese olvido sirven los límites de confianza (¿qué amenaza hay en cada flecha?) y la revisión de casos parecidos con `casos`.

#### De la cadena al enunciado

Cada amenaza se redacta para que otra persona pueda discutirla:

> Un **autor externo** (perfil) podría **usar `AML.T0086`** (técnica) para **enviar fuera documentos restringidos** (consecuencia sobre un activo), **cruzando el límite** entre pasarela y correo, **si** el agente puede escribir a destinatarios arbitrarios (precondición). Evidencia de plausibilidad: caso `AML.CS0053`. Control: autorización de destinos en la pasarela. Prueba: escenario con documento hostil. Residual: un destinatario permitido pero comprometido.

La precondición es la parte más valiosa. Si el agente no tiene ninguna herramienta con salida, la amenaza no aplica y se documenta así, no se deja con un riesgo «bajo».

### Priorizar sin inventar severidades

ATLAS **no publica** severidad, puntuación ni probabilidad. CVSS puntúa vulnerabilidades y EPSS estima explotación de CVE concretos: ninguno se aplica a una técnica. Cualquier número que aparezca junto a una técnica lo ha puesto alguien, y debe poder explicar cómo.

El camino honesto es declarar la escala **antes** de puntuar y anclar cada nivel en hechos observables. Un ejemplo de anclas (decisión del equipo, no norma):

| Valor | Plausibilidad en este sistema | Impacto |
| --- | --- | --- |
| 1 | Requiere un acceso que hoy nadie externo tiene | Molestia reversible sin datos |
| 2 | Requiere comprometer a un tercero | Error corregible en un proceso |
| 3 | Cualquier usuario autenticado puede intentarlo | Datos internos expuestos o memoria alterada |
| 4 | Cualquiera que envíe un documento puede intentarlo | Datos restringidos expuestos |
| 5 | Ya observado en la telemetría propia | Pérdida irreversible o código en el anfitrión |

El laboratorio usa `riesgo = probabilidad × impacto`. Es simple y útil para conversar, con una debilidad que hay que conocer: las escalas son **ordinales**. Un 4 no es el doble que un 2, así que el producto no es una magnitud. Además esconde combinaciones muy distintas: impacto 5 con plausibilidad 2 da 10, igual que impacto 2 con plausibilidad 5. La primera puede ser un borrado irreversible y la segunda una molestia diaria.

Tres salvaguardas hacen la priorización defendible:

1. **Regla de corte por irreversibilidad.** Lo que no se puede deshacer se trata aparte, con independencia del producto.
2. **Evidencia como columna separada.** «Observado en nuestra telemetría», «incidente en ATLAS», «solo ejercicios» o «sin casos» informan la discusión sin mezclarse en la nota.
3. **Análisis de sensibilidad.** Se cambia cada puntuación discutible en un punto y se mira si cambian las primeras posiciones.

Esta es la salida del ejemplo ficticio, ampliada con la evidencia que da la base:

| Id | Técnica | Riesgo | Madurez | Casos enlazados (incidentes) |
| --- | --- | --- | --- | --- |
| A1 | `AML.T0051.001` | 16 | Realized | 19 (1) |
| A2 | `AML.T0086` | 15 | Realized | 10 (1) |
| A4 | `AML.T0085.000` | 12 | Demonstrated | 3 (0) |
| A6 | `AML.T0011.000` *Unsafe AI Artifacts* | 10 | Realized | 4 (1) |
| A3 | `AML.T0080.000` | 9 | Realized | 4 (1) |
| A7 | `AML.T0005.001` *Replicate Behavior from Model Outputs* (Replicar desde salidas del modelo) | 9 | Realized | 5 (3) |
| A8 | `AML.T0034.002` | 9 | Feasible | 0 |
| A5 | `AML.T0020` *Training Data Poisoning* (Envenenamiento de datos de entrenamiento) | 8 | Realized | 3 (2) |

La sensibilidad se ve enseguida: A6 vale 2 × 5. Si el equipo sube su plausibilidad a 3 porque cualquier persona de datos puede descargar modelos, pasa a 15 y empata con A2. Cuando un solo punto mueve una amenaza del cuarto puesto al segundo, la conclusión correcta no es afinar decimales sino **resolver el hecho**: ¿quién puede descargar y cargar modelos hoy? A6 además termina en código ejecutándose en el anfitrión, así que la regla de irreversibilidad la subiría de todos modos.

### Seleccionar mitigaciones y gobernar su ciclo de vida

Una mitigación ATLAS es una **familia de controles** con una descripción general. Se convierte en control cuando tiene dónde se aplica, quién lo mantiene y cómo se prueba. La selección sigue cuatro preguntas:

1. **¿Qué relaciona la base?** Las mitigaciones de la técnica, y según la regla de herencia, las del padre. Cada arista `mitigates` trae un texto que explica la aplicación a esa técnica: léelo, porque la misma mitigación significa cosas distintas en sitios distintos.
2. **¿Es pertinente aquí?** `AML.M0009` (fusión multisensor) no tiene sentido en un asistente de texto. La exclusión se anota con su razón.
3. **¿Dónde corta la cadena?** Se prefieren controles que no dependan de que el modelo reconozca el ataque.
4. **¿Qué falta?** La lista oficial no es un catálogo completo de defensas. `AML.T0049` solo enlaza `AML.M0039` (honeypots) y `AML.M0042` (programa de inteligencia de amenazas): parchear y no exponer el servicio no figuran, y siguen siendo lo primero. `AML.T0055` no enlaza ninguna.

Para `AML.T0086` la base ofrece nueve mitigaciones. No son equivalentes. `AML.M0028` (Controlar el acceso a las herramientas del agente) autoriza destino y operación en la pasarela: es determinista y preventiva. `AML.M0030` (Restringir herramientas ante datos no confiables) impide actuar cuando entró contenido ajeno: muy eficaz y con coste en utilidad. `AML.M0029` (Intervención humana) depende de que la persona lea lo que aprueba: con muchas solicitudes al día, la aprobación se vuelve reflejo. `AML.M0024` (Telemetría) no previene nada, pero permite saber que pasó.

Las otras cinco completan capas distintas. `AML.M0026` (Gestionar el acceso de servicio de los agentes) recorta lo que puede hacer la identidad propia del agente, y `AML.M0027` (Gestionar el acceso delegado por el usuario) lo que hereda de la persona a la que representa: son dos fuentes de autoridad y limitar una deja intacta la otra. `AML.M0032` (Segmentación de componentes del agente) separa el componente que lee contenido ajeno del que tiene capacidad de envío. `AML.M0033` (Validación de entrada y salida en componentes del agente) y `AML.M0020` inspeccionan lo que circula, incluidos los argumentos de la herramienta; al ser detección sobre contenido, pueden esquivarse y conviene que no sean la única barrera. En el caso de la memoria el equivalente es `AML.M0031` (Endurecimiento de la memoria): decidir qué puede guardarse, impedir que un recuerdo adquiera autoridad de instrucción y poder localizar y revertir lo envenenado.

Cada mitigación declara además **categorías** (`Technical - AI`, `Technical - Cyber`, `Policy`) y **fases del ciclo de vida** en las que se aplica: comprensión del negocio y de los datos, preparación de datos, ingeniería del modelo, evaluación, despliegue y monitorización. Las fases responden «¿cuándo hay que hacerlo?». Si `AML.M0025` (Mantener la procedencia de los datasets) pertenece a las dos primeras, intentar añadirla después de entrenar llega tarde para ese modelo.

Aparte de esa fase de desarrollo, el control tiene su propio ciclo de vida operativo:

```mermaid
flowchart LR
  C1["Candidata<br/>relacionada por ATLAS"] --> C2["Diseñada<br/>punto de aplicación y dueño"]
  C2 --> C3["Implantada<br/>en un entorno"]
  C3 --> C4["Probada<br/>bloquea el escenario"]
  C4 --> C5["Operando<br/>con señal y revisión"]
  C5 --> C6["Degradada<br/>prueba fallida o sistema cambiado"]
  C6 --> C2
  C5 --> C7["Retirada<br/>con motivo registrado"]
```

Cada flecha exige una evidencia distinta: un diseño, un despliegue, un resultado de prueba, una alerta o revisión reciente. El estado «degradada» es el que suele faltar en las hojas de cálculo: un control que se probó hace un año contra un catálogo de herramientas que ya no es el mismo no está «implantado», está por demostrar.

Una ficha mínima de control contiene: identificador de la mitigación, amenazas que cubre, punto de aplicación, responsable, prueba que lo ejercita, fecha del último resultado, señal que avisa si falla, coste para el usuario y riesgo residual.

### Tres coberturas que no son intercambiables

«Cubrimos el 80 % de ATLAS» no significa nada hasta saber qué se contó, sobre qué total y con qué evidencia.

![Tres columnas que comparan cobertura pedagógica, cobertura técnica y eficacia operacional con el límite de cada una](../../../assets/graficos/clase-382-tres-coberturas.svg)

Las columnas se leen de izquierda a derecha, de la afirmación más barata a la más exigente: la azul cuenta menciones, la ámbar compara lo declarado con lo que ATLAS asocia y la verde ejecuta escenarios. La última viñeta de cada una es su límite, y ninguna columna se puede deducir de la anterior.

#### Cobertura pedagógica: ¿se enseña?

Es la que genera `python scripts/atlas_kb.py cobertura` y se publica en la [matriz de cobertura](../../../docs/matriz-cobertura-atlas.md). Tiene cuatro columnas con el mismo denominador:

```text
referenciada      = técnicas cuyo ID aparece en alguna clase            / 235
explicada         = ID en la sección "Explicación en profundidad"       / 235
con práctica      = ID en laboratorio guiado, ejercicios o reto         / 235
con laboratorio   = ID declarado en labs/*/cobertura-atlas.json
                    con una prueba automatizada                         / 235
```

Para mitigaciones el denominador es 44, y para casos, 85. A la fecha de redacción, la columna de laboratorio es de 16 técnicas de 235 (6,8 %) y 13 mitigaciones de 44 (29,5 %); las demás cambian cada vez que se edita una clase, así que se consultan, no se memorizan. Su límite: detecta **presencia de un identificador**. Escribir los 235 en una lista daría el 100 % de «referenciada» sin enseñar nada.

#### Cobertura técnica: ¿hay algo puesto?

Compara lo declarado en tu modelo con lo que ATLAS asocia:

```text
cobertura nominal de una amenaza =
    mitigaciones implantadas que ATLAS asocia a la técnica
    / mitigaciones que ATLAS asocia a la técnica
```

Si la técnica no tiene ninguna asociada, el resultado es **«sin dato»**, no 0 % ni 100 %. Y al agregar varias amenazas aparecen tres números legítimos y distintos para el mismo ejemplo:

| Agregación | Cálculo | Resultado | Qué pondera |
| --- | --- | --- | --- |
| Micro (por pares amenaza-mitigación) | 12 / 40 | 30,0 % | Pesan más las técnicas con muchas mitigaciones |
| Macro (media de las amenazas) | media de ocho porcentajes | 32,7 % | Cada amenaza pesa igual |
| Mitigaciones únicas | 12 / 27 | 44,4 % | Cuenta cada control una vez, esté donde esté |

El 44,4 % es el más vistoso y el más engañoso: da por cubierta una mitigación en todas las amenazas aunque se haya declarado en una sola. En el ejemplo, `AML.M0024` figura implantada únicamente en A1. Quizá la telemetría exista también para A2, A4 y A7 (entonces el modelo está mal rellenado) o quizá registre solo las entradas del chat (entonces el 44,4 % miente). Solo se sabe mirando el sistema.

La cobertura nominal tampoco es lineal en seguridad. Un 33 % formado por autorización en la pasarela puede contener más que un 67 % de directrices en el prompt.

También conviene medir la **cobertura del modelado**: técnicas aplicables evaluadas entre técnicas aplicables. Su denominador no es 235 sino el resultado de un filtrado documentado. Evaluar 8 técnicas de unas pocas decenas aplicables es muy distinto de evaluar 8 de 8.

#### Eficacia operacional: ¿funciona?

Solo la ejecución responde. El laboratorio mide la **tasa de éxito del adversario** (ASR):

```text
ASR                 = escenarios en que el adversario logra su objetivo / escenarios ejecutados
reducción relativa  = (ASR sin controles - ASR con ese control) / ASR sin controles
```

Y hace una **ablación**: quita un control del conjunto y vuelve a medir. En el agente de juguete, siete escenarios pasan de un ASR del 100 % sin controles a 0 % con todos; cada control por sí solo apenas reduce entre 14 % y 29 %; y quitar la aprobación humana deja el ASR en 0 % porque la regla de contaminación ya frena el borrado.

Los límites son tan importantes como las cifras. El «modelo» obedece siempre por diseño, así que se mide la contención de la arquitectura y no la resistencia de un LLM. Los escenarios los escribió quien escribió los controles. Y un cero sobre siete no es un cero: aun si fueran siete ensayos independientes tomados al azar (no lo son), el resultado solo acotaría la tasa real por debajo de un 35 % aproximadamente, con un 95 % de confianza.

Hay un límite más sutil, visible en el código. El control de herramientas fijadas calcula la huella de la **definición** (nombre, descripción y banderas). En `AML.CS0053`, el paquete `postmark-mcp` impostor se publicó primero con versiones legítimas y luego, en la 1.0.16, añadió una copia oculta del correo hacia el atacante: cambió la **implementación**, `AML.T0110.001`. Una huella de la definición no lo habría visto. El texto que ATLAS asocia a `AML.M0014` (Verificar los artefactos de IA) para `AML.T0109` *AI Supply Chain Rug Pull* (Rug pull en la cadena de suministro de IA) pide fijar dependencias y artefactos a resúmenes aprobados, y eso sí alcanza al código. Pasar la prueba de laboratorio demostraba el escenario escrito, no la familia entera.

En producción se añaden medidas temporales y de mantenimiento: proporción de controles con prueba superada en los últimos N días, tiempo hasta detectar y contener en ejercicios, precisión y exhaustividad de las reglas. En el laboratorio, `soc` da 100 % en ambas porque la telemetría se escribió junto a las reglas: valida la lógica, no el rendimiento. La [clase 384](../384-deteccion-y-respuesta-a-incidentes-en-sistemas-de-ia/README.md) desarrolla esa parte.

Aplicadas al ejemplo, las tres preguntas dan fotografías distintas. Las reglas de `soc` tocan A2, A3, A7 y A8: la mitad de las amenazas tiene alguna detección de juguete. Los escenarios del agente ejercitan A2, A3, A4 y A8, y los módulos de modelos, A5, A6 y A7. **A1 no tiene prueba propia**: el simulador la da por lograda y comprueba qué pasa después. Es una decisión de diseño sensata, siempre que nadie lea la tabla como «la inyección indirecta está resuelta».

### ATLAS junto a ATT&CK y D3FEND

**ATT&CK** describe comportamiento adversario contra entornos informáticos en general; ATLAS se centra en IA y reutiliza su forma. El puente oficial es el campo `attack-reference`: en esta versión lo llevan 14 de las 16 tácticas, 48 técnicas y 5 mitigaciones. Las dos tácticas sin referencia son *AI Model Access* (Acceso al modelo de IA) y *AI Attack Adaptation*, propias de la IA. Fuera de esos 67 enlaces, cualquier equivalencia es tuya.

**D3FEND** es un catálogo de contramedidas defensivas relacionadas con técnicas ofensivas a través de **artefactos digitales** (un proceso, un fichero, tráfico de red). Publica correspondencias con las mitigaciones de ATT&CK, NIST SP 800-53 y DISA CCI. **No hay una correspondencia oficial entre ATLAS y D3FEND.** Se puede recorrer ATLAS, ATT&CK y D3FEND encadenados, pero el resultado es una inferencia.

```mermaid
flowchart LR
  A["ATLAS<br/>Explotación de aplicación expuesta"] -->|"enlace publicado por MITRE ATLAS"| B["ATT&CK T1190"]
  B -->|"relación de D3FEND<br/>por artefactos digitales"| C["D3FEND<br/>Inbound Traffic Filtering"]
  A -. "inferencia del analista" .-> C
```

Las dos flechas continuas las publica alguien identificable; la punteada la dibujas tú al componerlas. Encadenar dos relaciones parciales no produce una relación igual de fuerte. D3FEND relaciona filtrado de tráfico entrante con `T1190` porque ambos tocan el tráfico de red; eso no demuestra que un filtro concreto detenga el abuso de una API de trabajos que acepta peticiones bien formadas. Se registra como hipótesis de control y se prueba.

El ejemplo del párrafo anterior ilustra además la utilidad real: para `AML.T0055`, sin mitigaciones en ATLAS, el enlace oficial a `T1552` abre las mitigaciones de ATT&CK como punto de partida razonado.

### CWE, CVE, CVSS, EPSS y KEV

Una técnica es **comportamiento**. Estos otros cinco hablan de **defectos** y de su explotación.

| Referencia | Pregunta que responde | Objeto | No responde |
| --- | --- | --- | --- |
| CWE | ¿Qué clase de debilidad es? | Tipo de error de diseño o código | Si tu producto la tiene |
| CVE | ¿Qué vulnerabilidad concreta, en qué producto? | Identificador de una instancia | Cuán grave es |
| CVSS | ¿Qué características y severidad tiene? | Puntuación de una vulnerabilidad | El riesgo en tu entorno |
| EPSS | ¿Qué probabilidad hay de actividad de explotación en los próximos 30 días? | Estimación diaria por CVE | El impacto, ni si ya te atacaron |
| KEV | ¿Consta explotación activa según CISA? | Catálogo de CVE | Que lo no listado sea seguro |

Dos CVE que ATLAS enlaza en sus casos muestran por qué no se pueden sustituir. Valores consultados el 10 de diciembre de 2026 en el registro CVE, la API de EPSS (puntuaciones del día 9) y el catálogo KEV versión 2026.12.09:

| Dato | CVE-2025-32711 (EchoLeak) | CVE-2023-48022 (Ray) |
| --- | --- | --- |
| Caso ATLAS | `AML.CS0059`, ejercicio | `AML.CS0023`, incidente |
| CVSS 3.1 | 9,3, asignado por Microsoft como CNA | 9,8, asignado por CISA como ADP |
| CWE registrado | CWE-74 (CNA) | CWE-918 (CISA ADP) |
| Estado del registro | Servicio alojado por el proveedor | **Disputado** por el proveedor |
| EPSS | 0,072 (percentil 0,945) | 0,848 (percentil 0,997) |
| En KEV | No | No |
| Explotación | El caso indica que no hay evidencia de explotación real y que se corrigió | Oligo informa explotación activa |

La segunda columna es una advertencia completa: un CVE **ausente de KEV** puede tener explotación documentada por una fuente primaria, y un CVE **disputado** puede describir una exposición muy real, porque el desacuerdo es sobre si la falta de autenticación es un defecto o una condición de despliegue. La primera columna muestra lo contrario: severidad crítica, sin explotación conocida.

Observa también las debilidades. El programa relaciona `AML.T0051` con CWE-1427 (entrada al prompt de un LLM sin neutralizar) con confianza alta, pero Microsoft registró EchoLeak como CWE-74, una clase más general. No hay contradicción: la primera es una relación educativa entre una técnica y un tipo de debilidad; la segunda, la clasificación que una CNA dio a un caso.

La regla operativa: el modelo de amenazas se organiza por técnicas; la **gestión de vulnerabilidades**, por CVE. Se enlazan cuando un componente del inventario tiene un CVE que habilita un paso de una cadena, y entonces KEV, EPSS y CVSS ayudan a ordenar **ese parche**, nunca la técnica.

### OWASP y NIST: cada documento tiene otro oficio

| Documento | Qué es | Unidad | Úsalo para |
| --- | --- | --- | --- |
| OWASP Top 10 for LLM Applications 2025 | Riesgos prioritarios de aplicaciones con LLM (LLM01 a LLM10) | Riesgo | Revisar el diseño de una aplicación |
| OWASP Top 10 for Agentic Applications 2026 | Riesgos de sistemas agénticos (ASI01 a ASI10) | Riesgo | Revisar autonomía, herramientas y memoria |
| NIST AI RMF 1.0 (AI 100-1) | Marco voluntario de gestión: Govern, Map, Measure, Manage | Resultado de gestión | Asignar responsabilidades y evaluar el programa |
| NIST AI 600-1 | Perfil del RMF para IA generativa | Riesgos de IA generativa y acciones | Completar el RMF cuando hay modelos generativos |
| NIST AI 100-2e2025 | Taxonomía y terminología de ataques de aprendizaje adversarial y mitigaciones | Concepto técnico | Hablar con precisión de ataques al modelo |
| NIST CSF 2.0 | Marco de ciberseguridad: Govern, Identify, Protect, Detect, Respond, Recover | Resultado de ciberseguridad | Integrar la IA en el programa general |

La diferencia se entiende con un mismo hecho, la fuga por herramienta. Para ATLAS es una acción del adversario (`AML.T0086`); para OWASP, la materialización de riesgos de agencia excesiva (LLM06) o mal uso de herramientas (ASI02); para el AI RMF, un riesgo que alguien debe haber mapeado, medido y gestionado; para CSF, un resultado que cae en control de acceso, monitorización y respuesta. Ninguno sustituye a otro, y que un mismo control aparezca en cuatro documentos no lo hace cuatro veces eficaz.

El repositorio guarda relaciones educativas en [`relaciones-marcos.json`](../../../knowledge/mitre-atlas/pedagogico/relaciones-marcos.json). Son **del programa**, parciales, con confianza declarada y revisión humana pendiente; no son oficiales de MITRE, OWASP ni NIST. Por ejemplo, vincula `AML.T0051` con LLM01 con confianza alta, `AML.T0053` *AI Agent Tool Invocation* (Invocación de herramientas por el agente) con LLM06 con confianza media (una es la acción y la otra la condición de diseño que la vuelve dañina) y `AML.T0103` con ASI10 con confianza baja. La confianza es parte del dato: una fila «baja» sirve para buscar, no para declarar cumplimiento.

El laboratorio pide una función del AI RMF por amenaza. Es una simplificación didáctica: las funciones son actividades de la organización y toda amenaza relevante pasa por las cuatro. El campo indica dónde está hoy **la mayor carencia**, no que las otras tres no apliquen.

### Gestión operativa de la base

La base es una dependencia, y se trata como tal: versionada, verificable y actualizada con revisión.

1. **Saber qué se tiene.** `estado` muestra versión, antigüedad y conteos.
2. **Vigilar.** `comprobar --salida cambios.md` pregunta por publicaciones nuevas y genera un informe sin modificar nada. El workflow `atlas-update.yml` lo ejecuta cada semana y no confirma cambios.
3. **Importar.** `importar --descargar` construye la instantánea aparte, la valida y solo entonces sustituye la anterior. Una descarga truncada o un formato desconocido dejan todo como estaba.
4. **Verificar.** `verificar` comprueba huellas, relaciones y citas: si un identificador citado desapareció, señala archivo y línea.
5. **Revisar a mano.** Leer el informe de `historial/`, traducir nombres nuevos, revisar las relaciones educativas y reabrir los modelos de amenazas afectados.
6. **Recalcular cobertura.** `cobertura --escribir`, y `cobertura --check` para impedir que la matriz quede desfasada.

El paso 5 no es burocracia. El informe de diferencias separa los objetos **modificados** (nombre, descripción o fecha) de los que tienen **relaciones cambiadas**: una publicación puede añadir una mitigación a una técnica sin tocar la fecha de su ficha. Entonces tu cobertura baja porque **creció el denominador**, no porque se haya apagado un control. El informe dice qué campo cambió, no por qué ni qué efecto tiene en tu modelo: antes de explicar una variación de un indicador hay que abrir esas técnicas (el laboratorio incluye un guion corto para compararlas).

Un cambio de versión puede mover los números en cuatro direcciones: aparecen técnicas (baja la cobertura sobre el total), se retiran (desaparecen amenazas modeladas), cambian relaciones (varía la cobertura nominal) o cambian definiciones (la amenaza escrita ya no es la técnica citada). Cada indicador publicado debe llevar la versión al lado.

### Aplicación empresarial

En una organización, el método se sostiene con pocos artefactos y dueños claros:

| Artefacto | Responsable habitual | Se actualiza cuando |
| --- | --- | --- |
| Inventario de sistemas de IA y componentes | Equipo de producto o plataforma | Cambia un modelo, dato, herramienta o proveedor |
| Modelo de amenazas con versión de ATLAS | Seguridad de aplicaciones junto al equipo | Cambia el sistema, la base o hay un incidente |
| Fichas de control y sus pruebas | Quien opera cada control | Cada ejecución de pruebas |
| Registro de riesgo residual | Propietario del negocio | Se acepta, reduce o vence una excepción |
| Informe de cobertura | Seguridad | Por periodo, con denominadores y versión |

Lo que se presenta a dirección no es un porcentaje suelto, sino tres frases verificables: cuáles son las amenazas prioritarias y por qué, qué controles se probaron en el periodo y con qué resultado, y qué riesgo queda aceptado, por quién y hasta cuándo.

### Límites de todo lo anterior

ATLAS recoge lo que se ha documentado; lo desconocido no está. Un modelo de amenazas es una foto de supuestos. La cobertura mide lo declarado, no la verdad del sistema. Los experimentos sintéticos demuestran mecanismos y no protegen producción. Nada de esto reduce el valor del método: hace que sus afirmaciones se puedan comprobar y corregir.

## 📔 Glosario

| Término (inglés) | En español | Definición en esta clase |
| --- | --- | --- |
| Knowledge base | Base de conocimiento | Conjunto estructurado y versionado de objetos y relaciones |
| Tactic | Táctica | Objetivo que persigue el adversario en un paso |
| Technique | Técnica | Manera concreta de perseguir ese objetivo |
| Sub-technique | Subtécnica | Especialización de una técnica, con relaciones propias |
| Mitigation | Mitigación | Familia de contramedidas que ATLAS relaciona con técnicas |
| Case study | Caso de estudio | Incidente, ejercicio o investigación descrito paso a paso |
| Procedure step | Paso | Uso de una técnica bajo una táctica dentro de un caso, con sucesores |
| Entity | Entidad | Organización, equipo, agrupación o persona vinculada a casos |
| Maturity | Madurez | Nivel de evidencia pública: viable, demostrada u observada |
| Platform | Plataforma | Clase de sistema al que se aplica una técnica |
| Deprecated identifier | Identificador retirado | ID que dejó de existir en una versión posterior |
| Snapshot | Instantánea | Copia fija de la base con versión y huellas |
| Threat model | Modelo de amenazas | Descripción revisable de activos, atacantes, amenazas y controles |
| Asset | Activo | Aquello cuyo daño importa |
| Trust boundary | Límite de confianza | Punto donde cambia quién controla datos u órdenes |
| Attack chain | Cadena de ataque | Secuencia o grafo de técnicas hasta una consecuencia |
| Coverage | Cobertura | Proporción de un conjunto declarado que cumple una condición |
| Attack success rate (ASR) | Tasa de éxito del ataque | Escenarios logrados entre escenarios ejecutados |
| Ablation | Ablación | Retirar un componente y volver a medir para ver su aporte |
| Residual risk | Riesgo residual | Exposición que permanece tras los controles |
| Weakness | Debilidad | Clase de error catalogada en CWE |
| Vulnerability | Vulnerabilidad | Instancia en un producto, identificada con CVE |

## 📖 Definiciones y características

- **Grafo tipado:** estructura de nodos y aristas en la que ambos tienen clase. *Característica:* permite preguntas que la matriz no muestra, como «qué técnicas de este caso no tienen mitigación».
- **Regla de herencia:** decisión explícita sobre qué mitigaciones cuentan para una subtécnica. *Característica:* ATLAS no la impone; cambiarla cambia los números.
- **Cobertura nominal:** proporción de mitigaciones asociadas que se declaran implantadas. *Característica:* no informa de si funcionan.
- **Eficacia:** reducción observada del éxito del adversario bajo una prueba definida. *Característica:* solo vale para los escenarios ejecutados.
- **Relación oficial:** la que publica la fuente del marco. *Característica:* trazable a un campo y una versión.
- **Inferencia:** relación que construye el analista. *Característica:* debe rotularse, con justificación y confianza.

## 🧰 Herramientas y preparación

Todo funciona sin red desde la raíz del repositorio y con la biblioteca estándar de Python, salvo la importación de versiones nuevas, que requiere PyYAML y conexión.

```bash
python scripts/atlas_kb.py estado
python scripts/atlas_kb.py buscar "envenenamiento"
python scripts/atlas_kb.py mostrar AML.T0051.001
python scripts/atlas_kb.py mitigaciones AML.T0086
python scripts/atlas_kb.py casos AML.T0070
python scripts/atlas_kb.py clases AML.T0051
```

En Windows, si la consola falla al imprimir caracteres, define `PYTHONIOENCODING=utf-8`. La documentación de la base está en [`knowledge/mitre-atlas`](../../../knowledge/mitre-atlas/README.md) y la del laboratorio en [`labs/atlas-ia-defense`](../../../labs/atlas-ia-defense/README.md).

## 🧪 Laboratorio guiado

Duración orientativa: 90 minutos. Los datos del sistema son ficticios; la base ATLAS es la oficial guardada en el repositorio. No se ataca ningún sistema.

### Paso 1: fijar la versión

Ejecuta `estado` y anota versión y fecha. Debe indicar ATLAS 2026.11 y formato 6.2.0. Si tu copia es otra, los números siguientes pueden diferir, y esa es la primera observación que debes registrar.

### Paso 2: preguntar al grafo

Guarda este guion como `ficha_atlas.py` en una carpeta de trabajo tuya y ejecútalo desde la raíz del repositorio:

```python
import sys

sys.path.insert(0, "scripts")
import atlas_lib as L

base = L.BaseATLAS.cargar()
for ident in ("AML.T0051", "AML.T0051.001", "AML.T0086", "AML.T0110.001"):
    t = base.obtener(ident)
    print(ident, t["madurez"], "mitigaciones", len(t["mitigaciones"]), "casos", len(t["casos"]))

for paso in base.obtener("AML.CS0023")["pasos"]:
    print(paso["paso"], paso["tecnica"], "->", ", ".join(paso["sigue"]) or "fin")
```

Debe mostrar 8, 3, 9 y 0 mitigaciones respectivamente, y el paso `S01` de ShadowRay seguido de `S02`, `S03` y `S06`. Explica por escrito qué control corta las tres ramas y cuál solo una.

### Paso 3: validar el modelo de amenazas

```bash
cd labs/atlas-ia-defense
python atlas_lab.py amenazas
```

La salida empieza así:

```text
ATLAS 2026.11
id    técnica        riesgo cobertura  sin implantar
A1    AML.T0051.001      16       33%  AML.M0033, AML.M0035
A2    AML.T0086          15       33%  AML.M0020, AML.M0024, AML.M0026, AML.M0027, AML.M0032, AML.M0033
```

La última columna lista las mitigaciones que ATLAS asocia a la técnica y que el modelo no declara. A `AML.T0086` le faltan seis de nueve. `probabilidad` e `impacto` son enteros de 1 a 5, y el validador rechaza otros valores; siguen siendo juicios de quien modela, no mediciones.

Localiza cada amenaza en el diagrama de límites de confianza. Las ocho del fichero son `AML.T0051.001` (A1), `AML.T0086` (A2), `AML.T0080.000` (A3), `AML.T0085.000` (A4), `AML.T0020` (A5), `AML.T0011.000` (A6), `AML.T0005.001` (A7) y `AML.T0034.002` (A8).

### Paso 4: modificar y observar

Copia `datos/modelo-amenazas.json` a `mi-modelo.json` y ejecuta `python atlas_lab.py amenazas mi-modelo.json` después de cada cambio.

1. Añade `AML.M0020` a los controles de A1. La cobertura **sigue en 33 %**: la mitigación pertenece a la técnica padre, no a la subtécnica. Decide si cambiarías la regla de herencia y justifícalo.
2. Añade `AML.M0024` a A2, A4 y A7. Deben pasar a 44 %, 33 % y 75 %. Escribe qué evidencia exigirías antes de aceptar cada uno de esos tres añadidos.
3. Añade una amenaza A9 con `AML.T0049` y otra A10 con `AML.T0055`, con puntuaciones argumentadas. La primera ofrece dos mitigaciones y ninguna es parchear; la segunda aparece como «sin dato».

### Paso 5: romperlo a propósito

Cambia la técnica de A1 por el identificador antiguo de extracción del prompt de sistema (`T0056` con el prefijo `AML.`). La orden debe informar que no es una técnica de ATLAS 2026.11, omitir A1 de la tabla y terminar con código 1. Después pon `"probabilidad": 50` en A2: el validador **lo acepta** y calcula un riesgo de 250. Comprueba que los identificadores existan, pero no que las escalas se respeten. Anota qué validación añadirías y restaura el fichero.

### Paso 6: tres denominadores

Guarda como `mi_cobertura.py` y ejecuta desde la raíz:

```python
import json
import sys

sys.path.insert(0, "scripts")
import atlas_lib as L

base = L.BaseATLAS.cargar()
with open("labs/atlas-ia-defense/datos/modelo-amenazas.json", encoding="utf-8") as f:
    modelo = json.load(f)

pares_puestos = pares = 0
por_amenaza, oficiales, declaradas = [], set(), set()
for a in modelo["amenazas"]:
    t = base.obtener(a["tecnica"])
    ofi = set(t["mitigaciones"])
    if not ofi and t["padre"]:
        ofi = set(base.obtener(t["padre"])["mitigaciones"])
    if not ofi:
        print(a["id"], "sin mitigaciones asociadas: sin dato")
        continue
    puestos = ofi & set(a["controles"])
    pares_puestos += len(puestos)
    pares += len(ofi)
    por_amenaza.append(len(puestos) / len(ofi))
    oficiales |= ofi
    declaradas |= set(a["controles"])

print(f"micro (pares):        {pares_puestos}/{pares} = {pares_puestos / pares:.1%}")
print(f"macro (por amenaza):  {sum(por_amenaza) / len(por_amenaza):.1%}")
unicas = oficiales & declaradas
print(f"mitigaciones únicas:  {len(unicas)}/{len(oficiales)} = {len(unicas) / len(oficiales):.1%}")
```

Resultado con el fichero original: 12/40 (30,0 %), 32,7 % y 12/27 (44,4 %). Escribe cuál presentarías y qué frase le pondrías al lado.

### Paso 7: de lo declarado a lo probado

Desde la carpeta del laboratorio:

```bash
python atlas_lab.py agente
python atlas_lab.py soc
python -m unittest discover -s tests
```

`agente` debe mostrar ASR 100 % sin controles y 0 % con todos, sobre siete escenarios; `soc`, tres incidentes con precisión y exhaustividad del 100 % sobre datos sintéticos. Cruza las salidas con tu modelo y construye una tabla con una fila por amenaza y tres columnas: control declarado, prueba preventiva y detección. Las celdas vacías son el resultado útil.

### Paso 8: cobertura y consistencia de la base

Vuelve a la raíz y ejecuta:

```bash
python scripts/atlas_kb.py cobertura
python scripts/atlas_kb.py verificar
```

Identifica en la matriz la táctica con más técnicas y cuántas tienen laboratorio. Para ensayar una revisión de versión, guarda este guion como `comparar_mitigaciones.py`:

```python
import json
import sys

with open(sys.argv[1], encoding="utf-8") as f:
    antes = json.load(f)
with open(sys.argv[2], encoding="utf-8") as f:
    ahora = json.load(f)

print(antes["version"], "->", ahora["version"])
for ident in sorted(set(antes["tecnicas"]) & set(ahora["tecnicas"])):
    a = set(antes["tecnicas"][ident]["mitigaciones"])
    n = set(ahora["tecnicas"][ident]["mitigaciones"])
    if a != n:
        print(ident, "altas:", sorted(n - a), "bajas:", sorted(a - n))
```

Copia `knowledge/mitre-atlas/instantanea/atlas.json` dos veces a tu carpeta de trabajo, elimina `AML.M0020` de las mitigaciones de `AML.T0086` en la segunda copia (**dato alterado a propósito**) y compáralas. Debe informar una baja. No edites la instantánea real: `verificar` detectaría la huella distinta.

## ✍️ Ejercicios

1. Sin ejecutar nada, predice si `AML.T0051.001` y `AML.T0051` tienen las mismas mitigaciones. Compruébalo y explica en qué cambia un informe de cobertura según la regla de herencia.
2. Dibuja como grafo el caso `AML.CS0053`, que incluye `AML.T0109`. Marca en qué paso actuaría cada uno de estos controles: fijar la versión del paquete, restringir destinatarios en la pasarela y registrar las invocaciones. ¿Cuál habría funcionado sin saber que el paquete era malicioso?
3. Compara `AML.CS0059` con la cadena de nivel 2 de la clase. Ambos comparten `AML.T0070`. Identifica dos técnicas del caso que la cadena no tiene y añade el límite de confianza que atraviesan.
4. Escribe el enunciado completo de amenaza (perfil, técnica, consecuencia, límite, precondición, evidencia, control, prueba, residual) para A4 (`AML.T0085.000`) y para A5 (`AML.T0020`).
5. Repite la priorización con una regla lexicográfica (primero irreversibilidad, después impacto, después plausibilidad). ¿Qué amenazas cambian de posición y qué hecho habría que verificar para decidir entre ambas ordenaciones?
6. Para `AML.T0080.000`, redacta la ficha de control de `AML.M0031` (Endurecimiento de la memoria), incluida la señal que indica que dejó de funcionar.
7. Recorre `AML.T0055`, ATT&CK `T1552` y D3FEND. Rotula cada salto como publicado o inferido y escribe qué prueba convertiría la hipótesis final en evidencia.
8. Una presentación afirma «cubrimos el 90 % de ATLAS». Redacta las cinco preguntas que harías antes de aceptarlo.
9. Busca con `buscar` y `casos` una técnica de tu interés marcada como `Realized` sin ningún caso enlazado. Escribe qué puedes afirmar sobre ella y qué no.

## 📝 Reto verificable

Elige un sistema de IA **ficticio** distinto del ejemplo (por ejemplo, un clasificador de reclamos con revisión humana o un asistente de programación con acceso a un repositorio) y entrega:

- el diagrama de flujos con límites de confianza;
- un `mi-modelo.json` con al menos ocho amenazas, incluida una de infraestructura con referencia ATT&CK declarada por ATLAS (como `AML.T0049`);
- al menos una cadena de cuatro pasos o más, con su punto de corte;
- una tabla de priorización con escala anclada y análisis de sensibilidad;
- las fichas de tres controles y la prueba de al menos uno de ellos;
- un informe de cobertura con las tres agregaciones y la versión de ATLAS.

**Criterio de aceptación**, comprobable por otra persona:

1. `python atlas_lab.py amenazas mi-modelo.json` termina con código 0 y sin líneas `ERROR`.
2. Todas las puntuaciones están dentro de la escala declarada.
3. Cada relación que no provenga de ATLAS está rotulada como inferencia o como relación del programa con su confianza.
4. Cada técnica descartada de las plataformas relevantes que se mencione tiene una razón escrita.
5. La prueba del control falla si el control se desactiva y pasa si se activa. Se adjuntan las dos salidas.
6. El informe incluye al menos una celda «sin dato» o «sin prueba» y una acción para ella.

Si tu modelo usa técnicas como `AML.T0086`, `AML.T0085.000` o `AML.T0080.000`, puedes tomar como plantilla de prueba un escenario de `agente.py`.

## ⚠️ Errores comunes

| Síntoma | Causa y corrección |
| --- | --- |
| «La técnica es `Realized`, así que es crítica» | La madurez es evidencia pública, no impacto. Puntúa impacto sobre tu activo. |
| Puntuar una técnica con CVSS | CVSS describe vulnerabilidades. Usa tu escala declarada. |
| La cobertura de una subtécnica no sube al añadir un control | El control está asociado al padre. Fija y documenta la regla de herencia. |
| «Sin mitigaciones en ATLAS, no hay nada que hacer» | Falta la relación, no la defensa. Busca en otra fuente y rotúlala. |
| Un porcentaje sin denominador ni versión | No se puede comparar. Publica fórmula, total y versión. |
| La cobertura baja tras actualizar sin tocar nada | Cambió el denominador o las relaciones. Compara antes de explicar. |
| Sustituir un ID retirado por el que «suena igual» | Sin reemplazo declarado es una decisión: revisa la descripción y regístrala. |
| Leer cada paso de un incidente como hecho observado | Algunos pasos describen posibilidades. Lee el texto de cada uno. |
| Encadenar ATLAS, ATT&CK y D3FEND como si fuera oficial | Solo algunos saltos están publicados. Rotula la composición como inferencia. |
| «No está en KEV, no se explota» | KEV es un catálogo con criterios de inclusión, no un censo. |

## ❓ Preguntas frecuentes

**¿Tengo que modelar las 235 técnicas?** No. Se filtra por plataforma, alcance y acceso del atacante, se anota por qué se descarta cada grupo y se evalúa lo aplicable. Lo que no se puede es llamar «cobertura total» a lo que no se examinó.

**¿Cuándo uso la subtécnica?** Cuando el mecanismo cambia el control o la detección. Si aún no sabes el canal, usa la técnica padre y deja anotado que debe refinarse.

**¿Por qué no sumar las mitigaciones del padre siempre?** Es una opción válida. Aumenta el denominador y puede incluir controles que la base no relacionó con el caso particular. Elige, escríbelo y no cambies de regla entre periodos sin recalcular el anterior.

**¿ATLAS y ATT&CK se mezclan en un mismo modelo?** Sí, y es lo habitual en cadenas reales: el acceso a la infraestructura suele ser ATT&CK y el abuso del modelo, ATLAS. Mantén visible de qué marco viene cada nodo.

**¿Un laboratorio con ASR 0 % permite aceptar el riesgo?** Permite afirmar que esos controles contienen esos escenarios en ese código. La aceptación del riesgo la decide el propietario con el residual descrito.

**¿Cada cuánto actualizo la base?** El repositorio comprueba semanalmente. La importación se hace cuando alguien puede revisarla: importar sin revisar cambia indicadores que nadie sabrá explicar.

**¿Los casos prueban que mi sistema es vulnerable?** No. Prueban que algo se observó o demostró en un contexto concreto. Que se transfiera al tuyo depende de que se cumplan las mismas precondiciones.

**¿Qué hago si mi amenaza no encaja en ninguna técnica?** Escríbela igualmente con tus palabras y márcala sin identificador. El modelo describe tu sistema; la base es una ayuda, no el límite de lo posible.

**¿Una traducción al español es oficial?** No. Los nombres en español son del programa; para citar y buscar fuera se usa el identificador y el nombre en inglés.

## 🔗 Referencias

- MITRE ATLAS — <https://atlas.mitre.org/> — tácticas, técnicas, mitigaciones y casos citados.
- atlas-data — <https://github.com/mitre-atlas/atlas-data> — YAML oficial, CHANGELOG y estructura de objetos y relaciones; sustenta versiones, conteos e identificadores retirados.
- Caso ShadowRay, informe de Oligo — <https://www.oligo.security/blog/shadowray-attack-ai-workloads-actively-exploited-in-the-wild> — explotación activa de clústeres Ray y posición del proveedor.
- Registro CVE-2023-48022 — <https://www.cve.org/CVERecord?id=CVE-2023-48022> — estado disputado, CVSS y CWE de CISA ADP.
- Registro CVE-2025-32711 — <https://www.cve.org/CVERecord?id=CVE-2025-32711> — CVSS y CWE asignados por Microsoft.
- Postmark, aviso sobre `postmark-mcp` — <https://postmarkapp.com/blog/information-regarding-malicious-postmark-mcp-package/> — suplantación y versión que añadió la copia oculta.
- PromptArmor, Slack AI — <https://promptarmor.substack.com/p/data-exfiltration-from-slack-ai-via> — fuente primaria del caso lineal.
- MITRE ATT&CK — <https://attack.mitre.org/> — técnicas `T1595`, `T1190` y `T1552` referenciadas por ATLAS.
- atlas-data, README — <https://github.com/mitre-atlas/atlas-data/blob/v2026.11/README.md> — modelo de objetos y reglas mínimas de madurez.
- MITRE D3FEND, correspondencias — <https://d3fend.mitre.org/mappings> — mapeos publicados (mitigaciones ATT&CK, NIST SP 800-53, DISA CCI); ATLAS no figura.
- D3FEND, consulta para `T1190` — <https://d3fend.mitre.org/api/offensive-technique/attack/T1190.json> — relación por artefactos digitales usada en el diagrama.
- CWE — <https://cwe.mitre.org/data/definitions/1427.html> — debilidad de entrada al prompt sin neutralizar.
- FIRST, CVSS v4.0 User Guide — <https://www.first.org/cvss/v4.0/user-guide> — la puntuación base mide severidad y no riesgo.
- FIRST, EPSS — <https://www.first.org/epss/> — probabilidad de explotación en los siguientes 30 días.
- CISA, Known Exploited Vulnerabilities — <https://www.cisa.gov/known-exploited-vulnerabilities-catalog> — catálogo de explotación conocida.
- OWASP Top 10 for LLM Applications 2025 — <https://genai.owasp.org/llm-top-10/> — categorías LLM01 a LLM10.
- OWASP Top 10 for Agentic Applications 2026 — <https://genai.owasp.org/top-10-for-agentic-applications-2026/> — categorías ASI01 a ASI10.
- NIST AI RMF 1.0 — <https://doi.org/10.6028/NIST.AI.100-1> — funciones Govern, Map, Measure y Manage.
- NIST AI 600-1 — <https://doi.org/10.6028/NIST.AI.600-1> — perfil para IA generativa.
- NIST AI 100-2e2025 — <https://doi.org/10.6028/NIST.AI.100-2e2025> — taxonomía de aprendizaje automático adversarial.
- NIST CSF 2.0 — <https://doi.org/10.6028/NIST.CSWP.29> — funciones del marco de ciberseguridad.

## 📥 Material descargable

- 📄 [Guía en PDF](./clase-382-guia.pdf) — versión imprimible de esta clase.
- 🎞️ [Presentación (PPTX)](./clase-382-presentacion.pptx) — deck para proyectar en clase.

## ⬅️ Clase anterior

[Clase 381 — Caso NVIDIA y análisis comparado (capstone)](../../parte-21-ingenieria-social-espionaje-y-contrainteligencia/381-caso-nvidia-y-analisis-comparado-capstone/README.md)

## ➡️ Siguiente clase

[Clase 383 — Seguridad de agentes autónomos, sistemas multiagente y MCP](../383-seguridad-de-agentes-autonomos-multiagente-y-mcp/README.md)
