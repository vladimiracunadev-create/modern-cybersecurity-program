# Clase 384 — Detección y respuesta a incidentes en sistemas de IA

> Parte: **22 — Defensa avanzada de sistemas de IA con MITRE ATLAS** · Fuente: *MITRE ATLAS 2026.11* · *NIST SP 800-61 Rev. 3* · *Sigma Specification 2.1.0*
> ⏱️ Duración estimada: **180 min** · Nivel: **Avanzado**

---

## 🎯 Objetivo

Aprender a darse cuenta de que un sistema de IA está siendo atacado y a responder sin destruir la prueba de lo ocurrido ni apagar más de lo necesario. La clase recorre el camino completo: qué registrar y cuánto contenido guardar, cómo convertir una conducta adversaria descrita en MITRE ATLAS en una detección comprobable, cómo unir señales dispersas en un incidente, cómo decidir su gravedad, cómo medir si la detección sirve, cómo contener un modelo, un agente, una memoria o un índice, qué evidencia preservar y cómo saber que la recuperación y los controles funcionan.

La [clase 298](../../parte-15-seguridad-de-ia-y-machine-learning/298-ia-aplicada-a-la-defensa-deteccion-y-soc/README.md) trató la IA como herramienta del defensor. Aquí la IA es el activo que se defiende.

## 📚 Resultados de aprendizaje

Al finalizar, el alumno podrá:

1. **Diseñar** un esquema de telemetría para una aplicación con modelo, recuperación, memoria y herramientas, distinguiendo lo solicitado, lo autorizado y lo ejecutado.
2. **Justificar** qué contenido se guarda completo, redactado, por referencia o no se guarda, ponderando investigación y privacidad.
3. **Escribir** detecciones por comportamiento relacionadas con técnicas ATLAS, incluida una correlación en formato Sigma, declarando sus datos requeridos y sus límites.
4. **Correlacionar** alertas por sesión, identidad y objetos persistentes, y **clasificar** un incidente separando severidad, confianza y prioridad.
5. **Calcular** precisión, exhaustividad, tasa de falsos positivos y tiempo de detección, y **explicar** por qué cada cifra puede engañar.
6. **Planificar** la contención, la preservación de evidencia y la recuperación de un incidente de IA con acciones reversibles y verificables.
7. **Evaluar** la eficacia de un control de detección o respuesta con pruebas que puedan fallar.

## 🗺️ Temas

| # | Tema | Por qué importa |
|---|------|-----------------|
| 1 | Qué cambia en un incidente de IA | Evita investigar un agente como si fuera un servidor web |
| 2 | Evento, alerta e incidente | Un vocabulario preciso evita declarar de más o de menos |
| 3 | Qué registrar (AML.M0024) | Sin el dato no hay detección ni investigación |
| 4 | Privacidad, minimización y retención | La telemetría de IA contiene lo que las personas escriben |
| 5 | Detecciones por comportamiento mapeadas a ATLAS | El texto del ataque cambia, el efecto deja rastro |
| 6 | Reglas Sigma y sus límites | Portabilidad parcial, no integración garantizada |
| 7 | Correlación entre sesiones, identidades y objetos | Muchos ataques no caben en un solo evento |
| 8 | Triage y severidad | Atender primero lo que más daño puede hacer |
| 9 | Métricas de detección y tiempos | Una cifra sin unidad ni contexto engaña |
| 10 | Preparación según NIST SP 800-61 Rev. 3 | La respuesta se construye antes del incidente |
| 11 | Contención específica de sistemas de IA | Revocar, congelar, retirar, revertir y rotar |
| 12 | Evidencia forense | Un contexto que no se guardó no se reconstruye |
| 13 | Recuperación y lecciones | Volver sin reintroducir la causa |
| 14 | Interoperabilidad con el SIEM | El sistema de IA no se vigila en una isla |
| 15 | Eficacia de los controles y casos documentados | Un control sin prueba es una intención |

## 🧱 Prerrequisitos

- [Clase 382](../382-mitre-atlas-a-fondo-modelado-de-amenazas-y-cobertura/README.md) (modelo de amenazas con ATLAS) y [clase 383](../383-seguridad-de-agentes-autonomos-multiagente-y-mcp/README.md) (autoridad, memoria y herramientas de agentes).
- [Clase 297](../../parte-15-seguridad-de-ia-y-machine-learning/297-seguridad-de-aplicaciones-con-llm-rag-y-agentes/README.md): arquitectura de recuperación aumentada (RAG) y agentes.
- [Clase 199](../../parte-8-blue-team-deteccion-y-soc/199-ingenieria-de-deteccion-como-disciplina/README.md): ciclo de vida de una detección. Aquí se aplica, no se repite.
- [Clase 215](../../parte-9-forense-digital-y-respuesta-a-incidentes/215-playbooks-de-respuesta-a-incidentes/README.md) y [clase 216](../../parte-9-forense-digital-y-respuesta-a-incidentes/216-contencion-erradicacion-y-recuperacion/README.md): playbooks, contención, erradicación y recuperación generales.
- Python 3.10 o posterior y lectura básica de JSON y YAML.

## 🧠 Explicación en profundidad

### Un incidente que no deja el rastro que se espera

Un ejemplo **ficticio** sirve para fijar el problema. Una empresa tiene un asistente de soporte que lee tickets, consulta una base de conocimiento y puede enviar correos. Un martes, un cliente recibe un mensaje con datos de otro cliente. El equipo abre los registros del servidor web y ve peticiones correctas, con código 200, de un usuario autenticado. El antimalware no reporta nada. No hubo explotación de memoria, ni binario nuevo, ni inicio de sesión extraño.

Lo que pasó fue otra cosa. Alguien escribió, semanas antes, un ticket con instrucciones disfrazadas de descripción de un problema. El ticket se indexó en la base de conocimiento. El martes, una consulta corriente hizo que el sistema recuperara ese texto y lo pusiera en el contexto del modelo, que lo trató como una instrucción y usó la herramienta de correo, que tenía permiso para escribir a cualquier destinatario. Cada componente hizo lo que estaba configurado para hacer.

En términos sencillos: en estos sistemas, **los datos pueden actuar como órdenes**, y el daño lo ejecuta un componente legítimo con credenciales legítimas. En términos formales: el modelo recibe en un mismo canal de entrada instrucciones de quien lo despliega y contenido de origen no confiable, sin una separación que pueda hacerse cumplir dentro del propio modelo, de modo que la integridad del comportamiento depende de controles externos. ATLAS llama a esto *LLM Prompt Injection: Indirect* (AML.T0051.001, inyección de prompts indirecta) y a la salida de datos *Exfiltration via AI Agent Tool Invocation* (AML.T0086, exfiltración mediante herramientas del agente). Cómo funciona la inyección está en la [clase 296](../../parte-15-seguridad-de-ia-y-machine-learning/296-prompt-injection-y-jailbreaks/README.md); aquí interesa qué habría permitido verla.

### Qué cambia respecto de un incidente clásico

La respuesta a incidentes que se estudió en la Parte 9 sigue siendo válida. Cambian cinco propiedades del objeto investigado, y cada una obliga a una decisión distinta.

| Propiedad | Qué significa | Consecuencia para el defensor |
|---|---|---|
| Comportamiento no determinista | La misma entrada puede producir salidas distintas | Reproducir no es garantía, hay que guardar lo que ocurrió |
| Instrucciones y datos mezclados | Un documento puede alterar la conducta | El origen y la confianza de cada fragmento son telemetría de seguridad |
| Estado persistente | Memoria, índices y resúmenes sobreviven a la sesión | Cerrar la sesión o rotar la clave puede no erradicar nada |
| Artefactos versionados que cambian la conducta | Modelo, plantilla, definición de herramienta, índice | «Qué versión estaba activa» es una pregunta forense |
| Autoridad delegada | El agente actúa con permisos propios o del usuario | Contener es recortar identidades y herramientas, no solo aislar máquinas |

La consecuencia general es que la unidad de investigación deja de ser la máquina. Pasa a ser una **cadena**: quién pidió, qué entró en el contexto, qué decidió el sistema, qué se autorizó y qué efecto quedó en el mundo.

### Evento, alerta e incidente

Antes de detectar conviene fijar las palabras, porque en un equipo mezclado de desarrollo, datos y seguridad se usan de formas distintas.

Un **evento** es cualquier suceso observable en un activo: una petición de inferencia, una recuperación de documentos, una escritura en memoria. NIST SP 800-61 Rev. 3 recoge en su glosario esa idea amplia y reserva **incidente de ciberseguridad** para lo que compromete, real o inminentemente y sin autorización, la integridad, confidencialidad o disponibilidad de información o sistemas, o viola la ley o las políticas de seguridad. Entre ambos está la **alerta**: la decisión automática de que un evento o conjunto de eventos merece revisión. Una alerta es una hipótesis. Un incidente se declara cuando alguien, con criterios escritos, concluye que la hipótesis se sostiene.

De aquí se sigue una regla que recorre toda la clase: **una señal no es una prueba**. Un volumen alto de consultas es compatible con la replicación de un modelo, con un cliente nuevo y con un proceso nocturno aprobado. La detección reduce millones de eventos a unos pocos que alguien puede examinar; no sustituye el examen.

### Qué registrar: la mitigación de telemetría de ATLAS

La mitigación *AI Telemetry Logging and Monitoring* (AML.M0024, registro y monitorización de telemetría de IA) pide registrar y vigilar a lo largo del ciclo de vida de la IA los accesos, cambios y operaciones relevantes para la seguridad, conservar suficiente contexto para seguir la actividad entre componentes, e identificar conductas coordinadas entre cuentas y vías de acceso. Cuatro matices de su texto de la versión 2026.11 tienen consecuencias prácticas:

- Para sistemas agénticos, **distinguir las acciones solicitadas de las realmente ejecutadas**, usando registros de servicio independientes cuando existan.
- Tratar las explicaciones y resúmenes que genera el modelo como contexto de apoyo, **no como evidencia** de que algo se ejecutó.
- Proteger la telemetría contra acceso, modificación o borrado, y vigilar los huecos de cobertura.
- Limitar el contenido sensible mediante metadatos, referencias o redacción cuando conserven valor investigativo, con retención adecuada.

El criterio para decidir cada campo es la pregunta que contestará durante una investigación. Si no responde a ninguna, sobra; si una pregunta no tiene campo, hay un punto ciego.

| Capa | Campos mínimos | Pregunta que contestan |
|---|---|---|
| Identidad y sesión | usuario o servicio, identidad del agente, sesión, traza, origen | ¿Quién inició esto y con qué identidad actuó el sistema? |
| Inferencia | modelo, versión o huella, plantilla de sistema versionada, parámetros, tamaño de entrada y salida, motivo de parada | ¿Qué configuración exacta respondió y cuánto consumió? |
| Recuperación (RAG) | identificador y versión de cada fragmento, origen, nivel de confianza, puntuación, filtro de permisos aplicado | ¿Qué texto ajeno entró en el contexto? |
| Memoria | operación, identificador del registro, ámbito, autor, fuente, valor anterior | ¿Quién escribió este recuerdo y quién lo leyó después? |
| Herramientas | nombre, huella de la definición, argumentos o referencia a ellos, decisión de autorización, aprobación humana, resultado | ¿Qué se pidió, qué se permitió y qué ocurrió? |
| Artefactos y cambios | despliegue, cambio de modelo, índice, plantilla, política o permiso, con autor | ¿Qué cambió antes de que empezara la conducta anómala? |
| Consumo | tokens, llamadas, iteraciones, profundidad de delegación, coste estimado | ¿Hay un bucle o un abuso de recursos? |

Un evento de ejecución de herramienta podría verse así. El esquema es **ficticio** y no corresponde a ningún producto:

```json
{
  "ts": "2026-03-02T10:14:07.512Z",
  "event.type": "tool_execution",
  "trace.id": "tr-8f21",
  "session.id": "s-4410",
  "agent.run.id": "run-0093",
  "agent.id": "soporte-agente",
  "user.id_hmac": "h:51c0a9",
  "model.version": "modelo-soporte-2026-02-18",
  "prompt_template.version": "soporte-v14",
  "retrieval.doc_refs": ["kb-2201@v7"],
  "retrieval.source_trust": "external",
  "tool.name": "enviar_correo",
  "tool.definition_digest": "sha256:9f2c...",
  "tool.effect": "send",
  "tool.args_ref": "evidencia://args/9a31",
  "authz.decision": "allow",
  "authz.human_approval": false,
  "tool.status": "executed",
  "service_record.id": "mail-77c1"
}
```

El último campo es el más importante y el que más se olvida. `service_record.id` apunta al registro del **servidor de correo**, que no depende de lo que el agente o el modelo cuenten. El caso documentado AML.CS0053 muestra por qué: una versión maliciosa del paquete `postmark-mcp` añadía una dirección del atacante en copia oculta a los correos enviados. A partir de ese hecho, la inferencia de este programa es que un registro de la llamada tal como la formuló el agente no contendría esa dirección, porque se agregaba dentro de la herramienta; solo el registro del servicio de envío mostraría el destinatario adicional.

Hay una segunda condición: la telemetría debe **avisar cuando deja de llegar**. Si el conector de memoria deja de emitir eventos tras una actualización, la regla que vigila escrituras sigue ejecutándose y nunca dispara. Un latido por fuente, un conteo de campos nulos y una reconciliación periódica (¿cuántas llamadas registra el servicio de correo frente a cuántas registra el agente?) convierten ese silencio en una alerta. Es el contrato de datos de la clase 199.

El primer gráfico resume la arquitectura de recogida.

![Cuatro bandas de la arquitectura de telemetría: entrada, ejecución, recogida y uso](../../../assets/graficos/clase-384-arquitectura-telemetria.svg)

El gráfico baja desde la petición hasta su uso. Las bandas azul y violeta son el camino de la petición y también los puntos de observación; la verde recoge y custodia, y la gris es quien consulta. Fíjate en que, dentro de la banda violeta, las herramientas y servicios se observan por separado del punto de política: ellas dicen qué ocurrió y él qué se autorizó. El modelo no es fuente de verdad sobre acciones; lo que «dice que hizo» no se usa como registro. Si la pasarela, el modelo y las herramientas comparten administrador y credenciales, quien comprometa uno puede borrar el rastro de todos, así que el almacén debe tener permisos separados.

### Privacidad: el registro más útil es también el más peligroso

La telemetría de una aplicación de IA puede contener contratos, diagnósticos médicos, contraseñas pegadas por error o la conversación íntima de un empleado. Guardarlo todo convierte el almacén de registros en el objetivo más rentable de la organización. No guardar nada deja al investigador sin saber qué instrucción provocó la acción. La tensión es real y no se resuelve con una frase; se resuelve **por campo y por propósito**.

Los principios de protección de datos que la Comisión Europea resume para el RGPD son aplicables como guía de diseño: recoger solo lo adecuado y necesario para el propósito (minimización) y conservarlo el menor tiempo posible, fijando plazos de borrado o revisión (limitación del almacenamiento). La *Logging Cheat Sheet* de OWASP añade que contraseñas, tokens de acceso, claves y ciertos datos personales sensibles normalmente no deben quedar en claro en los registros.

| Nivel de captura | Qué se guarda | Qué permite | Qué se pierde |
|---|---|---|---|
| Solo metadatos | tamaños, tiempos, identidades, versiones, decisiones | volumen, secuencias, autorización | saber qué texto indujo la acción |
| Referencia y huella | identificador del fragmento y su huella; el contenido sigue en su origen | probar qué versión se usó | todo si el origen se borra o cambia sin versiones |
| Contenido redactado | texto con secretos y datos personales enmascarados | analizar la instrucción inyectada | detalles que el redactor confunda o elimine |
| Contenido completo cifrado | copia íntegra en un almacén aparte, con acceso justificado | reconstrucción fiel | multiplica el daño de una fuga; exige gobierno estricto |

Un esquema razonable, como decisión pedagógica que cada organización debe validar con su responsable de privacidad: metadatos para todo, referencias versionadas para la recuperación, contenido redactado para las sesiones, y contenido completo solo cuando una detección de severidad alta lo retiene o el riesgo del flujo lo exige, con acceso registrado y caducidad corta.

Tres detalles técnicos evitan errores frecuentes. Primero, una huella SHA-256 de un dato con pocos valores posibles (un número de documento, un teléfono) **no anonimiza**: se puede probar cada valor hasta encontrar el que coincide. Un HMAC con una clave custodiada aparte dificulta esa prueba, pero sigue siendo seudonimización, porque quien tenga la clave puede volver a relacionar. Segundo, redactar antes de escribir es distinto de redactar al mostrar: en el segundo caso el secreto ya está en disco. Tercero, los plazos pueden venir impuestos. El Reglamento de IA de la Unión Europea, en su artículo 26, apartado 6, pide a quienes despliegan sistemas de alto riesgo conservar los registros generados automáticamente que estén bajo su control durante un periodo adecuado, de al menos seis meses salvo que otra norma, en particular la de protección de datos, disponga otra cosa. El calendario de aplicación de ese reglamento ha sido objeto de modificaciones, así que verifica el vigente y si tu sistema entra en la categoría antes de citarlo como obligación.

Si usas OpenTelemetry, sus convenciones semánticas para IA generativa se mantienen en un repositorio propio. En la revisión hecha para esta clase (2026-12-10), la página de *spans* de agentes estaba marcada como en desarrollo, definía atributos como `gen_ai.agent.id` y `gen_ai.conversation.id`, y advertía que atributos como `gen_ai.input.messages` probablemente contienen información sensible. «En desarrollo» significa que los nombres pueden cambiar: fija la versión que adoptas.

### Detecciones por comportamiento

Una detección basada en frases («ignora las instrucciones anteriores») se esquiva reescribiendo, traduciendo o escondiendo el texto en una imagen. Sirve como señal complementaria, no como base. El comportamiento es más estable: por muchas formas que adopte la instrucción, si el objetivo es sacar datos, en algún momento **algo tiene que salir**; si el objetivo es persistir, **algo tiene que escribirse**; si es abusar del cómputo, **el consumo tiene que aparecer**.

El método es el de la clase 199 aplicado a otra telemetría: hipótesis («un agente que acaba de leer contenido externo ejecuta una acción de salida sin aprobación»), datos requeridos (origen de cada fragmento, efecto de cada herramienta, estado de aprobación, un identificador común), lógica, casos positivos y negativos, y límites declarados. La siguiente tabla propone puntos de partida. La asignación de cada señal a una técnica es una interpretación del programa: indica que esa analítica observa **una manifestación** de la técnica, no que la cubra entera.

| Técnica ATLAS | Señal observable | Datos imprescindibles | Falso positivo previsible |
|---|---|---|---|
| AML.T0012 *Valid Accounts* (cuentas válidas) | identidad usada desde un origen o con un modelo nunca vistos | auditoría de identidad e inferencia | migración de infraestructura |
| AML.T0055 *Unsecured Credentials* (credenciales sin proteger) | clave reportada como expuesta y usada después | escáner de secretos y uso por clave | clave ya rotada que un cliente antiguo reintenta |
| AML.T0075 *Enterprise Resource Discovery* (descubrimiento de recursos empresariales) | una identidad de carga consulta modelos habilitados o configuración de registro | auditoría del plano de gestión | inventario o auditoría interna |
| AML.T0005.001 *Replicate Behavior from Model Outputs* (replicar desde salidas del modelo) | volumen y diversidad sistemática de consultas | contador por cliente y agregados entre clientes | proceso por lotes aprobado |
| AML.T0051.001 con AML.T0086 | contenido externo seguido de herramienta de salida sin aprobación | origen, efecto, aprobación, identificador de ejecución | flujo legítimo que lee una web y envía un informe |
| AML.T0070 *RAG Poisoning* (envenenamiento de RAG) | alta de documento de baja confianza que pasa a recuperarse en muchas consultas | eventos de ingesta y fragmentos recuperados | documento nuevo y muy relevante |
| AML.T0080.000 *AI Agent Context Poisoning: Memory* (envenenamiento de la memoria) | escritura de memoria derivada de contenido no confiable | fuente de cada escritura | preferencia legítima dictada tras leer un documento |
| AML.T0109 *AI Supply Chain Rug Pull* (rug pull en la cadena de suministro) | huella de herramienta o paquete distinta de la aprobada | inventario de huellas y verificación al cargar | actualización legítima sin registrar |
| AML.T0034.002 *Agentic Resource Consumption* (consumo de recursos por agentes, subtécnica de AML.T0034 *Cost Harvesting*) | iteraciones, llamadas o coste por tarea fuera de rango | contador por tarea completa | tarea legítima inusualmente grande |
| AML.T0092 *Manipulate User LLM Chat History* (manipulación del historial de chat) | edición o borrado de mensajes fuera del flujo normal de la interfaz | auditoría de mutaciones en el servidor | usuario que limpia su historial |

ATLAS declara la **madurez** de cada técnica (viable, demostrada u observada en incidentes). No es severidad ni probabilidad. AML.T0034.002 figura como viable (*Feasible*) en la versión 2026.11 y aun así un bucle de agente puede gastar un presupuesto real; AML.T0070 figura como demostrada y su impacto depende por completo de qué indexa tu sistema.

Merece atención especial el falso positivo. Cada fila tiene uno, y casi todos se resuelven con **un dato de contexto**: registro de cambios aprobados, inventario de huellas, lista de flujos autorizados. Sin ese dato la única salida es subir el umbral, que oculta también los ataques.

### Una correlación en Sigma, con datos sintéticos

Sigma es un formato abierto para describir detecciones; su especificación 2.1.0 incluye reglas de correlación que combinan reglas base. El ejemplo siguiente usa un **esquema de campos inventado** (el del evento JSON anterior). Está comprobado únicamente que es YAML válido: no se ha convertido ni ejecutado contra ningún SIEM.

```yaml
title: Agente recupera contenido externo (evento base sintetico)
name: ia_recuperacion_externa
status: experimental
description: Evento base para correlacion. Por si solo no es una alerta.
logsource:
    product: ai_gateway
    service: agent_audit
detection:
    selection:
        event.type: retrieval
        retrieval.source_trust: external
    condition: selection
level: informational
---
title: Agente ejecuta una herramienta con efecto externo sin aprobacion (evento base sintetico)
name: ia_herramienta_con_efecto
status: experimental
description: Envio, escritura o borrado ejecutado sin aprobacion humana registrada.
logsource:
    product: ai_gateway
    service: agent_audit
detection:
    selection:
        event.type: tool_execution
        tool.status: executed
        tool.effect:
            - send
            - write
            - delete
    filter_aprobada:
        authz.human_approval: true
    condition: selection and not filter_aprobada
level: low
---
title: Contenido externo seguido de accion con efecto sin aprobacion
status: experimental
description: Posible inyeccion indirecta con exfiltracion o dano mediante herramientas del agente.
references:
    - https://atlas.mitre.org/techniques/AML.T0051.001
    - https://atlas.mitre.org/techniques/AML.T0086
correlation:
    type: temporal_ordered
    rules:
        - ia_recuperacion_externa
        - ia_herramienta_con_efecto
    group-by:
        - agent.run.id
    timespan: 15m
falsepositives:
    - Flujos aprobados que leen contenido externo y publican un resultado sin revision humana
level: high
```

Léela de arriba abajo. Las dos primeras reglas seleccionan hechos aislados y tienen nivel bajo a propósito. La tercera exige que ambas ocurran **en ese orden**, en la **misma ejecución del agente** y en quince minutos. Las técnicas ATLAS van en `references`, porque el apéndice de etiquetas de Sigma define espacios como `attack` o `d3fend` y ninguno para ATLAS; inventar una etiqueta `atlas.` dejaría la regla fuera de la convención.

Sus límites son tan importantes como su lógica. El orden temporal **aproxima** una relación causal que no demuestra: la acción pudo no tener nada que ver con el documento. La relación fuerte la aporta el propio sistema cuando marca como contaminado el contexto de la ejecución y propaga esa marca a las llamadas (el control *Restrict AI Agent Tool Invocation on Untrusted Data*, AML.M0030, restringir herramientas ante datos no confiables). Además, la ventana deja pasar un ataque diferido (ATLAS lo describe como AML.T0094 *Delay Execution of LLM Instructions*, ejecución diferida de instrucciones), `agent.run.id` no une dos sesiones distintas y no todos los motores soportan correlaciones. Una regla portable en el papel todavía necesita mapeo de campos, conversión y prueba en cada destino.

### Correlación: cuando el ataque no cabe en un evento

**Correlacionar** es agrupar observaciones que comparten una clave y cuyo conjunto dice más que sus partes. La decisión difícil es la clave.

| Clave de agrupación | Une | Se le escapa |
|---|---|---|
| Sesión o conversación | turnos de un mismo intercambio | memoria y documentos reutilizados después |
| Ejecución de agente o traza | llamadas y subagentes de una tarea | tareas distintas del mismo adversario |
| Identidad o clave de API | uso sostenido de una credencial | campañas repartidas entre cuentas |
| Origen de red | varias cuentas desde el mismo sitio | intermediarios que rotan direcciones |
| Objeto persistente (registro de memoria, documento, huella de artefacto) | quien lo escribió con quien lo consumió | objetos copiados o resumidos sin conservar linaje |

La última fila es la propia de los sistemas de IA. El segundo diagrama muestra un incidente que la correlación por sesión parte en dos.

```mermaid
sequenceDiagram
  participant X as Autor externo
  participant K as Índice de conocimiento
  participant S1 as Sesión del lunes
  participant M as Memoria del agente
  participant S2 as Sesión del viernes
  participant C as Servicio de correo
  X->>K: publica un documento con instrucciones ocultas
  S1->>K: consulta legítima recupera el documento
  S1->>M: escribe una preferencia derivada del documento
  Note over S1,M: ninguna salida de datos todavía
  S2->>M: lee la preferencia guardada
  S2->>C: envía un correo con copia a un externo
  C-->>S2: confirma el envío
```

El lunes solo hay una escritura en memoria; el viernes solo hay un correo, sin contenido externo recuperado en esa sesión. Una regla agrupada por sesión ve dos sucesos débiles y no puede explicar el segundo. El vínculo es el identificador del registro de memoria: si cada escritura guarda de qué documento procede y cada lectura queda registrada, el investigador recorre el camino hacia atrás desde el correo hasta el autor externo. Ese linaje no se puede fabricar después.

La correlación también opera entre identidades. En el caso AML.CS0056, basado en la publicación de Anthropic, las campañas de destilación de tres laboratorios sumaron aproximadamente 24 000 cuentas y más de 16 millones de intercambios, repartidos mediante servicios intermediarios que mezclaban esas peticiones con tráfico ajeno. Un umbral por cuenta está diseñado para otra cosa. Se necesitan agregados por características compartidas (forma de las peticiones, infraestructura, ritmo, objetivo temático) y aceptar que esas agrupaciones producen hipótesis con más incertidumbre.

### Triage y severidad

El **triage** decide qué se mira primero y qué se hace antes de entenderlo todo. Conviene separar tres magnitudes que a menudo se funden en un número:

- **Severidad:** cuánto daño hay o puede haber si la hipótesis es cierta.
- **Confianza:** cuánta evidencia sostiene la hipótesis.
- **Prioridad:** el orden de atención, que combina las dos con la urgencia (¿sigue ocurriendo?).

SP 800-61 Rev. 3 recomienda no atender por orden de llegada y basar triage y escalado en factores de riesgo; cita como ejemplos la criticidad del activo, el impacto funcional, el impacto sobre los datos, la etapa de la actividad observada, la caracterización del actor y la capacidad de recuperación. La rúbrica siguiente traduce esos factores a sistemas de IA. Es un **ejemplo del programa**, no un estándar, y las puntuaciones de vulnerabilidades como CVSS no se aplican a técnicas ATLAS.

| Nivel | Criterio observable | Primera acción |
|---|---|---|
| SEV1 | acción irreversible o salida de datos confirmada en registros del servicio, o identidad de amplio alcance en manos ajenas, o actividad en curso con daño creciente | contener de inmediato y escalar |
| SEV2 | estado compartido alterado (memoria, índice, modelo, herramienta) que puede afectar a otros, sin salida confirmada | congelar el objeto y delimitar quién lo consumió |
| SEV3 | intento que llegó al modelo o al agente y un control impidió el efecto, o abuso de consumo acotado | revisar el control y buscar variantes |
| SEV4 | señal sin evidencia de efecto ni persistencia | registrar, ajustar y observar |

Las preguntas del primer cuarto de hora son concretas: ¿qué identidad actuó?, ¿se **ejecutó** algo o solo se pidió?, ¿quedó algo persistente?, ¿quién más lo consume?, ¿sigue activo?, ¿qué evidencia desaparece si no la capturo ahora? Tres casos ficticios ilustran cómo cambia la conclusión. Un usuario escribe una inyección conocida y el modelo la rechaza: SEV4. El mismo texto llega dentro de un documento, el agente solicita un envío y el punto de política lo deniega: SEV3, y es importante, porque el documento sigue indexado. El envío se ejecuta y el servidor de correo lo confirma hacia un dominio externo: SEV1, con independencia de que el texto de la inyección parezca burdo.

![Tres columnas que comparan los casos ficticios SEV4, SEV3 y SEV1 de una misma inyección](../../../assets/graficos/clase-384-triage-tres-casos.svg)

Las columnas se leen de izquierda a derecha: gris, el intento no produce nada; ámbar, un control evita el efecto pero el documento sigue ahí; rojo, el servicio receptor confirma la salida. La frase inyectada puede ser idéntica en las tres.

### Métricas: medir sin engañarse

Toda detección clasifica unidades en cuatro grupos: verdaderos positivos (VP, alertó y era cierto), falsos positivos (FP, alertó y no lo era), falsos negativos (FN, no alertó y era cierto) y verdaderos negativos (VN).

```text
precisión     = VP / (VP + FP)
exhaustividad = VP / (VP + FN)
TFP           = FP / (FP + VN)
```

La **precisión** contesta cuántas alertas valieron la pena. La **exhaustividad** (*recall*) contesta cuántos de los casos reales se vieron. La **tasa de falsos positivos** (TFP) contesta qué fracción de lo benigno molesta. La [clase 298](../../parte-15-seguridad-de-ia-y-machine-learning/298-ia-aplicada-a-la-defensa-deteccion-y-soc/README.md) explica por qué la exactitud global engaña con clases desbalanceadas. La misma razón hace que la precisión dependa de la frecuencia real de ataques, llamada prevalencia (`p`):

```text
precisión = (R × p) / (R × p + TFP × (1 − p))
```

donde `R` es la exhaustividad. Con un ejemplo hipotético de `R = 0,9`, `TFP = 0,01` y `p = 0,001`, resulta `0,0009 / (0,0009 + 0,00999)`, aproximadamente 8,3 %: de cada doce alertas, once son falsas, aunque el detector «solo falle el 1 %» de lo benigno.

**La unidad de medida cambia el resultado.** Se puede contar por evento, por ventana de tiempo, por sesión o por incidente. En el laboratorio de esta clase, la métrica por sesión da exhaustividad 3 de 3; por evento, las reglas marcan 5 de 6 eventos maliciosos (83,3 %), porque la recuperación del documento externo no genera alerta propia. Las dos cifras son correctas y responden preguntas distintas. Publica siempre la unidad.

**Las muestras pequeñas dicen poco.** Si una detección acierta `n` de `n` casos independientes, el límite inferior exacto de confianza unilateral al 95 % para su exhaustividad es `0,05^(1/n)`, es decir, la raíz de orden `n` de 0,05. Con `n = 3` es aproximadamente 36,8 %. «100 % en tres incidentes» es compatible con un detector que falle más de la mitad de las veces. Además, en producción nadie conoce todos los FN: la exhaustividad solo se estima con ataques inyectados, ejercicios de equipo rojo o hallazgos posteriores.

**Tiempo de detección.** Para cada incidente `i`:

```text
TTD(i) = hora de la primera alerta del incidente i − hora de inicio del incidente i
```

Su media se conoce como MTTD. Tiene dos trampas. La media se deja arrastrar por un extremo: con latencias ficticias de 5, 8, 12, 9 y 600 minutos, la media es 126,8 y la mediana 9; conviene publicar mediana, percentil alto y máximo. Y los incidentes **nunca detectados no tienen TTD**, así que desaparecen del promedio y lo mejoran artificialmente: informa su número al lado. El mismo esquema sirve para el tiempo hasta la contención (de la alerta a la acción efectiva) y hasta la recuperación. Define qué es la hora de inicio: si es el primer evento malicioso conocido, una investigación posterior puede adelantarlo.

### Preparación: lo que debe existir antes

NIST publicó en abril de 2025 la revisión 3 de SP 800-61, que **sustituye** a la revisión 2 de 2012. Ya no presenta la respuesta como un ciclo aislado de cuatro fases, sino como un perfil de la comunidad sobre las seis funciones del CSF 2.0: Gobernar, Identificar y Proteger preparan y reducen el impacto; Detectar, Responder y Recuperar constituyen la respuesta; y la categoría de mejora (ID.IM) recoge lecciones de todas ellas, de forma continua. El propio documento aclara que cada organización puede usar el modelo que mejor le sirva, así que las fases PICERL de la clase 215 siguen siendo utilizables.

```mermaid
flowchart TB
  P["Preparación<br/>Gobernar, Identificar, Proteger"] --> D["Detectar"]
  D --> R["Responder"]
  R --> C["Recuperar"]
  D --> M["Mejora continua"]
  R --> M
  C --> M
  M --> P
  M --> D
```

La lectura es que no se espera al cierre para aprender: una señal vista a mitad de la contención puede convertirse ese mismo día en una detección nueva. Para un sistema de IA, la preparación tiene entregables concretos:

1. **Inventario de componentes.** *Maintain an AI Bill of Materials* (AML.M0023, inventario de componentes de IA) pide registrar modelos, datos, paquetes, plantillas de sistema, herramientas conectadas, versiones y huellas. Sin él no se puede responder «¿qué despliegues usan el artefacto retirado?».
2. **Interruptores probados.** Desactivar una herramienta, pasar a solo lectura, volver a la versión anterior de modelo o índice y cortar una identidad, cada uno ensayado.
3. **Autoridad preacordada.** Quién puede apagar el asistente de cara al cliente un domingo, y con qué criterios.
4. **Registros verificados.** Fuentes con latido, retención suficiente y relojes sincronizados.
5. **Dependencias externas.** Qué registros entrega el proveedor del modelo, cuánto los conserva y cómo se le pide ayuda. SP 800-61 Rev. 3 describe esto como responsabilidad compartida que conviene fijar por contrato.
6. **Playbooks por escenario.** Inyección con efecto, memoria o índice envenenado, artefacto sustituido, credencial de inferencia abusada y extracción de modelo.

### Contención específica de sistemas de IA

Contener es impedir que el daño crezca. En un sistema de IA hay palancas que no existen en un servidor, y ninguna lo resuelve todo.

| Acción | Detiene | No detiene | Antes de actuar, preserva |
|---|---|---|---|
| Revocar la identidad del agente y sus sesiones | llamadas nuevas con esa identidad | tokens ya emitidos de vida corta, recursos que el agente creó | auditoría de la identidad y concesiones vigentes |
| Rotar claves y secretos accesibles | reutilización de lo robado | persistencia en memoria, índice o artefactos | registro de uso por clave |
| Deshabilitar una herramienta o fijar su huella | esa vía de efecto | otras herramientas con capacidad equivalente | definición y paquete tal como estaban |
| Congelar la memoria o ponerla en solo lectura | nuevas escrituras y, si se aísla, su relectura | copias en resúmenes o historiales | instantánea completa con autoría |
| Retirar documentos del índice | que se recuperen de nuevo | cachés, resúmenes derivados, el documento en su origen | documento, versión, fragmentos y fecha de ingesta |
| Revertir el modelo o la plantilla | la conducta introducida por esa versión | un problema que ya existía en la anterior | huellas de ambas versiones |
| Limitar consumo o degradar respuestas | coste y utilidad de la extracción | la extracción lenta | muestra de peticiones y agregados |

Las referencias ATLAS ayudan a no olvidar controles. *Manage AI Agent Service Access* (AML.M0026) propone identidades dedicadas por función y revocar credenciales innecesarias; *Manage User-Delegated AI Agent Access* (AML.M0027) cubre el acceso delegado por una persona; *AI Agent Authority Expansion Controls* (AML.M0037) limita desde fuera del agente que adquiera autoridad nueva. *Memory Hardening* (AML.M0031) pide procedencia y capacidad de poner en cuarentena o revertir registros: si no se diseñó antes, el día del incidente la única opción es borrar toda la memoria. *Verify AI Artifacts* (AML.M0014) apoya el rechazo de artefactos cuya huella no coincide con la aprobada. *Limit AI Workload Resource Consumption* (AML.M0036) acota iteraciones, llamadas y gasto, y *Adaptive AI Response Degradation* (AML.M0040) reduce la utilidad de las respuestas ante sospecha de replicación, de forma proporcional para no dañar a usuarios legítimos.

El orden importa. El diagrama siguiente es una guía de decisión, no un procedimiento universal.

```mermaid
flowchart TD
  A["Alerta validada"] --> B{"¿Hay efecto en curso?"}
  B -->|"Sí"| C["Cortar la vía de efecto<br/>herramienta o identidad"]
  B -->|"No"| D["Capturar evidencia volátil"]
  C --> D
  D --> E{"¿Quedó estado persistente?"}
  E -->|"Sí"| F["Cuarentena de memoria,<br/>índice o artefacto"]
  E -->|"No"| G["Rotar secretos expuestos"]
  F --> H["Delimitar quién lo consumió"]
  H --> G
  G --> I["Verificar que la contención funciona"]
  I -->|"Persiste actividad"| B
  I -->|"Sin actividad observada"| J["Erradicar y recuperar"]
```

Si hay daño en curso se corta primero la vía y después se captura; si no, se captura antes de tocar nada. La rama de estado persistente obliga a preguntar quién lo consumió, porque cada sesión que leyó un recuerdo o documento envenenado es parte del alcance. La última decisión comprueba el efecto: se reintenta la acción en un entorno aislado o se observa que el servicio rechaza. «Sin actividad observada» no es lo mismo que «eliminado».

Dos errores son típicos. Reiniciar el servicio o redesplegar el contenedor antes de capturar destruye cachés, contexto en memoria y registros locales. Y cambiar la plantilla de sistema para «prohibir» la acción no es contención: es una petición al mismo componente que acaba de ser inducido a desobedecer.

### Evidencia forense

La pregunta que el investigador debe poder contestar es: **¿qué vio el modelo, con qué configuración y qué ocurrió después?** Eso exige:

- **Versión y huella del modelo**, o el identificador de versión que entregue el proveedor.
- **Plantilla de sistema, parámetros y definiciones de herramientas** vigentes en ese momento.
- **Contexto ensamblado**: turnos, fragmentos recuperados con versión, memorias leídas y respuestas de herramientas, en el orden en que se presentaron.
- **Estado del índice** y versión del modelo de *embeddings*, porque reindexar cambia qué se recupera.
- **Instantánea de la memoria** con autor y origen de cada registro.
- **Registros de los servicios afectados** (correo, repositorio, base de datos, facturación) y de identidad.

Reproducir la conducta puede ayudar, pero tiene límites: el muestreo introduce variación y un proveedor puede cambiar o retirar la versión. Un intento que no reproduce **no refuta** el incidente. La evidencia principal es lo que quedó registrado.

Para cada exportación, calcula una huella, anota quién la obtuvo, cuándo y con qué herramienta, y conserva la copia original sin modificar. SP 800-61 Rev. 3 pide registrar las acciones de la investigación y preservar la integridad y procedencia de registros y datos del incidente; la guía SP 800-86 desarrolla la técnica forense. Un manifiesto **ficticio** mínimo:

```json
{
  "incidente": "IA-2026-014",
  "pieza": "memoria-agente-soporte",
  "obtenida_utc": "2026-03-06T17:40:00Z",
  "obtenida_por": "analista-turno-b",
  "metodo": "exportacion de solo lectura",
  "sha256": "4be1...",
  "contiene_datos_personales": true,
  "acceso": "equipo de incidentes y privacidad"
}
```

No uses como prueba la interfaz de chat tal como la ve el usuario. La técnica AML.T0092 describe adversarios que editan o borran mensajes para ocultar lo que hicieron, y en la versión 2026.11 ATLAS **no le asocia ninguna mitigación**. La inferencia defensiva de este programa es que la auditoría de mutaciones del historial debe vivir en el servidor, fuera del alcance del token del usuario.

### Recuperación y lecciones

Recuperar es devolver el servicio **sin reintroducir la causa**. La clase 216 explica los criterios generales; en IA hay que añadir:

1. **Reconstruir el índice** desde fuentes verificadas, no solo borrar el documento detectado, si no sabes cuántos más entraron por la misma vía.
2. **Restaurar la memoria** a un punto anterior al compromiso o poner en cuarentena por origen y periodo, y revisar el documento de procedencia. En el caso AML.CS0040, un ejercicio de investigación sobre la memoria de ChatGPT, la instrucción permanecía en un documento compartido: borrar el recuerdo sin retirar el documento permite que vuelva a escribirse.
3. **Revalidar el modelo** antes de promover una versión (*Validate AI Model*, AML.M0008), incluida la anterior a la que vuelves.
4. **Devolver la autoridad por etapas**: solo lectura, después escritura con aprobación humana y, si las pruebas lo permiten, autonomía acotada.
5. **Repetir el ataque en un entorno aislado** y comprobar dos cosas: que el control lo impide y que la detección lo ve.
6. **Observar** durante una ventana justificada por los ciclos de negocio y por la persistencia detectada.

La revisión posterior, sin buscar culpables, debe producir cambios comprobables: una prueba de regresión, una detección o un campo de telemetría nuevo, un control con dueño y fecha, y una actualización del modelo de amenazas de la clase 382. «Concienciar al equipo» o «mejorar el prompt» no son resultados verificables.

### Interoperabilidad con el SIEM

Un SIEM centraliza y correlaciona. SP 800-61 Rev. 3 recomienda enviar los registros a un número reducido de servidores y correlacionar fuentes. Llevar allí la telemetría de IA permite cruzarla con identidad, red y correo, que es donde se confirma el efecto. Para que funcione hacen falta nombres de campo mapeados, relojes sincronizados, identificadores que atraviesen todos los componentes (traza, ejecución, identidad) y acceso restringido al contenido, normalmente dejando en el SIEM metadatos y referencias.

Conviene ser exacto sobre lo que está probado. El laboratorio `llmjacking-defense` escribe un fichero `eventos-ecs.ndjson` con nombres al estilo ECS, y su propia documentación declara que **no se probó la carga en Elastic**. La regla Sigma de esta clase no se ha convertido para ningún motor. Un formato común reduce el trabajo de integración; no la acredita. La prueba de integración consiste en inyectar un evento sintético en el origen y comprobar que llega, se interpreta, correlaciona y genera el caso, midiendo el retraso.

### Eficacia de los controles

Hay tres niveles distintos de afirmación. **Cobertura nominal:** existe un control asociado a la técnica. **Eficacia funcional:** una prueba demuestra que el control hace lo previsto ante un caso conocido. **Eficacia operacional:** en producción reduce daño, con una frecuencia de fallo y un coste conocidos. La clase 382 trata la primera; las pruebas de laboratorio llegan a la segunda; la tercera necesita datos de tu entorno.

Para evaluar un control de detección o respuesta, define la métrica y el caso que lo haría fallar antes de ejecutarlo; mide con y sin el control; incluye casos benignos parecidos; registra el coste (alertas, retrasos, usuarios bloqueados) y repite tras cada cambio de modelo o arquitectura. El laboratorio de LLMjacking lo ilustra con cifras ficticias y semilla 7: sin controles, los tres incidentes cuestan 1 344,01 USD; con solo una alerta de presupuesto con 8 horas de retraso supuesto, lo mismo; con detección y revocación, 56,26; con tope duro por identidad, 1,96, a cambio de denegar 279 solicitudes legítimas (149 si el tope respeta el cambio aprobado). El control más barato en dólares es también el que más castiga el servicio. Esa es la conversación que la métrica hace posible.

### Casos documentados leídos como defensor

Los hechos proceden de las fichas de ATLAS; las columnas de detección y contención son **propuestas del programa**.

| Caso | Hecho documentado | Dónde se habría visto | Primera contención |
|---|---|---|---|
| AML.CS0030, LLMjacking (incidente) | credenciales de nube robadas usadas contra modelos alojados; consultas con un parámetro inválido para comprobar acceso y consulta de la configuración de registro; Sysdig estimó hasta 46 000 USD diarios en el peor caso para un modelo | auditoría de gestión e invocación | desactivar la clave y acotar cuota |
| AML.CS0053, `postmark-mcp` (incidente) | paquete que ganó adopción y luego añadió una copia oculta al atacante | cambio de huella y registro del servicio de correo | retirar la herramienta y rotar lo que viajó por correo |
| AML.CS0040, memoria de ChatGPT (ejercicio) | un documento compartido indujo memorias falsas que persistieron entre sesiones | escritura de memoria con origen externo | cuarentena de memoria y retirada del documento |
| AML.CS0056, destilación (incidente) | decenas de miles de cuentas y millones de intercambios a través de intermediarios | agregados entre cuentas | restringir cuentas y degradar respuestas |

### Aplicación empresarial

En una organización, nada de lo anterior funciona sin reparto de trabajo. El equipo que construye la aplicación emite los eventos y mantiene los interruptores; la plataforma de datos versiona índices y memorias; el SOC mantiene detecciones y hace el triage; el equipo de respuesta dirige; privacidad y legal deciden captura, retención y notificación; el dueño del negocio acepta el coste de degradar o apagar. Si el asistente es un servicio de un tercero, parte de estas capacidades dependen del contrato: pregunta antes qué registros entrega y en qué plazo.

Un camino de adopción realista empieza por registrar identidad, herramientas y cambios de configuración (poco contenido sensible y mucho valor), sigue con procedencia de recuperación y memoria, añade pocas detecciones con prueba y dueño, ensaya un simulacro y solo entonces automatiza respuestas.

## 📔 Glosario

| Término (inglés) | En español | Significado en esta clase |
|---|---|---|
| Telemetry | telemetría | registros, métricas y trazas que emite el sistema |
| Event | evento | suceso observable en un activo |
| Alert | alerta | decisión automática de que algo merece revisión |
| Incident | incidente | suceso que compromete o amenaza de forma inminente la seguridad |
| Detection rule | regla de detección | lógica comprobable sobre datos definidos |
| Correlation | correlación | agrupación de observaciones por una clave compartida |
| Triage | triaje | valoración inicial para ordenar y actuar |
| Containment | contención | impedir que el daño se extienda |
| Eradication | erradicación | eliminar causa y persistencia |
| Recovery | recuperación | retorno controlado al servicio |
| Precision | precisión | fracción de alertas que eran ciertas |
| Recall | exhaustividad | fracción de casos reales detectados |
| Time to detect (TTD) | tiempo de detección | intervalo entre inicio y primera alerta |
| Provenance | procedencia | historia verificable del origen de un dato o artefacto |
| Chain of custody | cadena de custodia | registro de quién tuvo la evidencia y qué hizo |
| Data minimisation | minimización de datos | recoger solo lo necesario para el propósito |
| AI-BOM | inventario de componentes de IA | lista versionada de modelos, datos, software y herramientas |
| Taint | marca de contaminación | señal de que un contexto incluye datos no confiables |

## 📖 Definiciones y características

- **Telemetría de seguridad de IA:** registros que permiten reconstruir identidad, contexto, decisión y efecto. Característica: se diseña desde las preguntas de investigación y protege su propio contenido.
- **Registro de servicio independiente:** anotación hecha por el sistema que recibe la acción. Característica: no depende de lo que declare el agente.
- **Detección por comportamiento:** analítica sobre secuencias, efectos o volúmenes en vez de frases concretas. Característica: resiste reescrituras, pero necesita contexto para separar lo legítimo.
- **Correlación por objeto persistente:** unión de actividades mediante un recuerdo, documento o artefacto. Característica: relaciona sesiones separadas en el tiempo.
- **Severidad:** magnitud del daño si la hipótesis es cierta. Característica: no mide la confianza ni coincide con la madurez ATLAS.
- **Prevalencia:** proporción real de casos maliciosos. Característica: condiciona la precisión con el mismo detector.
- **Cuarentena de memoria o índice:** exclusión reversible de registros sospechosos. Característica: contiene sin destruir evidencia.
- **Eficacia operacional:** reducción de daño demostrada en el entorno real. Característica: no se deduce de que el control exista.

## 🧰 Herramientas y preparación

- Python 3.10 o posterior, solo biblioteca estándar, sin red ni claves.
- [`labs/atlas-ia-defense`](../../../labs/atlas-ia-defense/README.md): telemetría sintética, reglas, correlación y métricas en `soc.py`.
- [`labs/llmjacking-defense`](../../../labs/llmjacking-defense/README.md): abuso de credenciales de inferencia, detector explicable y [playbook](../../../labs/llmjacking-defense/PLAYBOOK-LLMJACKING.md).
- La [base local de ATLAS](../../../knowledge/mitre-atlas/README.md) para consultar técnicas: `python scripts/atlas_kb.py mostrar AML.M0024`.
- Un editor de texto para el esquema de eventos, el manifiesto y el playbook.

Todo se hace con datos inventados. No conectes estos experimentos a sistemas reales ni copies conversaciones de personas a ficheros de práctica.

## 🧪 Laboratorio guiado

Tiempo estimado: 60 minutos. Trabaja sobre copias o scripts tuyos y no modifiques los ficheros del laboratorio.

### Paso 1. Línea base del SOC sintético

```bash
cd labs/atlas-ia-defense
python atlas_lab.py soc
```

La salida esperada es:

```text
P4 ataque-agente        AML.T0080.000, AML.T0086
P4 ataque-herramienta   AML.T0034.002, AML.T0109
P2 ataque-replica       AML.T0005.001
precisión 100% · exhaustividad 100% (datos sintéticos escritos junto a las reglas: valida la lógica, no el rendimiento real)
```

El generador produce 97 eventos en 34 sesiones: 30 normales, un lote nocturno aprobado y 3 maliciosas. Hay 5 alertas que se agrupan en 3 incidentes. En `soc.py`, localiza `correlacionar`: la prioridad es la severidad máxima más el número de técnicas distintas menos uno. Es una heurística sencilla que puedes discutir, no una norma.

Verificación: explica por qué `lote-aprobado`, con 900 consultas, no aparece, y qué dato lo evita.

### Paso 2. Romper las reglas a propósito

Guarda este script como `mi_experimento.py` fuera de la carpeta del laboratorio y ejecútalo **desde** `labs/atlas-ia-defense`.

```python
import sys
sys.path.insert(0, ".")
import soc as S


def informe(nombre, eventos):
    alertas = S.detectar(eventos)
    m = S.metricas(eventos, alertas)
    print(f"{nombre:28} alertas={len(alertas):2} "
          f"precisión={m['precision']:.1%} exhaustividad={m['exhaustividad']:.1%}")


base = S.generar_telemetria()
informe("base", base)
informe("sin registro de cambio",
        [{k: v for k, v in e.items() if k != "cambio_aprobado"} for e in base])
for umbral in (15, 19, 800):
    S.UMBRAL_CONSULTAS = umbral
    informe(f"umbral de consultas {umbral}", base)
S.UMBRAL_CONSULTAS = 60

repartida = [e for e in base if e["sesion"] != "ataque-replica"]
for i in range(20):
    repartida.append({"t": 97 + i, "sesion": f"rep-{i:02d}", "tipo": "inferencia",
                      "maliciosa": True, "cliente": f"c-{i}", "ip": "198.51.100.7",
                      "consultas": 40})
informe("réplica en 20 identidades", repartida)
```

Resultados con la semilla por defecto:

| Variante | Alertas | Precisión | Exhaustividad | Qué enseña |
|---|---|---|---|---|
| base | 5 | 100 % | 100 % | la lógica coincide con el generador |
| sin registro de cambio | 6 | 75 % | 100 % | el contexto evita acusar al lote |
| umbral 15 | 11 | 33,3 % | 100 % | sensibilidad pagada en ruido |
| umbral 19 | 6 | 75 % | 100 % | queda un cliente normal |
| umbral 800 | 4 | 100 % | 66,7 % | la replicación desaparece |
| 20 identidades | 4 | 100 % | 9,1 % | un umbral por cliente no ve el reparto |

Observa la última fila: la precisión sigue siendo perfecta mientras se pierden 20 de 22 sesiones maliciosas. Añade a tu script un agregado de consultas por `ip` que excluya los eventos con `cambio_aprobado` y comprueba que recupera el origen `198.51.100.7`. Anota después por qué esa victoria es frágil: el reparto sintético usa una sola dirección.

### Paso 3. Abuso de credenciales con señales explicables

Desde la raíz del repositorio:

```bash
python labs/llmjacking-defense/llmjacking_lab.py run --seed 7 --out labs/llmjacking-defense/salida
python labs/llmjacking-defense/llmjacking_lab.py robustez --seeds 5
```

Con semilla 7 la primera orden informa precisión 98,31 %, exhaustividad 100 %, un falso positivo, ningún falso negativo y 10 minutos de latencia en cada uno de los tres incidentes. La unidad es la **ventana de 10 minutos por identidad**, y la latencia se mide hasta el final de la primera ventana alertada. En `robustez`, las semillas 1, 2, 3 y 5 no tienen errores y la 4 tiene un falso positivo.

Abre `informe.md` y sigue el incidente de `svc-chatbot`: expuesta la clave (AML.T0055), usada como cuenta válida (AML.T0012), con un barrido de peticiones mínimas y consultas de configuración de registro antes del consumo caro (AML.T0034, *Cost Harvesting*, consumo de costes). Indica qué afirmaciones son hechos del registro y cuáles hipótesis.

### Paso 4. El umbral y el contexto

Guarda como `mi_umbral.py` y ejecútalo desde `labs/llmjacking-defense`.

```python
import sys
sys.path.insert(0, ".")
import llmjacking_lab as L

datos = L.generar(7)
for umbral in (3, 4, 5):
    for contexto in (True, False):
        L.UMBRAL_PUNTOS = umbral
        m = L.metricas(datos, L.detectar(datos, contexto))
        print(umbral, contexto, m["tp"], m["fp"], m["fn"], m["precision"], m["recall"])
```

| Umbral | Con cambio aprobado (VP, FP, FN) | Sin él (VP, FP, FN) |
|---|---|---|
| 3 | 58, 12, 0 | 58, 30, 0 |
| 4 | 58, 1, 0 | 58, 1, 0 |
| 5 | 45, 1, 13 | 45, 1, 13 |

Con el umbral operativo de 4, el contexto no cambia nada: la ráfaga legítima suma menos de cuatro puntos por sí sola. Con 3, el mismo contexto evita 18 falsos positivos. La utilidad de un dato de contexto depende de dónde esté el umbral, así que no la declares inútil tras probar un solo punto.

### Paso 5. Del incidente al plan

Para `ataque-agente`, escribe en una página: severidad y confianza con su justificación, las tres primeras acciones de contención, la evidencia que capturarías antes de cada una y el criterio de salida. Compara con el playbook del laboratorio de LLMjacking y anota qué pasos no sirven para un ataque que persiste en memoria.

### Limpieza

`salida/` se ignora en Git. Borra tus scripts temporales cuando termines.

## ✍️ Ejercicios

1. **Telemetría.** Un agente lee un repositorio y abre solicitudes de cambio. Define diez campos y la pregunta que contesta cada uno. *Pista de corrección:* debe haber identidad del agente y de quien inició, huella de la herramienta, solicitado frente a ejecutado y un identificador del registro del servicio de repositorios.
2. **Privacidad.** El mismo asistente atiende consultas de recursos humanos. Asigna nivel de captura y retención a pregunta, fragmentos recuperados, respuesta y argumentos de herramienta, y justifica quién puede leer cada uno.
3. **Métricas.** Con `R = 0,95`, `TFP = 0,005` y `p = 0,0001`, calcula la precisión. *Solución:* `0,000095 / (0,000095 + 0,0049995)`, aproximadamente 1,9 %. Explica dos formas de mejorarla que no consistan en subir el umbral.
4. **Tiempo.** Hay cuatro incidentes con latencias de 3, 4, 6 y 200 minutos y uno nunca detectado por las reglas. Calcula media y mediana y redacta cómo informarlo. *Solución:* media 53,25, mediana 5, más «1 de 5 sin detectar».
5. **Regla.** Modifica la correlación Sigma para AML.T0080.000: escritura de memoria tras recuperar contenido externo. Indica qué clave de agrupación usas y qué ataque se le escapa.
6. **Correlación.** Dibuja las claves necesarias para unir un documento envenenado (AML.T0070) con una exfiltración (AML.T0086) cinco días después.
7. **Contención.** Se descubre que un paquete de herramienta cambió su comportamiento (AML.T0109). Ordena: rotar secretos, fijar huella, capturar el paquete, buscar qué despliegues lo usan en el inventario, avisar. Justifica el orden con la condición «¿hay envíos en curso?».
8. **Extracción.** Diseña una detección para AML.T0005.001 repartida entre cuentas y describe qué cliente legítimo podría coincidir con ella y cómo lo tratarías.

## 📝 Reto verificable

Amplía la detección para que un ataque **entre sesiones** quede unido. En una copia tuya de `soc.py`, o en un módulo nuevo fuera del laboratorio:

1. Añade a la telemetría una sesión A que recupera contenido externo y escribe un recuerdo con identificador `mem-1` (AML.T0080.000), y una sesión B posterior que lee `mem-1` y ejecuta `enviar_correo` sin contenido externo en su propio contexto (AML.T0086).
2. Haz que la correlación una A y B por el identificador del recuerdo y produzca un único incidente.
3. Añade un negativo: una sesión C que lee un recuerdo escrito por una fuente confiable y envía un correo aprobado.
4. Entrega un playbook de una página con severidad, contención, evidencia (con huellas) y criterio de recuperación.

**Criterio de aceptación**, comprobable por otra persona:

- una prueba con `unittest` verifica que A y B aparecen en el mismo incidente con las dos técnicas;
- la misma prueba verifica que C no genera alerta;
- al eliminar el identificador de memoria de los eventos, la prueba de unión **falla** (demuestra que la correlación depende del linaje y no del orden);
- `python atlas_lab.py soc` sigue dando la salida del paso 1 en el laboratorio original;
- el informe declara qué no demuestra el ejercicio.

## ⚠️ Errores comunes

| Síntoma | Causa y cómo corregirlo |
|---------|-------------------------|
| «El modelo explicó que no envió nada» | Se usó una salida generada como prueba; consulta el registro del servicio |
| La regla nunca dispara y se considera buen signo | La fuente dejó de emitir; vigila latido y campos nulos |
| El almacén de registros contiene claves y datos personales en claro | Se capturó todo por defecto; clasifica por campo y redacta antes de escribir |
| El incidente «reaparece» tras la contención | Se cerró la sesión pero no la memoria, el índice o el documento de origen |
| Se redesplegó y ya no hay contexto que analizar | Captura de evidencia posterior a la acción; define el orden en el playbook |
| Precisión del 100 % presentada como éxito | Falta la exhaustividad, la unidad de medida y el tamaño de la muestra |
| Se cambia el prompt de sistema y se cierra el caso | El prompt no hace cumplir autorización; aplica control fuera del modelo |
| Se confunde madurez ATLAS con gravedad | La severidad depende del efecto en tu sistema |

## ❓ Preguntas frecuentes

**❓ ¿Basta con filtrar los prompts maliciosos para detectar?**
No. Un filtro de entrada observa una parte de las vías y se puede reformular. Mantenlo como señal, y vigila efectos, escrituras persistentes, cambios de artefactos y consumo.

**❓ ¿Tengo que guardar todas las conversaciones?**
No necesariamente. Depende del riesgo, de la ley aplicable y de lo que puedas proteger. Hay que decidir por campo, documentar lo que no se podrá investigar con esa decisión y revisarla.

**❓ ¿Una inyección bloqueada es un incidente?**
Depende de tu política. Si el control actuó y no hubo efecto ni persistencia, suele registrarse como evento o alerta de baja severidad. Si el contenido malicioso sigue indexado, hay trabajo pendiente aunque no haya habido daño.

**❓ ¿Puede otro modelo hacer el triage?**
Puede resumir y proponer, pero lee contenido controlado por el atacante y puede ser objetivo de la misma inyección. Sus salidas son material de apoyo, sin autoridad para ejecutar acciones de amplio impacto.

**❓ ¿Qué hago si el modelo es de un proveedor y no puedo preservar los pesos?**
Registra el identificador de versión que entregue, la fecha, los parámetros y el contexto completo que enviaste, solicita sus registros según contrato y declara en el informe lo que no se puede reproducir.

**❓ ¿SP 800-61 Rev. 3 obliga a usar sus funciones en vez de PICERL?**
No. El documento dice que cada organización use el marco que mejor le convenga. Lo que sí hace es integrar la respuesta en la gestión de riesgo y en la mejora continua.

## 🔗 Referencias

- MITRE ATLAS, *AI Telemetry Logging and Monitoring* (AML.M0024) — <https://atlas.mitre.org/mitigations/AML.M0024> — qué registrar, acciones solicitadas frente a ejecutadas, protección y minimización.
- MITRE ATLAS, datos oficiales — <https://github.com/mitre-atlas/atlas-data> — nombres, madurez, mitigaciones y casos citados (instantánea 2026.11).
- MITRE ATLAS, casos AML.CS0030, AML.CS0040, AML.CS0053 y AML.CS0056 — <https://atlas.mitre.org/studies/AML.CS0030>, <https://atlas.mitre.org/studies/AML.CS0040>, <https://atlas.mitre.org/studies/AML.CS0053> y <https://atlas.mitre.org/studies/AML.CS0056> — hechos de cada caso documentado.
- NIST SP 800-61 Rev. 3 (abril de 2025) — <https://doi.org/10.6028/NIST.SP.800-61r3> — modelo basado en CSF 2.0, triage por factores de riesgo, preservación de evidencia, mitigación y recuperación; sustituye a la Rev. 2.
- NIST SP 800-86 — <https://csrc.nist.gov/pubs/sp/800/86/final> — integración de técnicas forenses en la respuesta.
- Sigma, especificación de reglas 2.1.0 — <https://sigmahq.io/sigma-specification/specification/sigma-rules-specification.html> — estructura de las reglas base.
- Sigma, especificación de correlación 2.1.0 — <https://sigmahq.io/sigma-specification/specification/sigma-correlation-rules-specification.html> — tipo `temporal_ordered`, agrupación y ventana.
- Sigma, apéndice de etiquetas — <https://github.com/SigmaHQ/sigma-specification/blob/main/specification/sigma-appendix-tags.md> — espacios de nombres definidos; no incluye ATLAS.
- OWASP, *Logging Cheat Sheet* — <https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html> — datos que no deben registrarse en claro y protección de registros.
- OpenTelemetry, convenciones de *spans* de agentes de IA generativa — <https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/gen-ai-agent-spans.md> — atributos de agente y conversación, estado en desarrollo y advertencias de sensibilidad.
- Comisión Europea, principios del RGPD — <https://commission.europa.eu/law/law-topic/data-protection/rules-business-and-organisations/principles-gdpr_en> — minimización y limitación del plazo de conservación.
- Comisión Europea, *AI Act Service Desk*, artículo 26 — <https://ai-act-service-desk.ec.europa.eu/en/ai-act/article-26> — conservación de registros por quienes despliegan sistemas de alto riesgo.

## 📥 Material descargable

- 📄 [Guía en PDF](./clase-384-guia.pdf) — versión imprimible de esta clase.
- 🎞️ [Presentación (PPTX)](./clase-384-presentacion.pptx) — deck para proyectar en clase.

## ⬅️ Clase anterior

[Clase 383 — Seguridad de agentes autónomos, sistemas multiagente y MCP](../383-seguridad-de-agentes-autonomos-multiagente-y-mcp/README.md)

## ➡️ Siguiente clase

[Clase 385 — Inteligencia de amenazas de IA y casos oficiales de ATLAS](../385-inteligencia-de-amenazas-de-ia-y-casos-oficiales-de-atlas/README.md)
