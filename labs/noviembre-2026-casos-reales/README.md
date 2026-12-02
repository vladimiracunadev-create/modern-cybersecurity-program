# Laboratorio — Noviembre de 2026: casos reales defendidos con código

**Modalidad:** modelos locales y deterministas más tres demostraciones con intérpretes reales y cargas inofensivas (`reales.py`), **sin red, sin exploits y sin credenciales reales**. Solo biblioteca estándar de Python 3.12 (sin Docker ni dependencias).
**Clases:** [058](../../classes/parte-2-criptografia-aplicada/058-generacion-de-aleatoriedad-segura-csprng/README.md),
[095](../../classes/parte-4-seguridad-de-aplicaciones-web/095-inyeccion-de-comandos-del-sistema-operativo/README.md),
[101](../../classes/parte-4-seguridad-de-aplicaciones-web/101-fallos-de-autenticacion-y-bypass/README.md),
[105](../../classes/parte-4-seguridad-de-aplicaciones-web/105-control-de-acceso-roto-idor-y-path-traversal/README.md),
[242](../../classes/parte-11-devsecops-y-seguridad-del-sdlc/242-seguridad-en-pipelines-ci-cd/README.md),
[246](../../classes/parte-11-devsecops-y-seguridad-del-sdlc/246-supply-chain-security-sbom-y-slsa/README.md),
[273](../../classes/parte-13-seguridad-movil-iot-e-inalambrica/273-seguridad-de-sistemas-de-control-industrial-ics-scada/README.md),
[332](../../classes/parte-18-ia-aplicada-a-la-ciberseguridad/332-agentes-de-ia-y-el-model-context-protocol-mcp-para-seguridad/README.md),
[369](../../classes/parte-20-debilidades-y-vulnerabilidades-cwe-cve-cvss/369-epss-cisa-kev-y-priorizacion-por-riesgo/README.md) y
[370](../../classes/parte-20-debilidades-y-vulnerabilidades-cwe-cve-cvss/370-ciclo-completo-de-la-debilidad-a-la-correccion-verificada/README.md).
Informe del mes: [docs/casos-reales/2026-11](../../docs/casos-reales/2026-11/README.md).

> ⚠️ **Ética y límites.** Las funciones «vulnerables» **no ejecutan órdenes, no abren conexiones ni tocan sistemas**: devuelven la decisión que tomaría un componente ingenuo. **No reproducen el código de ningún producto real.** No las adaptes para probar sistemas ajenos: eso es acceso no autorizado.

## 1. Objetivo y competencias

Convertir seis casos del mes en controles comprobables. Al terminar podrás:

- explicar por qué un dato acaba siendo instrucción y corregirlo sin escapar «a mano»;
- distinguir identidad, tipo, canonicalización y aleatoriedad como cuatro fallos de confianza distintos;
- auditar qué código ejecuta Python al arrancar;
- comparar una regla de indicador con una de comportamiento midiendo falsos positivos;
- demostrar una corrección sobre todos los estados, no sobre un caso;
- priorizar 44 CVE con evidencia, exposición e impacto.

## 2. Requisitos y herramientas

| Requisito | Detalle |
|---|---|
| Python | 3.12 (probado); solo biblioteca estándar |
| Sistema | Windows, Linux o macOS |
| Conocimientos | clases 058, 095, 101 y 105; lectura básica de JSON |
| Red | no se usa |

## 3. Fundamentos mínimos

- **Intérprete:** programa que da significado a un texto (shell, analizador XML, despachador). La inyección ocurre cuando un dato cambia la **estructura** de lo interpretado.
- **Autenticación / autorización:** quién eres / qué puedes hacer.
- **Canonicalización:** reducir variantes de un nombre a una sola forma antes de decidir.
- **CSPRNG:** generador cuyas salidas no permiten predecir otras; en Python, `secrets`.
- **Archivo `.pth`:** en `site-packages`; sus líneas que empiezan por `import` se ejecutan al arrancar Python.
- **Invariante:** propiedad que debe cumplirse en todos los estados.

## 4. Arquitectura

| Archivo | Qué modela | Caso real que lo inspira |
|---|---|---|
| `interpretes.py` | herramienta que arma una línea de shell; despachador por nombre | mittwald (servidor MCP); `CVE-2026-116779` |
| `identidad.py` | loopback, token objeto, nombre sin resolver, PRNG débil | `CVE-2026-102895`, `-133469`, `-129243`, `-61500` |
| `cadena_suministro.py` | auditoría de `.pth`, versiones retiradas, secuestro de repositorios | `agent-framework`; campaña wfx-loot |
| `verificacion.py` | instalador con tres políticas (**modelo hipotético**) | Drupal SA-CORE-2026-017 y 019 |
| `cadena_frio.py` | telemetría de dos cámaras y cuatro reglas | nota conjunta de CISA y CERT-FR |
| `triaje.py` | plazos BOD 26-04 de los KEV del mes (reutiliza el código de octubre) | catálogo KEV |
| `reales.py` | **comportamiento real**, no modelo: sustitución de órdenes en un shell, ejecución de `.pth` y XInclude, con marcas inofensivas | mittwald, `agent-framework`, GeoServer |
| `tests/test_noviembre_2026.py` | 41 pruebas, incluidas las de comportamiento real, contraste de fechas, datos y trazabilidad | — |

Datos: `knowledge/cve/2026-11/` (`instantanea.json`, `mapa-curricular.json`, `incidentes.json`, `inventario.csv.gz`, `estadisticas.json`).

## 5. Ejecución y resultados esperados

Desde la raíz del repositorio. No hay nada que instalar ni configurar.

```bash
python -m unittest discover -s labs/noviembre-2026-casos-reales/tests -v
```

Esperado: `Ran 41 tests` y `OK` (en un sistema sin `sh`, una se marca como omitida).

```bash
python labs/noviembre-2026-casos-reales/reales.py
```

Esperado: con shell, `equipo-EJECUTADO`; sin shell, el texto literal; `PTH-EJECUTADO`; y el dato interno solo cuando se procesa XInclude.

```bash
python labs/noviembre-2026-casos-reales/verificacion.py
```

Esperado: `v0` y `v1` con estados inseguros mayores que cero; `v2` con `0` y `instalación legítima: True`.

```bash
python labs/noviembre-2026-casos-reales/cadena_suministro.py
```

Esperado: la regla `R1-indicador` con al menos un falso positivo; `R2-ida-y-vuelta` con 3 verdaderos y 0 falsos.

```bash
python labs/noviembre-2026-casos-reales/cadena_frio.py
```

Esperado: cuatro alertas, todas en `camara-2`.

```bash
python labs/noviembre-2026-casos-reales/triaje.py
```

Esperado: 44 CVE, 30 publicados en el mes y 14 antes, y su plazo. El parámetro `--interno` recalcula como si el activo no estuviera expuesto.

Con un argumento, `cadena_suministro.py` audita un directorio real de paquetes (solo lectura):

```bash
python labs/noviembre-2026-casos-reales/cadena_suministro.py RUTA_A_SITE_PACKAGES
```

## 6. Guía paso a paso

### Paso 1 — Datos que se vuelven instrucciones (clases 095 y 332)

Abre `interpretes.py`. Lee `linea_vulnerable` y localiza dónde entran los dos argumentos. Sigue `peligros_en_linea` carácter a carácter con `comentario = "$(id)"`. **Pregunta:** ¿por qué las comillas dobles no lo detienen?
**Criterio:** explicas la diferencia entre `argv_seguro` y «escapar las comillas».

### Paso 2 — Cuatro confianzas (clases 101, 105 y 058)

Ejecuta las pruebas `OrigenDeRed`, `ConfusionDeTipo`, `Canonicalizacion` y `Aleatoriedad`. Para cada una escribe una frase: qué se creyó, quién lo controlaba y qué invariante lo corrige.
**Criterio:** cuatro frases sin repetir la misma causa.

### Paso 3 — Cadena de suministro (clases 242 y 246)

Audita tu propio `site-packages` y atribuye cada gancho a un paquete. Después cambia en `generar` los nombres de rama maliciosos y vuelve a medir.
**Criterio:** explicas por qué R1 deja de ver y R2 no.

### Paso 4 — Verificar de verdad (clase 370)

Antes de leer `permite_v2`, escribe tu propia política y pásala por `violaciones` e `instalacion_legitima_posible`.
**Criterio:** cero estados inseguros sin romper la instalación legítima.

### Paso 5 — Proceso físico (clase 273)

Añade a `generar` un cambio malicioso **dentro** del rango y desde la estación autorizada. **Pregunta:** ¿qué dato independiente necesitarías para verlo?

### Paso 6 — Priorizar (clase 369)

Compara `triaje.py` con y sin `--interno`. **Pregunta:** ¿qué cambia y qué no cambia al dejar de estar expuesto?

## 7. Vulnerable frente a corregido

| Pieza | Vulnerable (didáctica) | Corregida |
|---|---|---|
| Línea de órdenes | `linea_vulnerable` | `argv_seguro` |
| Despachador | `despachar_vulnerable` | `despachar_seguro` |
| Identidad | `usuario_vulnerable` | `usuario_seguro` + `ip_del_cliente` |
| Token | `autenticar_vulnerable` | `autenticar_seguro` |
| Servicio | `autorizar_vulnerable` | `autorizar_seguro` |
| Clave | `ServidorConPrngDebil` | `ServidorSeguro` |
| Instalador | `permite_v0`, `permite_v1` | `permite_v2` |

## 8. Errores habituales

| Síntoma | Causa | Solución |
|---|---|---|
| `ModuleNotFoundError` al importar | ejecutaste un fragmento fuera de la carpeta | usa `python -m unittest discover -s …` o añade la carpeta a `sys.path` |
| `falsificar_firma` no coincide | alteraste el orden de las llamadas al generador | la clave se crea justo después de los 624 identificadores |
| `auditar_pth` marca paquetes conocidos | los ganchos también son legítimos | atribuye antes de borrar |
| El triaje muestra `sin SSVC` | el registro no trae valoración de CISA | decide con KEV, exposición e impacto, y anótalo |
| En Windows aparece `UnicodeEncodeError` | consola sin UTF-8 | define `PYTHONIOENCODING=utf-8` |

## 9. Análisis defensivo y pruebas de regresión

Cada corrección tiene dos pruebas: **bloquea** el caso hostil y **no rompe** el legítimo (`test_seguro_lo_rechaza_y_no_rompe_lo_legitimo`, `test_invariante_en_todos_los_estados`). Cuando añadas un control, escribe ambas. Para detección, mide siempre falsos positivos y cambia el texto de los indicadores para comprobar qué sobrevive.

## 10. Actividades complementarias

1. Escribe una regla Semgrep que encuentre `execSync` o `subprocess` con `shell=True` y datos interpolados, y anota un falso positivo.
2. Amplía `autorizar_seguro` para registrar los intentos rechazados y propón el umbral de alerta.
3. Añade a `detectar` de la cadena de frío una regla de tasa de cambio de temperatura.
4. Para la pasarela de modelos, enlaza con el [laboratorio de LLMjacking](../llmjacking-defense/README.md): ¿qué control habría limitado el gasto?

## 11. Solución razonada

- **Intérpretes:** dentro de comillas dobles el shell sigue sustituyendo órdenes; sin shell no hay quien sustituya. La lista blanca es una segunda capa y evita además argumentos que empiecen por `-`.
- **Confianzas:** loopback (la red no es identidad), token (validar tipo), nombre (canonicalizar y denegar por defecto), clave (CSPRNG). Ninguna corrección sirve para otra.
- **Cadena:** el indicador depende del texto que el atacante elige; la secuencia «tocar CI y revertir» depende de lo que necesita hacer. R3 (borrar ejecuciones) es evidencia fuerte, pero llega después.
- **Verificación:** el invariante es «no instalar si hay cualquier rastro de un sitio»; `base_accesible` evita decidir a ciegas.
- **Frío:** un cambio dentro del rango desde una estación legítima solo se ve con un sensor independiente o con autorización por cambio.
- **Triaje:** al no estar expuesto bajan muchos plazos, no la confirmación de explotación; un activo «interno» alcanzado por un atacante vuelve a ser urgente.

## 12. Criterios de aceptación

1. Las 41 pruebas terminan en `OK`.
2. Puedes explicar cada corrección **y qué no cubre**.
3. Dejas por escrito qué parte de cada caso es dato documentado y cuál es inferencia.

## 13. Entorno, limpieza y límites

- No se inicia ningún servicio. Las pruebas crean un directorio temporal que se borra solo.
- Las reglas se miden con datos sintéticos: **un resultado perfecto aquí no prueba el rendimiento en producción**.
- El modelo de shell es una simplificación de POSIX. El modelo de instalador es inventado. El PRNG es el de Python. La telemetría no habla ningún protocolo industrial.
- `auditar_pth` no detecta código malicioso dentro de módulos que se cargan al importar (el caso npm tiene su equivalente en Python).

## 14. Referencias

- mittwald, postmortem — <https://www.mittwald.de/blog/mittwald/postmortem-wie-ein-angreifer-ueber-unseren-mcp-server-und-neos-eindrang>
- Aikido, campaña wfx-loot — <https://www.aikido.dev/blog/compromised-github-accounts-push-ci-secret-stealer-to-tens-of-thousands-of-repositories>
- StepSecurity, `agent-framework` — <https://www.stepsecurity.io/blog/microsoft-agent-framework-pypi-package-compromised>
- Drupal, SA-CORE-2026-019 — <https://www.drupal.org/sa-core-2026-019>
- CISA y socios, refrigeración — <https://www.ic3.gov/CSA/2026/261105.pdf>
- CISA, catálogo KEV — <https://www.cisa.gov/known-exploited-vulnerabilities-catalog>
- Python, módulos `site` y `secrets` — <https://docs.python.org/3/library/site.html> · <https://docs.python.org/3/library/secrets.html>
