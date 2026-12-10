# 🧪 Laboratorios ejecutables

Entornos de práctica reproducibles para el **Programa de Ciberseguridad Moderna**.
Cada laboratorio se levanta con un comando (Docker) y está ligado a las clases que
lo usan. Aquí **practicas** lo que leíste en las clases.

> ⚠️ **Seguridad y ética.** Estos entornos son **deliberadamente vulnerables**.
> Nunca los expongas a Internet ni a una red compartida: todos escuchan solo en
> `127.0.0.1` (tu propia máquina) por diseño. Practica únicamente contra estos
> objetivos de laboratorio o contra sistemas para los que tengas **autorización
> explícita**. Atacar sistemas ajenos es delito (ver [Clase 025](../classes/parte-0-fundamentos-y-prerrequisitos/025-etica-legalidad-alcance-y-divulgacion-responsable/README.md)).

## Requisitos

- [Docker](https://docs.docker.com/get-docker/) y Docker Compose v2 (`docker compose version`).
- 4 GB de RAM libres recomendados.
- Opcional: [Burp Suite](https://portswigger.net/burp/communitydownload) o [OWASP ZAP](https://www.zaproxy.org/) para interceptar tráfico.

## Cómo usar un laboratorio

```bash
cd labs/<nombre-del-lab>
docker compose up -d        # levantar en segundo plano
# ... practicar ...
docker compose down         # apagar (borra los contenedores)
docker compose down -v      # apagar y borrar también los volúmenes/datos
```

## Catálogo

| Lab | Descripción | Clases relacionadas | Estado |
|---|---|---|---|
| [`appsec-web`](appsec-web/README.md) | OWASP Juice Shop + DVWA para practicar el OWASP Top 10 (SQLi, XSS, CSRF, IDOR…) | Parte 4 (086–115) | ✅ Disponible |
| [`blue-team-soc`](blue-team-soc/README.md) | [Detecciones de noviembre de 2026](blue-team-soc/DETECCIONES-NOVIEMBRE-2026.md) · Elasticsearch + Kibana para autenticación y escenario DDoS sintético con analizador y playbook · [trayecto Analista SecOps](blue-team-soc/TRAYECTO-ANALISTA-SECOPS.md) | Partes 1, 8 y 17 · 202, 215–217, 318, 324 | ✅ Disponible |
| [`red-team-ad`](red-team-ad/README.md) | Caja de atacante (Impacket/NetExec/BloodHound) + guía GOAD para atacar Active Directory | Parte 7 (161–180) | ✅ Disponible |
| [`cripto`](cripto/README.md) | Retos de criptografía aplicada en Python puro (XOR, RSA-Fermat, MD5, ECB) | Parte 2 (046–065) | ✅ Disponible |
| [`dfir-memoria`](dfir-memoria/README.md) | Estación Volatility 3 + YARA para forense de memoria y malware en IR | Partes 9 y 17 · SANS/BTL1 | ✅ Disponible |
| [`appsec-code`](appsec-code/README.md) | App vulnerable con 8 debilidades, versión corregida, mapa CWE y pruebas que fallan antes y pasan después (+ Semgrep/Bandit) | Partes 11, 17 y 20 · PenTest+/CISSP | ✅ Disponible |
| [`kali-mcp-ia`](kali-mcp-ia/README.md) | Agente de IA orquestando Kali vía MCP (usa kali-mcp, MIT) | Parte 18 | ✅ Disponible |
| [`atlas-ia-defense`](atlas-ia-defense/README.md) | Defensa de IA con datos sintéticos: robustez, abuso de API, datos envenenados, artefactos, agente con controles medidos por ablación, reglas de SOC y cobertura de mitigaciones de MITRE ATLAS | Partes 15 y 22 (291–300, 382–385) | ✅ Disponible |
| [`llmjacking-defense`](llmjacking-defense/README.md) | Simulación local de abuso de recursos de IA: eventos sintéticos, detector explicable, métricas, comparación de controles (alerta de presupuesto, revocación, tope duro) y playbook. Solo Python estándar, sin red ni claves | Parte 15 (295, 297, 300) y conexiones con Partes 8–11, 14 y 18 | ✅ Disponible |
| [`octubre-2026-casos-reales`](octubre-2026-casos-reales/README.md) | Casos de CVE e incidentes de octubre de 2026 convertidos en práctica: validación de destinos, rutas y argumentos (vulnerable frente a corregido), reglas de detección sobre identidades de aplicación, supervivencia de copias y triaje con BOD 26-04. Solo Python estándar, sin red ni exploits | Partes 4, 8, 9, 10 y 20 (95, 99, 101, 105, 199, 216, 222, 367, 369) | ✅ Disponible |
| [`noviembre-2026-casos-reales`](noviembre-2026-casos-reales/README.md) | Casos de noviembre de 2026 convertidos en práctica: inyección en una herramienta de agente, confianza en loopback, confusión de tipo, canonicalización, PRNG débil, ganchos `.pth`, secuestro de repositorios, verificación de correcciones y cadena de frío. Solo Python estándar, sin red ni exploits | Partes 2, 4, 11, 13, 18 y 20 (58, 95, 101, 105, 242, 246, 273, 332, 369, 370) | ✅ Disponible |
| [`ingenieria-inversa-triage`](ingenieria-inversa-triage/README.md) | Triaje de ELF sintéticos (cabecera, secciones, símbolos, entropía, cadenas), comparación de dos versiones, detección de texto dirigido a analistas o agentes y cuaderno de hipótesis con evidencia. Solo Python estándar; no ejecuta binarios | Parte 5 (130, 133, 134, 135, 137), notas en 146 y 246 y caso en 332 | ✅ Disponible |
| [`hardware-tamper-defense`](hardware-tamper-defense/README.md) | Simulación local de manipulación física de hardware: comparación de PCB, bus de pantalla simulado, ráfagas de consumo, cadena de custodia, tres veredictos independientes (autenticidad, integridad, custodia) e informe forense. Solo Python estándar, datos ficticios | Partes 7 y 13 (177, 267, 268) y notas en las clases 213, 215, 237, 246, 284 y 312 | ✅ Disponible |
| [`rootcause-windows`](rootcause-windows/README.md) | Triaje forense de Windows con RootCause (sensor de comportamiento en Rust, Apache-2.0) | Partes 6, 8 y 9 | ✅ Disponible |
| [`custodia-activos-digitales`](custodia-activos-digitales/README.md) | Caso ficticio profesional: conciliación ledger–operación–blockchain, IAM/PAM/SoD, insider risk, threat model, DFIR, playbooks, dataset y tests | Partes 8, 9, 11, 14, 16 y 17 | ✅ Disponible · Python, sin fondos |
| [`lanzamientos-virales`](lanzamientos-virales/README.md) | Caso ficticio offline: video viral, suplantación, fake token/site/airdrop, account takeover, permisos de wallet, drainer, seed theft, clipboard y rug pull | Partes 4, 6, 9, 12 y 14 | ✅ Disponible · Python, sin wallets ni fondos |
| [`redes-nmap`](redes-nmap/README.md) | Objetivos en red aislada + scanner nmap para descubrimiento y enumeración | Parte 1 | ✅ Disponible |
| [`pwn-binarios`](pwn-binarios/README.md) | Binario vulnerable + gdb/pwntools para explotación de stack overflow | Parte 5 | ✅ Disponible |
| [`cloud-security`](cloud-security/README.md) | Toolbox Prowler/ScoutSuite/trivy/kube-bench para auditoría CSPM | Parte 10 | ✅ Disponible |
| [`ciso-leadership`](ciso-leadership/README.md) | **Laboratorio ejecutivo**: 14 escenarios de dirección sobre organizaciones ficticias, 15 plantillas y evaluación · [organizaciones](ciso-leadership/ORGANIZACIONES.md) · [plantillas](ciso-leadership/PLANTILLAS.md) · [evaluación](ciso-leadership/EVALUACION.md) | Partes 14 y 17 · 202, 215, 219, 284, 287, 300, 273 | ✅ Disponible · 📄 sin Docker |
| [`devsecops-pipeline`](devsecops-pipeline/README.md) | Repo vulnerable + auditoría en **8 capas** (deps, SAST, secretos, Dockerfile, contenedor, CI/CD, typosquat y priorización KEV/EPSS/CVSS) con informe, calculadora CVSS v3.1/v4.0, plazos de CISA BOD 26-04 y comparación de fuentes CNA/ADP/NVD (Parte 20) · trayectos [Analista](devsecops-pipeline/TRAYECTO-ANALISTA-DEVSECOPS.md) e [Ingeniero DevSecOps](devsecops-pipeline/TRAYECTO-INGENIERO-DEVSECOPS.md) | Parte 11 (236–248) · 227, 318, 330 | ✅ Disponible |
| [`game-security`](game-security/README.md) | Simulación cliente-servidor con modos vulnerable/seguro, matemática de aim, telemetría, datasets y detectores explicables | Parte 19 (341–360) | ✅ Disponible · Python, local |

Además: **[🚩 Retos tipo CTF](../ctf/README.md)** — colección de retos por categoría (web, cripto, redes, forense, OSINT, pwn) con solución.

## Trayectos por rol dentro de un laboratorio

Algunos laboratorios tienen **trayectos**: recorridos que continúan el guiado base con el trabajo
concreto de un puesto, sin duplicar el entorno ni tocar su funcionamiento.

| Trayecto | Laboratorio base | Ruta | Qué añade |
|---|---|---|---|
| [Analista SecOps](blue-team-soc/TRAYECTO-ANALISTA-SECOPS.md) | `blue-team-soc` (+ `rootcause-windows`, `devsecops-pipeline`) | [Analista SecOps](../rutas/secops-analista.md) | Cierra la alerta: activo, vulnerabilidad, contención, runbook, parcheo, SLA con tiempos, evidencia y mejora preventiva |
| [Analista DevSecOps](devsecops-pipeline/TRAYECTO-ANALISTA-DEVSECOPS.md) | `devsecops-pipeline` | [Analista DevSecOps](../rutas/devsecops-analista.md) | Normalizar, deduplicar, triar falsos positivos, priorizar, tickets y SLA, excepción, verificación e informe |
| [Ingeniero DevSecOps](devsecops-pipeline/TRAYECTO-INGENIERO-DEVSECOPS.md) | `devsecops-pipeline` | [Ingeniero DevSecOps](../rutas/devsecops-engineer.md) | Construir el pipeline: gates proporcionales, secretos y permisos, SBOM, firma, policy as code, excepciones que caducan y reversión demostrada |

Y en `ciso-leadership` el reparto es por escenario en lugar de por trayecto: los escenarios **1–7**
son de [CISO](../rutas/ciso.md), el **8** y el **9** de [Field CISO](../rutas/field-ciso.md), el
**10** de [vCISO](../rutas/vciso.md), el **11** de [BISO](../rutas/biso.md), el **12** de
[Product CISO](../rutas/product-ciso.md), el **13** de [AI CISO](../rutas/ai-ciso.md) y el **14**
de [OT CISO](../rutas/ot-ciso.md). El mapa completo de cargos está en el
[ecosistema CISO](../rutas/ecosistema-ciso.md).

## Convención de cada laboratorio

Cada carpeta `labs/<lab>/` contiene:

- `docker-compose.yml` — el entorno, con puertos atados a `127.0.0.1` y red aislada.
- `README.md` — objetivo, cómo levantarlo, **recorrido guiado** paso a paso ligado a las clases, retos con criterio de aceptación y cómo apagarlo.

### La excepción: laboratorios documentales

[`ciso-leadership`](ciso-leadership/README.md),
[`custodia-activos-digitales`](custodia-activos-digitales/README.md) y
[`lanzamientos-virales`](lanzamientos-virales/README.md) **no tienen
`docker-compose.yml` y no atacan nada**. El primero trabaja decisiones y documentos;
el segundo analiza custodia y ofrece una consulta opcional de Bitcoin testnet exclusivamente de
lectura; el tercero analiza una campaña viral totalmente offline, sin wallets, claves ni fondos.
Mantiene el resto de la convención —README con recorrido guiado, entregables y criterio de
aceptación— y añade rúbricas, porque lo que se evalúa no es un resultado técnico reproducible sino
un juicio profesional. Sus escenarios se trabajan sobre **entidades ficticias**, con límites
éticos y legales explícitos en cada uno.
