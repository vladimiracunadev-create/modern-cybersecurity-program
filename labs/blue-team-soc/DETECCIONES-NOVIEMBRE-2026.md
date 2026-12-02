# Detecciones de noviembre de 2026

Trayecto del [laboratorio Blue Team / SOC](README.md) con siete reglas derivadas de incidentes reales del mes. Cada una se mide **dos veces**: con Python puro y contra el Elasticsearch del laboratorio.

**Clases:** [186](../../classes/parte-8-blue-team-deteccion-y-soc/186-escritura-de-reglas-de-deteccion-con-sigma/README.md), [199](../../classes/parte-8-blue-team-deteccion-y-soc/199-ingenieria-de-deteccion-como-disciplina/README.md), [216](../../classes/parte-9-forense-digital-y-respuesta-a-incidentes/216-contencion-erradicacion-y-recuperacion/README.md), [242](../../classes/parte-11-devsecops-y-seguridad-del-sdlc/242-seguridad-en-pipelines-ci-cd/README.md) y [273](../../classes/parte-13-seguridad-movil-iot-e-inalambrica/273-seguridad-de-sistemas-de-control-industrial-ics-scada/README.md).
**Informe del mes:** [docs/casos-reales/2026-11](../../docs/casos-reales/2026-11/README.md).

> ⚠️ Todos los eventos son **sintéticos**: nombres inventados, rangos privados y de documentación. El dominio `webhook.site` aparece como cadena en un registro porque las fuentes lo publican como indicador; nada se conecta a él.

## Ejecutar

Sin Docker (la misma lógica que se prueba en CI):

```bash
python labs/blue-team-soc/noviembre.py
python -m unittest discover -s labs/blue-team-soc/tests -v
```

Con el laboratorio levantado (solo hace falta Elasticsearch):

```bash
cd labs/blue-team-soc
docker compose up -d elasticsearch
python noviembre.py --elastic
docker compose down -v
```

`noviembre.py --elastic` borra y recrea el índice `eventos-noviembre` **del laboratorio local** (`127.0.0.1:9200`) con un mapeo explícito, carga los eventos y ejecuta las consultas. Termina con código 1 si alguna difiere del resultado en Python. Para inspeccionarlas en Kibana (Dev Tools), están en [`datos/consultas-noviembre.json`](datos/consultas-noviembre.json) y los eventos en [`datos/eventos-noviembre.ndjson`](datos/eventos-noviembre.ndjson).

## Reglas

| Regla | Tipo | Qué busca | Caso que la inspira | ATT&CK (mapeo del programa) |
|---|---|---|---|---|
| `shell` | DSL | un servicio `node` que lanza `sh` o `bash`, salvo el compilador declarado | inyección en el servidor MCP de mittwald | T1190, T1059 |
| `webhook` | agregación | 20 o más cambios de webhook hacia destinos internos por una cuenta | SSRF por webhooks en el mismo incidente | — |
| `ida_y_vuelta` | EQL (secuencia) | un flujo de CI modificado y revertido en menos de 5 minutos | campaña wfx-loot | T1677 |
| `borrado` | DSL | borrado de una ejecución de flujo | campaña wfx-loot | T1070 |
| `recolector` | DSL | `python3` conectando al recolector publicado | `agent-framework` | T1552.001 |
| `admin_sin_auth` | DSL | operación de administración sin método de autenticación | GPUStack | T1190 |
| `frio` | DSL | consigna fuera de rango o desde un origen no autorizado | controladores de refrigeración | T0836 (ICS) |

Las técnicas se comprobaron en ATT&CK v20.1 el 2026-12-02. La asignación es del programa.

## Resultado medido

Ejecutado el 2026-12-02 contra Elasticsearch 8.15.3 (imagen oficial, un nodo, sin seguridad, solo `127.0.0.1`). Python y Elasticsearch devolvieron **los mismos identificadores** en las siete reglas.

| Regla | Alertas | Verdaderos | Falsos |
|---|---|---|---|
| `shell` | 1 | 1 | 0 |
| `shell` sin la exclusión del compilador | 2 | 1 | 1 |
| `webhook` | 40 | 40 | 0 |
| `ida_y_vuelta` | 2 | 2 | 0 |
| `borrado` | 1 | 1 | 0 |
| `recolector` | 1 | 1 | 0 |
| `admin_sin_auth` | 1 | 1 | 0 |
| `frio` | 1 | 1 | 0 |

**Qué no demuestran estas cifras.** Los datos se diseñaron junto con las reglas: un resultado perfecto aquí solo prueba que la consulta expresa la lógica. No mide el rendimiento con tu telemetría. Kibana no se usó, y no se escribieron ni convirtieron reglas Sigma.

## Cómo investigar cada alerta

1. **Confirma el hecho**: abre el evento y el proceso, cuenta o dispositivo.
2. **Busca la explicación legítima**: compilador, integración, ventana de mantenimiento. Exige un registro de ella, no una suposición.
3. **Amplía alrededor**: qué hizo la misma identidad antes y después.
4. **Decide**: contener (clase 216) o cerrar con motivo escrito.

## Ejercicios

1. `shell` excluye `service.name == ci-builder`. ¿Cómo evadiría esa exclusión quien controle el servicio atacado y qué señal añadirías?
2. Baja `UMBRAL_WEBHOOK` a 5 y añade en `generar` una integradora legítima que registre 8 destinos internos. ¿Qué cambia?
3. El atacante espera 6 minutos antes de revertir. ¿Qué regla sigue viéndolo?
4. Escribe `borrado` como regla Sigma con `falsepositives` razonados.
5. `frio` no ve una consigna de -19 enviada desde la estación autorizada comprometida. ¿Qué fuente independiente necesitas?

## Solución razonada

1. Ejecutando órdenes sin shell intermedio, o desde un servicio con nombre excluido si puede cambiar esa etiqueta: la exclusión debe basarse en algo que el atacante no controle (identidad del host de compilación asignada por la plataforma) y combinarse con conexiones salientes nuevas.
2. Aparecen falsos positivos: el umbral solo separa si conoces la línea base; mejor, alertar por destinos internos **nunca antes configurados** por esa cuenta.
3. Ya no `ida_y_vuelta`; sí `borrado` si elimina la ejecución. Por eso se combinan señales y no se depende de un tiempo que el atacante elige.
4. `logsource` de la auditoría de la plataforma, selección por la acción de borrado, `falsepositives`: limpieza programada de ejecuciones antiguas por una cuenta de servicio (que se excluye por identidad y antigüedad).
5. Un sensor de temperatura que no dependa del controlador y un registro de las órdenes de mantenimiento aprobadas para cruzar cada cambio.

## Referencias

- mittwald, postmortem — <https://www.mittwald.de/blog/mittwald/postmortem-wie-ein-angreifer-ueber-unseren-mcp-server-und-neos-eindrang>
- Aikido, campaña wfx-loot — <https://www.aikido.dev/blog/compromised-github-accounts-push-ci-secret-stealer-to-tens-of-thousands-of-repositories>
- StepSecurity, `agent-framework` — <https://www.stepsecurity.io/blog/microsoft-agent-framework-pypi-package-compromised>
- CISA y socios, refrigeración — <https://www.ic3.gov/CSA/2026/261105.pdf>
- Elastic, EQL — <https://www.elastic.co/guide/en/elasticsearch/reference/8.15/eql.html>
