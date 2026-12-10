# Parte 15 — Seguridad de IA y machine learning

> [⬅️ Volver al programa](../../README.md) · [📚 Índice completo](../README.md) · [⏭️ Parte siguiente](../parte-16-capstones-y-preparacion-de-certificaciones/README.md)

**10 clases** · rango 291–300 · Ataques adversariales, OWASP LLM, prompt injection y defensa con IA

**Fuentes de referencia de esta parte:**

- **OWASP Top 10 for Large Language Model Applications** (OWASP Foundation, 2023–2025) — taxonomía de riesgos de aplicaciones con LLM.
- **MITRE ATLAS™** (*Adversarial Threat Landscape for AI Systems*) — tácticas, técnicas, mitigaciones y casos de adversarios contra sistemas de IA y con IA; la instantánea vigente y su consulta sin conexión están en [`knowledge/mitre-atlas`](../../knowledge/mitre-atlas/README.md).
- **NIST AI Risk Management Framework (AI RMF 1.0, NIST AI 100-1)** y su perfil de IA generativa (NIST AI 600-1).
- Biggio & Roli, *"Wild Patterns: Ten Years After the Rise of Adversarial Machine Learning"* (Pattern Recognition, 2018).
- Goodfellow, Shlens & Szegedy, *"Explaining and Harnessing Adversarial Examples"* (ICLR, 2015).
- **ISO/IEC 42001:2023** — sistema de gestión de la IA (AI management system) y **ISO/IEC 23894:2023** — gestión del riesgo de IA.

---

## 🎯 ¿De qué trata esta parte?

Los modelos de machine learning y, sobre todo, los grandes modelos de lenguaje (LLM) ya no son curiosidades de laboratorio: son componentes de producción que toman decisiones de crédito, filtran spam, detectan fraude, moderan contenido y conversan con clientes. Esa superficie nueva trae vulnerabilidades nuevas. Un clasificador puede engañarse con ruido imperceptible; un conjunto de entrenamiento puede envenenarse con puertas traseras; un modelo caro puede robarse a través de su propia API; y un asistente con LLM puede secuestrarse con una simple frase escondida en un documento. Esta parte enseña a pensar en la seguridad del ciclo de vida completo de la IA: datos, entrenamiento, modelo, despliegue e inferencia.

La disciplina se apoya en marcos serios y reproducibles: la taxonomía **OWASP Top 10 para LLM**, la matriz de amenazas **MITRE ATLAS**, y el **NIST AI RMF** para gobernar el riesgo. No se trata de alarmismo, sino de ingeniería: entender qué puede fallar, cómo medirlo con herramientas reales (garak, PyRIT, Adversarial Robustness Toolbox) y cómo mitigarlo con controles concretos.

Sirve a ingenieros de ML que quieren endurecer sus modelos, a equipos de AppSec que ahora heredan aplicaciones con LLM, a red teamers que evalúan sistemas de IA y a responsables de GRC que deben gobernar su adopción con criterios de seguridad y ética.

## 🧩 Problemas que resuelve

- Modelos de visión o NLP que se equivocan ante entradas manipuladas de forma imperceptible (ejemplos adversariales).
- Conjuntos de datos y modelos preentrenados contaminados con puertas traseras o sesgos inyectados.
- Fuga y robo de propiedad intelectual: extracción de modelos y de datos de entrenamiento vía la API.
- Aplicaciones con LLM vulnerables a *prompt injection*, *jailbreaks*, fuga de secretos y ejecución de acciones no autorizadas por agentes.
- Pipelines RAG que exponen datos sensibles o son manipulables desde documentos hostiles.
- Uso ofensivo de la IA (phishing automatizado, deepfakes, malware asistido) y falta de gobernanza y controles éticos.

## 🎓 Resultados de aprendizaje

Al terminar la parte, el alumno podrá:

1. Mapear la superficie de ataque de un sistema de ML/LLM sobre MITRE ATLAS y OWASP LLM.
2. Generar y evaluar ejemplos adversariales con Adversarial Robustness Toolbox (ART).
3. Diseñar y detectar ataques de envenenamiento y puertas traseras en datos y modelos.
4. Ejecutar y mitigar ataques de extracción/robo de modelos e inversión/inferencia de membresía.
5. Auditar una aplicación con LLM contra el OWASP Top 10 y probarla con garak y PyRIT.
6. Construir defensas para prompt injection en arquitecturas RAG y de agentes (aislamiento, allowlists, human-in-the-loop).
7. Aplicar IA a la defensa (detección, triage de SOC) evaluando falsos positivos y evadibilidad.
8. Gobernar el riesgo de IA con NIST AI RMF e ISO/IEC 42001, incluyendo consideraciones éticas y legales.

## 🧱 Prerrequisitos

- **Parte 14 — GRC, riesgo y cumplimiento** (marcos de riesgo, políticas, controles).
- Fundamentos de programación en Python y familiaridad con conceptos básicos de ML (entrenamiento, inferencia, features, etiquetas).
- Nociones de seguridad de aplicaciones web y APIs (partes previas del programa).
- Un entorno de laboratorio aislado con Python 3.10+, capacidad de crear entornos virtuales y, deseablemente, GPU opcional.

## 🗺️ Estructura temática

```mermaid
flowchart LR
  A["291–294<br/>activos, robustez,<br/>datos y extracción"] --> B["295–297<br/>LLM, inyección,<br/>RAG y agentes"] --> C["298–300<br/>operación, abuso<br/>y gobierno"]
```

## 🧭 Recorrido clase a clase

Las clases 291–294 construyen el modelo de amenaza desde el ciclo de datos hasta inferencia y extracción. Las clases 295–297 trasladan ese razonamiento a aplicaciones LLM, contenido no confiable, RAG y herramientas. Dentro de ese tramo, la 295 es también el núcleo del **abuso de recursos de IA (LLMjacking)**: primero se distingue de la injection y de la extracción, luego se desmonta su cadena de intrusión y por último se miden controles y detección en un laboratorio local; la 297 lo retoma desde agentes, gateways y servidores de modelos, y la 300 lo convierte en riesgo económico gobernable. Las clases 298–300 evalúan uso defensivo, abuso y gobierno durante todo el ciclo. Cada clase produce evidencia reproducible y declara incertidumbre; ninguna taxonomía ni benchmark funciona como certificado de seguridad.

### Capítulos enlazados

**[Clase 291 — Introducción a la seguridad de IA y ML](291-introduccion-a-la-seguridad-de-ia-y-ml/README.md).** Construir el mapa mental de la seguridad de la IA: entender por qué un sistema de machine learning tiene una superficie de ataque propia, distinta de la del software tradicional, y aprender a describir esa superficie con marcos estándar (MITRE ATLAS y NIST AI RMF).

**[Clase 292 — Ataques adversariales a modelos](292-ataques-adversariales-a-modelos/README.md).** Comprender por qué existen los ejemplos adversariales y aprender a generarlos, evaluarlos y defenderlos con herramientas reales.

**[Clase 293 — Envenenamiento de datos y modelos](293-envenenamiento-de-datos-y-modelos/README.md).** Entender cómo un adversario contamina el proceso de aprendizaje —no la inferencia— para degradar el modelo o instalar una puerta trasera.

**[Clase 294 — Robo y extracción de modelos](294-robo-y-extraccion-de-modelos/README.md).** Aprender cómo un adversario con solo acceso a la API de predicción puede robar la funcionalidad de un modelo (model extraction), reconstruir datos de entrenamiento (model inversion) o determinar si un registro estuvo en el entrenamiento (membership inference).

**[Clase 295 — OWASP Top 10 para aplicaciones con LLM](295-owasp-top-10-para-aplicaciones-con-llm/README.md).** Dominar la taxonomía OWASP Top 10 para aplicaciones con LLM como marco de referencia para auditar y asegurar sistemas basados en modelos de lenguaje, y entender el consumo no acotado (LLM10:2025) a través del LLMjacking: qué es, cómo evoluciona una intrusión, qué controles la cortan en cada fase, por qué una alerta de presupuesto no limita el gasto y cómo demostrar con datos sintéticos que la detección funciona. Aparece aquí porque necesita el vocabulario de riesgos de la taxonomía y prepara las clases siguientes. Evidencia: auditoría con checklist, informe del laboratorio [`llmjacking-defense`](../../labs/llmjacking-defense/README.md). Añade los agentes que roban claves de modelos para pagarse la inferencia (noviembre de 2026).

**[Clase 296 — Prompt injection y jailbreaks](296-prompt-injection-y-jailbreaks/README.md).** Entender a fondo la vulnerabilidad número uno de las aplicaciones con LLM: la prompt injection, y su primo el jailbreak.

**[Clase 297 — Seguridad de aplicaciones con LLM: RAG y agentes](297-seguridad-de-aplicaciones-con-llm-rag-y-agentes/README.md).** Asegurar las arquitecturas de LLM más potentes y más peligrosas: RAG (Retrieval-Augmented Generation) y agentes con herramientas, incluyendo el agente como consumidor de inferencia con credenciales propias, los gateways de modelos y la exposición de servidores como Ollama. Añade las pasarelas y plataformas de modelos que entraron a KEV en noviembre de 2026.

**[Clase 298 — IA aplicada a la defensa: detección y SOC](298-ia-aplicada-a-la-defensa-deteccion-y-soc/README.md).** Usar la IA como herramienta defensiva de forma realista: detección de anomalías, priorización de alertas, triage y apoyo al analista en el SOC, sin caer en el "AI washing".

**[Clase 299 — IA ofensiva y deepfakes](299-ia-ofensiva-y-deepfakes/README.md).** Comprender cómo los atacantes aprovechan la IA generativa —phishing hiperpersonalizado, deepfakes de voz e imagen, malware asistido, automatización de reconocimiento— y, sobre todo, cómo defenderse: detección de contenido sintético, procedencia (C2PA), verificación fuera de banda y concienciación.

**[Clase 300 — Gobernanza y ética de la IA segura](300-gobernanza-y-etica-de-la-ia-segura/README.md).** Cerrar la parte llevando todo lo aprendido al plano de la gobernanza: cómo una organización adopta IA de forma segura, responsable y conforme a la regulación, incluido el gobierno del consumo (inventario de claves, apetito de riesgo en dinero, KRI y aceptación del coste colateral de los límites).

| Bloque | Clases | Foco |
|--------|--------|------|
| Fundamentos y superficie de ataque | 291 | Panorama, ciclo de vida, MITRE ATLAS, NIST AI RMF |
| Ataques al modelo | 292, 293, 294 | Adversariales, envenenamiento/backdoors, robo/extracción |
| Seguridad de LLM y aplicaciones | 295, 296, 297 | OWASP Top 10 LLM, abuso de recursos de IA (LLMjacking), prompt injection/jailbreaks, RAG y agentes |
| IA como herramienta | 298, 299 | Defensa (SOC/detección), ofensiva y deepfakes |
| Gobernanza | 300 | Ética, regulación, gestión del riesgo de IA |

## 🔗 Referencias de la parte

- OWASP Top 10 for LLM Applications — <https://genai.owasp.org/>
- MITRE ATLAS — <https://atlas.mitre.org/>
- NIST AI Risk Management Framework — <https://www.nist.gov/itl/ai-risk-management-framework>
- Adversarial Robustness Toolbox (IBM/LF AI) — <https://github.com/Trusted-AI/adversarial-robustness-toolbox>
- garak (NVIDIA) — <https://github.com/NVIDIA/garak> · PyRIT (Microsoft) — <https://github.com/Azure/PyRIT>
- ISO/IEC 42001:2023 — <https://www.iso.org/standard/81230.html>
- LLMjacking: GTIG (2026) <https://cloud.google.com/blog/topics/threat-intelligence/llmjacking-monetizing-compromised-cloud-models/> · Sysdig (2024) <https://www.sysdig.com/blog/llmjacking-stolen-cloud-credentials-used-in-new-ai-attack> · OWASP LLM10:2025 <https://genai.owasp.org/llmrisk/llm102025-unbounded-consumption/>

### Conexiones del LLMjacking con otras partes

El tema vive en la 295, pero se practica donde cada competencia es natural: detección con métricas (clase 199, Parte 8), contención y preservación de evidencia (216, Parte 9), permisos de invocación de modelos (222, Parte 10), claves como secretos de alto valor (241, Parte 11), escenarios de estrés económico (277, Parte 14) y agentes que consumen inferencia (332, Parte 18). Cada una añade una nota breve que remite a la 295 para no duplicar el desarrollo.

## 🔬 Práctica y continuación

El laboratorio [`atlas-ia-defense`](../../labs/atlas-ia-defense/README.md) mide robustez, replicación,
integridad, contención de agentes y detección sobre datos sintéticos. La
[Parte 22](../parte-22-defensa-avanzada-de-ia-con-mitre-atlas/README.md) continúa esta parte con
modelado a fondo, agentes autónomos, respuesta a incidentes e inteligencia con casos oficiales.

## ▶️ Empezar

[Clase 291 — Introducción a la seguridad de IA y ML](291-introduccion-a-la-seguridad-de-ia-y-ml/README.md)
