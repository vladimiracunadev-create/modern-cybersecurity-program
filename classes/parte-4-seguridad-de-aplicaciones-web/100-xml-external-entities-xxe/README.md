# Clase 100 — XML External Entities (XXE)

> Parte: **4 — Seguridad de aplicaciones web** · Fuente: *The Web Application Hacker's Handbook* / *OWASP*
> ⏱️ Duración estimada: **100 min** · Nivel: **Avanzado**

---

## 🎯 Objetivo

Explotar vulnerabilidades **XXE (XML External Entities)**: abusar de parsers XML mal configurados para leer archivos locales, provocar SSRF y, en casos ciegos, exfiltrar datos out-of-band. Es un fallo clásico que sigue apareciendo en importadores, SOAP, SAML y formatos basados en XML.

> ⚠️ **Ética**: solo en labs propios/autorizados. Leer archivos del servidor ajeno es un delito.

## 📚 Resultados de aprendizaje

Al finalizar, el alumno podrá:

1. **Explicar** qué son las entidades externas y por qué son peligrosas.
2. **Leer** archivos del servidor con XXE in-band.
3. **Provocar** SSRF a través de entidades externas.
4. **Exfiltrar** datos con XXE ciega y DTD externo (OOB).
5. **Configurar** parsers para deshabilitar entidades externas (defensa).

## 🗺️ Temas

| # | Tema | Por qué importa |
|---|------|-----------------|
| 1 | XML, DTD y entidades | Base del ataque |
| 2 | Entidades externas | El vector principal |
| 3 | Lectura de archivos locales | Impacto directo |
| 4 | XXE → SSRF | Encadenar impactos |
| 5 | XXE ciega y OOB con DTD externo | Exfiltración sin salida |
| 6 | XXE en SAML, DOCX, SVG | Superficie oculta |
| 7 | Defensa: deshabilitar DTD/entidades | Cierre del fallo |
| 8 | Casos de noviembre de 2026: BroadWorks y GeoServer | Entidades activadas por defecto y XInclude: apagar el DTD no basta |

## 🧠 Explicación en profundidad

### Una característica de XML pensada para el bien, usada para el mal

El **XML External Entity** abusa de una funcionalidad legítima del formato XML: las **entidades**,
que son como variables que se definen en la cabecera del documento (la **DTD**) y se expanden en el
cuerpo. XML permite además que una entidad apunte a un recurso **externo** —un fichero, una URL—, y
ahí está el problema: si un parser XML procesa entidades externas y el atacante controla el XML de
entrada, puede definir una entidad que lea un fichero del servidor o haga una petición de red. La
causa raíz no es un bug, es una **característica peligrosa activada por defecto** en muchos parsers
antiguos, y por eso la defensa consiste sobre todo en **desactivarla**.

```mermaid
flowchart TD
  X["La app procesa XML del usuario<br/>parser con DTD/entidades activas"] --> E["Atacante define entidad externa<br/>&xxe; -> SYSTEM 'file:///etc/passwd'"]
  E --> R{"Que consigue?"}
  R -->|"file://"| F["Lectura de ficheros locales<br/>/etc/passwd, config, codigo"]
  R -->|"http://interno"| S["XXE -> SSRF<br/>red interna y metadata cloud"]
  R -->|"sin salida visible"| B["XXE ciega<br/>OOB con DTD externo"]
  classDef n fill:#eaf3ee,stroke:#2e8b57,color:#12321f
  classDef d fill:#0b3d2e,stroke:#0b3d2e,color:#ffffff
  classDef x fill:#c0392b,stroke:#7b241c,color:#ffffff
  class X,E,F,S,B n
  class R d
  class F,S x
```

### Leer ficheros y saltar a SSRF

El uso más directo es la **lectura de ficheros locales**: se define una entidad
`<!ENTITY xxe SYSTEM "file:///etc/passwd">` y se coloca `&xxe;` donde su contenido se refleje en la
respuesta, y el parser inserta el contenido del fichero. Así se leen configuraciones, código fuente,
claves y cualquier fichero que el proceso pueda abrir. El segundo uso convierte el XXE en un **SSRF**
(clase 099): si la entidad apunta a una URL (`http://169.254.169.254/...` o un servicio interno), el
parser hace la petición desde el servidor, con todo lo que eso implica —incluido el ataque al
metadata cloud—. XXE y SSRF son primos: el XXE es a menudo una **vía de entrada al SSRF** en
aplicaciones que procesan XML.

### XXE ciega y los formatos que llevan XML por debajo

Cuando la respuesta **no refleja** la entidad, existe la **XXE ciega**, que se explota con un canal
**out-of-band** y un truco: una entidad que carga una **DTD externa** desde el servidor del atacante,
la cual a su vez define entidades que exfiltran el contenido de un fichero por una petición HTTP o
DNS. Es más elaborado pero igual de efectivo. Y una advertencia que amplía enormemente la superficie:
**muchos formatos que no parecen XML lo son por dentro**. Los documentos ofimáticos **DOCX**, **XLSX**
y **PPTX** son archivos ZIP con XML dentro; los **SVG** son XML; los mensajes **SAML** de
autenticación (clase 104) son XML firmado; los feeds **RSS** son XML. Si una aplicación procesa
cualquiera de estos —al subir un documento, al mostrar un SVG, al autenticar por SAML— y su parser
tiene las entidades activas, es candidata a XXE, aunque el desarrollador nunca "eligiera" usar XML.

### La defensa es apagar la característica

A diferencia de la inyección SQL, la remediación del XXE no requiere reescribir cómo se construyen
las consultas: consiste en **configurar el parser para que no procese entidades externas ni DTDs**.
Cada lenguaje tiene su forma —en Java, `setFeature` desactivando `external-general-entities` y
DOCTYPE; en Python, usar `defusedxml` en lugar del parser estándar; en .NET, `XmlResolver = null`—,
pero la idea es universal: **deshabilitar DTDs y entidades externas** por completo, ya que la
inmensa mayoría de las aplicaciones no las necesitan. Como medida adicional, preferir formatos más
simples y menos peligrosos (JSON en lugar de XML) donde sea posible reduce la superficie de raíz. El
mensaje de la clase es claro: el XXE es un fallo de **configuración por defecto**, y la corrección es
una línea de configuración, no una reescritura —lo que lo hace, cuando se conoce, uno de los fallos
más fáciles de cerrar del Top 10—.

### Cómo lo nombra el catálogo CWE y qué cambia al priorizar

El catálogo nombra el XXE como `CWE-611` (*restricción incorrecta de una referencia a entidad externa XML*), una debilidad de nivel *Base* cuyo padre es `CWE-610` (referencia a un recurso controlada externamente). Que su padre sea una *referencia a recurso* y no una «inyección» explica lo que viste en la clase: no se trata de ejecutar código inyectado, sino de que el analizador **resuelve una referencia** que el atacante controla. Por eso el XXE enlaza tan fácilmente con el SSRF de la clase anterior (`CWE-918`): ambas hacen que el servidor acceda a un recurso por orden del atacante. En OWASP, el XXE pasó de A05:2021 a **A02:2025 Security Misconfiguration**, lo que refleja su defensa: apagar la característica en la configuración del analizador.

Un detalle que evita errores de clasificación: la expansión recursiva de entidades para agotar memoria (el *billion laughs*) no es `CWE-611` sino `CWE-776` (*restricción incorrecta de referencias recursivas de entidades en DTD*), una debilidad distinta cuyos padres son el consumo asimétrico de recursos y la recursión incontrolada. El mismo analizador mal configurado puede dar dos CWE, y el informe debe separarlos porque su impacto (lectura de archivos frente a denegación de servicio) y su prioridad difieren. La configuración segura de analizadores se recoge en la [clase 366](../../parte-20-debilidades-y-vulnerabilidades-cwe-cve-cvss/366-familias-cwe-configuracion-dependencias-contenedores-apis-nube-so/README.md).

<!-- noviembre-2026-100 -->
### Casos reales de noviembre de 2026: el valor por defecto y el XML que se concatena

**Cisco BroadWorks, `CVE-2026-20320`.** El analizador de la interfaz de aprovisionamiento (OCI-P) resolvía **entidades externas por defecto**: un mensaje XML manipulado, **sin autenticar**, permitía leer archivos con los privilegios del usuario de BroadWorks. Es el XXE de manual; Cisco fija la primera versión corregida en RI.2026.07 y declara que no hay solución alternativa. El registro se publicó el 2026-08-19 y entró a KEV el 2026-11-10: casi tres meses en los que existía la corrección y alguien seguía sin aplicarla.

**GeoServer, `CVE-2026-120705`.** Este es más instructivo porque combina dos errores. La consulta almacenada `GetFeatureById`, expuesta en la operación pública `GetFeature`, **insertaba el parámetro ID dentro de una plantilla XML sin escaparlo** y después analizaba el resultado sin el resolutor de entidades de GeoServer. Quien llamaba, sin autenticar, podía inyectar XML, incluido un `xi:include`. Está corregido en `gs-wfs-core` 2.27.7, 2.28.6 y 3.0.2 y en `gt-metadata` 33.7, 34.6 y 35.2 (en KEV desde el 2026-11-27, antes incluso de que el registro CVE figurara como publicado, el 2026-11-30).

Lo que añade a la defensa de esta clase:

1. **XInclude es otra característica, con otro interruptor.** No necesita un DOCTYPE: prohibir DTD y entidades externas no lo desactiva. Hay que comprobar qué funciones de inclusión habilita tu analizador y apagarlas.
2. **El XML construido por concatenación es inyección** (CWE-91), la misma familia que SQL concatenado. Se construye con una API que escapa los valores, no con plantillas de texto.
3. **La configuración segura se pierde en los caminos secundarios.** El producto tenía un resolutor controlado, pero este camino analizaba sin él. La prueba de regresión debe recorrer **cada punto donde se crea un analizador**, no solo el principal.

El CWE que registra el CNA para GeoServer es el 91; la entrada KEV añade 611 (XXE) y 918 (SSRF), porque la inclusión también puede provocar peticiones salientes (véase la [clase 367](../../parte-20-debilidades-y-vulnerabilidades-cwe-cve-cvss/367-cve-identificar-vulnerabilidades-concretas/README.md) sobre discrepancias entre fuentes, y el [informe del mes](../../../docs/casos-reales/2026-11/README.md)).

**Fichas técnicas completas:** [CVE-2026-120705](../../../docs/casos-reales/2026-11/cve/CVE-2026-120705.md) · [CVE-2026-20320](../../../docs/casos-reales/2026-11/cve/CVE-2026-20320.md).

## 📖 Definiciones y características

- **XXE**: abuso de entidades externas en un parser XML. Característica: permite leer archivos y hacer SSRF.
- **DTD (Document Type Definition)**: define estructura y entidades del XML. Característica: donde se declaran las entidades externas.
- **Entidad externa**: referencia a un recurso externo (`SYSTEM "file:///etc/passwd"`). Característica: el parser la resuelve si no está deshabilitada.
- **XXE ciega**: no hay salida directa; se usa DTD externo para exfiltrar. Característica: requiere servidor del atacante.
- **Parameter entity** (`%`): entidad usada dentro del DTD. Característica: clave para exfiltración OOB.
- **Deshabilitar DTD**: configurar el parser para no procesar entidades. Característica: defensa definitiva.

## 📔 Glosario

| Término | Definición concisa |
|---------|--------------------|
| XXE | Abuso de las entidades externas de XML |
| Entidad XML | Variable definida en la DTD que se expande en el cuerpo |
| DTD | Definición de tipo de documento; donde se declaran entidades |
| Entidad externa | Entidad que apunta a un fichero o URL |
| `SYSTEM` | Palabra clave que declara un recurso externo |
| Lectura de ficheros | `file:///etc/passwd` insertado en la respuesta |
| XXE → SSRF | La entidad apunta a una URL interna o al metadata |
| XXE ciega | Sin reflejo; se exfiltra por OOB con DTD externa |
| DTD externa maliciosa | Cargada del servidor del atacante para exfiltrar |
| Formatos con XML | DOCX, XLSX, SVG, SAML, RSS lo llevan por dentro |
| SAML | Autenticación basada en XML firmado; candidata a XXE |
| Parser XML | Componente que procesa el XML; suele traer entidades activas |
| defusedxml | Librería Python segura frente a XXE |
| Deshabilitar DTD | La defensa: apagar entidades externas y DOCTYPE |
| XInclude | Mecanismo de XML que incorpora el contenido de otro recurso mediante `xi:include`, sin necesidad de DTD. |

## 🧰 Herramientas y preparación

- **PortSwigger labs** de XXE y **Juice Shop** (reto de XXE).
- **Burp** para editar cuerpos XML.
- Servidor propio para alojar el DTD externo en XXE ciega.

## 🧪 Laboratorio guiado

> ⚠️ Solo en labs propios.

1. Encuentra un endpoint que acepte XML (importar datos, SOAP, comprobar stock).
2. Inyecta una entidad externa para leer un archivo:

```xml
<?xml version="1.0"?>
<!DOCTYPE foo [ <!ENTITY xxe SYSTEM "file:///etc/passwd"> ]>
<stockCheck><productId>&xxe;</productId></stockCheck>
```

3. Observa el contenido del archivo reflejado en la respuesta.
4. Convierte el XXE en **SSRF** apuntando la entidad a `http://169.254.169.254/...`.
5. Para XXE **ciega**, aloja un DTD externo en tu servidor y usa parameter entities para exfiltrar por HTTP/OOB.
6. Prueba XXE en un archivo **SVG** o **DOCX** subido (son XML por dentro).
7. Documenta el archivo leído, el vector y el impacto.

## ✍️ Ejercicios

1. Lee `/etc/hostname` y `/etc/passwd` en el lab y explica la diferencia de impacto.
2. Transforma un XXE de lectura en un SSRF a metadata.
3. Construye el DTD externo para una XXE ciega OOB.
4. Investiga cómo un SVG subido puede desencadenar XXE.
5. Escribe la configuración segura de un parser en Java/Python que deshabilite DTD.
6. Explica por qué SAML es históricamente vulnerable a XXE.
7. Noviembre de 2026. Un equipo corrigió un XXE prohibiendo DOCTYPE y da el asunto por cerrado. (a) Nombra dos situaciones de los casos del mes que ese cambio no cubre. (b) Escribe las pruebas de regresión que pedirías. *Solución razonada:* (a) un `xi:include` no requiere DOCTYPE; un segundo analizador creado en otro camino puede no heredar la configuración; además, la concatenación sigue permitiendo alterar la estructura del documento. (b) para cada fábrica de analizadores del código: documento con DTD rechazado, `xi:include` sin efecto, y un ID con `<` y `"` que llega escapado como texto.

## 📝 Reto verificable

Resuelve un lab de **XXE ciega** de PortSwigger exfiltrando el contenido de un archivo del servidor mediante un DTD externo alojado por ti.
**Criterio de aceptación**: el lab queda resuelto, entregas el DTD externo, el payload y el dato exfiltrado, y explicas la configuración de parser que lo evitaría.

## ⚠️ Errores comunes

| Síntoma / mensaje | Causa y cómo arreglar |
|-------------------|------------------------|
| La entidad no se resuelve | Parser con entidades deshabilitadas; busca otro endpoint |
| Error de sintaxis XML | DTD mal formado; valida la estructura |
| Sin salida del archivo | XXE ciega; usa DTD externo OOB |
| DTD externo no se carga | El servidor no permite conexiones salientes |
| Parameter entity ignorada | Restricciones del parser; ajusta la técnica |

## ❓ Preguntas frecuentes

**❓ ¿Por qué sigue existiendo XXE si es antiguo?**
Porque muchos parsers procesan DTD por defecto y XML se esconde en SAML, SVG, DOCX y APIs SOAP.

**❓ ¿JSON es inmune?**
JSON no tiene entidades externas, así que no sufre XXE. Pero otras inyecciones sí aplican.

**❓ ¿Cuál es la defensa definitiva?**
Deshabilitar el procesamiento de DTD y entidades externas en la configuración del parser.

## 🔗 Referencias

- Stuttard & Pinto, *The Web Application Hacker's Handbook*, cap. 9.
- OWASP XXE: <https://owasp.org/www-community/vulnerabilities/XML_External_Entity_(XXE)_Processing>
- OWASP XXE Prevention Cheat Sheet.
- PortSwigger XXE: <https://portswigger.net/web-security/xxe>
- CVE Program, registro `CVE-2026-20320` — <https://www.cve.org/CVERecord?id=CVE-2026-20320> — entidades externas habilitadas por defecto en BroadWorks.
- CVE Program, registro `CVE-2026-120705` — <https://www.cve.org/CVERecord?id=CVE-2026-120705> — inyección XML y `xi:include` en GeoServer.
- GeoServer, aviso GHSA-39mw-5chv-jh47 — <https://github.com/geoserver/geoserver/security/advisories/GHSA-39mw-5chv-jh47> — versiones corregidas.
- OWASP, *XML External Entity Prevention Cheat Sheet* — <https://cheatsheetseries.owasp.org/cheatsheets/XML_External_Entity_Prevention_Cheat_Sheet.html> — configuración segura por analizador, XInclude incluido.

## 📥 Material descargable

- 📄 [Guía en PDF](./clase-100-guia.pdf) — versión imprimible de esta clase.
- 🎞️ [Presentación (PPTX)](./clase-100-presentacion.pptx) — deck para proyectar en clase.

## ⬅️ Clase anterior

[Clase 099 — Server-Side Request Forgery (SSRF)](../099-server-side-request-forgery-ssrf/README.md)

## ➡️ Siguiente clase

[Clase 101 — Fallos de autenticación y bypass](../101-fallos-de-autenticacion-y-bypass/README.md)
