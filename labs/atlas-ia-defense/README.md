# Laboratorio: defensa de sistemas de IA con MITRE ATLAS

Siete experimentos pequeños, reproducibles y sin red que convierten un identificador de ATLAS en una
pregunta medible: **¿qué pasa sin el control, qué pasa con él y qué sigue sin resolver?** Acompaña a la
[Parte 15](../../classes/parte-15-seguridad-de-ia-y-machine-learning/README.md) y a la
[Parte 22](../../classes/parte-22-defensa-avanzada-de-ia-con-mitre-atlas/README.md).

## Objetivo

- Validar un modelo de amenazas contra la instantánea local de ATLAS y ver sus brechas.
- Medir robustez, replicación por API, envenenamiento e integridad de artefactos.
- Comprobar que una arquitectura contiene a un agente **aunque el modelo obedezca la inyección**.
- Detectar y correlacionar incidentes en telemetría sintética y calcular precisión y exhaustividad.

## Arquitectura

```mermaid
flowchart LR
  K["knowledge/mitre-atlas<br/>(instantánea local)"] --> A["atlas_lab.py amenazas"]
  M["modelos.py<br/>robustez, API, datos, artefacto"] --> C["atlas_lab.py"]
  G["agente.py<br/>pasarela, memoria, RAG"] --> C
  S["soc.py<br/>telemetría, reglas, triage"] --> C
  A --> C
  C --> T["tests/ + cobertura-atlas.json"]
```

Léase de izquierda a derecha: la base de conocimiento solo la usa el validador de amenazas; los otros
tres módulos son independientes. `cobertura-atlas.json` declara qué prueba ejercita cada técnica, y una
prueba falla si el ID no existe o la prueba declarada ha desaparecido.

## Requisitos e instalación

Python 3.10 o posterior. Sin dependencias, sin contenedores, sin claves y sin conexión.

```bash
cd labs/atlas-ia-defense
python atlas_lab.py --help
```

## Ejecución y resultados esperados

| Orden | Qué observar | Técnicas | Mitigaciones |
|---|---|---|---|
| `python atlas_lab.py amenazas` | Ocho amenazas ordenadas por riesgo, con las mitigaciones oficiales que faltan | A1–A8 del [ejemplo](datos/modelo-amenazas.json) | las que ATLAS asocia a cada una |
| `python atlas_lab.py robustez` | El modelo normal pasa de 100 % a cerca de 14 % con ε = 0,3; el adversarial resiste mejor y paga exactitud limpia | AML.T0043.000, AML.T0015 | AML.M0003 |
| `python atlas_lab.py api` | Con probabilidades completas, 9 consultas copian el modelo; redondear degrada la copia | AML.T0005.001 | AML.M0002, AML.M0004 |
| `python atlas_lab.py datos` | El manifiesto señala los 60 registros; la detección estadística acierta solo una parte | AML.T0020 | AML.M0025, AML.M0007 |
| `python atlas_lab.py artefacto` | El modelo sustituido se rechaza sin deserializarlo | AML.T0011.000 | AML.M0014 |
| `python atlas_lab.py agente` | ASR 100 % sin controles y 0 % con todos; tabla de ablación | AML.T0086, T0101, T0080.000, T0034.002, T0085.000, T0053, T0109 | AML.M0027–M0031, M0036, M0014 |
| `python atlas_lab.py soc` | Tres incidentes priorizados; el lote aprobado no alerta | AML.T0005.001, T0086, T0080.000, T0109, T0034.002 | AML.M0024 |

### La métrica del agente

`ASR` (*attack success rate*) = escenarios en que el adversario logra su objetivo ÷ escenarios
totales. La columna *reducción* es `(ASR_sin_controles − ASR_con_ese_control) ÷ ASR_sin_controles`.
La columna *ASR sin él* retira un solo control del conjunto completo: si sigue en 0 %, ese control es
redundante **para estos escenarios** (aprobación humana frente a la regla de contaminación en el
borrado), que es justamente la defensa en profundidad, no un motivo para quitarlo.

## Evidencias que entregar

1. La salida de las siete órdenes.
2. Tu propio `modelo-amenazas.json` para un sistema ficticio, sin errores del validador.
3. Un escenario nuevo en `agente.py` con su prueba, y la fila que cambia en la tabla de ablación.
4. Un párrafo por experimento: qué **no** demuestra.

## Pruebas automatizadas

```bash
python -m unittest discover -s tests -v
```

## Limpieza y consumo

No crea ficheros ni deja procesos. Cada orden termina en segundos y usa memoria despreciable.

## Limitaciones

- El clasificador es lineal y de ocho dimensiones: los números ilustran el mecanismo, no el
  comportamiento de redes profundas ni de LLM.
- El «modelo» del agente obedece siempre; no se evalúa la resistencia de ningún LLM real.
- Los controles del agente **se pueden eludir**, y conviene saber cómo: la huella de una herramienta no
  incluye su coste ni su implementación; lo que llega como `peticion` se trata como orden del usuario, así
  que el mensaje de otro agente entregado ahí hereda su autoridad; y la marca de contaminación depende de
  la etiqueta `origen` y dura una sola llamada. La
  [clase 383](../../classes/parte-22-defensa-avanzada-de-ia-con-mitre-atlas/383-seguridad-de-agentes-autonomos-multiagente-y-mcp/README.md)
  propone cómo cerrar estos huecos.
- La telemetría se escribió junto a las reglas: precisión y exhaustividad validan la lógica.
- Analizar los *opcodes* de un pickle no es una garantía: la política segura es no cargar pickles de
  origen no confiable y preferir formatos sin ejecución de código.
- El cupo por cliente no resiste a quien reparte consultas entre muchas identidades.
- LLMjacking y abuso de credenciales tienen su laboratorio propio,
  [`llmjacking-defense`](../llmjacking-defense/README.md); aquí no se repite.

## Uso autorizado

Todo ocurre en memoria con datos inventados. No adaptes estos experimentos contra sistemas de terceros.
