# Parte 22 — Defensa avanzada de sistemas de IA con MITRE ATLAS

> [⬅️ Volver al programa](../../README.md) · [📚 Índice completo](../README.md) · [⏮️ Parte anterior](../parte-21-ingenieria-social-espionaje-y-contrainteligencia/README.md)

**4 clases** · rango 382–385 · Modelado de amenazas de IA, agentes autónomos, detección, respuesta e inteligencia con casos oficiales

**Fuentes de referencia de esta parte:**

- **MITRE ATLAS** y sus datos oficiales ([atlas-data](https://github.com/mitre-atlas/atlas-data)), con la instantánea local descrita en [`knowledge/mitre-atlas`](../../knowledge/mitre-atlas/README.md).
- **OWASP Top 10 for LLM Applications 2025** y **OWASP Top 10 for Agentic Applications 2026**.
- **NIST** AI RMF 1.0 (AI 100-1), AI 600-1, AI 100-2e2025 y SP 800-61.
- Guía de seguridad de **Model Context Protocol**.

---

## 🎯 ¿De qué trata esta parte?

La [Parte 15](../parte-15-seguridad-de-ia-y-machine-learning/README.md) es el núcleo: enseña qué es un
sistema de IA atacable, cómo se le engaña, envenena, copia o secuestra, y cómo se gobierna. Esta parte
**continúa** donde terminan esas clases, con cuatro competencias que ya no cabían en ellas sin volverlas
extensas y dispersas: manejar ATLAS como base de datos y método de modelado, asegurar agentes con
autonomía y varios participantes, detectar y responder cuando el sistema atacado es la IA, y convertir
casos documentados en decisiones.

No es un programa aparte ni repite la Parte 15: cada clase remite a ella y añade lo que falta.

## 🧱 Prerrequisitos

- Parte 15 completa (clases 291–300).
- Nociones de ATT&CK (clases 162 y 187), detección (Parte 8) y respuesta a incidentes (Parte 9).
- Python 3.10 o posterior para los laboratorios; no hace falta GPU, nube ni claves.

## 🎓 Resultados de aprendizaje

Al terminar la parte, el alumno podrá:

- Modelar las amenazas de un sistema de IA con identificadores ATLAS vigentes y justificar prioridades.
- Distinguir cobertura curricular, cobertura técnica y eficacia operacional, y medir cada una.
- Diseñar la autoridad, la memoria y las herramientas de un agente para que un modelo engañado no pueda causar daño no autorizado.
- Escribir detecciones, correlacionarlas y conducir la respuesta a un incidente de IA preservando evidencia.
- Analizar un caso oficial separando hecho, interpretación y control propuesto.

## 🗺️ Estructura temática

![Recorrido de la Parte 22: modelo de amenazas, agentes y MCP, detección y respuesta, inteligencia y casos](../../assets/graficos/parte-22-recorrido.svg)

Lo importante es el cierre del bucle: los casos cambian el modelo de amenazas, no solo lo ilustran.

## 🧭 Recorrido clase a clase

**[Clase 382 — MITRE ATLAS a fondo: modelado de amenazas y cobertura](382-mitre-atlas-a-fondo-modelado-de-amenazas-y-cobertura/README.md).**
*Por qué aquí:* la clase 291 enseñó a leer la matriz; para modelar un sistema real hace falta entender
el modelo de datos, las versiones, las relaciones con otros marcos y qué significa «cubrir».
*Conecta con:* 291 y 300. *Evidencia:* un modelo de amenazas validado por el laboratorio y su matriz de
brechas.

**[Clase 383 — Seguridad de agentes autónomos, multiagente y MCP](383-seguridad-de-agentes-autonomos-multiagente-y-mcp/README.md).**
*Por qué aquí:* con el método ya fijado, se aplica a la superficie que más cambió en ATLAS durante 2026.
*Conecta con:* 297 y 332. *Evidencia:* tabla de ablación de controles y una prueba nueva.

**[Clase 384 — Detección y respuesta a incidentes en sistemas de IA](384-deteccion-y-respuesta-a-incidentes-en-sistemas-de-ia/README.md).**
*Por qué aquí:* prevenir no basta; hay que saber qué registrar, cuándo alertar y cómo contener un agente.
*Conecta con:* 298, 215 y 216. *Evidencia:* reglas, métricas y un plan de respuesta.

**[Clase 385 — Inteligencia de amenazas de IA y casos oficiales](385-inteligencia-de-amenazas-de-ia-y-casos-oficiales-de-atlas/README.md).**
*Por qué al final:* los casos solo se pueden analizar cuando ya se conocen técnicas, controles y
detecciones. *Conecta con:* todas las anteriores. *Evidencia:* informe de inteligencia que modifica el
modelo de amenazas de la clase 382.

## 🔬 Práctica

- [`labs/atlas-ia-defense`](../../labs/atlas-ia-defense/README.md): modelado, robustez, API, datos, artefactos, agente y SOC.
- [`labs/llmjacking-defense`](../../labs/llmjacking-defense/README.md): abuso de credenciales e inferencia.

## ▶️ Empezar

[Clase 382 — MITRE ATLAS a fondo](382-mitre-atlas-a-fondo-modelado-de-amenazas-y-cobertura/README.md)
