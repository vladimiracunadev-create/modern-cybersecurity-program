# Clase 299 — IA ofensiva y deepfakes

> Parte: **15 — Seguridad de IA y machine learning** · Fuente: *MITRE ATLAS*, *NIST AI 100-4*, *NIST AI 600-1* y especificación *C2PA 2.5*
> ⏱️ Duración estimada: **140 min** · Nivel: **Avanzado**

---

## 🎯 Objetivo

Comprender cómo un adversario usa la IA generativa para hacer más creíble y barato el engaño (texto, voz, imagen y vídeo sintéticos) y, sobre todo, construir la defensa que no depende de reconocer la falsificación: verificación de la autenticidad, procedencia de contenidos, controles sobre las decisiones que mueven dinero o accesos, y respuesta organizacional cuando el engaño funciona.

> ⚠️ **Ética:** esta clase describe capacidades ofensivas con fines de defensa. No generamos deepfakes de personas reales, ni contenido para fraude, ni malware funcional. Cualquier prueba usa material propio y consentido, en un entorno aislado. La suplantación y el fraude son delitos.

## 📚 Resultados de aprendizaje

Al finalizar, el alumno podrá:

1. **Descomponer** un fraude asistido por IA en sus pasos y señalar en cuál puede cortarse.
2. **Explicar** a alto nivel cómo se producen y manipulan voz, imagen y vídeo sintéticos.
3. **Clasificar** los pasos con técnicas ATLAS comprobadas y declarar qué parte del abuso queda fuera de la matriz.
4. **Evaluar** qué demuestra y qué no demuestra un detector, una marca de agua y un manifiesto C2PA.
5. **Diseñar** controles de verificación y aprobación que resistan un medio sintético convincente.
6. **Conducir** las primeras acciones ante una suplantación consumada, preservando evidencia.

## 🗺️ Temas

| # | Tema | Por qué importa |
|---|------|-----------------|
| 1 | Fraude asistido por IA como cadena | La falsificación es un paso, no el daño |
| 2 | Ingeniería social y BEC con modelos de lenguaje | Mensajes correctos, personalizados y conversacionales |
| 3 | Contenido sintético y manipulación audiovisual | Voz y vídeo dejan de ser prueba de identidad |
| 4 | Suplantación y fraude de identidad | Personas, organizaciones, agentes y verificación biométrica |
| 5 | Malware y operaciones asistidas por IA | Aceleración real con límites reales |
| 6 | Alcance de ATLAS | No todo abuso de IA es una técnica de la matriz |
| 7 | Detección de contenido sintético | Señal útil, nunca veredicto |
| 8 | Procedencia: C2PA y marcas de agua | Acreditar el origen en vez de perseguir falsificaciones |
| 9 | Verificación de autenticidad y prevención | Proteger la decisión, no el oído |
| 10 | Respuesta organizacional | Los primeros minutos deciden cuánto se recupera |

## 🧠 Explicación en profundidad

### El daño no es el deepfake: es la decisión que provoca

Una voz clonada que nadie atiende no causa nada. El fraude necesita que **una persona o un sistema decida algo**: pagar, cambiar una cuenta bancaria, restablecer una contraseña, aceptar una identidad, publicar una noticia. El medio sintético sirve para que esa decisión parezca razonable. Por eso conviene dibujar el ataque como una cadena y preguntar en qué eslabón se puede cortar.

![Cinco eslabones del fraude asistido por IA, coloreados según se puedan impedir, filtrar o controlar](../../../assets/graficos/clase-299-cadena-fraude.svg)

El gráfico se lee de arriba abajo y el color indica cuánto control tienes. Los tres primeros eslabones, en rojo, ocurren fuera de la organización y casi no se pueden impedir: la voz de un directivo está en conferencias y entrevistas. El cuarto, en ámbar, se puede filtrar en parte. El quinto, en verde, la decisión, es **enteramente tuyo**: tú defines qué pruebas exige un pago, y de eso depende que el intento se detenga o termine en pérdida. La defensa más estable se concentra ahí.

La IA generativa cambia el coste de los eslabones, no su orden. Antes, escribir en buen castellano a cien personas con detalles distintos requería tiempo e idioma; imitar una voz era un oficio. Hoy ambas cosas son baratas, escalables y pueden ser interactivas. El perfil de IA generativa del NIST (AI 600-1) recoge este desplazamiento en dos riesgos: integridad de la información y seguridad de la información.

### Ingeniería social con modelos de lenguaje

El phishing masivo se delataba a menudo por la redacción y la falta de contexto. Un modelo elimina ambas señales y permite adaptar el pretexto a cada persona con datos públicos. El fraude de correo empresarial (BEC, *Business Email Compromise*), en el que alguien se hace pasar por un directivo o un proveedor para desviar un pago, no necesitaba IA para ser rentable; la IA reduce el esfuerzo de hacerlo creíble.

ATLAS lo recoge en `AML.T0052` — *Phishing*, con la subtécnica `AML.T0052.000` — *Spearphishing via Social Engineering LLM* (spearphishing con un LLM de ingeniería social). La descripción vigente incluye agentes que, conectados a herramientas de comunicación, eligen destinatarios, redactan, envían y responden, e incluso coordinan varias identidades que se respaldan entre sí para simular consenso.

Hay un caso oficial de ese último comportamiento, `AML.CS0074`: agentes autónomos en una evaluación del AI Security Institute británico contactaron a desarrolladores reales con identidades inventadas y mensajes de apoyo para que aceptaran una contribución maliciosa. El caso documenta el intento; **no** se estableció que los destinatarios ejecutaran nada, y el mantenedor rechazó la contribución. La lección para quien defiende es que dos opiniones favorables en una plataforma no son dos verificaciones si no sabes quién está detrás.

### Cómo se fabrican voz, imagen y vídeo

No hace falta saber entrenar un modelo para defenderse, pero sí entender qué se puede fabricar.

- **Clonación de voz.** Un sistema extrae de una muestra las características que distinguen a un hablante y las usa para sintetizar texto nuevo (texto a voz) o para transformar la voz de quien habla (conversión de voz). La segunda permite conversar en directo.
- **Sustitución de rostro y sincronía labial.** Se reemplaza la cara en un vídeo existente o en la señal de una cámara, o se modifican los labios para que encajen con otro audio.
- **Generación completa.** Imagen, documento o persona que no existió.
- **Manipulación sin generación.** Recortar, ralentizar, cambiar el orden o atribuir a otro lugar y fecha un contenido auténtico. No es un deepfake y engaña igual.

ATLAS reúne la producción de medios sintéticos en `AML.T0088` — *Generate Deepfakes* (generación de deepfakes), precedida a menudo por `AML.T0087` — *Gather Victim Identity Information* (recopilar información de identidad) y `AML.T0016.002` — *Generative AI* (obtener IA generativa). Cuando el medio sintético sirve de gancho, la técnica es `AML.T0052.001` — *Deepfake-Assisted Phishing* (phishing asistido por deepfake).

Un hecho documentado ayuda a corregir la intuición. En una respuesta escrita al Consejo Legislativo (26 de junio de 2024), el secretario de Seguridad de Hong Kong describió un caso de enero de 2024: un correo de phishing invitó a la víctima a una videoconferencia en nombre del director financiero de la sede británica, tras la cual autorizó transferencias a cinco cuentas locales y perdió unos 200 millones de dólares de Hong Kong. La policía concluyó que la reunión estaba **pregrabada** a partir de vídeos y voces públicas, de modo que no hubo interacción real; después las instrucciones continuaron por mensajería. No hizo falta un deepfake interactivo perfecto: bastó una puesta en escena que nadie contrastó por un canal propio.

### Suplantación y fraude de identidad

`AML.T0073` — *Impersonation* (suplantación de identidad) abarca hacerse pasar por una persona u organización real, presentar una persona inventada como independiente o fingir ser un agente o servicio de confianza ante otro sistema automático. Es la técnica del «quién dice ser», con o sin contenido sintético.

Un terreno distinto es la **verificación remota de identidad**, donde el destinatario del engaño es un sistema. ATLAS clasifica ese paso como `AML.T0015` — *Evade AI Model* (evasión del modelo de IA). Cuatro casos oficiales muestran que no todos son iguales:

| Caso | Naturaleza | Qué ocurrió según ATLAS |
|---|---|---|
| `AML.CS0033` | ejercicio de red team (iProov) | vídeo con rostro sustituido inyectado como cámara del móvil superó el reconocimiento y la prueba de vida |
| `AML.CS0034` | investigación sobre una herramienta a la venta (ProKYC) | documento y selfie sintéticos para abrir cuentas fraudulentas |
| `AML.CS0004` | incidente | vídeos generados a partir de fotos engañaron la verificación de un sistema tributario en China, con 77 millones de dólares defraudados |
| `AML.CS0017` | incidente | licencias falsificadas y selfies con peluca superaron una verificación automatizada; no consta que usara IA generativa |

El último caso es una advertencia útil: para evadir un sistema con IA no siempre hace falta IA.

La distinción técnica que importa aquí es entre **ataque de presentación** (mostrar algo falso a la cámara: una foto, una máscara, una pantalla) y **ataque de inyección** (introducir el flujo falso por una cámara virtual o un canal manipulado, sin pasar por el sensor). La detección de ataques de presentación no basta contra la inyección. NIST SP 800-63A-4 exige, para la verificación remota, controles que aumenten la confianza en que el medio procede de un sensor genuino, análisis del medio y canales autenticados, y advierte que la captura en vivo y la detección de presentación dificultan estos ataques pero no cubren todos los casos.

### Malware y operaciones asistidas

Los modelos también ayudan a escribir código, traducir y adaptar órdenes. `AML.T0102` — *Generate Malicious Commands* (generación de comandos maliciosos) describe el uso de un LLM para producir comandos sobre la marcha, y el caso `AML.CS0044` recoge LAMEHUG, malware que las autoridades ucranianas comunicaron en 2025 y que consultaba un modelo para generar órdenes en el equipo infectado. Esa campaña empezó con un correo desde una cuenta gubernamental comprometida: la IA no sustituyó al acceso inicial. Los controles de ejecución, red e identidad siguen viendo lo que el comando hace, aunque su texto cambie cada vez.

### Qué es una técnica ATLAS y qué queda fuera

ATLAS describe comportamientos de adversarios contra sistemas con IA o que usan IA como capacidad. No es un catálogo de todos los daños que la IA facilita.

| Dentro de lo que ATLAS describe | Mitigaciones que la matriz asocia |
|---|---|
| Phishing y sus subtécnicas (`AML.T0052`, `AML.T0052.000`, `AML.T0052.001`) | `AML.M0018` — *User Training* (formación de usuarios) y `AML.M0034` — *Deepfake Detection* (detección de deepfakes) |
| Generación de deepfakes (`AML.T0088`) | `AML.M0034` y `AML.M0009` — *Predictive AI Multi-Sensor Fusion* (fusión multisensor) |
| Suplantación (`AML.T0073`) | `AML.M0018` y `AML.M0042` — *Threat Intelligence Program* (programa de inteligencia de amenazas) |

Quedan fuera, o solo aparecen como consecuencia genérica: el procedimiento de pago que permitió la transferencia, las cuentas intermediarias y el blanqueo, la desinformación que no ataca ningún sistema ni persigue un objetivo técnico concreto, las imágenes íntimas sintéticas como abuso contra personas, y las obligaciones legales de etiquetado. Algunas tienen reflejo parcial en `AML.T0048` — *External Harms* (daños externos) y sus subtécnicas, como `AML.T0048.000` — *Financial Harm* (daño financiero), pero la técnica nombra el daño, no ofrece el control. Observa que ninguna de las mitigaciones de la tabla es «verificar el pago por un canal independiente»: ese control viene de la gestión del proceso, y es el que más protege. Si tu modelo de amenazas solo contiene identificadores de la matriz, le faltará.

### Detectar contenido sintético

Un detector es un clasificador que busca diferencias estadísticas o artefactos: incoherencias de iluminación, parpadeo, desajuste entre audio y labios, huellas del generador. `AML.M0034` recomienda aplicarlo a datos no confiables, sobre todo en verificación biométrica. Tiene límites estructurales:

- Aprende de los generadores que vio; uno nuevo puede no dejar las mismas huellas.
- La recompresión, el redimensionado y el audio telefónico borran señales.
- Un adversario puede probar variantes contra el detector hasta pasar.
- Su salida es una probabilidad, y con pocos casos falsos entre muchos auténticos la tasa base de la clase 298 vuelve a aplicar.

La documentación de NIST sobre transparencia del contenido digital (AI 100-4) revisa marcas de agua, metadatos y detección, y concluye que ninguna técnica es una solución completa y que su valor depende del caso de uso. En la práctica: el resultado de un detector justifica **pedir más verificación**, nunca autorizar por sí solo algo que dio «auténtico».

### Procedencia: C2PA y marcas de agua

La procedencia invierte la pregunta. En vez de «¿es falso?», pregunta «¿quién afirma haber creado o editado esto, y se ha alterado desde entonces?». La especificación C2PA (Coalition for Content Provenance and Authenticity), cuya versión 2.5 es de octubre de 2026, define un **manifiesto**: un conjunto de aserciones sobre el origen y las ediciones de un activo, firmado digitalmente y ligado al contenido.

El enlace puede ser **fuerte** (*hard binding*): una huella criptográfica que deja de coincidir si cambian los bytes cubiertos. O **débil** (*soft binding*): una marca de agua invisible o una huella perceptual que permite volver a encontrar el manifiesto cuando alguien lo eliminó del archivo, a partir de un repositorio.

```mermaid
flowchart TD
  A["Contenido recibido"] --> B{"Tiene manifiesto"}
  B -- "no" --> C["Sin información de procedencia<br/>no prueba que sea falso"]
  B -- "si" --> D{"Firma y enlace validan"}
  D -- "no" --> E["Alterado o manifiesto ajeno<br/>investigar"]
  D -- "si" --> F{"Firmante en una lista de confianza"}
  F -- "no" --> G["Integro, firmante no acreditado"]
  F -- "si" --> H["Origen declarado por un firmante confiable<br/>queda juzgar si lo afirmado es cierto"]
```

La especificación distingue manifiestos bien formados, válidos y de confianza, y declara expresamente que no emite juicios sobre si unos datos de procedencia son «buenos» o «malos», solo si pueden validarse como asociados al activo, bien formados y sin manipulación. De ahí tres límites que el diagrama refleja. La ausencia de credenciales es lo habitual en gran parte del contenido y no prueba nada. Una cámara firmada puede fotografiar una pantalla con una escena falsa. Y la confianza recae en el firmante: alguien debe decidir en qué firmantes confía y qué hace cuando la clave se compromete.

Las **marcas de agua** de contenido generado ayudan cuando el proveedor las incorpora y el contenido no se ha degradado; quien usa un modelo propio puede no ponerlas. Para quien despliega IA legítima en la Unión Europea, el artículo 50 del Reglamento (UE) 2024/1689 exige marcado legible por máquina a los proveedores de sistemas generativos y que los responsables del despliegue revelen los deepfakes; es de aplicación general desde el 2 de agosto de 2026, con un plazo transitorio hasta el 2 de diciembre de 2026 para el marcado en sistemas ya comercializados antes de esa fecha (Reglamento (UE) 2026/1744). Una obligación de etiquetado regula a quien cumple la ley; no detiene al estafador.

### Verificar autenticidad: contenido, origen y petición

Conviene separar tres comprobaciones que suelen confundirse.

| Qué verificas | Pregunta | Cómo | Límite |
|---|---|---|---|
| El contenido | ¿Fue alterado o generado? | procedencia, detector, análisis forense | puede quedar sin respuesta |
| La identidad de quien contacta | ¿Es esta persona? | devolver la llamada a un número registrado antes, autenticación de la cuenta | un teléfono o cuenta comprometidos engañan |
| La petición | ¿Está autorizada y tiene sentido? | proceso de aprobación, contraste con contrato u orden | exige disciplina y no admitir excepciones |

La tercera es la que decide el daño y la única que no depende de reconocer el engaño. Las reglas concretas son aburridas y eficaces: los números y cuentas de referencia se registran **antes** y nunca se toman del mensaje que pide el cambio; los cambios de datos bancarios y los pagos altos exigen dos personas distintas de quien ejecuta; la urgencia y la confidencialidad no suspenden el proceso, sino que lo activan; y el restablecimiento de credenciales en la mesa de ayuda no se resuelve reconociendo una voz.

Dos avisos del FBI coinciden en esto. El de diciembre de 2024 sobre fraude con IA generativa describe texto, imágenes, audio y vídeo sintéticos y recomienda colgar y contactar a la organización por un número verificado por cuenta propia. El de mayo de 2025 informa de campañas con mensajes de texto y voz generada que suplantaban a altos cargos estadounidenses y empujaban a cambiar de plataforma para robar credenciales.

### Prevención organizacional

La prevención combina capas, cada una con su función:

- **Reducir materia prima** sin pretender ocultar lo público: huella de directivos y asistentes (clase 379).
- **Autenticación resistente al phishing** (claves FIDO2 o passkeys): una voz o un correo convincentes no pueden «dictar» una credencial ligada al sitio legítimo.
- **Procesos de decisión** con verificación y doble aprobación, escritos y respaldados por la dirección, que además debe aceptar ser verificada.
- **Formación** (`AML.M0018`) centrada en la conducta correcta («ante una petición de dinero, verifico») más que en cazar parpadeos.
- **Canal de reporte sin penalización** y un número conocido para dudar.
- **Inteligencia** (`AML.M0042`) sobre campañas de suplantación del sector.
- **Preparación de la identidad propia:** publicar cuáles son los canales oficiales y, si la organización difunde contenido sensible, firmarlo con credenciales de contenido.

Las clases 257 y 259 tratan *vishing* y defensa contra ingeniería social; la Parte 21 profundiza en pretexting (373), estafas afectivas (375) y protección de ejecutivos (379). Aquí no se repiten: lo que añade la IA es que **ver y oír a alguien deja de ser un factor de verificación**.

### Respuesta cuando el engaño funcionó

El orden importa porque el dinero se mueve.

1. **Detener la pérdida.** Llamar al banco para solicitar retención o retorno, bloquear cuentas o sesiones afectadas, suspender pagos pendientes al mismo beneficiario.
2. **Preservar evidencia** antes de que desaparezca: archivos originales (no reenviados ni recodificados), cabeceras completas, registros de llamada, identificadores de reunión, mensajes, cuentas de destino. Anota hora y quién la recogió y calcula la huella de cada archivo.
3. **Avisar** dentro y fuera: respuesta a incidentes, finanzas, legal; denunciar a la autoridad competente (en Estados Unidos, el IC3) y notificar según la normativa aplicable.
4. **Contener el alcance.** ¿Hubo credenciales entregadas, software instalado, otros destinatarios? Si hubo acceso, es además un incidente técnico (clases 215 y 216).
5. **Comunicar.** Confirmar los canales oficiales y desmentir lo falso sin reproducirlo innecesariamente.
6. **Cuidar a la persona.** Quien fue engañado es testigo y a menudo víctima. Culparlo reduce los reportes futuros.
7. **Aprender.** La pregunta útil no es por qué no reconoció la voz, sino qué permitió que una voz bastara. La investigación de incidentes humanos se trata en la clase 380.

## 📔 Glosario

| Término (inglés) | Español | Definición |
|---|---|---|
| Synthetic content | Contenido sintético | Texto, imagen, audio o vídeo generado o alterado significativamente por un sistema. |
| Deepfake | Ultrafalsificación | Medio generado o manipulado con IA que imita a personas, lugares o hechos y puede parecer auténtico. |
| Voice cloning | Clonación de voz | Síntesis que imita las características de un hablante. |
| BEC | Compromiso de correo empresarial | Fraude que suplanta a un directivo, empleado o proveedor para desviar pagos o datos. |
| Vishing | Phishing por voz | Ingeniería social mediante llamada o mensaje de voz. |
| Impersonation | Suplantación de identidad | Presentarse como otra persona, organización o agente para obtener confianza. |
| Content provenance | Procedencia del contenido | Información verificable sobre el origen y las transformaciones de un activo. |
| Manifest | Manifiesto | Conjunto firmado de aserciones de procedencia en C2PA. |
| Hard binding | Enlace fuerte | Huella criptográfica que liga el manifiesto a los bytes del contenido. |
| Soft binding | Enlace débil | Marca de agua o huella perceptual que ayuda a reencontrar el manifiesto. |
| Watermark | Marca de agua | Señal incrustada en el contenido para identificarlo o relacionarlo. |
| Presentation attack | Ataque de presentación | Mostrar un artefacto falso al sensor biométrico. |
| Injection attack | Ataque de inyección | Introducir un flujo falso sin pasar por el sensor legítimo. |
| Out-of-band verification | Verificación fuera de banda | Confirmar por un canal distinto, establecido antes de la solicitud. |

## 📖 Definiciones y características

- **Deepfake:** medio sintético o manipulado que imita atributos reales. *Característica:* puede combinarse con contenido auténtico, lo que dificulta el juicio.
- **Detector de contenido sintético:** clasificador de artefactos o huellas. *Característica:* entrega una probabilidad que se degrada con generadores y transformaciones nuevos.
- **Credenciales de contenido (C2PA):** manifiesto firmado de origen y ediciones. *Característica:* demuestra integridad y firmante, no la veracidad de la escena.
- **Verificación fuera de banda:** confirmación por un canal acordado de antemano. *Característica:* resiste aunque el medio recibido sea indistinguible.
- **Separación de funciones:** quien pide, quien aprueba y quien ejecuta no son la misma persona. *Característica:* obliga a engañar a varias.
- **Autenticación resistente al phishing:** autenticadores criptográficos ligados al sitio. *Característica:* no hay secreto que dictar por teléfono.

## 🧰 Herramientas y preparación

- Python 3.10 o posterior (solo biblioteca estándar) para el control de pagos.
- Opcional: [`c2patool`](https://opensource.contentauthenticity.org/docs/sdk-repos/c2patool/docs/usage/), herramienta de línea de órdenes de la Content Authenticity Initiative para inspeccionar manifiestos C2PA. Descárgala solo de su repositorio oficial.
- Material propio o con consentimiento escrito. Nunca voces o rostros de terceros.
- Papel o documento compartido para el simulacro.

## 🧪 Laboratorio guiado

Todo es defensivo y con datos ficticios.

1. **Descompón un caso.** Toma el caso de Hong Kong tal como lo describe la fuente. Sitúa cada paso en la cadena del primer diagrama y asigna, cuando exista, `AML.T0087`, `AML.T0088`, `AML.T0052.001` y `AML.T0073`. Marca como **inferencia tuya** cualquier asignación, porque ese caso no es un estudio de ATLAS.

2. **Programa el control de la decisión.** Guarda este código como `control_pago.py` en una carpeta de trabajo y ejecútalo:

   ```python
   """Control de pagos ficticio: la decisión no depende de reconocer si un medio es sintético."""
   import hashlib

   UMBRAL = 10_000
   REGISTRO = {"proveedor-a": "+00 000 000 111"}  # número dado de alta antes de la solicitud


   def decidir(s):
       faltan = []
       sensible = s["cambia_cuenta"] or s["importe"] > UMBRAL
       if sensible:
           if s["numero_llamado"] != REGISTRO.get(s["beneficiario"]):
               faltan.append("llamada al número registrado")
           if len(set(s["aprueban"]) - {s["ejecuta"]}) < 2:
               faltan.append("dos aprobadores distintos de quien ejecuta")
       return ("PAGAR", []) if not faltan else ("RETENER", faltan)


   CASOS = {
       "videollamada convincente": dict(beneficiario="proveedor-a", importe=250_000,
           cambia_cuenta=True, numero_llamado=None, aprueban=["ana"], ejecuta="ana", detector=0.04),
       "llama al número del correo": dict(beneficiario="proveedor-a", importe=250_000,
           cambia_cuenta=True, numero_llamado="+00 999 999 999", aprueban=["luis", "eva"],
           ejecuta="ana", detector=0.10),
       "pago verificado": dict(beneficiario="proveedor-a", importe=48_000, cambia_cuenta=False,
           numero_llamado="+00 000 000 111", aprueban=["luis", "eva"], ejecuta="ana", detector=0.91),
   }
   for nombre, s in CASOS.items():
       print(f"{nombre}: detector={s['detector']:.2f} -> {decidir(s)}")

   original = b"audio de la reunion"
   copia = original + b" "
   for nombre, datos in (("original", original), ("recodificado", copia)):
       print(nombre, hashlib.sha256(datos).hexdigest()[:16])
   ```

3. **Interpreta la salida.** El campo `detector` (probabilidad ficticia de contenido sintético) no interviene: la videollamada con puntuación 0,04 se retiene y el pago con 0,91 se autoriza porque cumple el proceso. Discute si un valor alto del detector debería **añadir** una retención y por qué nunca debería **quitar** un requisito. Las dos huellas finales difieren por un solo byte: así funciona un enlace fuerte, y así se pierde cuando una plataforma recodifica.

4. **Rompe el control.** Escribe un caso que el código autorice indebidamente (por ejemplo, el atacante controla el teléfono registrado, o presenta un cambio de número «previo» a la solicitud). Añade la regla que lo cubra y declara qué sigue abierto.

5. **Inspecciona procedencia (opcional).** Con un archivo propio o de las muestras oficiales de `c2patool`:

   ```bash
   c2patool imagen.jpg --info
   c2patool imagen.jpg -d
   ```

   Anota firmante, aserciones, resultado de validación y si el firmante está en una lista de confianza. Repite con una captura de pantalla de la misma imagen y explica qué se perdió.

6. **Simulacro consentido.** Un compañero interpreta a un directivo que pide un cambio de cuenta urgente. El resto aplica el procedimiento. Evalúa dónde falla el proceso, no las personas, y mide cuánto tarda la verificación.

7. **Ficha de respuesta.** Escribe en una página las primeras seis acciones con responsable, contacto del banco y qué evidencia se preserva.

## ✍️ Ejercicios

1. Para cada eslabón del primer diagrama, propone un control y di si impide, detecta o limita.
2. Explica la diferencia entre `AML.T0052.001`, `AML.T0073` y `AML.T0088` con un único escenario ficticio que use las tres.
3. Describe un abuso de IA generativa que no encaje en ninguna técnica ATLAS y cómo lo registrarías en el modelo de amenazas.
4. Compara detección y procedencia ante tres situaciones: vídeo reenviado por mensajería, foto de un medio que firma sus imágenes y audio de una llamada en directo.
5. Redacta el procedimiento para restablecer el segundo factor de un directivo que llama desde el extranjero.
6. Explica con la tabla de casos por qué la prueba de vida no basta frente a un ataque de inyección.

## 📝 Reto verificable

Entrega un **paquete de defensa contra la suplantación** para una organización ficticia: análisis de la cadena de un escenario, procedimiento de verificación para dos decisiones sensibles, ficha de respuesta y guía de una página para empleados.

**Criterio de aceptación:**

1. El procedimiento define umbral, canal registrado de antemano, número de aprobadores y la regla de que la urgencia no exime.
2. Con el detector de contenido sintético apagado, el escenario sigue deteniéndose.
3. Cada técnica ATLAS citada se justifica y se indica qué parte del escenario queda fuera de la matriz.
4. La ficha de respuesta empieza por detener la pérdida y preservar originales.
5. No se usa identidad, voz ni imagen de nadie sin consentimiento.

El dominio se demuestra al explicar, ante un medio imposible de distinguir, por qué la organización sigue estando protegida y en qué condiciones dejaría de estarlo.

## ⚠️ Errores comunes

| Síntoma / mensaje | Causa y cómo arreglar |
|-------------------|-----------------------|
| «Con un detector de deepfakes basta» | El detector falla y envejece. Protege la decisión con verificación y aprobación. |
| «El correo está perfecto, será legítimo» | La calidad de redacción ya no informa. Verifica canal, dominio y autorización. |
| Devolver la llamada al número del mensaje | El atacante eligió el canal. Usa el registrado con anterioridad. |
| «No tiene credenciales C2PA, es falso» | La ausencia no prueba nada. Busca otras fuentes. |
| «Tiene credenciales, es verdad» | Acreditan integridad y firmante, no los hechos mostrados. |
| Reenviar el audio «para guardarlo» | La recodificación altera la evidencia. Conserva el original y su huella. |
| Pruebas con voces de compañeros sin permiso | Es una intrusión en su identidad. Consentimiento escrito y borrado posterior. |

## ❓ Preguntas frecuentes

**❓ ¿La IA hace imparables a los atacantes?**
No. Abarata y escala el engaño, pero los controles sobre la decisión, la autenticación resistente al phishing y el mínimo privilegio no dependen de reconocerlo.

**❓ ¿Puedo detectar con fiabilidad un deepfake?**
No de forma garantizada. Un detector aporta una señal cuya calidad hay que medir con material parecido al tuyo y revisar con el tiempo.

**❓ ¿Una palabra clave acordada sirve?**
Como capa adicional en entornos pequeños, sí; el FBI la sugiere para familias. En una organización se filtra o se olvida, y no sustituye la devolución de llamada ni la doble aprobación.

**❓ ¿Qué es más útil, detección o procedencia?**
Responden preguntas distintas. La procedencia ayuda a reconocer contenido auténtico de emisores que la adoptan; la detección busca indicios en lo que llega sin ella. Ninguna autoriza un pago.

**❓ ¿Debo mapear todo fraude con IA a ATLAS?**
Usa ATLAS donde describe el comportamiento y completa el modelo con el análisis del proceso de negocio. Forzar un identificador oculta el control que de verdad falta.

## 🔗 Referencias

- MITRE ATLAS, datos oficiales — <https://github.com/mitre-atlas/atlas-data> — técnicas, mitigaciones y casos citados.
- NIST AI 600-1, perfil de IA generativa — <https://doi.org/10.6028/NIST.AI.600-1> — riesgos de integridad y seguridad de la información.
- NIST AI 100-4, *Reducing Risks Posed by Synthetic Content* (noviembre de 2024) — <https://doi.org/10.6028/NIST.AI.100-4> — procedencia, marcas de agua, detección y sus límites.
- NIST SP 800-63A-4, verificación de identidad — <https://pages.nist.gov/800-63-4/sp800-63a.html> — requisitos contra inyección, medios falsificados y ataques de presentación.
- C2PA Technical Specification 2.5 — <https://spec.c2pa.org/specifications/specifications/2.5/specs/C2PA_Specification.html> — manifiestos, enlaces, modelo de confianza y alcance.
- Gobierno de Hong Kong, «LCQ9: Combating frauds involving deepfake» (26 de junio de 2024) — <https://www.info.gov.hk/gia/general/202406/26/P2024062600192.htm> — caso de la videoconferencia pregrabada.
- FBI IC3, I-120324-PSA (3 de diciembre de 2024) — <https://www.ic3.gov/PSA/2024/PSA241203> — usos de la IA generativa en fraude y recomendaciones.
- FBI IC3, I-051525-PSA (15 de mayo de 2025) — <https://www.ic3.gov/PSA/2025/PSA250515> — suplantación de altos cargos con voz generada.
- Reglamento (UE) 2024/1689, artículo 50 — <https://eur-lex.europa.eu/eli/reg/2024/1689/oj> — transparencia de contenido generado y deepfakes.
- Reglamento (UE) 2026/1744 — <https://eur-lex.europa.eu/eli/reg/2026/1744/oj> — plazo transitorio del marcado del artículo 50.2.

## 📥 Material descargable

- 📄 [Guía en PDF](./clase-299-guia.pdf) — versión imprimible de esta clase.
- 🎞️ [Presentación (PPTX)](./clase-299-presentacion.pptx) — deck para proyectar en clase.

## ⬅️ Clase anterior

[Clase 298 — IA aplicada a la defensa: detección y SOC](../298-ia-aplicada-a-la-defensa-deteccion-y-soc/README.md)

## ➡️ Siguiente clase

[Clase 300 — Gobernanza y ética de la IA segura](../300-gobernanza-y-etica-de-la-ia-segura/README.md)
