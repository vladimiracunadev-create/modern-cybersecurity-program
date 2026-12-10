# Clase 300 — Gobernanza y ética de la IA segura

> Parte: **15 — Seguridad de IA y machine learning** · Fuente: *NIST AI RMF 1.0*, *NIST AI 600-1*, *ISO/IEC 42001:2023* y Reglamento (UE) 2024/1689 modificado por el 2026/1744
> ⏱️ Duración estimada: **160 min** · Nivel: **Avanzado**

---

## 🎯 Objetivo

Cerrar la parte convirtiendo lo aprendido en decisiones que una organización pueda sostener y demostrar: saber qué sistemas de IA tiene, qué riesgos presentan, quién responde, qué controles existen y funcionan, qué exige la regulación, cuánto puede costar un fallo y qué se hace cuando ocurre. El alumno producirá un expediente de gobierno con inventario, registro de riesgos, indicadores calculables, evidencias y plan de incidentes.

## 📚 Resultados de aprendizaje

Al finalizar, el alumno podrá:

1. **Inventariar** sistemas de IA con sus componentes, datos, proveedores y dueños.
2. **Evaluar** riesgos con escenarios concretos y recorrer las funciones del NIST AI RMF.
3. **Gobernar** el ciclo de vida de un modelo y la relación con terceros, con responsabilidades explícitas.
4. **Situar** un sistema en el Reglamento de IA de la UE, distinguiendo rol, categoría y fecha de aplicación.
5. **Diferenciar** control declarado, control implantado y control eficaz, con evidencia para auditoría.
6. **Calcular** indicadores de riesgo y escenarios económicos con sus supuestos.
7. **Preparar** la gestión de un incidente de IA, incluida la desactivación del sistema.

## 🗺️ Temas

| # | Tema | Por qué importa |
|---|------|-----------------|
| 1 | Inventario de sistemas de IA | No se gobierna lo que no se sabe que existe |
| 2 | Evaluación de riesgos | Convierte inquietudes en escenarios con dueño |
| 3 | NIST AI RMF, AI 600-1 e ISO/IEC 42001 | Estructura el trabajo y permite compararlo |
| 4 | Gobierno de modelos y responsabilidad | Quién aprueba, cambia, retira y responde |
| 5 | Terceros | Gran parte del sistema no es tuyo |
| 6 | Cumplimiento: Reglamento de IA de la UE | Obligaciones según rol, uso y fecha |
| 7 | Auditoría, evidencias y eficacia de mitigaciones | Una política no demuestra un control |
| 8 | Indicadores de riesgo y riesgo económico | Anticipar y cuantificar, con supuestos a la vista |
| 9 | Gestión de incidentes | Contener, notificar y aprender |
| 10 | Ética: sesgo, equidad, transparencia y apelación | El daño a personas no aparece en las métricas de seguridad |

## 🧠 Explicación en profundidad

### Gobernar es decidir con dueño y evidencia

Una política que dice «usaremos la IA de forma responsable» no decide nada. Gobernar es poder contestar, para cada sistema: para qué existe, quién responde, qué puede salir mal, qué se hace para evitarlo, cómo sabemos que funciona y quién puede apagarlo. Cada respuesta necesita una persona y una prueba. Las clases 291 a 299 aportan los riesgos técnicos; aquí se convierten en un sistema de decisiones.

![Ciclo de gobierno en seis bandas: inventario, evaluación, controles, evidencia, indicadores y decisión según el apetito de riesgo](../../../assets/graficos/clase-300-ciclo-gobierno.svg)

Las seis bandas se recorren de arriba abajo: primero se sabe qué existe (azul) y qué puede pasar (ámbar), después se actúa (verde), se prueba y se vigila (azul), y la última banda obliga a decidir según el apetito de riesgo. El ciclo no termina en el despliegue. La nota al pie es la parte que suele faltar: un cambio de modelo, una herramienta nueva o un incidente devuelven el sistema a evaluación.

### Inventario de sistemas de IA

El inventario es el punto de partida: el AI RMF pide mecanismos para inventariar sistemas de IA (GOVERN 1.6) y ATLAS describe `AML.M0023` — *Maintain an AI Bill of Materials* (mantener un inventario de componentes de IA o AI-BOM). Son dos niveles complementarios: el **inventario de sistemas** responde qué usos hay; el **AI-BOM** responde de qué está hecho cada uno.

| Campo | Ejemplo ficticio | Para qué sirve |
|---|---|---|
| Sistema y finalidad | asistente que responde sobre políticas internas | define qué uso está autorizado |
| Dueño de negocio y dueño técnico | dos personas con nombre | evita decisiones huérfanas |
| Modelo, versión y proveedor | identificador y fecha de adopción | permite reaccionar a avisos y cambios |
| Datos y recuperación | repositorios indexados, permisos | acota fuga y envenenamiento |
| Herramientas y autoridad | envía correo, no borra | mide el daño posible |
| Identidades y claves | cuenta de servicio, límite, rotación | cubre abuso de consumo |
| Usuarios y afectados | empleados y terceros mencionados | orienta impacto y derechos |
| Supervisión humana | quién aprueba qué | verifica que el control existe |
| Estado y clasificación | piloto, producción, retirado | fija exigencias |

Un AI-BOM aporta trazabilidad, no garantía: que un componente figure en él no demuestra que sea auténtico ni inocuo. Para eso están la verificación de artefactos (`AML.M0014`), la procedencia de datos (`AML.M0025`) y la validación del modelo (`AML.M0008`).

El inventario falla por lo que no entra: asistentes incorporados en productos que ya se usaban, cuentas personales en servicios públicos, notebooks con una clave. Por eso se alimenta de varias fuentes (compras, registros de red e identidad, facturación, encuesta a equipos) y declara sus huecos. Una vía de alta sencilla reduce el uso oculto más que una prohibición sin alternativa.

### Evaluación de riesgos

Un riesgo útil se escribe como escenario: **quién**, con **qué acceso**, hace **qué**, sobre **qué activo**, con **qué consecuencia**. «Riesgo de prompt injection» no se puede priorizar. «Un tercero publica un documento que el asistente recupera y consigue que envíe fuera datos de un empleado» sí: tiene precondiciones, controles posibles y una forma de probarse. El método para construirlo con ATLAS está en la clase 291 y se profundiza en la [clase 382](../../parte-22-defensa-avanzada-de-ia-con-mitre-atlas/382-mitre-atlas-a-fondo-modelado-de-amenazas-y-cobertura/README.md).

La matriz de probabilidad por impacto ordena una conversación, pero sus números son categorías: multiplicar 4 por 4 no produce una cantidad medible. Úsala declarando qué significa cada nivel y acompaña los riesgos mayores con un escenario económico (clase 277). El riesgo que queda tras los controles, el **residual**, lo acepta por escrito alguien con autoridad y con fecha de revisión.

### NIST AI RMF, AI 600-1 e ISO

El AI RMF 1.0 (NIST AI 100-1) es voluntario y organiza el trabajo en cuatro funciones. No prescribe una puntuación ni equivale a cumplimiento legal.

| Función | Pregunta | Artefacto de esta clase |
|---|---|---|
| *Govern* | ¿Hay políticas, roles, cultura y cadencia? | RACI, política de uso, apetito de riesgo |
| *Map* | ¿Cuál es el contexto y qué puede pasar? | inventario, escenarios, clasificación |
| *Measure* | ¿Cómo medimos los riesgos y los controles? | pruebas, indicadores, red team |
| *Manage* | ¿Qué priorizamos, tratamos y vigilamos? | plan de tratamiento, incidentes, retirada |

*Govern* es transversal a las otras tres; el orden de lectura no es una secuencia que se recorre una sola vez. El perfil de IA generativa, **NIST AI 600-1**, añade doce riesgos propios o agravados (entre ellos confabulación, privacidad de datos, integridad y seguridad de la información, configuración humano-IA y cadena de valor) y acciones sugeridas por subcategoría. Para el inventario, por ejemplo, propone registrar procedencia de datos, roles de supervisión y versiones de los modelos base.

Estado a 10 de diciembre de 2026: la versión 1.0 es la publicada como definitiva. El 9 de diciembre de 2026 NIST abrió a comentarios, hasta el 8 de febrero de 2027, un borrador 2.0 que en esa publicación y en su sitio usa la denominación *Super Intelligence (SI) Risk Management Framework*. NIST indica que mantiene las cuatro funciones y es compatible con 1.0. Un borrador no sustituye a la versión vigente: anota qué versión usas y revisa la situación antes de actualizar tu marco.

**ISO/IEC 42001:2023** define requisitos de un sistema de gestión de IA certificable, análogo en su estructura a ISO/IEC 27001, e **ISO/IEC 23894:2023** orienta la gestión del riesgo de IA. Certificar el sistema de gestión demuestra que la organización gestiona según la norma dentro de un alcance; no certifica que un modelo sea seguro o justo.

### Gobierno de modelos y responsabilidad

Cada paso del ciclo necesita una puerta de entrada con criterio: **solicitud** (finalidad y datos), **evaluación** (rendimiento, robustez, seguridad, equidad), **aprobación**, **despliegue**, **cambio**, **vigilancia** y **retirada**. Un cambio de modelo del proveedor, de instrucciones del sistema, de corpus o de herramientas es un cambio del sistema y vuelve a pasar por las pruebas que correspondan. La retirada incluye revocar claves, eliminar índices y memorias y conservar lo que la ley o la investigación exijan (GOVERN 1.7).

La *model card* documenta propósito, datos, métricas, límites y usos no previstos; la hoja de datos (*datasheet*) documenta origen y composición del dataset. Son útiles si cambian alguna decisión, por ejemplo cuando declaran un uso fuera de alcance que luego se rechaza.

| Actividad | Dueño de negocio | Equipo técnico | Seguridad | Legal y privacidad | Dirección |
|---|---|---|---|---|---|
| Aprobar uso y riesgo residual | A | C | C | C | I |
| Evaluar y desplegar | C | A/R | C | I | I |
| Vigilar y responder | I | R | A/R | C | I |
| Desactivar ante incidente | A | R | R | C | I |
| Aceptar excepción mayor que el apetito | R | C | C | C | A |

La tabla es un punto de partida ficticio. Lo que no es negociable es que cada fila tenga un solo responsable final (A) y que quien deba poder apagar el sistema lo pueda hacer a cualquier hora, sin esperar a un comité.

### Terceros

En muchas aplicaciones el modelo, el alojamiento, los conectores y las herramientas son de otros. La responsabilidad ante tus usuarios no se transfiere con el contrato. Preguntas que se contestan antes de contratar y se revisan después:

- ¿Qué datos reciben, dónde, cuánto tiempo los conservan y si los usan para entrenar?
- ¿Cómo avisan de cambios de modelo, incidentes y retirada de versiones, y con qué plazo?
- ¿Qué registros puedes obtener para investigar y durante cuánto tiempo?
- ¿Quién asume cargos por abuso de credenciales y qué límites puedes imponer?
- ¿Puedes salir sin perder datos ni dejar accesos vivos?

El riesgo de cadena de suministro tiene técnicas propias: `AML.T0010` — *Supply Chain Compromise* (compromiso de la cadena de suministro) y `AML.T0109` — *AI Supply Chain Rug Pull* (rug pull en la cadena de suministro de IA), en la que un componente adoptado cambia después. De ahí que la diligencia no sea solo de alta: se fija la versión, se verifica la huella y se reevalúa al cambiar. La gestión general de proveedores está en la clase 284.

### Cumplimiento: el Reglamento de IA de la Unión Europea

El Reglamento (UE) 2024/1689 se basa en el uso y en el rol. Distingue **proveedor** (quien desarrolla o hace desarrollar un sistema y lo comercializa bajo su nombre) y **responsable del despliegue** (quien lo usa bajo su autoridad), con obligaciones distintas. Puede aplicarse a organizaciones de fuera de la Unión, por ejemplo cuando el resultado del sistema se utiliza dentro de ella.

| Grupo | Contenido | Aplicación |
|---|---|---|
| Prácticas prohibidas | artículo 5, además de la alfabetización en IA del artículo 4 | desde el 2 de febrero de 2025; dos prohibiciones añadidas en 2026, sobre generación de material íntimo no consentido y de abuso sexual infantil, desde el 2 de diciembre de 2026 |
| Modelos de uso general | obligaciones de sus proveedores | desde el 2 de agosto de 2025 |
| Aplicación general y transparencia | incluye el artículo 50 (aviso de interacción, marcado y deepfakes) | desde el 2 de agosto de 2026, con transitorio hasta el 2 de diciembre de 2026 para el marcado en sistemas generativos ya comercializados |
| Alto riesgo del anexo III | biometría, empleo, educación, crédito, entre otros | desde el 2 de diciembre de 2027 |
| Alto riesgo del anexo I | IA en productos ya regulados | desde el 2 de agosto de 2028 |

Las dos últimas fechas proceden del Reglamento (UE) 2026/1744, publicado el 24 de julio de 2026, que aplazó las originales y modificó además el artículo 4: ahora pide a proveedores y responsables del despliegue **adoptar medidas que apoyen** la alfabetización en IA de su personal. Comprueba siempre el texto vigente.

Dos matices evitan errores frecuentes. Figurar en un área del anexo III no basta ni excluye por sí solo: el artículo 6.3 permite no considerar de alto riesgo sistemas que no planteen un riesgo significativo (por ejemplo, una tarea de procedimiento limitada), salvo que elaboren perfiles de personas, y esa valoración se documenta. Y para los sistemas de alto riesgo, el responsable del despliegue tiene deberes concretos (artículo 26): usar según instrucciones, asignar supervisión humana con competencia y autoridad, vigilar, informar de incidentes graves y conservar los registros bajo su control al menos seis meses, salvo otra norma. Los incumplimientos de las prohibiciones pueden sancionarse con hasta 35 millones de euros o el 7 % del volumen de negocios mundial, y otros, como los del artículo 26 o el 50, con hasta 15 millones o el 3 %; para pymes rige la cifra menor.

El Reglamento no sustituye a la protección de datos ni a la regulación sectorial (clases 281 y 289). La clasificación de un sistema real requiere asesoría jurídica.

### Auditoría, evidencias y eficacia de las mitigaciones

Un auditor distingue tres afirmaciones: el control está **definido**, está **implantado** y **funciona** de forma continuada. Cada una exige evidencia distinta.

| Control | Evidencia de diseño | Evidencia de funcionamiento | Frecuencia sugerida |
|---|---|---|---|
| Aprobación humana de acciones de impacto | regla y roles en la pasarela | muestra de acciones con aprobador, hora y resultado | mensual |
| Límite de consumo | configuración de cuotas | prueba que corta una ráfaga | trimestral |
| Procedencia de datos | manifiesto y fuentes | recálculo de huellas del conjunto en uso | en cada entrenamiento |
| Evaluación previa al despliegue | criterios de aceptación | informe fechado de la versión desplegada | en cada cambio |
| Desactivación | procedimiento | ejercicio cronometrado | semestral |

La evidencia debe ser atribuible, fechada, ligada a una versión y protegida contra cambios. Un resumen generado por un modelo no es evidencia de que algo se ejecutó (clase 298).

Respecto de las mitigaciones, hay que separar **cobertura nominal** de **eficacia**:

```text
cobertura nominal = mitigaciones implantadas que ATLAS asocia a la técnica / mitigaciones que ATLAS asocia a la técnica
reducción de un control = (ASR sin controles - ASR con ese control) / ASR sin controles
```

La orden `python atlas_lab.py amenazas` calcula la primera sobre un modelo de ejemplo: la inyección indirecta (`AML.T0051.001`) queda en 33 % y la recolección de datos desde la base de recuperación (`AML.T0085.000` — *RAG Databases*, bases de datos de RAG) en 17 %. La orden `python atlas_lab.py agente` mide la segunda en siete escenarios: sin controles el adversario logra su objetivo en el 100 % y con todos en el 0 %; cada control por separado reduce entre 14 % y 29 %. Ninguna de las dos cifras mide protección en producción: la cobertura no dice si el control funciona, y la ablación solo habla de los escenarios probados. A escala de curso o programa, `python scripts/atlas_kb.py cobertura` genera una matriz que distingue técnicas referenciadas, explicadas, practicadas y probadas en laboratorio. Es el mismo principio aplicado a una organización: no se suman niveles distintos.

El red team (`AML.M0035` — *AI Red Team*) y la telemetría (`AML.M0024` — *AI Telemetry Logging and Monitoring*) son las dos fuentes que convierten un control declarado en uno comprobado.

### Indicadores de riesgo

Un **KPI** mide desempeño; un **KRI** avisa de que la exposición se acerca a lo que no se acepta (clase 287). Un KRI útil tiene fórmula, fuente, umbral, dueño y acción. Los umbrales siguientes son ficticios.

| KRI | Fórmula | Umbral de ejemplo | Acción al superarlo |
|---|---|---|---|
| Sistemas con dueño | con dueño / inventariados | menor que 100 % | asignar dueño o suspender |
| Críticos evaluados | críticos evaluados en 90 días / críticos | menor que 90 % | bloquear cambios hasta evaluar |
| Claves limitadas | claves de IA con límite / claves de IA | menor que 100 % | configurar o revocar |
| Antigüedad de claves | máximo de (hoy - fecha de emisión) | mayor que 90 días | rotar |
| Trazabilidad de acciones | acciones con registro de ejecución / acciones | menor que 99 % | corregir telemetría |
| Éxito adversario en pruebas | escenarios logrados / escenarios probados | mayor que 0 en escenarios críticos | no desplegar |
| Tiempo de desactivación | hora de sistema inactivo - hora de decisión | mayor que 15 minutos | revisar procedimiento |
| Desviación de gasto | gasto del periodo / mediana de periodos anteriores | mayor que 3 | investigar identidad y modelo |

Dos trampas: el denominador es el inventario, de modo que un inventario incompleto mejora artificialmente todos los porcentajes; y una media puede ocultar el único sistema crítico sin control.

### El riesgo económico de la IA: gobernar el consumo, no solo el modelo

La gobernanza de IA suele empezar por el sesgo, la transparencia y la regulación. Hay otro riesgo con un dueño mucho más claro: **el consumo**. Un servicio de IA de pago por uso convierte cualquier credencial en una línea de gasto, y los informes de 2024 a 2026 sobre LLMjacking (clase 295) muestran que ese gasto puede dispararse en horas por obra de un tercero. Una organización que gobierna sus modelos pero no sus claves ni sus límites tiene un hueco de gobierno, aunque tenga una política de IA impecable.

**Qué debe tener una gobernanza que lo cubra.**

1. **Inventario con dueño.** Cada clave, cuenta de servicio, endpoint y gateway de IA figura en el registro de activos (NIST AI RMF, funciones *Govern* y *Map*) con un responsable y una fecha de recertificación. Una clave sin dueño no se rota ni se revoca a tiempo.
2. **Apetito de riesgo expresado en dinero.** La política fija un gasto máximo tolerable por servicio y por periodo, y quién puede autorizar excepciones. Esa cifra alimenta los límites técnicos y el análisis cuantitativo de la clase 277. Una cifra pública como los 100 000 USD en un día que menciona GTIG sirve de **escenario de estrés**, no de predicción.
3. **Indicadores de riesgo (KRI) medibles** (función *Measure*): porcentaje de claves con dueño, edad máxima de una clave sin rotar, porcentaje de identidades con límite de gasto, tiempo medio de detección en los ejercicios y cobertura del registro de invocaciones.
4. **Respuesta ensayada** (función *Manage*): el playbook de LLMjacking está en el [laboratorio](../../../labs/llmjacking-defense/README.md) y se ensaya en un tabletop (clase 219). Debe incluir contactos del proveedor, política de preservación de evidencia y quién decide cortar un servicio legítimo si hace falta contener.
5. **Terceros.** El contrato y los términos del proveedor determinan qué ocurre con los cargos fraudulentos: no se supone un reembolso, se verifica con anticipación y se anota como riesgo residual en el registro (clase 284).
6. **Decisión explícita sobre el coste colateral.** Un tope duro protege el presupuesto pero puede interrumpir un servicio legítimo; un tope laxo protege la disponibilidad pero admite más gasto. Esa elección es una decisión del comité de riesgo, no de quien configura la cuota, y debe quedar registrada como aceptación de riesgo.

**RACI mínimo.** Dueño del servicio (A): aprueba límites y excepciones. Plataforma/FinOps (R): configura cuotas, presupuestos y acciones automáticas. Seguridad (R/C): detección, respuesta y revisión de accesos. Legal/compras (C): términos con el proveedor. Dirección (I): recibe los KRI y las excepciones aceptadas.

**Ejemplo.** Un equipo de marketing pide ampliar el acceso de una cuenta de servicio a un modelo caro para un lote puntual. Si existe un registro de cambio con ventana, identidad, modelo y tope, la ráfaga se distingue de un abuso en el análisis (escenario S8 del laboratorio) y el tope se amplía solo para esa ventana. Si no existe, se obtiene lo que muestra el laboratorio: o se bloquea trabajo legítimo, o se pierde la señal. La gobernanza es lo que hace posible esa diferencia.

**Cuantificar la exposición.** Una primera aproximación para un escenario es `exposición = gasto por hora × horas hasta contener`, acotada por los topes que de verdad cortan. Con un supuesto de 900 USD por hora, contener en 1, 8 o 72 horas cuesta 900, 7 200 o 64 800 USD sin tope; con un tope duro diario de 5 000 USD queda en 900, 5 000 y 15 000. Si además estimas cuántas veces al año ocurre, obtienes la pérdida anual esperada de la clase 277. Esa frecuencia es una estimación con incertidumbre, no un dato.

![Barras de exposición ficticia en USD al contener en 1, 8 o 72 horas, con y sin tope diario](../../../assets/graficos/clase-300-exposicion-consumo.svg)

Las barras van por pares: rojo sin tope, verde con tope. Contener en una hora da la misma cifra en ambos casos, porque el tope todavía no ha actuado. A las 72 horas la barra roja ocupa toda la escala y la verde menos de una cuarta parte: el tope limita el daño cuando la detección falla, y la rapidez lo limita cuando el tope aún no corta.

### Gestión de incidentes de IA

Un incidente de IA no es solo una intrusión. También lo es un modelo que empieza a producir resultados dañinos, un agente que actúa fuera de su alcance, una fuga por el contexto o un abuso de consumo. La preparación decide antes del suceso:

1. **Qué cuenta como incidente** y su gravedad, con ejemplos por sistema.
2. **Cómo se detiene.** Desactivar herramientas, revocar identidades, volver a una versión anterior, aislar el corpus o apagar el sistema (MANAGE 2.4). Debe poder hacerse sin el proveedor del modelo.
3. **Qué se preserva:** versiones, instrucciones, documentos recuperados, memoria, registros de ejecución y cambios recientes. Borrar la memoria antes de copiarla destruye la prueba.
4. **A quién se notifica** y en qué plazo: dirección, afectados, proveedor y autoridades. El artículo 73 del Reglamento de IA obliga a los proveedores de sistemas de alto riesgo a notificar incidentes graves, como máximo en 15 días desde que tienen conocimiento, 10 en caso de fallecimiento y 2 en infracciones generalizadas o alteración grave de infraestructura crítica. Confirma desde cuándo es exigible para tu sistema y qué otros plazos concurren (por ejemplo, brechas de datos personales).
5. **Cómo se vuelve:** criterios de recuperación probados y no solo «ya no se repite».
6. **Qué cambia:** el incidente actualiza escenarios, controles y pruebas.

La metodología general está en NIST SP 800-61 Rev. 3 y en la Parte 9; la detección y respuesta específicas de sistemas de IA se profundizan en la [clase 384](../../parte-22-defensa-avanzada-de-ia-con-mitre-atlas/384-deteccion-y-respuesta-a-incidentes-en-sistemas-de-ia/README.md).

### Ética: sesgo, equidad, transparencia y apelación

Un sistema puede ser seguro frente a atacantes y dañar a personas funcionando como fue diseñado. Piensa en un modelo ficticio de priorización de solicitudes que supera el objetivo de exactitud y no ofrece forma de reclamar: quien resulta mal clasificado no sabe que intervino un modelo ni puede corregir un dato erróneo. El control que falta no es una métrica, es un **mecanismo de apelación** con una persona que pueda cambiar la decisión.

La equidad se mide comparando errores entre grupos: tasa de selección, tasa de falsos positivos, tasa de falsos negativos y precisión por grupo. Estas medidas pueden ser **incompatibles**: cuando la proporción real de casos positivos difiere entre grupos, un clasificador imperfecto no puede igualar a la vez la precisión y las tasas de falsos positivos y negativos (Chouldechova, 2017; Kleinberg y colaboradores, 2016). Elegir cuál priorizar es una decisión de valores y de contexto que debe documentarse, no un ajuste técnico. La transparencia tiene también límites: explicar que hay un modelo y cómo reclamar es distinto de publicar detalles que facilitan evadirlo.

## 📔 Glosario

| Término (inglés) | Español | Definición |
|---|---|---|
| AI inventory | Inventario de IA | Registro de sistemas de IA con finalidad, dueños, componentes y estado. |
| AI BOM | Lista de materiales de IA | Componentes y dependencias que forman un sistema, con versiones y orígenes. |
| Risk scenario | Escenario de riesgo | Descripción de actor, acceso, acción, activo y consecuencia. |
| Risk appetite | Apetito de riesgo | Nivel de exposición que la organización acepta, en términos medibles. |
| Residual risk | Riesgo residual | Exposición que permanece tras los controles y que alguien debe aceptar. |
| KRI | Indicador clave de riesgo | Métrica que avisa de que la exposición se acerca al apetito. |
| Provider | Proveedor | En el Reglamento de IA, quien desarrolla y comercializa bajo su nombre. |
| Deployer | Responsable del despliegue | Quien usa un sistema de IA bajo su propia autoridad. |
| Evidence | Evidencia | Registro atribuible y fechado que respalda una afirmación sobre un control. |
| Impact assessment | Evaluación de impacto | Análisis de efectos, afectados y mitigaciones en un contexto concreto. |
| Model card | Ficha de modelo | Documento de propósito, datos, rendimiento, límites y riesgos de un modelo. |
| AI incident | Incidente de IA | Suceso en que un sistema de IA causa o puede causar daño o pierde su integridad. |
| Algorithmic bias | Sesgo algorítmico | Desviación sistemática que perjudica a ciertos grupos o casos. |
| Appeal | Apelación | Vía para que una persona afectada pida revisión y corrección. |

## 📖 Definiciones y características

- **Gobernanza de IA:** políticas, roles y procesos para decidir y demostrar cómo se usa la IA. *Característica:* atraviesa seguridad, legal, negocio y ética.
- **AIMS (ISO/IEC 42001):** sistema de gestión de IA certificable. *Característica:* certifica la gestión dentro de un alcance, no la bondad de cada modelo.
- **Control eficaz:** control que cambia el resultado de un escenario y sigue haciéndolo. *Característica:* se demuestra con pruebas, no con configuración.
- **Aceptación de riesgo:** decisión escrita de convivir con una exposición. *Característica:* tiene autoridad, motivo y fecha de revisión.
- **Supervisión humana:** capacidad real de entender, anular o detener. *Característica:* un clic sin información ni tiempo no la proporciona.
- **Datasheet for datasets:** ficha de origen, composición y usos previstos de un conjunto de datos. *Característica:* hace visibles sesgos y restricciones antes de entrenar.

## 🧰 Herramientas y preparación

- NIST AI RMF Playbook y AI 600-1 para acciones sugeridas.
- Python 3.10 o posterior para los cálculos; sin dependencias externas.
- [`labs/atlas-ia-defense`](../../../labs/atlas-ia-defense/README.md) y [`labs/llmjacking-defense`](../../../labs/llmjacking-defense/README.md).
- Una hoja de cálculo o documento para el registro de riesgos.
- Un sistema de caso: el asistente con recuperación de la clase 297 o el detector de la 298.

## 🧪 Laboratorio guiado

Ejercicio sobre un sistema de caso ficticio.

1. **Inventaría.** Completa la tabla de campos del inventario para el asistente y para tres sistemas más, incluyendo uno sin dueño.

2. **Calcula indicadores.** Guarda como `kri.py` en una carpeta de trabajo y ejecútalo:

   ```python
   """KRI de un inventario de IA ficticio. Solo biblioteca estándar."""
   from datetime import date

   HOY = date(2026, 12, 1)
   SISTEMAS = [
       # id, dueño, criticidad, última evaluación, claves, claves con límite, alta de la clave más antigua
       ("asistente-rag", "ana", "alta", date(2026, 10, 15), 3, 2, date(2026, 9, 1)),
       ("detector-soc", "luis", "media", date(2026, 3, 1), 1, 1, date(2026, 11, 1)),
       ("agente-compras", None, "alta", None, 4, 1, date(2025, 12, 1)),
       ("resumen-actas", "eva", "baja", date(2026, 8, 20), 1, 0, date(2026, 7, 1)),
   ]


   def pct(n, d):
       return None if d == 0 else round(100 * n / d, 1)


   def kri(sistemas, hoy=HOY):
       altos = [s for s in sistemas if s[2] == "alta"]
       vigentes = [s for s in altos if s[3] and (hoy - s[3]).days <= 90]
       return {
           "sistemas_con_dueno_pct": pct(sum(1 for s in sistemas if s[1]), len(sistemas)),
           "criticos_evaluados_90d_pct": pct(len(vigentes), len(altos)),
           "claves_con_limite_pct": pct(sum(s[5] for s in sistemas), sum(s[4] for s in sistemas)),
           "edad_maxima_clave_dias": max((hoy - s[6]).days for s in sistemas),
       }


   for nombre, valor in kri(SISTEMAS).items():
       print(f"{nombre}: {valor}")

   # Escenario de estrés (cifras ficticias): 900 USD por hora y un tope duro diario.
   for horas in (1, 8, 72):
       dias = -(-horas // 24)  # días de facturación tocados (redondeo hacia arriba)
       for tope in (None, 5_000):
           bruto = 900 * horas
           perdida = bruto if tope is None else min(bruto, tope * dias)
           print(f"horas={horas:3} tope_diario={tope} exposicion={perdida}")
   ```

   Debes obtener 75,0 % de sistemas con dueño, 50,0 % de críticos evaluados, 44,4 % de claves limitadas y 365 días de antigüedad máxima. Decide qué acción dispara cada uno y quién la ejecuta.

3. **Mide mitigaciones.** En `labs/atlas-ia-defense`, ejecuta `python atlas_lab.py amenazas` y `python atlas_lab.py agente`. Para la amenaza con menor cobertura (observa `AML.T0085.000`) anota qué mitigaciones faltan y qué evidencia pedirías antes de darlas por implantadas. Compara con la eficacia de los controles para `AML.T0086`.

4. **Clasifica.** Para tres usos (asistente interno de políticas, cribado de candidatos y generación de vídeos promocionales) determina rol, artículos aplicables y desde cuándo. Escribe tus dudas jurídicas como preguntas, no como conclusiones.

5. **Registra riesgos.** Al menos ocho de la parte, entre ellos `AML.T0015`, `AML.T0020`, `AML.T0051.001`, `AML.T0086`, `AML.T0109` y el abuso de consumo, con escenario, controles preventivos, detectivos y correctivos, dueño, KRI y riesgo residual.

6. **Ensaya un incidente.** Una mesa de 45 minutos: el asistente envió datos a un destinatario externo. Cronometra la decisión de desactivar y anota qué evidencia faltaría.

## ✍️ Ejercicios

1. Explica por qué un AI-BOM completo no demuestra que el sistema sea seguro y qué añadirías.
2. Relaciona cinco riesgos de las clases 291 a 299 con subcategorías del AI RMF y justifica cada relación como interpretación tuya.
3. Escribe ocho cláusulas de una política de uso aceptable de IA generativa que se puedan comprobar.
4. Completa una *model card* de un modelo usado en la parte, incluidos usos no previstos.
5. Añade al registro cuatro filas de consumo de IA (clave expuesta, endpoint sin autenticar, bucle de agente y rampa legítima no coordinada) con probabilidad, impacto en USD según tu escenario de estrés, controles, dueño y KRI.
6. Construye un ejemplo numérico con dos grupos donde igualar la tasa de falsos positivos impida igualar la precisión.
7. Redacta cinco preguntas de diligencia para un proveedor de un conector de agente.

## 📝 Reto verificable

Entrega un **expediente de gobierno de IA** para un sistema concreto: ficha de inventario y AI-BOM, clasificación regulatoria razonada, recorrido de las cuatro funciones del AI RMF, política de uso, *model card*, registro de riesgos, tabla de evidencias, KRI calculados y plan de incidentes.

**Criterio de aceptación:**

1. Al menos ocho riesgos escritos como escenarios, cada uno con control, responsable y riesgo residual.
2. Cada control crítico distingue evidencia de diseño y de funcionamiento, y al menos uno se prueba.
3. Los KRI se reproducen a partir de los datos entregados y tienen umbral y acción.
4. La clasificación indica rol, categoría, fechas y dudas abiertas, con enlace al texto oficial.
5. Hay una forma de desactivar el sistema y una vía de apelación cuando afecta a personas.
6. Un comité podría aprobar o rechazar el despliegue solo con el expediente.

El dominio se demuestra al formular un escenario específico, reproducir la evidencia, explicar sus límites y diseñar controles técnicos y de gobierno sin atribuir certeza al modelo.

## ⚠️ Errores comunes

| Síntoma / mensaje | Causa y cómo arreglar |
|-------------------|-----------------------|
| «Gobernanza es un documento que nadie usa» | Faltan dueños y cadencia. Liga cada decisión a una puerta del ciclo de vida. |
| Inventario con un solo sistema | Solo se miró lo oficial. Cruza compras, identidad, red y facturación. |
| «Estamos fuera de la UE, no aplica» | Depende de dónde se comercializa y se usa el resultado. Analízalo. |
| «Las obligaciones de alto riesgo ya no existen» | Se aplazaron, no se derogaron. Planifica contra las fechas vigentes. |
| «Tenemos el control porque está configurado» | Implantado no es eficaz. Pruébalo. |
| KRI en verde con un agente sin dueño | El denominador omite sistemas. Revisa el inventario. |
| El proveedor «se hace responsable» | El contrato no elimina tu deber ante usuarios. Conserva control y salida. |
| Seguridad y ética en carriles separados | Comparten datos, supervisión y transparencia. Evalúalos juntos. |

## ❓ Preguntas frecuentes

**❓ ¿NIST AI RMF e ISO/IEC 42001 compiten?**
No. El primero es un marco voluntario de gestión de riesgo; la segunda, requisitos certificables de un sistema de gestión. Pueden usarse juntos.

**❓ ¿Toda IA cae bajo el Reglamento europeo?**
No con las mismas obligaciones, y hay exclusiones. Los usos prohibidos no se permiten, los de alto riesgo tienen requisitos estrictos, algunos tienen deberes de transparencia y muchos no tienen obligaciones específicas.

**❓ ¿Puedo asignar CVSS a las técnicas ATLAS para priorizar?**
No. CVSS puntúa vulnerabilidades concretas. Prioriza escenarios por exposición, impacto y controles; la madurez de una técnica solo indica si se ha observado.

**❓ ¿Qué entrego primero si tengo poco tiempo?**
Inventario con dueños y forma de desactivar cada sistema. Sin eso, el resto de documentos no se puede ejecutar.

**❓ ¿Quién acepta el riesgo residual?**
Quien tiene autoridad sobre el activo y el presupuesto, informado por seguridad y legal. No quien configura el control.

## 🔗 Referencias

- NIST AI RMF 1.0 (AI 100-1) — <https://doi.org/10.6028/NIST.AI.100-1> — funciones y subcategorías citadas.
- NIST AI 600-1, perfil de IA generativa — <https://doi.org/10.6028/NIST.AI.600-1> — doce riesgos y acciones de inventario.
- NIST, anuncio del borrador 2.0 (9 de diciembre de 2026) — <https://www.nist.gov/news-events/news/2026/12/nist-drafts-updated-super-intelligence-risk-management-framework-seeks> — estado y plazo de comentarios.
- NIST SP 800-61 Rev. 3 — <https://doi.org/10.6028/NIST.SP.800-61r3> — respuesta a incidentes.
- ISO/IEC 42001:2023 — <https://www.iso.org/standard/81230.html> — sistema de gestión de IA.
- ISO/IEC 23894:2023 — <https://www.iso.org/standard/77304.html> — gestión del riesgo de IA.
- Reglamento (UE) 2024/1689 — <https://eur-lex.europa.eu/eli/reg/2024/1689/oj> — roles, clasificación, artículos 26, 50, 73 y 99.
- Reglamento (UE) 2026/1744 — <https://eur-lex.europa.eu/eli/reg/2026/1744/oj> — nuevas fechas de aplicación, artículo 4 y prohibiciones añadidas.
- MITRE ATLAS, datos oficiales — <https://github.com/mitre-atlas/atlas-data> — técnicas y mitigaciones citadas.
- Mitchell et al., «Model Cards for Model Reporting» — <https://arxiv.org/abs/1810.03993> — contenido de una ficha de modelo.
- Gebru et al., «Datasheets for Datasets» — <https://arxiv.org/abs/1803.09010> — documentación de datasets.
- Chouldechova, «Fair prediction with disparate impact» — <https://arxiv.org/abs/1703.00056> — incompatibilidad entre medidas de equidad.
- Kleinberg, Mullainathan y Raghavan, «Inherent Trade-Offs in the Fair Determination of Risk Scores» — <https://arxiv.org/abs/1609.05807> — compromisos entre criterios.
- Google Threat Intelligence Group, «The Rise of LLMJacking» — <https://cloud.google.com/blog/topics/threat-intelligence/llmjacking-monetizing-compromised-cloud-models/> — cifra usada como escenario de estrés.
- Cloud Security Alliance AI Safety Initiative, «LLMjacking Evolves» (18 de junio de 2026) — <https://labs.cloudsecurityalliance.org/research/csa-research-note-llmjacking-offensive-ai-tooling-20260618-c/> — recomendaciones de gobierno de credenciales de IA.

## 📥 Material descargable

- 📄 [Guía en PDF](./clase-300-guia.pdf) — versión imprimible de esta clase.
- 🎞️ [Presentación (PPTX)](./clase-300-presentacion.pptx) — deck para proyectar en clase.

## ⬅️ Clase anterior

[Clase 299 — IA ofensiva y deepfakes](../299-ia-ofensiva-y-deepfakes/README.md)

## ➡️ Siguiente clase

[Clase 301 — Roadmap de certificaciones: CompTIA, OSCP, CISSP y más](../../parte-16-capstones-y-preparacion-de-certificaciones/301-roadmap-de-certificaciones-comptia-oscp-cissp-y-mas/README.md)
