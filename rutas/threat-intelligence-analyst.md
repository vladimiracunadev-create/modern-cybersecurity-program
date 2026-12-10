# 🕸️ Threat Intelligence Analyst / Analista CTI

> Convierte observables dispersos en inteligencia con procedencia, confianza, vigencia y una
> decisión destinataria. **Nivel de entrada:** intermedio–avanzado · **Foco:** colecciones,
> relaciones, TTP, hipótesis, estimación y comunicación.

## 🧭 Qué es y por qué importa

El analista CTI explica qué amenaza importa para una organización, qué se sabe, qué se infiere,
qué falta y qué decisión puede tomarse. Mantiene separados actor, capacidad, infraestructura,
servicio, cliente, campaña, objetivo e indicador. En CaaS esa separación evita atribuir una campaña
al proveedor de infraestructura, tratar una IP compartida como identidad o confundir una marca
criminal con una capacidad que puede reaparecer bajo otro nombre.

No es un SOC con más feeds. El SOC actúa sobre eventos propios; CTI construye contexto y requisitos
de inteligencia para detección, hunting, respuesta, gestión de terceros y dirección. Tampoco es una
autoridad investigadora: conserva hechos públicos y telemetría autorizada, y expresa incertidumbre.

## 🧠 Qué necesitas saber

- Redes, DNS, hosting, malware, campañas, respuesta a incidentes y ecosistemas criminales.
- Requisitos de inteligencia, plan de colección, evaluación de fuentes y análisis de hipótesis.
- STIX/TAXII, MISP u OpenCTI, MITRE ATT&CK y Diamond Model como modelos, no como prueba automática.
- Procedencia, ventana temporal, confianza, vigencia, sesgos y lenguaje estimativo.
- TLP, privacidad, riesgo legal y límites de investigar infraestructura o foros de terceros.
- Comunicación táctica, operacional, estratégica y ejecutiva con acciones concretas.

## 📚 Tu ruta en el programa

1. [Parte 0](../classes/parte-0-fundamentos-y-prerrequisitos/README.md): redes, sistemas, Python y
   ética, con foco en 011, 023–025.
2. [Partes 1 y 6](../classes/parte-1-redes-y-seguridad-de-redes/README.md): tráfico, NetFlow,
   comportamiento de malware e inteligencia derivada (026–027, 045, 149, 154, 157).
3. [Partes 7–9](../classes/parte-8-blue-team-deteccion-y-soc/README.md): adversary emulation,
   hunting, CTI operacional, detección, IR y línea temporal (161–180, 187–195, 201–220).
4. [Parte 12](../classes/parte-12-osint-e-ingenieria-social/README.md): OSINT y OPSEC (249–255, 260), y la
   [Parte 21](../classes/parte-21-ingenieria-social-espionaje-y-contrainteligencia/README.md): ciclo de
   inteligencia, captación, espionaje industrial y análisis de casos con niveles de evidencia
   (371, 374–376, 381).
5. [Partes 14 y 17](../classes/parte-17-profundizacion-para-certificaciones/README.md): riesgo de
   terceros, comunicación y CTI avanzada (284, 321–322).
6. Recurso transversal [Cybercrime-as-a-Service](../docs/cybercrime-as-a-service.md): modelo de
   mercado, DDoS-for-hire, niveles de evidencia y coordinación por rol.

### Laboratorio, portafolio y capstone

- Usa telemetría sintética del [escenario DDoS](../labs/blue-team-soc/PLAYBOOK-DDOS.md) y fuentes
  públicas primarias; no interactúes con servicios criminales ni infraestructura sospechosa.
- Portafolio mínimo: PIR, plan de colección, tabla de procedencia, grafo de relaciones, dos
  hipótesis alternativas, estimación con nivel de confianza, paquete SOC y briefing ejecutivo.
- Entrega indicadores con contexto, ventana, propósito, confianza y condición de retiro.
- Cierra con una evaluación posterior: qué decisión cambió, qué indicador caducó y qué brecha de
  colección permanece.

### 🔧 Ampliación: defensa de IA con MITRE ATLAS (analista de inteligencia)

Los incidentes contra sistemas de IA se publican con calidad muy desigual. Aprendes a separar incidente real de ejercicio o demostración, a usar los casos oficiales de ATLAS como evidencia graduada y a convertirlos en requisitos de inteligencia sin inflar la atribución.

- **Clases:** [382](../classes/parte-22-defensa-avanzada-de-ia-con-mitre-atlas/382-mitre-atlas-a-fondo-modelado-de-amenazas-y-cobertura/README.md), [385](../classes/parte-22-defensa-avanzada-de-ia-con-mitre-atlas/385-inteligencia-de-amenazas-de-ia-y-casos-oficiales-de-atlas/README.md), [299](../classes/parte-15-seguridad-de-ia-y-machine-learning/299-ia-ofensiva-y-deepfakes/README.md).
- **Prerrequisitos:** Es posterior a la Parte 12 y a la 291.
- **Práctica:** `python scripts/atlas_kb.py casos` y `mostrar` para recorrer la base local, y el [explorador de ATLAS](../knowledge/mitre-atlas/README.md).
- **Evidencia de aprendizaje:** Una ficha de caso que distinga hecho publicado, inferencia y recomendación, con identificadores verificados y nivel de confianza.
- **Progresión:** De fichar casos a mantener el perfil de amenazas de IA de la organización y avisar cuando una publicación de ATLAS lo cambia.

## 🎓 Certificaciones

Security+, CySA+ o formación de análisis de inteligencia pueden aportar base, pero ninguna etiqueta
sustituye una estimación trazable.

## 📈 Progresión de carrera y salario

La progresión suele venir de SOC, DFIR, malware, fraude u OSINT y avanza hacia CTI
operacional/estratégica, liderazgo de inteligencia o detección. No se publica una cifra salarial sin
mercado, moneda y fecha; depende del país, sector, guardias y nivel de especialización.

## 🎤 Preguntas de entrevista

1. ¿Qué diferencia hay entre observable, indicador, inferencia y atribución?
2. ¿Cómo evitas que una IP compartida se convierta en una acusación?
3. ¿Qué PIR justifica recolectar un dato y cuándo dejas de hacerlo?
4. ¿Cómo expresas confianza y qué haría cambiar tu estimación?
5. ¿Qué entregas distinto a SOC, DFIR, infraestructura y CISO?
6. ¿Cómo mides si un informe produjo una decisión mejor?

## ⚠️ Mitos y errores comunes

- **«Más feeds equivalen a más inteligencia».** Sin requisito, procedencia y decisión sólo hay datos.
- **«ATT&CK atribuye actores».** Describe comportamientos y relaciones documentadas.
- **«Una marca criminal es una organización estable».** Proveedores, operadores y nombres cambian.
- **«OSINT significa permiso ilimitado».** Acceso público no elimina límites legales, contractuales o éticos.
- **«El informe termina al publicarse».** Debe medirse uso, caducidad y cambio de decisión.

## 🔗 Volver

- [Índice de rutas](README.md) · [Examen por rol](../docs/examen-final-por-rol.md) ·
  [Cybercrime-as-a-Service](../docs/cybercrime-as-a-service.md)
