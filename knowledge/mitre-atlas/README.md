# Base de conocimiento MITRE ATLAS

[MITRE ATLAS](https://atlas.mitre.org/) (*Adversarial Threat Landscape for AI Systems*) es la base de
conocimiento de tácticas y técnicas de adversarios contra sistemas de IA y con IA. Aquí vive una
**instantánea versionada** de sus datos oficiales, consultable sin conexión, junto con la capa
educativa del programa. La licencia y la autoría de cada fichero están en
[`LICENCIA-ATLAS.md`](LICENCIA-ATLAS.md).

La versión, la fecha, el commit de origen y las huellas SHA-256 están en
[`instantanea/PROCEDENCIA.json`](instantanea/PROCEDENCIA.json). No se escriben aquí para que no puedan
quedar desfasadas: `python scripts/atlas_kb.py estado` las muestra.

## Cómo llega un dato oficial al programa

![Flujo de importación de ATLAS, desde la publicación de MITRE hasta la revisión humana](../../assets/graficos/atlas-flujo-datos.svg)

Cada paso puede detener el siguiente: una importación que no valida no sustituye la base que funciona, y
nada cambia en las clases sin que una persona lo decida.

## Capas: qué es oficial y qué no

| Capa | Ubicación | Naturaleza |
|---|---|---|
| Datos oficiales originales | `instantanea/ATLAS.yaml.gz` | El YAML publicado por MITRE, byte a byte (comprimido) |
| Datos normalizados | `instantanea/atlas.json`, `indices.json` | El mismo contenido reorganizado; las relaciones se resuelven en listas |
| Referencias oficiales a ATT&CK | campo `attack` de `atlas.json` | Publicadas por MITRE (`attack-reference`) |
| Historial entre publicaciones | `historial/` | Altas, bajas y renombrados calculados; reemplazos solo si el CHANGELOG oficial los declara |
| Traducciones educativas | `pedagogico/traducciones-es.json` | Del programa; **no** son nombres oficiales; pendientes de revisión humana |
| Interpretaciones y relaciones | `pedagogico/relaciones-marcos.json` | Del programa, con confianza `alta`/`media`/`baja` y justificación |
| Relaciones inferidas | — | Ninguna se almacena: si una clase encadena ATLAS → ATT&CK → D3FEND, lo declara como inferencia |
| Ejemplos sintéticos | `labs/atlas-ia-defense/` | Datos inventados para practicar; nunca se presentan como incidentes |

## Qué contiene la instantánea

Tácticas, técnicas y subtécnicas, mitigaciones, casos de estudio (con su cadena de pasos), entidades,
software y las relaciones entre ellos. `entidades` y `software` existen desde el formato 6.1
(publicación 2026.10).

Cada técnica declara una **madurez** (`Feasible`, `Demonstrated`, `Realized`): viable en teoría,
demostrada en un ejercicio o usada en una evaluación de seguridad, u observada en un incidente real. Los
casos de investigación no fijan una madurez mínima. No es una puntuación de severidad ni una probabilidad.

## Consultar

```bash
python scripts/atlas_kb.py estado
python scripts/atlas_kb.py mostrar AML.T0051.001
python scripts/atlas_kb.py buscar "envenenamiento"
python scripts/atlas_kb.py mitigaciones AML.T0053
python scripts/atlas_kb.py casos AML.T0070
python scripts/atlas_kb.py clases AML.T0051
```

Todas funcionan sin red y solo con la biblioteca estándar de Python. En el sitio publicado, el mismo
contenido se explora en la página **ATLAS** (`atlas/index.html`), que genera
`scripts/generar_atlas_web.py`.

## Actualizar

La importación necesita PyYAML (`python -m pip install pyyaml==6.0.3`).

```bash
python scripts/atlas_kb.py comprobar --salida cambios.md
python scripts/atlas_kb.py importar --descargar
python scripts/atlas_kb.py verificar --reconstruir
python scripts/atlas_kb.py cobertura --escribir
```

Propiedades del proceso:

- **Idempotente:** importar dos veces la misma publicación no cambia nada.
- **Atómico:** la instantánea nueva se construye aparte, se valida y solo entonces sustituye a la
  anterior; una descarga truncada o un formato desconocido dejan la base como estaba.
- **Sin conexión:** si no hay red, todo sigue usando la última instantánea válida.
- **Sin sobrescribir trabajo humano:** nunca toca `pedagogico/` ni las clases. Si un ID citado
  desaparece, `verificar` falla y señala archivo y línea para que una persona decida.
- **Revisión humana:** el workflow `atlas-update.yml` solo lee y publica un informe de diferencias;
  no confirma cambios.

Pasos de la revisión humana tras importar: leer `historial/cambios-*.md`, corregir las citas que señale
`verificar`, traducir los nombres nuevos y revisar `relaciones-marcos.json`.

## Identificadores retirados

Un identificador puede desaparecer entre publicaciones. [`historial/retirados.json`](historial/retirados.json)
conserva su nombre y, cuando el CHANGELOG oficial lo dice, a dónde se movió. Por ejemplo,
`Extract LLM System Prompt` pasó en 2026.10 a ser una subtécnica de «Data from AI Services». Material
externo anterior a esa fecha seguirá usando el identificador antiguo.
