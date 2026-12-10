# Matriz de cobertura de MITRE ATLAS

> Generada por `python scripts/atlas_kb.py cobertura --escribir`. No se edita a mano.
> Instantánea: ATLAS **2026.11** publicada el 2026-11-27.

## Qué mide cada columna

| Métrica | Fórmula | Qué **no** demuestra |
|---|---|---|
| Referenciada | técnicas cuyo ID aparece en alguna clase ÷ técnicas totales | que se explique |
| Explicada | ID dentro de la sección «Explicación en profundidad» ÷ total | que el alumno la domine |
| Con práctica | ID dentro de laboratorio guiado, ejercicios o reto ÷ total | que exista código |
| Con laboratorio probado | ID declarado en `labs/*/cobertura-atlas.json` con prueba automatizada ÷ total | eficacia en producción |

Los denominadores incluyen técnicas y subtécnicas. La presencia de un identificador es una aproximación a la cobertura curricular, no una medida de calidad. Una técnica explicada no implica una detección implementada, y una detección probada con datos sintéticos no protege por sí sola un entorno real.

## Resumen

| Objeto | Referenciado | Explicado | Con práctica | Con laboratorio probado |
|---|---|---|---|---|
| Técnicas y subtécnicas | 167 de 235 (71.1 %) | 165 de 235 (70.2 %) | 61 de 235 (26.0 %) | 16 de 235 (6.8 %) |
| Mitigaciones | 43 de 44 (97.7 %) | 43 de 44 (97.7 %) | 17 de 44 (38.6 %) | 13 de 44 (29.5 %) |
| Casos de estudio | 46 de 85 (54.1 %) | 46 de 85 (54.1 %) | 11 de 85 (12.9 %) | no aplica |

## Por táctica

Una técnica asociada a varias tácticas cuenta en cada una.

| Táctica | Técnicas | Referenciadas | Explicadas | Con laboratorio |
|---|---:|---:|---:|---:|
| AML.TA0002 Reconocimiento | 18 | 8 | 6 | 0 |
| AML.TA0003 Desarrollo de recursos | 36 | 17 | 17 | 1 |
| AML.TA0001 Adaptación del ataque a la IA | 31 | 30 | 30 | 2 |
| AML.TA0004 Acceso inicial | 18 | 15 | 15 | 3 |
| AML.TA0000 Acceso al modelo de IA | 4 | 4 | 4 | 0 |
| AML.TA0005 Ejecución | 14 | 11 | 11 | 2 |
| AML.TA0006 Persistencia | 27 | 27 | 27 | 2 |
| AML.TA0012 Escalada de privilegios | 5 | 4 | 4 | 2 |
| AML.TA0007 Evasión de defensas | 25 | 18 | 18 | 2 |
| AML.TA0013 Acceso a credenciales | 7 | 4 | 4 | 1 |
| AML.TA0008 Descubrimiento | 19 | 13 | 13 | 0 |
| AML.TA0015 Movimiento lateral | 10 | 6 | 6 | 2 |
| AML.TA0009 Recolección | 19 | 17 | 17 | 1 |
| AML.TA0014 Mando y control | 5 | 2 | 2 | 0 |
| AML.TA0010 Exfiltración | 5 | 5 | 5 | 1 |
| AML.TA0011 Impacto | 21 | 14 | 14 | 4 |

## Laboratorios y su evidencia

### `labs/atlas-ia-defense`

| ID | Prueba que lo ejercita |
|---|---|
| AML.T0005.001 Replicar desde salidas del modelo | `test_con_probabilidad_completa_se_replica_con_nueve_consultas` |
| AML.T0011.000 Artefactos de IA inseguros | `test_admite_el_registrado_y_rechaza_importaciones_sin_ejecutarlas` |
| AML.T0015 Evasión del modelo de IA | `test_la_evasion_hunde_al_modelo_normal_y_el_entrenamiento_adversarial_resiste` |
| AML.T0020 Envenenamiento de datos de entrenamiento | `test_el_manifiesto_senala_exactamente_lo_alterado` |
| AML.T0034.002 Consumo de recursos por agentes | `test_presupuesto_corta_el_bucle` |
| AML.T0043.000 Optimización de caja blanca | `test_la_perturbacion_respeta_el_presupuesto` |
| AML.T0053 Invocación de herramientas por el agente | `test_un_permiso_no_concedido_se_niega` |
| AML.T0080.000 Memoria | `test_memoria_no_se_escribe_desde_fuera` |
| AML.T0085.000 Bases de datos RAG | `test_la_acl_actua_antes_de_recuperar` |
| AML.T0086 Exfiltración mediante herramientas del agente | `test_contaminacion_bloquea_la_exfiltracion` |
| AML.T0101 Destrucción de datos mediante herramientas del agente | `test_aprobacion_humana_frena_el_borrado` |
| AML.T0109 Rug pull en la cadena de suministro de IA | `test_una_herramienta_modificada_tras_aprobarse_no_se_ejecuta` |
| AML.M0002 Ofuscar las salidas de la IA predictiva | `test_redondear_la_salida_empeora_la_copia` |
| AML.M0003 Endurecer modelos de IA predictiva | `test_la_evasion_hunde_al_modelo_normal_y_el_entrenamiento_adversarial_resiste` |
| AML.M0004 Limitar volumen y ritmo de consultas | `test_el_cupo_corta_la_replicacion_pero_no_entre_identidades` |
| AML.M0007 Sanear los datos de entrenamiento | `test_la_deteccion_estadistica_es_util_pero_imperfecta` |
| AML.M0014 Verificar los artefactos de IA | `test_admite_el_registrado_y_rechaza_importaciones_sin_ejecutarlas` |
| AML.M0024 Registro y monitorización de telemetría de IA | `test_detecta_los_tres_incidentes_sin_alertar_el_lote_aprobado` |
| AML.M0025 Mantener la procedencia de los datasets | `test_el_manifiesto_senala_exactamente_lo_alterado` |
| AML.M0027 Gestionar el acceso delegado por el usuario | `test_la_acl_actua_antes_de_recuperar` |
| AML.M0028 Controlar el acceso a las herramientas del agente | `test_un_permiso_no_concedido_se_niega` |
| AML.M0029 Intervención humana en las acciones del agente | `test_aprobacion_humana_frena_el_borrado` |
| AML.M0030 Restringir herramientas ante datos no confiables | `test_contaminacion_bloquea_la_exfiltracion` |
| AML.M0031 Endurecimiento de la memoria | `test_memoria_no_se_escribe_desde_fuera` |
| AML.M0036 Limitar el consumo de recursos de cargas de IA | `test_presupuesto_corta_el_bucle` |

### `labs/llmjacking-defense`

| ID | Prueba que lo ejercita |
|---|---|
| AML.T0012 Cuentas válidas | `test_tras_la_revocacion_el_atacante_recibe_403_y_no_factura` |
| AML.T0034 Consumo de costes | `test_deteccion_y_tope_reducen_la_exposicion` |
| AML.T0055 Credenciales sin proteger | `test_detecta_formatos_y_oculta_el_valor` |
| AML.T0132 Servicios de IA mal configurados o expuestos | `test_ollama_loopback_bajo_y_todas_las_interfaces_alto` |
| AML.M0024 Registro y monitorización de telemetría de IA | `test_cada_incidente_se_detecta_en_menos_de_20_minutos` |
| AML.M0036 Limitar el consumo de recursos de cargas de IA | `test_el_tope_duro_tiene_costo_colateral_y_el_cambio_aprobado_lo_reduce` |

## Relaciones con otros marcos

- Referencias a ATT&CK **oficiales** (campo `attack-reference` de MITRE): 67.
- Relaciones **educativas** del programa (`pedagogico/relaciones-marcos.json`): 38.

## Brechas

Técnicas de primer nivel sin ninguna referencia en las clases:

- AML.T0001 — Búsqueda de análisis de vulnerabilidades de IA abiertos
- AML.T0002 — Obtención de artefactos de IA públicos
- AML.T0003 — Búsqueda en sitios web de la víctima
- AML.T0004 — Búsqueda en repositorios de aplicaciones
- AML.T0008 — Adquisición de infraestructura
- AML.T0011 — Ejecución por el usuario
- AML.T0013 — Descubrir la ontología del modelo
- AML.T0014 — Descubrir la familia del modelo
- AML.T0016 — Obtención de capacidades
- AML.T0021 — Creación de cuentas de servicio externas
- AML.T0046 — Inundación del sistema de IA con datos basura
- AML.T0060 — Publicación de entidades alucinadas
- AML.T0064 — Identificar objetivos indexados por RAG
- AML.T0069 — Descubrir información del sistema del LLM
- AML.T0074 — Enmascaramiento
- AML.T0078 — Compromiso por navegación
- AML.T0079 — Preparación de capacidades
- AML.T0084 — Descubrir la configuración del agente
- AML.T0090 — Volcado de credenciales del sistema operativo
- AML.T0091 — Uso de material de autenticación alternativo
- AML.T0095 — Búsqueda en sitios y dominios abiertos
- AML.T0096 — API de un servicio de IA
- AML.T0097 — Evasión de virtualización y sandbox
- AML.T0106 — Explotación para acceder a credenciales
- AML.T0107 — Explotación para evadir defensas
- AML.T0112 — Compromiso de la máquina
- AML.T0113 — Robo de cookie de sesión web
- AML.T0114 — Interfaz web de un servicio de IA
- AML.T0119 — Explotación de pipelines que procesan artefactos
- AML.T0120 — Repositorio de artefactos de IA
- AML.T0122 — Explotación de servicios remotos
- AML.T0123 — Ficheros o información ofuscados
- AML.T0130 — Sesgado de las respuestas del agente
- AML.T0131 — Enlaces manipulados hacia asistentes de IA
- AML.T0134 — Cloaking dirigido a la IA
- AML.T0141 — Saneado de metadatos de las peticiones a IA
- AML.T0146 — Transformación del modelo para desarrollar ataques
- AML.T0151 — Inducción de fallos de hardware
- AML.T0152 — Activación de troyanos de hardware
- AML.T0153 — Recolección de datos de la memoria del acelerador
