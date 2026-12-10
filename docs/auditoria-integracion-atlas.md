# Auditoría e integración de MITRE ATLAS

Informe técnico de la integración de **MITRE ATLAS 2026.11** en el programa, realizada el 2026-12-10.
Recoge el estado inicial, las decisiones, lo que se cambió, lo que se verificó y lo que sigue pendiente.

> ⚠️ **Falta la revisión humana.** El contenido nuevo, las traducciones al español y las relaciones
> educativas entre marcos no han sido revisados por una persona. Este informe no la sustituye.

## 1. Estado inicial

ATLAS estaba presente como **referencia bibliográfica y mención general**, sobre todo en la Parte 15. No
había base local, ni un solo identificador `AML.*`, ni correspondencia entre clases, laboratorios y técnicas.

| Archivo o componente | Contenido existente | Nivel | Problema | Verificado contra | Mejora aplicada | Riesgo del cambio |
|---|---|---|---|---|---|---|
| Clase 291 | Párrafo sobre ATLAS y ejercicio de mapeo | introductorio | usaba nombres que la publicación actual no tiene («Evade ML Model», «ML Model Access») y no daba identificadores | `ATLAS.yaml` 2026.11 | clase ampliada con tácticas, identificadores y ejercicios de clasificación | bajo: se conservan las secciones |
| Clases 292 y 294 | cita de técnicas por nombre antiguo | mención | «Exfiltration via ML Inference API» y «Evade ML Model» desfasados | `ATLAS.yaml` 2026.11 | ampliadas con identificadores vigentes | bajo |
| Clases 293 y 295–300 | referencias generales | mención | sin relación explícita entre el tema y las técnicas | `ATLAS.yaml` 2026.11 | ampliadas | bajo |
| Clase 339 | cita en la bibliografía | mención | sin controles trazables | `ATLAS.yaml` 2026.11 | ampliada sin repetir la Parte 15 | bajo |
| Clases 162 y 187 (ATT&CK) | sin referencia a ATLAS | ninguno | no se explicaba dónde termina ATT&CK en un sistema de IA | documentación de ATLAS | un apartado breve y un enlace en cada una | nulo |
| Clase 105 (Parte 4) | ninguno | ninguno | la bibliografía la atribuía a ATLAS porque el patrón `atlas` coincidía con «Atlassian» | `sources_lib.py` | patrón cambiado a `mitre atlas` | bajo |
| `sources/bibliography.json` y README | «MITRE ATLAS v2026.07» | referencia | versión superada | releases de `mitre-atlas/atlas-data` | actualizado a v2026.11 | nulo |
| `docs/auditoria-integracion-llmjacking.md` | identificadores declarados como no verificados | hueco declarado | pendiente de cerrar | `ATLAS.yaml` 2026.11 | nota de actualización; el texto original se conserva | nulo |
| `labs/llmjacking-defense` | laboratorio completo | práctica | sin correspondencia con ATLAS | sus propias pruebas | `cobertura-atlas.json`, sin tocar el código | nulo |
| `knowledge/` | CWE y CVE | base local | no existía ATLAS | — | `knowledge/mitre-atlas/` siguiendo el patrón de `knowledge/cwe/` | bajo |
| Sitio y búsqueda | generador estático propio | sitio | no se podía explorar ATLAS | — | explorador estático en `site/atlas/` | bajo |
| Agentes, RAG o buscador semántico | no existen en el repositorio | — | — | — | **no se crearon** | — |

Dos asuntos pedidos junto con la integración: **no había pull requests ni issues abiertos** en el
repositorio al empezar (`gh pr list` y `gh issue list` devolvieron listas vacías), así que no hubo nada que
resolver ni cerrar.

## 2. Arquitectura

```mermaid
flowchart LR
  R["Release oficial<br/>mitre-atlas/atlas-data"] --> I["atlas_kb.py importar<br/>validar · huellas · diff"]
  I --> S["instantanea/<br/>YAML original + JSON"]
  I --> H["historial/<br/>cambios y retirados"]
  P["pedagogico/<br/>traducciones y relaciones"] --> K["atlas_kb.py<br/>consulta y cobertura"]
  S --> K
  C["classes/ y labs/<br/>citas y declaraciones"] --> K
  K --> M["matriz de cobertura"]
  K --> W["explorador web"]
  K --> CI["CI: verificar"]
```

La instantánea oficial y la capa pedagógica viven en carpetas distintas: una actualización de ATLAS
reemplaza la primera y **nunca escribe** en la segunda. La escritura es atómica; una descarga corrupta o una
relación rota dejan intacta la base anterior. Todo lo demás funciona sin red.

El flujo semanal [`atlas-update.yml`](../.github/workflows/atlas-update.yml) solo tiene permiso de lectura:
avisa de una publicación nueva y adjunta el informe, pero no modifica el repositorio. Incorporarla es una
decisión humana.

## 3. Fuentes y versión

| Fuente | Qué respalda |
|---|---|
| [`mitre-atlas/atlas-data` v2026.11](https://github.com/mitre-atlas/atlas-data/releases) (formato 6.2.0, publicada el 2026-11-27) | tácticas, técnicas, mitigaciones, casos, software, relaciones e identificadores |
| `CHANGELOG` de esa publicación | identificadores retirados y sus sustitutos; recuentos de contraste |
| [OWASP GenAI Security Project](https://genai.owasp.org/) | nombres de LLM01–LLM10 (2025) y ASI01–ASI10 (2026) |
| `knowledge/cwe/` | existencia de las CWE citadas en las relaciones |

El commit, la huella SHA-256 y la fecha de consulta están en
[`PROCEDENCIA.json`](../knowledge/mitre-atlas/instantanea/PROCEDENCIA.json). Los recuentos de la instantánea
coinciden con los del `CHANGELOG` oficial: 16 tácticas, 137 técnicas, 98 subtécnicas, 44 mitigaciones y 85
casos. Las fuentes de cada afirmación del contenido nuevo figuran en las referencias de cada clase.

**Identificadores retirados** respecto de 2026.07: `AML.T0018.002` y `AML.T0024.002` (sin sustituto
declarado), `AML.T0024.000` → `AML.T0137.000`, `AML.T0024.001` → `AML.T0137.002`, `AML.T0056` →
`AML.T0085.003` y `AML.T0057` → `AML.T0085.002`. La CI falla si una clase cita uno inexistente.

## 4. Cambios curriculares

Extensión de cada README antes y después, en palabras totales (incluye tablas, código y referencias; no
mide calidad):

| Clase | Antes | Después |
|---|---:|---:|
| 162 · ATT&CK ofensivo | 1759 | 1883 |
| 187 · Detección con ATT&CK | 2142 | 2232 |
| 291 · Introducción a la seguridad de IA | 1624 | 5443 |
| 292 · Ataques adversariales | 1433 | 4796 |
| 293 · Envenenamiento | 1406 | 4542 |
| 294 · Robo y extracción | 1396 | 4427 |
| 295 · OWASP Top 10 para LLM | 5858 | 9041 |
| 296 · Inyección y jailbreaks | 1504 | 5626 |
| 297 · RAG y agentes | 2664 | 6885 |
| 298 · IA para defender | 1410 | 5262 |
| 299 · IA ofensiva y deepfakes | 1473 | 4815 |
| 300 · Gobernanza | 2150 | 5898 |
| 339 · Guardrails y OPSEC | 1180 | 2724 |
| 382 · ATLAS a fondo (nueva) | — | 11169 |
| 383 · Agentes, multiagente y MCP (nueva) | — | 11644 |
| 384 · Detección y respuesta (nueva) | — | 9758 |
| 385 · Inteligencia y casos (nueva) | — | 11304 |

Las cuatro nuevas forman la [Parte 22](../classes/parte-22-defensa-avanzada-de-ia-con-mitre-atlas/README.md).
El programa pasa a **385 clases en 23 partes**.

### Por qué cuatro clases nuevas y no más

| Clase nueva | Hueco que cubre | Por qué no cabía en una existente |
|---|---|---|
| 382 | modelar amenazas y medir cobertura con ATLAS | la 291 es introductoria; esto exige haber visto 292–300 |
| 383 | agentes, multiagente y MCP con profundidad | la 297 cubre aplicaciones con LLM; la delegación entre agentes es otro modelo de confianza |
| 384 | detección y respuesta a incidentes de IA | la 298 trata la IA **para** defender, que es lo contrario |
| 385 | inteligencia de amenazas y casos oficiales | no había ninguna clase que enseñara a leer los casos y graduar evidencia |

De la lista de candidatas, la cadena de suministro se quedó en la 293, RAG y MCP se ampliaron en la 297 y
la multimodalidad en la 292: separarlas habría duplicado explicaciones.

## 5. Laboratorios

[`labs/atlas-ia-defense`](../labs/atlas-ia-defense/README.md) usa solo la biblioteca estándar y datos
sintéticos, sin red ni modelos externos: robustez, abuso de una API de inferencia, datos envenenados,
inspección de un pickle sin cargarlo, un agente con controles medidos por ablación, reglas de SOC y cobertura
de mitigaciones. Su modelo víctima es lineal y su agente es un simulador del peor caso: **las cifras
demuestran el razonamiento, no el rendimiento de ningún producto**. `llmjacking-defense` declara además su
correspondencia con ATLAS.

## 6. Archivos e integraciones

- Base y herramientas: `knowledge/mitre-atlas/`, `scripts/atlas_lib.py`, `scripts/atlas_kb.py`,
  `scripts/generar_atlas_web.py`, `scripts/tests/test_atlas_kb.py`.
- CI: pasos nuevos en `ci.yml`, rutas en `deploy-pages.yml`, análisis Bandit del laboratorio en
  `security.yml` y `atlas-update.yml`.
- Navegación: sitio, índices, syllabus, roadmap, nueve rutas profesionales y su trayecto transversal,
  autoevaluación de la Parte 22, catálogo móvil, manual, PDF y PPTX.
- Licencia: Apache-2.0 de MITRE, con su aviso en
  [`LICENCIA-ATLAS.md`](../knowledge/mitre-atlas/LICENCIA-ATLAS.md), `THIRD_PARTY_NOTICES.md` y
  `DATA_LICENSES.md`.

### Gráficos, glosarios y coherencia

- **Gráficos SVG propios** (`assets/graficos/`): 30 gráficos de ancho fijo con una paleta de significado
  constante, generados desde JSON por `scripts/graficos_svg.py`. Cubren las clases 291–300, 339 y 382–385,
  el README de la Parte 22 y el de la base ATLAS. Los diagramas Mermaid del resto del programa no se
  tocaron.
- **Corrección en la rasterización y en el manual:** Edge puede devolver el control antes de escribir el
  archivo. `mermaid_svg.py` borraba el HTML temporal en ese momento y `salida_atomica.py` abandonaba el
  manual (49,9 MB, 1.789 páginas) antes de que terminara. Ambos esperan ahora a que el archivo deje de crecer.
- **Verificador de diagramas:** daba por ausente el de la clase 353 porque una palabra se parte en un
  guion al imprimir; el diagrama sí estaba. Ahora tolera ese corte.
- **Glosarios:** el generador solo leía glosarios en tabla; 53 clases (167–220) los tenían en lista y no
  llegaban al glosario global. Se añadió glosario a las 15 clases que no tenían (221–235) y se fusionaron
  términos equivalentes. El global pasa a 3.321 términos de 385 clases.
- **Coherencia:** cifras de clases, partes, preguntas, laboratorios y obras citadas alineadas con el
  repositorio; el README enumera el flujo `atlas-update.yml`. Las cifras de auditorías pasadas se conservan
  porque describen su fecha.
- **Fuentes:** 29 obras nuevas registradas. PyRIT apunta a `microsoft/PyRIT` y C2PA a su especificación.

## 7. Relaciones entre marcos

Las relaciones de [`relaciones-marcos.json`](../knowledge/mitre-atlas/pedagogico/relaciones-marcos.json) son
**educativas, parciales y con nivel de confianza**; no hay correspondencias 1:1 inventadas. ATLAS describe
conducta adversaria, CWE una debilidad, CVE una vulnerabilidad concreta, CVSS su severidad, EPSS su
probabilidad de explotación y KEV que se explota. Por eso no se puntúan técnicas de ATLAS con CVSS ni EPSS.
No se publica ninguna relación con D3FEND porque no se encontró una correspondencia oficial.

## 8. Pruebas ejecutadas

Ejecutadas en local sobre Windows 11 con Python y Microsoft Edge, el 2026-12-10. La CI las repite en Linux.

| Prueba | Resultado |
|---|---|
| Estructura y enlaces | 385 clases, 624 Markdown, 0 enlaces rotos |
| Navegación, rutas y codificación | sin incidencias |
| Registro de fuentes (`verify-sources`) | coherente; 116 entradas siguen marcadas como pendientes |
| Base ATLAS: pruebas, `verificar --reconstruir` y cobertura | 16 pruebas; sin incidencias |
| Laboratorio `atlas-ia-defense` | 28 pruebas |
| Glosario global y gráficos SVG | 7 y 5 pruebas; salidas al día |
| Base CWE | 84 pruebas, 29 comprobaciones y matriz al día |
| Resto de laboratorios | appsec-code 81 (2 omitidas), devsecops 87, llmjacking 26, hardware 25, ingeniería inversa 23, octubre 33, noviembre 41, blue team 6, custodia 3, lanzamientos 5, game security 8 |
| Bandit y markdownlint | sin hallazgos medios o altos; 0 errores |
| Sitio | 604 páginas e índice |
| Exportación web de la app y `verificar_bundle.py` | 385 clases y 7 recursos completos |
| `verificar_diagramas.py` | todos presentes en PDF, PPTX, HTML y app; en el manual se comprueba una muestra de 21 |

El explorador de ATLAS y los gráficos se miraron en el navegador, en ancho de escritorio y de teléfono. No se
probó en un dispositivo físico ni en otros sistemas operativos.

## 9. Cobertura

La [matriz de cobertura](matriz-cobertura-atlas.md) se genera desde los archivos y la CI comprueba que no
esté desfasada. Sus fórmulas y denominadores van en la propia matriz. Citar una técnica, tener un ejercicio
y detectarla en un sistema real son tres cosas distintas, y la matriz solo mide las dos primeras.

## 10. Decisiones

- La instantánea se versiona en el repositorio, a diferencia del ZIP de CWE, para que todo funcione sin red.
- La actualización es de solo lectura y exige revisión humana.
- No se crearon agentes, servidores MCP ni un buscador semántico: el repositorio no tenía esa capa.
- El explorador va en el sitio y no en la app móvil, que sí recibe las clases nuevas.

## 11. Límites, riesgos y revisión humana pendiente

- Las traducciones de nombres son propias y no oficiales.
- Las 38 relaciones entre marcos son interpretación del programa y necesitan una segunda opinión.
- ATLAS cambia con frecuencia y retira identificadores: el contenido envejece si no se revisa.
- Los laboratorios no miden eficacia frente a atacantes reales ni en modelos grandes.
- No se probó la compilación del APK en local; la cubre el flujo de release al publicar una etiqueta, que
  no forma parte de este cambio.
- Las dos entradas de reglamentos de la UE quedan como **pendientes**: EUR-Lex no entregó el texto a la
  comprobación automática. Hay que leer el artículo 50.2 y el 4 que cita la clase 300.
- Los gráficos nuevos no dibujan retornos ni ramas; el texto que los acompaña los explica.
- Al escribir los glosarios de las clases 221–235 se señalaron errores y comandos desfasados **anteriores a
  este cambio** en esas clases (por ejemplo, los pilares de Well-Architected en la 221 o la sintaxis de
  Prowler en la 222). No se corrigieron: requieren su propia revisión con fuentes.
- Pendiente de persona: leer las clases nuevas y ampliadas, las traducciones y las relaciones.
