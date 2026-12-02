# Noviembre de 2026: CVE e incidentes reales integrados en el programa

> **Periodo:** 1 al 30 de noviembre de 2026. **Fecha de verificación:** 2026-12-02 (catálogo KEV versión 2026.11.30).
> Este informe documenta qué se investigó, qué se confirmó, dónde se integró y **qué no se hizo**. Los hechos van separados de las hipótesis; donde una fuente no lo dice, el informe tampoco.

**Decisión curricular.** El programa es un curso, no un archivo de noticias: los casos se incorporan **dentro de clases existentes** (sin clases ni partes nuevas y sin renumerar) donde enseñan una competencia. Cada familia tiene una clase canónica. Archivos de este informe: [registro verificado](registro-verificado.md) · [incidentes](incidentes.md) · [matriz de trazabilidad](matriz-curricular.md). Datos reutilizables en `knowledge/cve/2026-11/` y práctica en [`labs/noviembre-2026-casos-reales`](../../../labs/noviembre-2026-casos-reales/README.md). El mes anterior está en [2026-10](../2026-10/README.md).

## 1. Contexto del mes

Tres rasgos técnicos destacan en los casos con fuente comprobada. Son una lectura del programa sobre una **selección**, no una medición de tendencias:

1. **La infraestructura de IA es infraestructura.** Entraron a KEV una pasarela de modelos (LiteLLM), un gestor de clústeres de GPU (GPUStack) y un servidor de anotación médica (MONAI Label); un servidor MCP fue la puerta de entrada a un proveedor de alojamiento; y Amazon y CISA describieron agentes que atacan, entre otras cosas, para robar claves de modelos.
2. **La cadena de entrega como objetivo:** paquetes en PyPI y npm, cuentas de GitHub, un CDN de experimentación web.
3. **Autenticación que confía en lo que no debe:** origen de red, tipo del dato, valor de retorno, camino alterno.

## 2. Inventario y estadísticas

Reproducible con `python scripts/cve_inventario.py estadisticas --mes 2026-11` (sin red). La fuente es el campo `published` de la API 2.0 de NVD, en UTC; la consulta se paginó hasta agotar `totalResults`.

| # | Medida | Valor |
|---|---|---|
| 1 | Registros publicados en noviembre devueltos por NVD | **17 750** (524 rechazados; **17 226** no rechazados) |
| 2 | CVE incorporados a KEV en noviembre | **44** (30 con registro CVE publicado en el mes, 14 anteriores) |
| 3 | CVE con explotación confirmada identificados | **46**: los 44 de KEV y 2 fuera de KEV descritos por un afectado (`CVE-2023-5991`, `CVE-2022-1386`). Además, una vulnerabilidad de Neos explotada y sin CVE localizado |
| 4 | Incidentes registrados | **14**: 11 documentados (9 sin CVE asociado) y 3 pendientes de validación |
| 5 | CVE anteriores a noviembre con novedades en el mes | **17** integrados: 14 altas en KEV, 2 explotados fuera de KEV y `CVE-2026-82384` (corregido por un registro posterior) |
| 6 | Registros pendientes de validación | 3 incidentes (ver [incidentes](incidentes.md)); 0 CVE |
| 7 | Casos relevantes para el currículo | los 44 de KEV (mapeados) y 9 incidentes con clase |

Notas de lectura:

- De los registros publicados en noviembre, la valoración SSVC de CISA-ADP marcaba explotación `active` en **31**, y los 31 estaban en KEV. La cifra 31 frente a 30 (fila 2) se debe al campo de fecha: NVD sitúa en noviembre un registro que su CNA publicó el 31 de octubre.
- **EPSS** (2026-12-02): solo 36 de los 17 226 tenían 0,1 o más y 10 tenían 0,5 o más.
- **Severidad** (versión CVSS más reciente por registro): 1 352 críticos, 6 607 altos, 6 586 medios, 1 071 bajos, 3 ninguna y 1 607 sin dato.
- **CWE más frecuentes:** 79 (1 623), 862 (1 063), 416 (645), 863 (620), 284 (521), 639 (500), 22 (489).
- Identificadores incorrectos o inexistentes detectados: **ninguno** entre los 44 detallados. Ningún registro del mes llevaba la etiqueta de disputado en NVD.
- Un `CVE` ausente de KEV **no** está demostrado como no explotado (fila 3).

## 3. Explotación confirmada (CISA KEV)

La tabla completa, con las tres fechas, plazos, CWE, CVSS, EPSS, versiones y referencias, está en el [registro verificado](registro-verificado.md). Observaciones:

- **KEV antes que el registro:** `CVE-2026-132165`, `CVE-2026-120705` y `CVE-2026-129243`.
- **CWE distintos entre KEV y el registro:** `CVE-2026-132165`, `CVE-2026-40217`, `CVE-2026-120705`.
- **CVSS inferior a 7:** 8 de 44. **EPSS inferior al 5 %:** 20 de 44.
- **Uso conocido en ransomware según KEV:** solo `CVE-2024-10441`.
- **Fecha de explotación observada:** KEV no la publica. Se conoce para algunos por el registro o el proyecto (MONAI Label desde septiembre; Drupal desde el 19 de noviembre).
- **Remediación:** cada caso remite a la versión corregida o mitigación del fabricante. El programa no ha comprobado ninguna corrección contra el producto real.

## 4. Incidentes

Detalle, fuentes e incertidumbre en [incidentes](incidentes.md). Con fuente primaria: mittwald, 1Password, Equinor, Optimizely y la actividad contra refrigeración (CERT-FR y nota conjunta de CISA). Con investigación de terceros: `agent-framework`, wfx-loot, paquetes npm y ARTEX (esta última, telemetría de Amazon más alerta de CISA). Solo fuente secundaria: FIFA y Hospital Clínico de la Universidad de Chile. **No verificados** y excluidos del currículo: Bell Canada, el tercero de JPMorgan/Visa/Mastercard y Premise Health.

Sobre Chile: el único incidente del mes localizado con detalle es el del Hospital Clínico; no se pudo leer su comunicado original ni se halló una alerta del CSIRT Nacional sobre él. No justifica contenido técnico de clase porque no se ha publicado el mecanismo.

No se localizó en las búsquedas un aviso conjunto `AA26` **nuevo** de ransomware fechado en noviembre; la actualización del de SafePay citada por una fuente secundaria no se pudo comprobar.

## 5. Cadenas de ataque

La [matriz](matriz-curricular.md) distingue cadenas documentadas (mittwald, 1Password, wfx-loot, Drupal) de hipótesis (Barracuda, Danfoss). La cadena integradora del mes es la de mittwald: se estudia en la clase 332 (arquitectura), la 095 (código), la 099 (SSRF por webhooks), la 108 (Neos), la 216 (contención), la 217 (causa raíz) y la 369 (explotación fuera de KEV).

## 6. Lecciones técnicas

| Debilidad recurrente | Mecanismo en el mes | Clase |
|---|---|---|
| Datos convertidos en instrucciones | shell, protocolo, XML, nombre de clase, nombre de manejador | 095, 100, 106 |
| Confianza mal situada | origen de red, tipo del token, camino alterno | 101 |
| Dos interpretaciones del mismo dato | autorizar un nombre y despachar otro | 105 |
| Orden de comprobaciones | deserializar o subir antes de autenticar | 106, 108 |
| Aleatoriedad no criptográfica | clave de sesión reconstruible | 058 |
| Ejecución implícita | `.pth`, carga de módulo, flujo de CI | 242, 246 |
| Corrección incompleta | estados no probados | 370 |

## 7. Lecciones organizacionales

- **Inventario:** pasarelas de modelos, servidores MCP y controladores de refrigeración tienen que estar en él y tener dueño.
- **Priorización:** evidencia de explotación (KEV y otras) cruzada con exposición; ni CVSS ni EPSS por separado.
- **Evidencia:** los registros deben salir del componente antes de que un redespliegue los borre.
- **Desarrollo asistido por IA:** el código generado necesita la misma revisión y análisis estático.
- **Terceros:** guiones, paquetes y proveedores con acceso son parte de la superficie propia.
- **Comunicación:** «sin indicios» no significa «confirmado que no ocurrió».

## 8. Aplicación educativa

**23 clases modificadas** (cada una con fila de temas, sección, ejercicio con solución y fuentes): 058, 076, 095, 099, 100, 101, 105, 106, 108, 115, 216, 217, 242, 246, 273, 295, 297, 332, 365, 366, 367, 369 y 370. Diagramas nuevos en 242, 332 y 370. **16 preguntas** nuevas de autoevaluación (de 171 a 187). **Un laboratorio** nuevo, con el mismo patrón mensual que octubre, que reutiliza su triaje, `bod2604.py` y remite a `llmjacking-defense`.

**Parte 20.** Se actualizaron 365, 366, 367, 369 y 370. En 361–364 y 368 no se incorporó nada: no se identificó un cambio de CWE o CVSS del mes que lo exigiera, y **no se hizo una relectura completa** de esas cinco.

No se cambiaron rutas, certificaciones ni los README de parte: no cambia el recorrido ni la secuencia de clases.

## 9. Laboratorios: qué se hizo y qué no

| Propuesta | Estado | Razón |
|---|---|---|
| Intérpretes (MCP y despachador) | hecho (modelo) | no se ejecuta ninguna orden |
| Autenticación, canonicalización y PRNG | hecho (modelo) | usa MT19937 de Python, no el generador de JavaScript |
| Cadena de suministro | hecho | `auditar_pth` es utilizable en un entorno real; las reglas de repositorio usan eventos sintéticos |
| Verificación de correcciones | hecho (hipotético) | no reproduce Drupal |
| Cadena de frío | hecho (sintético) | sin protocolos industriales |
| Reproducción de CVE concretos en productos reales | **no hecho** | exigiría montar software vulnerable y escribir exploits; no es necesario para la competencia |
| Reglas en `blue-team-soc` (Elastic) | **no hecho** | pendiente |

## 10. Motor de actualización mensual

Se amplió lo existente, sin arquitectura nueva:

- `scripts/cve_mensual.py snapshot --mes AAAA-MM` (ya existía): detalle de los CVE de KEV del mes.
- `scripts/cve_inventario.py` (nuevo): `adquirir` (NVD paginado, EPSS, KEV), `estadisticas`, `verificar` (duplicados, fechas, cuadre y clases citadas; se ejecuta en CI) y `cobertura` (qué clases citan ya cada CVE y propuesta por CWE).

Adquisición, análisis e integración están separadas: ninguna orden modifica clases. La detección de materiales existentes es por identificador CVE: **no** detecta un caso ya explicado sin su número, ni incidentes sin CVE.

## 11. Limitaciones

- El inventario usa NVD, no el repositorio `cvelistV5`: no se contrastó registro por registro la fecha del CNA para los 17 750.
- El inventario completo guarda un fabricante y producto por registro y una referencia; el detalle con versiones y descripción existe solo para los 44 de KEV.
- Los avisos de los fabricantes se leyeron en su texto solo en parte; en el resto, el programa se apoya en el registro CVE que los enlaza (por ejemplo, X41 y Check Point se comprobaron solo como localizadores).
- El aviso de Broadcom sobre vCenter no se leyó.
- No se localizó el comunicado de Microsoft sobre `agent-framework`.
- El *flash* del FBI sobre ARTEX no se pudo extraer.
- La lista de incidentes es una selección, no un censo.
- Los registros cambian: la copia es del 2026-12-02.
- Los datos posteriores al 30 de noviembre solo se usan cuando completan un hecho del mes (alerta de CERT-FR cerrada el 1 de diciembre; actualización de 1Password del 1 de diciembre).

## 12. Evidencia de validación

Ejecutada el 2026-12-02 en Windows con Python 3.12. El resultado de CI se consulta en GitHub Actions para el commit.

| Comprobación | Resultado |
|---|---|
| `validar_estructura.py`, `generar_navegacion.py --check`, `validar_rutas.py`, `validar_encoding.py` | en verde |
| `verify-sources` | en verde; 838 entradas (18 nuevas); 4 avisos que ya existían |
| `cve_inventario.py verificar --mes 2026-11` | íntegro |
| Laboratorio de noviembre (35 pruebas) y de octubre | en verde |
| Resto de pruebas del CI, `bandit -ll` y `markdownlint-cli2@0.23.0` | en verde |
| `generar_curriculum_movil.py --check`, `generar_glosario_global.py --check`, `cwe_kb.py cobertura --check` | en verde tras regenerar |
| PDF y PPTX de las 23 clases y manual PDF | regenerados |
| `expo export` y verificación del bundle | los ejecuta el CI; el APK **no** se reconstruyó ni se publicó ningún release |
