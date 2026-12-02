# Incidentes de noviembre de 2026

> Verificado el 2026-12-02. Datos estructurados en `knowledge/cve/2026-11/incidentes.json`. Los identificadores `INC-…` son **internos del programa**. En cada caso se separan los hechos documentados y lo no confirmado. No se atribuye ninguna causa que la fuente no sostenga.

**No es un inventario exhaustivo** de los incidentes del mes: se seleccionaron los que tienen fuente primaria o de un tercero técnico identificable y valor pedagógico, más los que, siendo relevantes para sectores pedidos (salud, energía, finanzas, Chile), se dejan registrados con su nivel de incertidumbre.

## Documentados

### INC-2026-11-MITTWALD — mittwald (alojamiento, Alemania)

- **Sector:** proveedor de alojamiento.
- **Vector:** inyección de shell en una herramienta de su servidor MCP; en una segunda fase, complementos de WordPress y una subida sin autenticar en Neos.
- **CVE asociados:** `CVE-2023-5991`, `CVE-2022-1386`.
- **Clases:** [332](../../../classes/parte-18-ia-aplicada-a-la-ciberseguridad/332-agentes-de-ia-y-el-model-context-protocol-mcp-para-seguridad/README.md), [095](../../../classes/parte-4-seguridad-de-aplicaciones-web/095-inyeccion-de-comandos-del-sistema-operativo/README.md), [217](../../../classes/parte-9-forense-digital-y-respuesta-a-incidentes/217-analisis-de-causa-raiz/README.md), [216](../../../classes/parte-9-forense-digital-y-respuesta-a-incidentes/216-contencion-erradicacion-y-recuperacion/README.md), [108](../../../classes/parte-4-seguridad-de-aplicaciones-web/108-vulnerabilidades-en-carga-de-archivos/README.md), [099](../../../classes/parte-4-seguridad-de-aplicaciones-web/099-server-side-request-forgery-ssrf/README.md).
- **Incertidumbre:** baja para el mecanismo (postmortem del propio afectado); abierta para el alcance de la exfiltración.

**Hechos documentados**

- Primera prueba del fallo el 21 de octubre y explotación dirigida el 27 de octubre de 2026; detección el 4 de noviembre.
- La herramienta que generaba claves SSH construía una línea de shell con dos argumentos del cliente.
- El atacante leyó el almacén de sesiones, montó volúmenes vecinos y creó tokens y usuarios SSH; intentó además llegar a sistemas internos por una debilidad en los webhooks de extensiones, sin conseguirlo (obtuvo metadatos en casos aislados).
- La empresa informa de 56 proyectos comprometidos y revocó todos los tokens de acceso y actualización.
- La noche del 12 de noviembre se explotó una vulnerabilidad no pública de Neos (aviso GHSA-7wrr-qcrp-4hhf del 13).

**No confirmado**

- Cómo se obtuvo la contraseña de la cuenta de un empleado (en investigación según la empresa).
- Uso de herramientas de IA por el atacante: la empresa lo infiere por la velocidad; no está probado.
- Qué datos salieron efectivamente de los proyectos afectados.

**Fuentes**

- <https://www.mittwald.de/blog/mittwald/postmortem-wie-ein-angreifer-ueber-unseren-mcp-server-und-neos-eindrang>
- <https://www.mittwald.de/blog/mittwald/sicherheitsvorfall-am-mcp-server>
- <https://www.neos.io/blog/2026/security-advisory-critical-remote-code-execution-vulnerabilities-in-flow-and-neos.html>

### INC-2026-11-1PASSWORD — 1Password

- **Sector:** software de seguridad.
- **Vector:** acceso a la cuenta corporativa de GitHub de un empleado; cómo se comprometió no se ha publicado.
- **CVE asociados:** ninguno.
- **Clases:** [242](../../../classes/parte-11-devsecops-y-seguridad-del-sdlc/242-seguridad-en-pipelines-ci-cd/README.md), [216](../../../classes/parte-9-forense-digital-y-respuesta-a-incidentes/216-contencion-erradicacion-y-recuperacion/README.md).
- **Incertidumbre:** media: comunicado del afectado, sin análisis de causa raíz todavía.

**Hechos documentados**

- La investigación comenzó el 19 de noviembre y se publicó el 25.
- El atacante leyó y copió código fuente, introdujo código malicioso en servicios de backend, accedió al sistema CI/CD y descargó datos administrativos de un subconjunto de clientes.
- La empresa afirma que no se accedió al contenido de las bóvedas ni a sus claves.

**No confirmado**

- El vector de compromiso de la cuenta y el análisis de causa raíz (anunciado para las semanas siguientes).
- El número de clientes afectados.

**Fuentes**

- <https://www.1password.com/blog/update-on-nov-2026-security-incident>

### INC-2026-11-AGENT-FRAMEWORK — Paquete agent-framework de Microsoft en PyPI

- **Sector:** cadena de suministro / IA.
- **Vector:** publicación de dos versiones maliciosas; el acceso inicial no está establecido.
- **CVE asociados:** ninguno.
- **Clases:** [246](../../../classes/parte-11-devsecops-y-seguridad-del-sdlc/246-supply-chain-security-sbom-y-slsa/README.md), [242](../../../classes/parte-11-devsecops-y-seguridad-del-sdlc/242-seguridad-en-pipelines-ci-cd/README.md), [295](../../../classes/parte-15-seguridad-de-ia-y-machine-learning/295-owasp-top-10-para-aplicaciones-con-llm/README.md).
- **Incertidumbre:** baja para el hecho (confirmado por Microsoft); alta para el vector de publicación.

**Hechos documentados**

- El 17 de noviembre se subieron 1.26.1 (20:35 UTC) y 1.26.2 (21:08 UTC); ambas quedaron en cuarentena en menos de una hora.
- Un archivo .pth ejecutaba un recolector de credenciales en cada arranque de Python, sin necesidad de importar el paquete.
- El código intentaba obtener tokens de identidad federada (GitHub Actions, Azure DevOps) y de identidad administrada.
- Microsoft confirmó el 25 de noviembre que las versiones se subieron sin autorización y que el código malicioso no estaba en el repositorio.

**No confirmado**

- Cómo consiguió el atacante permiso de publicación: ni Microsoft ni el aviso lo explican.
- Si la exfiltración se completó o algún token se llegó a usar.

**Fuentes**

- <https://devblogs.microsoft.com/agent-framework/microsoft-agent-framework-repository-update/>
- <https://github.com/advisories/GHSA-764m-3ppc-5m73>
- <https://www.stepsecurity.io/blog/microsoft-agent-framework-pypi-package-compromised>
- <https://socket.dev/blog/agent-framework-pypi-package-compromised-with-credential-stealer>

### INC-2026-11-WFX-LOOT — Repositorios de GitHub (campaña wfx-loot)

- **Sector:** cadena de suministro / CI/CD.
- **Vector:** credenciales de GitHub robadas con permiso de escritura.
- **CVE asociados:** ninguno.
- **Clases:** [242](../../../classes/parte-11-devsecops-y-seguridad-del-sdlc/242-seguridad-en-pipelines-ci-cd/README.md).
- **Incertidumbre:** media: investigación de un tercero; la propia fuente da dos cifras.

**Hechos documentados**

- Desde el 10 de noviembre, 4 837 cuentas comprometidas abrieron solicitudes de sondeo en 61 764 repositorios.
- En al menos 1 806 repositorios hubo indicios de ejecución (el resumen de la fuente dice 1 835).
- El guion recogía secretos del flujo, pedía tokens OIDC para la nube, añadía persistencia en IAM y borraba la ejecución y sus registros.

**No confirmado**

- Cómo se robaron las credenciales de cada cuenta.
- El alcance en repositorios privados.

**Fuentes**

- <https://www.aikido.dev/blog/compromised-github-accounts-push-ci-secret-stealer-to-tens-of-thousands-of-repositories>

### INC-2026-11-POLINRIDER-NPM — Paquetes npm secuestrados (@adminide-stack y otros)

- **Sector:** cadena de suministro.
- **Vector:** publicación de versiones maliciosas en paquetes existentes.
- **CVE asociados:** ninguno.
- **Clases:** [246](../../../classes/parte-11-devsecops-y-seguridad-del-sdlc/246-supply-chain-security-sbom-y-slsa/README.md).
- **Incertidumbre:** media: investigación de un tercero.

**Hechos documentados**

- Sonatype documenta 12 versiones maliciosas de 10 paquetes (2026-11-04).
- No había guiones de instalación: el código corría al cargar el módulo.
- El cargador obtenía la dirección del servidor leyendo transacciones de una cartera de Ethereum.

**No confirmado**

- Que una entrada en un lockfile implique ejecución.
- Que el operador sea el mismo de campañas anteriores.

**Fuentes**

- <https://www.sonatype.com/blog/polinrider-loader-reappears-in-hijacked-npm-packages>

### INC-2026-11-ARTEX — Operaciones con marcos agénticos ofensivos (ARTEX y otros)

- **Sector:** multisectorial / IA.
- **Vector:** aplicaciones de IA expuestas con credenciales por defecto, endpoints sin autenticar y secretos publicados.
- **CVE asociados:** ninguno.
- **Clases:** [295](../../../classes/parte-15-seguridad-de-ia-y-machine-learning/295-owasp-top-10-para-aplicaciones-con-llm/README.md), [297](../../../classes/parte-15-seguridad-de-ia-y-machine-learning/297-seguridad-de-aplicaciones-con-llm-rag-y-agentes/README.md).
- **Incertidumbre:** media: telemetría de señuelos y alerta sin cifras.

**Hechos documentados**

- Amazon observó entre el 3 de octubre y el 5 de noviembre registros operativos de agentes contra sensores señuelo.
- Una campaña robaba claves de proveedores de modelos y las usaba para pagar la propia inferencia de los agentes.
- CISA avisó el 30 de noviembre de que había respondido a numerosos incidentes con marcos agénticos ofensivos.

**No confirmado**

- Amazon no observó los ataques directamente ni puede verificar los resultados que los agentes declaran.
- La atribución a grupos con nexo chino es de confianza moderada.

**Fuentes**

- <https://aws.amazon.com/blogs/security/amazon-threat-intelligence-observes-threat-actors-running-cybercrime-campaigns-with-artex-ai-agents/>
- <https://www.cisa.gov/news-events/alerts/2026/11/30/defending-against-malicious-use-agentic-offensive-frameworks>

### INC-2026-11-OPTIMIZELY — Optimizely Web Experimentation y los sitios que cargaban su script

- **Sector:** SaaS / cadena de suministro web.
- **Vector:** fallo en el alta de cuentas que permitió suplantar usuarios de clientes e insertar JavaScript.
- **CVE asociados:** `CVE-2026-132224`.
- **Clases:** [115](../../../classes/parte-4-seguridad-de-aplicaciones-web/115-secure-coding-y-defensa-de-aplicaciones-web/README.md), [246](../../../classes/parte-11-devsecops-y-seguridad-del-sdlc/246-supply-chain-security-sbom-y-slsa/README.md).
- **Incertidumbre:** baja para el hecho; media para el alcance.

**Hechos documentados**

- El 16 de noviembre se insertó código en proyectos de clientes, entregado desde el CDN del proveedor.
- La empresa afirma que bloqueó la entrega en las tres horas siguientes a la detección y que afectó a menos del 5 % de sus clientes.
- Zscaler describe sustitución de direcciones de criptomonedas, captura de tarjetas y cookies y entrega de exploits para iOS.

**No confirmado**

- El número de visitantes afectados.
- Las dos fuentes describen el mecanismo de acceso con distinto detalle.

**Fuentes**

- <https://status.optimizely.com/incidents/ftw0fh9wx43z>
- <https://www.zscaler.com/blogs/security-research/attackers-exploit-optimizely-flaw-inject-malicious-javascript>

### INC-2026-11-REFRIGERACION — Controladores de refrigeración comercial e industrial

- **Sector:** OT / alimentación y cadena de frío.
- **Vector:** interfaces de gestión expuestas a Internet; ninguna fuente oficial asigna un CVE a los compromisos.
- **CVE asociados:** ninguno.
- **Clases:** [273](../../../classes/parte-13-seguridad-movil-iot-e-inalambrica/273-seguridad-de-sistemas-de-control-industrial-ics-scada/README.md).
- **Incertidumbre:** baja para la actividad; alta para el vector concreto.

**Hechos documentados**

- CERT-FR alertó desde el 12 de octubre de múltiples compromisos (Danfoss AK-SC y AK-SM, Copeland y Dixell XWEB) y cerró la alerta el 1 de diciembre sin dar por terminada la amenaza.
- El 5 de noviembre CISA, FBI, HHS, USDA y DOT publicaron una nota conjunta sobre cambios de temperatura y desescarche forzado.
- El 25 de noviembre tres CVE de Danfoss AK-SM entraron a KEV.

**No confirmado**

- Que esos tres CVE fueran el vector de los compromisos europeos.
- Actor, número de equipos afectados e indicadores.

**Fuentes**

- <https://www.ic3.gov/CSA/2026/261105.pdf>
- <https://cert.cyber.gouv.fr/alerte/CERTFR-2026-ALE-012/>

### INC-2026-11-EQUINOR — Equinor (energía, Noruega)

- **Sector:** energía.
- **Vector:** no divulgado.
- **CVE asociados:** ninguno.
- **Clases:** [216](../../../classes/parte-9-forense-digital-y-respuesta-a-incidentes/216-contencion-erradicacion-y-recuperacion/README.md).
- **Incertidumbre:** alta sobre la técnica: la empresa no la publica.

**Hechos documentados**

- El 17 de noviembre informó de un ataque en curso contra algunos sistemas de TI; el 20 lo dio por detenido.
- La producción no se vio afectada y la empresa no halló indicios de robo o alteración de datos.

**No confirmado**

- Vector, actor y sistemas afectados.

**Fuentes**

- <https://www.equinor.com/news/20261711-equinor-detected-cyber-attack>

### INC-2026-11-FIFA — FIFA

- **Sector:** deporte.
- **Vector:** no divulgado.
- **CVE asociados:** ninguno.
- **Clases:** no integrado.
- **Incertidumbre:** alta: solo una fuente secundaria.

**Hechos documentados**

- FIFA reconoció un acceso no autorizado a un conjunto limitado de información personal y de negocio (según The Record, 2026-11-25).

**No confirmado**

- Las afirmaciones del grupo que publicó datos (volumen, tipos de documentos, entorno comprometido).

**Fuentes**

- <https://therecord.media/fifa-data-breach-limited>

### INC-2026-11-HOSPITAL-UCHILE — Hospital Clínico de la Universidad de Chile

- **Sector:** salud.
- **Vector:** no divulgado.
- **CVE asociados:** ninguno.
- **Clases:** no integrado.
- **Incertidumbre:** alta: no se pudo leer el comunicado original.

**Hechos documentados**

- Desde el 14 de noviembre el hospital informó de un ciberataque a sus servidores; la reserva de horas web y telefónica quedó fuera de servicio y la atención continuó con dificultades (según NIVEL4, que cita el comunicado).

**No confirmado**

- Fuga de datos, vector, actor y fecha de restauración.

**Fuentes**

- <https://blog.nivel4.com/ciberataque/ciberataque-hospital-clinico-universidad-chile>

## Pendientes de validación (no se usan en ninguna clase)

### INC-2026-11-BELL — Bell Canada

- **Sector:** telecomunicaciones.
- **Vector:** no verificado.
- **CVE asociados:** ninguno.
- **Clases:** no integrado.
- **Incertidumbre:** máxima: no incorporado al currículo.

**Hechos documentados**

- Un agregador afirma una intrusión asistida por IA el 17 de noviembre.

**No confirmado**

- Todo: no se halló comunicado de la empresa ni medio identificable.

**Fuentes**

- <https://www.cm-alliance.com/cybersecurity-blog/cyber-attacks-breaches-ransomware-november-2026>

### INC-2026-11-PROVEEDOR-PAGOS — Tercero de JPMorgan, Visa y Mastercard (grupo n0n)

- **Sector:** finanzas.
- **Vector:** no verificado.
- **CVE asociados:** ninguno.
- **Clases:** no integrado.
- **Incertidumbre:** máxima: no incorporado al currículo.

**Hechos documentados**

- Agregadores informan de archivos publicados el 16 de noviembre y de confirmaciones el 19.

**No confirmado**

- No se leyó ninguna confirmación de las empresas.

**Fuentes**

- <https://www.cm-alliance.com/cybersecurity-blog/cyber-attacks-breaches-ransomware-november-2026>

### INC-2026-11-PREMISE-HEALTH — Premise Health

- **Sector:** salud.
- **Vector:** no verificado.
- **CVE asociados:** ninguno.
- **Clases:** no integrado.
- **Incertidumbre:** máxima: no incorporado al currículo.

**Hechos documentados**

- Un agregador informa de sustracción de datos por personal interno.

**No confirmado**

- No se leyó la notificación original.

**Fuentes**

- <https://strobes.co/blog/top-data-breaches-november-2026>
