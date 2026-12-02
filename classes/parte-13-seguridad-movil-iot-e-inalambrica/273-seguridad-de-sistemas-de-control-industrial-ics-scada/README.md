# Clase 273 — Seguridad de sistemas de control industrial (ICS/SCADA)

> Parte: **13 — Seguridad móvil, IoT e inalámbrica** · Fuente: NIST SP 800-82 Rev. 3, ISA/IEC 62443 y *Practical IoT Hacking* (Chantzis et al.)
> ⏱️ Duración estimada: **120 min** · Nivel: **Avanzado**

---

## 🎯 Objetivo

Entender la seguridad de sistemas de control industrial y SCADA donde un fallo puede tener consecuencias físicas. El alumno estudiará Purdue como referencia, zonas y conductos y las propiedades de seguridad variables de protocolos como Modbus, DNP3 y S7; practicará observación contra un simulador aislado, no contra producción.

> ⚠️ **Nota ética y de seguridad crítica:** NUNCA escanees ni pruebes sistemas ICS/SCADA en producción; un simple escaneo puede detener procesos físicos y poner en riesgo vidas. Todo se practica en simuladores/laboratorios aislados (Conpot, GRFICS, PLCs de práctica) de tu propiedad.

## 📚 Resultados de aprendizaje

Al finalizar, el alumno podrá:

1. **Describir** el modelo Purdue y la segmentación TI/OT.
2. **Explicar** por qué los protocolos ICS carecen de autenticación y cifrado.
3. **Enumerar** dispositivos y protocolos ICS con herramientas seguras.
4. **Analizar** tráfico Modbus/DNP3 en Wireshark.
5. **Interactuar** con un PLC simulado para leer/escribir registros en laboratorio.
6. **Aplicar** controles de IEC 62443 y NIST SP 800-82 a un caso.

## 🗺️ Temas

| # | Tema | Por qué importa |
|---|------|-----------------|
| 1 | ICS vs. TI: prioridades | Disponibilidad y seguridad física ante todo |
| 2 | Modelo Purdue y zonas | Base de la segmentación defensiva |
| 3 | Componentes: PLC, HMI, RTU, DCS | Vocabulario y roles del entorno OT |
| 4 | Protocolos (Modbus, DNP3, S7) | Inseguros por diseño |
| 5 | Enumeración segura | Cómo mirar sin romper procesos |
| 6 | Casos: Stuxnet, TRITON, Ukraine | Impacto real demostrado |
| 7 | IEC 62443 y SP 800-82 | Marcos de defensa OT |
| 8 | Caso de noviembre de 2026: controladores de refrigeración expuestos | Consignas, desescarches y pérdida de visibilidad en la cadena de frío |

## 🧠 Explicación en profundidad

### En OT, la seguridad protege un proceso físico

OT mide o cambia el mundo: PLC ejecuta lógica, HMI presenta estado, estaciones de ingeniería modifican programas y sistemas de seguridad llevan el proceso a condición segura. La consecuencia puede ser indisponibilidad, daño ambiental o riesgo humano. NIST SP 800-82 Rev. 3 exige considerar rendimiento, confiabilidad y seguridad funcional; copiar un control IT sin evaluar el proceso puede aumentar riesgo.

```mermaid
flowchart TD
  E["Empresa / IT"] --> DMZ["DMZ industrial<br/>servicios intermediarios"]
  DMZ --> SCADA["Supervisión<br/>SCADA/HMI"]
  SCADA --> PLC["Control<br/>PLC/RTU"]
  PLC --> PROC["Proceso físico"]
  SIS["Sistema instrumentado<br/>de seguridad"] --> PROC
  ENG["Estación de ingeniería"] --> PLC
```

Zonas y conductos agrupan activos por función y riesgo y controlan flujos necesarios. El modelo Purdue es una referencia, no una topología obligatoria ni un firewall por nivel. Inventario y diagramas se validan con ingeniería. La monitorización comienza pasiva; escanear o enviar paquetes desconocidos puede alterar dispositivos legados.

Protocolos como Modbus/TCP fueron diseñados sin autenticación en muchos despliegues. Encapsular, segmentar y restringir comandos reduce exposición, pero el control también necesita identidad de operadores, backups de lógica, gestión de cambios y recuperación ensayada. Disponibilidad no significa «nunca parchear»: implica planificar ventana, compatibilidad y rollback.

### Caso razonado: regla de firewall aparentemente segura

Una regla permite todo desde la estación de ingeniería porque «es de confianza». Su cuenta comprometida puede modificar múltiples PLC. El equipo limita destino, función y ventana, usa jump host con MFA, registra cambios y verifica backup. La segmentación reduce caminos; no convierte el endpoint privilegiado en confiable por ubicación.

<!-- noviembre-2026-273 -->
### Caso real de noviembre de 2026: refrigeración y cadena de frío

Es un ejemplo de OT cercano: el proceso físico es la temperatura de una cámara, y el daño es mercancía perdida o un riesgo sanitario.

**Qué está documentado.** El 12 de octubre, CERT-FR alertó de **numerosos compromisos** de controladores de refrigeración a distancia (Danfoss AK-SC y AK-SM, Copeland XWEB y Dixell XWEB) con interfaces de gestión **expuestas a Internet**; cerró la alerta el 1 de diciembre aclarando que eso no significa el fin de la amenaza. El 5 de noviembre, CISA, FBI, HHS, USDA y DOT publicaron una nota conjunta: actores que pueden aprovechar elusión de autenticación, inyección de código o configuraciones débiles para **alterar consignas, forzar ciclos continuos de calentamiento y desescarche** y provocar **pérdida de visibilidad** de la temperatura.

El 25 de noviembre entraron a KEV tres CVE de Danfoss AK-SM: `CVE-2023-25914` (lectura de archivos del sistema; el registro la da como autenticada y el investigador Synacktiv, como no autenticada), `CVE-2023-25915` (ejecución de órdenes, autenticada) y `CVE-2025-41450` (elusión de autenticación con privilegios, anterior a la versión 4.2).

**Qué no está documentado:** ninguna de las fuentes oficiales consultadas afirma que esos CVE fueran el vector de los compromisos europeos. Coinciden en producto y en fechas; eso es una **hipótesis**, no una atribución. Para defender no hace falta resolverla: hay que sacar el equipo de Internet **y** actualizarlo.

**Aplicado al método de esta clase:**

| Medida de las fuentes | En términos de zonas y conductos | Cuidado operativo |
|---|---|---|
| Quitar la exposición pública | ningún conducto directo Internet → controlador | coordinar antes con el mantenedor externo: puede perder su acceso y su monitorización |
| Acceso remoto por VPN o red protegida | conducto autenticado y registrado | el filtrado por IP del mantenedor es solo un apaño de emergencia |
| Cambiar credenciales por defecto, MFA donde se pueda | identidad en el conducto | si el equipo no admite MFA, se pone delante |
| Actualizar firmware y retirar equipos sin soporte | reducir defectos conocidos | un restablecimiento de fábrica no basta si el equipo sigue expuesto y sin soporte |
| Definir rangos admisibles de consigna y alertar desviaciones | vigilar el **proceso**, no solo la red | los límites los fija quien conoce el producto almacenado |
| Registrar; si el equipo no puede, capturar el tráfico | evidencia | |

**Si hubo compromiso:** además de aislar, revisar **toda** la configuración, incluida la programación de desescarches (puede quedar alterada sin que nada «falle»), antes de volver a servicio.

**Práctica.** `cadena_frio.py` del [laboratorio](../../../labs/noviembre-2026-casos-reales/README.md) genera un día de telemetría sintética de dos cámaras y aplica cuatro reglas (consigna fuera de rango, origen no autorizado, exceso de desescarches y hueco de lecturas). No habla ningún protocolo industrial ni se conecta a nada.

**Fichas técnicas completas:** [CVE-2023-25914](../../../docs/casos-reales/2026-11/cve/CVE-2023-25914.md) · [CVE-2023-25915](../../../docs/casos-reales/2026-11/cve/CVE-2023-25915.md) · [CVE-2025-41450](../../../docs/casos-reales/2026-11/cve/CVE-2025-41450.md).

## 📔 Glosario operativo

| Término | Definición útil |
|---|---|
| PLC | Controlador que ejecuta lógica sobre entradas y salidas. |
| HMI | Interfaz para observar y operar el proceso. |
| Zona/conducto | Agrupación y comunicación controlada según riesgo y función. |
| SIS | Sistema independiente destinado a llevar el proceso a estado seguro. |
| Passive monitoring | Observación sin generar sondeo hacia activos OT. |
| Desescarche (defrost) | Ciclo que calienta el evaporador para retirar hielo; forzado de forma continua, eleva la temperatura de la cámara. |

## ✅ Criterio de dominio

El alumno domina OT cuando relaciona activo con consecuencia física, propone zonas y flujos necesarios, prioriza descubrimiento pasivo y diseña cambio, backup y recuperación con participación de ingeniería.

## 📖 Definiciones y características

- **SCADA:** sistema de supervisión y adquisición de datos que monitoriza y controla procesos distribuidos. Característica: prioriza disponibilidad y tiempo real.
- **PLC (Controlador Lógico Programable):** dispositivo que ejecuta la lógica de control de un proceso físico. Característica: acepta comandos de escritura sin autenticar en muchos protocolos.
- **Modelo Purdue:** arquitectura de referencia por niveles (0 proceso físico a 5 red corporativa). Característica: guía la segmentación entre OT y TI.
- **Modbus/TCP tradicional:** protocolo industrial simple que no incorpora autenticación ni cifrado en su forma base. Característica: el acceso de red y controles externos determinan quién puede intentar funciones; existen perfiles y arquitecturas seguras que deben evaluarse por despliegue.
- **DNP3:** protocolo común en servicios eléctricos/agua. Característica: más rico que Modbus pero también inseguro sin Secure Authentication.
- **Zona desmilitarizada industrial (iDMZ):** capa intermedia entre TI y OT. Característica: control de flujo estricto entre niveles Purdue.

## 🧰 Herramientas y preparación

- **Simuladores:** Conpot (honeypot ICS), GRFICS (planta virtual), OpenPLC, ModbusPal, PLC de práctica propio.
- **Wireshark** con disectores Modbus/DNP3, **nmap** con scripts NSE ICS (solo contra simuladores), **pymodbus**.

```bash
# SOLO contra tu simulador/laboratorio
nmap -Pn -p 502 --script modbus-discover <ip_simulador>     # enumerar Modbus
python3 -c "from pymodbus.client import ModbusTcpClient as C;\
c=C('127.0.0.1',port=502);print(c.read_holding_registers(0,10).registers)"
# Captura y análisis
wireshark -k -i lo -f "tcp port 502"
```

## 🧪 Laboratorio guiado

1. **Levanta el laboratorio:** despliega OpenPLC/GRFICS o Conpot en una red aislada.
2. **Dibuja el modelo Purdue** del entorno simulado: ubica proceso, PLC, HMI y red.
3. **Enumera de forma segura:** con nmap contra el **simulador**, identifica el puerto 502 y usa `modbus-discover`.
4. **Analiza el protocolo:** captura tráfico Modbus en Wireshark y descompón funciones (read/write coils, holding registers).
5. **Interactúa con el PLC:** con pymodbus lee registros y, en tu simulador, escribe un valor observando el efecto en la HMI/proceso simulado.
6. **Estudia casos reales:** analiza cómo Stuxnet, la red eléctrica de Ucrania y TRITON comprometieron OT y qué controles habrían ayudado.
7. **Propón defensas:** segmentación Purdue/iDMZ, monitorización pasiva, allowlisting, IEC 62443 zonas y conductos.

## ✍️ Ejercicios

1. Explica tres diferencias de prioridades entre seguridad TI y OT.
2. Sitúa PLC, HMI, historiador y firewall en los niveles del modelo Purdue.
3. Enumera un PLC Modbus simulado y lista sus registros.
4. Descompón una transacción Modbus capturada indicando función y datos.
5. Escribe un registro en tu simulador y describe el impacto en el proceso.
6. Resume un incidente ICS real y los controles IEC 62443 que lo habrían mitigado.
7. Noviembre de 2026. (a) Ejecuta `cadena_frio.py` y ordena las cuatro alertas por la que llega antes. (b) ¿Qué ataque no detectaría ninguna? (c) Redacta qué dirías a un supermercado cuyo instalador pide mantener el puerto web abierto «porque lo necesita». *Solución razonada:* (a) primero consigna y origen (minuto 600), después el exceso de desescarches y por último el hueco de lecturas: vigilar cambios es más temprano que vigilar efectos. (b) cambios dentro del rango admisible hechos desde la estación autorizada comprometida, o lecturas falseadas por el propio controlador; haría falta un sensor independiente. (c) que el acceso es necesario pero no tiene por qué ser público: VPN con credenciales propias del instalador, registro de sesiones y cierre del puerto; como transición breve, filtrado por su IP.

## 📝 Reto verificable

Sobre un PLC **simulado** propio, demuestra la ausencia de autenticación de Modbus: lee y modifica un holding register y observa el cambio reflejado en la HMI/proceso simulado. **Criterio de aceptación:** documentas la transacción Modbus (función, dirección, valor) con evidencia de captura, y propones al menos dos controles concretos de segmentación/monitorización que reducirían el riesgo en un entorno real.

## ⚠️ Errores comunes

| Síntoma / mensaje | Causa y cómo arreglar |
|-------------------|-----------------------|
| Escaneo detiene el proceso | Nunca escanees producción; usa solo simuladores y escaneo pasivo real |
| Wireshark no descompone Modbus | Puerto no estándar; fuerza el disector "Decode As" TCP/502 |
| pymodbus no conecta | Firewall/segmentación o IP/puerto erróneos; verifica el simulador |
| Registros vacíos | Dirección/función incorrecta; revisa el mapa de memoria del PLC |
| Confundir coils y registers | Tipos de datos distintos; consulta la especificación Modbus |

## ❓ Preguntas frecuentes

**❓ ¿Por qué no puedo escanear un ICS como una red TI normal?**
Porque muchos dispositivos OT son frágiles: un escaneo agresivo puede colgar un PLC y detener un proceso físico con consecuencias graves. En OT se prioriza el análisis pasivo.

**❓ ¿Por qué los protocolos industriales no tienen cifrado?**
Se diseñaron hace décadas para redes aisladas y deterministas, priorizando latencia y fiabilidad. La convergencia TI/OT los expuso sin que su diseño evolucionara.

**❓ ¿Qué marco debo seguir para asegurar OT?**
IEC 62443 (zonas y conductos, niveles de seguridad SL) y NIST SP 800-82 son las referencias centrales para arquitectura y controles.

## 🔗 Referencias

- NIST SP 800-82 Rev. 3: <https://csrc.nist.gov/pubs/sp/800/82/r3/final>
- ISA/IEC 62443: <https://www.isa.org/standards-and-publications/isa-standards/isa-iec-62443-series-of-standards>
- MITRE ATT&CK for ICS: <https://attack.mitre.org/matrices/ics/>
- Conpot: <https://github.com/mushorg/conpot> · GRFICS: <https://github.com/Fortiphyd/GRFICSv2>
- CISA, FBI, HHS, USDA y DOT, *US Government Partners Urge Hardening Industrial Refrigeration and Cold Chain Monitoring Systems* (2026-11-05) — <https://www.ic3.gov/CSA/2026/261105.pdf> — actividad, efectos y mitigaciones.
- CERT-FR, CERTFR-2026-ALE-012 — <https://cert.cyber.gouv.fr/alerte/CERTFR-2026-ALE-012/> — equipos afectados, exposición y respuesta.
- CVE Program, registro `CVE-2025-41450` — <https://www.cve.org/CVERecord?id=CVE-2025-41450> — elusión de autenticación en Danfoss AK-SM.
- CVE Program, registro `CVE-2023-25914` — <https://www.cve.org/CVERecord?id=CVE-2023-25914> — lectura de archivos en Danfoss AK-SM.
- CVE Program, registro `CVE-2023-25915` — <https://www.cve.org/CVERecord?id=CVE-2023-25915> — ejecución de órdenes en Danfoss AK-SM.
- CISA, *Known Exploited Vulnerabilities Catalog* (versión 2026.11.30) — <https://www.cisa.gov/known-exploited-vulnerabilities-catalog> — fecha de incorporación y explotación observada.

## 📥 Material descargable

- 📄 [Guía en PDF](./clase-273-guia.pdf) — versión imprimible de esta clase.
- 🎞️ [Presentación (PPTX)](./clase-273-presentacion.pptx) — deck para proyectar en clase.

## ⬅️ Clase anterior

[Clase 272 — Auditoría WiFi avanzada: Evil Twin, PMKID y defensa](../272-ataques-wifi-avanzados-evil-twin-y-pmkid/README.md)

## ➡️ Siguiente clase

[Clase 274 — Seguridad automotriz y bus CAN](../274-seguridad-automotriz-y-bus-can/README.md)
