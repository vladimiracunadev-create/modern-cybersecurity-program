# Parte 13 — Seguridad móvil, IoT e inalámbrica

> [⬅️ Volver al programa](../../README.md) · [📚 Índice completo](../README.md) · [⏭️ Parte siguiente](../parte-14-grc-riesgo-y-cumplimiento/README.md)

**15 clases** · rango 261–275 · Android, iOS, firmware, hardware, SDR e ICS/SCADA

**Fuentes de referencia de esta parte:**

- *The Mobile Application Hacker's Handbook* — Dominic Chell, Tyrone Erasmus, Shaun Colley, Ollie Whitehouse (Wiley).
- *Practical IoT Hacking* — Fotios Chantzis, Ioannis Stais, Paulino Calderon, Evangelos Deirmentzoglou, Beau Woods (No Starch Press).
- *Hacking Exposed Wireless, 3rd Edition* — Joshua Wright, Johnny Cache (McGraw-Hill).
- OWASP Mobile Application Security (MASVS/MASTG) y OWASP Internet of Things Project.
- NIST SP 800-82 *Guide to Operational Technology (OT) Security* y ISA/IEC 62443.

---

## 🎯 ¿De qué trata esta parte?

Esta parte estudia sistemas donde software, hardware, radio y procesos físicos se encuentran: aplicaciones móviles, dispositivos conectados, vehículos, equipos médicos y OT. Lleva la evaluación más allá del navegador, pero evita una explicación única para dominios distintos. El alumno audita aplicaciones Android e iOS, analiza firmware, identifica interfaces de depuración sin dañar placas, interpreta capturas de radio propias y comprende cómo seguridad, disponibilidad y seguridad física condicionan OT y sistemas regulados.

El hilo conductor es que cada producto tiene una **superficie de ataque multicapa**: aplicación, comunicaciones, nube, firmware y hardware físico. Las marcas aparecen como ejemplos verificables, no como competencias aisladas: HackRF One enseña límites de un transceptor SDR; Proxmark3 y Flipper Zero permiten comparar instrumentación especializada y multiprotocolo; Bus Pirate, sondas y analizadores responden preguntas eléctricas distintas; WiFi Pineapple integra tareas que también pueden reproducirse con APs y adaptadores compatibles. El estudiante aprende a elegir por mecanismo y evidencia, no por catálogo.

Esta parte sirve a pentesters que quieren expandir su alcance, a ingenieros de producto que diseñan dispositivos conectados, a equipos de OT/ICS que heredaron infraestructura crítica insegura, y a investigadores de seguridad que quieren entrar en RE móvil o hardware hacking.

## 🧩 Problemas que resuelve

- Auditar aplicaciones móviles (Android/iOS) contra almacenamiento inseguro, comunicación débil y controles del lado del cliente evadibles.
- Instrumentar apps propias o autorizadas para evaluar qué propiedades dependen de controles locales, root/jailbreak detection o certificate pinning.
- Extraer, desempaquetar y analizar firmware de dispositivos embebidos en busca de credenciales, claves y binarios vulnerables.
- Identificar interfaces UART, JTAG/SWD y SPI en placas propias, medir niveles y obtener evidencia reproducible mediante técnicas no destructivas.
- Capturar y analizar tráfico inalámbrico no-WiFi (RFID/NFC, BLE, IEEE 802.15.4 y señales sub-GHz) con SDR, placas y lectores dedicados, declarando qué queda cifrado o fuera de captura.
- Diagnosticar interferencias mediante grabaciones, telemetría y simulación; los inhibidores se estudian sin adquirirlos, poseerlos ni emitir interferencias.
- Reproducir en un AP y clientes aislados capturas WPA2/PMKID y un Evil Twin inocuo, explicando límites, WPA3-SAE, PMF y validación de certificados sin afectar terceros ni recolectar credenciales.
- Evaluar riesgos en entornos donde un fallo de seguridad tiene consecuencias físicas: plantas industriales, vehículos y dispositivos médicos.

## 🎓 Resultados de aprendizaje

Al terminar la parte, el alumno podrá:

- Describir la arquitectura de seguridad de Android e iOS (sandbox, permisos, Keychain/Keystore, arranque seguro) y sus límites.
- Montar un entorno de pentest móvil con emuladores/dispositivos rooteados o con jailbreak y proxy interceptor.
- Realizar RE estático y dinámico de una app usando apktool, Ghidra/Hopper y Frida.
- Extraer firmware con `binwalk`/`dd` y analizar sistemas de archivos y binarios embebidos.
- Medir e instrumentar UART, JTAG/SWD y SPI de un dispositivo propio sin asumir voltajes, pinout ni acceso; aceptar lecturas solo cuando son reproducibles.
- Administrar herramientas de laboratorio —firmware, credenciales, configuración, evidencia y restauración— y controlar separadamente el riesgo que representan.
- Capturar una autenticación WiFi propia, verificar una lista sintética offline y montar un Evil Twin inocuo que permita evaluar perfiles, certificados y WIDS.
- Explicar el modelo Purdue, protocolos ICS (Modbus/DNP3), el bus CAN y los riesgos de dispositivos médicos conectados.
- Redactar hallazgos y recomendaciones alineados a OWASP MASVS, NIST SP 800-82 e IEC 62443.

## 🧱 Prerrequisitos

- Fundamentos de redes y TCP/IP (Parte 1) y de criptografía aplicada (Parte 2).
- Manejo de Linux y línea de comandos (Parte 0).
- Bases de pentest web y de aplicaciones (Partes 3–4): proxies interceptores y autorización.
- Nociones de explotación y RE (Parte 5) y análisis de malware (Parte 6) ayudan en RE móvil y firmware.

## 🗺️ Estructura temática

| Bloque | Clases | Enfoque |
|--------|--------|---------|
| Móvil Android | 261–262 | Arquitectura de seguridad y pentest de apps Android |
| Móvil iOS | 263–264 | Arquitectura de seguridad y pentest de apps iOS |
| RE móvil | 265 | Ingeniería inversa estática y dinámica de apps |
| IoT y firmware | 266–267 | Superficie de ataque IoT y hacking de firmware |
| Hardware y radio | 268–271 | Medición UART/JTAG/SPI, SDR e interferencia, RFID/NFC, BLE y 802.15.4 |
| Inalámbrica WiFi | 272 | Evil Twin inocuo, handshake/PMKID, WiFi Pineapple, detección y respuesta |
| OT y sistemas críticos | 273–275 | ICS/SCADA, automotriz/CAN y dispositivos médicos |

## 🧭 Recorrido pedagógico clase a clase

La progresión avanza desde plataformas con sandbox y APIs documentadas hacia sistemas con acceso físico, señales de radio y consecuencias sobre el mundo. Cada bloque reutiliza el método anterior —activos, fronteras, evidencia y límites—, pero cambia deliberadamente las condiciones de seguridad del laboratorio.

```mermaid
flowchart LR
  A["261–265<br/>plataformas y apps<br/>móviles"] --> B["266–268<br/>producto IoT,<br/>firmware y placa"]
  B --> C["269–272<br/>radio, proximidad,<br/>BLE y WiFi"]
  C --> D["273–275<br/>OT, vehículo<br/>y dispositivo médico"]
```

1. **[Clase 261 — Arquitectura Android](261-seguridad-de-android-arquitectura/README.md).** Explica UID, SELinux, Binder, permisos, Verified Boot y Keystore como capas con límites. La evidencia es un mapa de una solicitud entre componentes y la capa que realmente decide.
2. **[Clase 262 — Pentest Android](262-pentest-de-aplicaciones-android/README.md).** Convierte MASVS y MASTG en propiedades comprobables. Integra manifiesto, código, proxy e instrumentación y distingue un control local evadible de una autorización de servidor.
3. **[Clase 263 — Arquitectura iOS](263-seguridad-de-ios-arquitectura/README.md).** Relaciona cadena de arranque, firma, sandbox, entitlements, Data Protection y Keychain. El alumno decide protección según estado del dispositivo y necesidad de la aplicación.
4. **[Clase 264 — Pentest iOS](264-pentest-de-aplicaciones-ios/README.md).** Evalúa bundle, datos, comunicación, IPC y runtime en un dispositivo de laboratorio, indicando qué conclusiones dependen del jailbreak y qué backend está incluido en alcance.
5. **[Clase 265 — Ingeniería inversa móvil](265-ingenieria-inversa-de-aplicaciones-moviles/README.md).** Sigue DEX, ELF, Mach-O y bridges con análisis estático y dinámico. La salida es un modelo de comportamiento con incertidumbre, no una copia imaginaria del código fuente.
6. **[Clase 266 — Superficie IoT](266-seguridad-de-iot-panorama-y-superficie-de-ataque/README.md).** Amplía el objeto desde la placa al producto completo: app, cloud, identidad, actualización, soporte y efecto físico. Adapta las capacidades de NIST al riesgo concreto.
7. **[Clase 267 — Firmware](267-hacking-de-firmware/README.md).** Separa cabecera, bootloader, kernel, rootfs, firma y recuperación. El alumno conserva hashes y offsets, valida secretos en contexto y comprende firma, anti-rollback y límites de emulación.
8. **[Clase 268 — UART, JTAG/SWD y SPI](268-analisis-de-hardware-uart-jtag-y-spi/README.md).** Introduce el banco eléctrico seguro y separa multímetro, analizador lógico, Bus Pirate, sonda y programador. La evidencia es un pinout sustentado, una captura pasiva y, cuando el kit lo permite, dos lecturas coincidentes. ChipWhisperer aparece después como especialización en canales laterales con prerrequisitos explícitos.
9. **[Clase 269 — SDR e interferencias](269-radio-definida-por-software-sdr/README.md).** Explica la cadena RF–I/Q, capacidades concretas de HackRF One y diferencias con un receptor o instrumento calibrado. La práctica correlaciona archivos SigMF, AP, cliente y backhaul; distingue cobertura, congestión, avería e interferencia. Los jammers se tratan solo con simulación y normativa chilena vigente.
10. **[Clase 270 — RFID y NFC](270-ataques-a-rfid-y-nfc/README.md).** Distingue credencial, lector, controlador, backend y herramienta. Compara Proxmark3, Flipper Zero y PC/SC; separa UID, datos, autenticación, emulación y autorización, y valida controles con tarjetas y lector de mesa.
11. **[Clase 271 — Bluetooth y BLE](271-seguridad-de-bluetooth-y-ble/README.md).** Separa advertising, pairing/bonding, seguridad de enlace, GATT y autorización de aplicación. Compara HCI, captura aérea y trazas de placa, y extiende el método a Zigbee/Thread sin confundir protocolos que comparten IEEE 802.15.4.
12. **[Clase 272 — WiFi](272-ataques-wifi-avanzados-evil-twin-y-pmkid/README.md).** Explica handshake/PMKID, SAE, PMF, selección del cliente y cifrado por capas. WiFi Pineapple se administra por modelo y firmware dentro de un banco sin Internet; el Evil Twin no desautentica ni recopila credenciales y la evaluación exige detección, contención y restauración.
13. **[Clase 273 — ICS/SCADA](273-seguridad-de-sistemas-de-control-industrial-ics-scada/README.md).** Sitúa PLC, HMI, ingeniería y SIS alrededor de un proceso físico. El alumno diseña zonas y conductos, monitorización pasiva, backups y cambio seguro con participación operacional. Incluye los ataques a controladores de refrigeración de 2026 y separa lo atribuido de lo hipotético.
14. **[Clase 274 — Automoción y CAN](274-seguridad-automotriz-y-bus-can/README.md).** Enseña arbitraje, ausencia de identidad de emisor y papel del gateway. Toda inferencia e inyección ocurre sobre `vcan`/ICSim y no se traslada a vehículos reales.
15. **[Clase 275 — Dispositivos médicos](275-seguridad-de-dispositivos-medicos/README.md).** Cierra relacionando vulnerabilidad, daño clínico, TPLC, SBOM, parche y divulgación coordinada según la guía vigente de FDA, sin presentar su jurisdicción como norma mundial.

El proyecto integrador selecciona un producto ficticio y entrega arquitectura multicapa, modelo de amenazas, análisis de firmware de práctica, una captura o bus simulado, telemetría defensiva, control seleccionado, validación posterior y plan de respuesta. Quien no dispone de hardware trabaja con fotos, logs, PCAPNG, SigMF y trazas suministradas: puede demostrar interpretación y decisión, pero no se certifican conexión eléctrica, acoplamiento de antena, temporización física, alcance ni calidad de captura. La evaluación exige trazabilidad y seguridad del banco; ejecutar más comandos no compensa una conclusión sin contexto.

## 🔗 Referencias de la parte

- OWASP Mobile Application Security — <https://mas.owasp.org/>
- OWASP Internet of Things Project — <https://owasp.org/www-project-internet-of-things/>
- NIST SP 800-82 Rev. 3 — <https://csrc.nist.gov/pubs/sp/800/82/r3/final>
- Frida — <https://frida.re/> · MobSF — <https://github.com/MobSF/Mobile-Security-Framework-MobSF>
- Aircrack-ng — <https://www.aircrack-ng.org/> · hcxdumptool — <https://github.com/ZerBea/hcxdumptool>
- GNU Radio — <https://www.gnuradio.org/> · Proxmark3 — <https://github.com/RfidResearchGroup/proxmark3>
- HackRF One — <https://hackrf.readthedocs.io/en/stable/hackrf_one.html> · Flipper Zero — <https://docs.flipper.net/zero>
- ChipWhisperer — <https://chipwhisperer.readthedocs.io/en/latest/getting-started.html> · Bus Pirate — <https://docs.buspirate.com/>
- Bluetooth SIG — <https://www.bluetooth.com/specifications/specs/> · Thread Group — <https://threadgroup.org/What-is-Thread/Overview>
- SUBTEL — <https://www.subtel.gob.cl/> · Ley Chile — <https://www.bcn.cl/leychile/navegar?idNorma=29591>
- NIST IR 8259 Rev. 1 — <https://csrc.nist.gov/pubs/ir/8259/r1/final>
- FDA — *Cybersecurity in Medical Devices* (guía final vigente). <https://www.fda.gov/regulatory-information/search-fda-guidance-documents/cybersecurity-medical-devices-quality-management-system-considerations-and-content-premarket>

> ⚠️ **Nota ética:** todo el contenido de doble uso se practica **solo** en dispositivos, redes y sistemas propios o autorizados por escrito, según el marco de la [Clase 025](../parte-0-fundamentos-y-prerrequisitos/025-etica-legalidad-alcance-y-divulgacion-responsable/README.md). Interceptar comunicaciones ajenas, clonar credenciales de terceros o manipular sistemas industriales/médicos en producción es ilegal y peligroso. La autorización sobre un activo no reemplaza la normativa del espectro; en Chile, los inhibidores quedan fuera del laboratorio.

## ▶️ Empezar

[Clase 261 — Seguridad de Android: arquitectura](261-seguridad-de-android-arquitectura/README.md)
