# Clase 294 — Robo y extracción de modelos

> Parte: **15 — Seguridad de IA y machine learning** · Fuente: *Tramèr et al., "Stealing Machine Learning Models via Prediction APIs" (USENIX Security 2016)*
> ⏱️ Duración estimada: **110 min** · Nivel: **Intermedio**

---

## 🎯 Objetivo

Entender qué puede llevarse alguien de un sistema de IA —el archivo del modelo, su comportamiento o información sobre los datos con que aprendió— y por qué cada cosa exige defensas distintas. El alumno copiará un modelo propio a través de su interfaz, medirá la fidelidad de la copia, observará cuánto ayudan el redondeo y los cupos, probará una inferencia de pertenencia y diseñará la protección y la monitorización de una API de inferencia.

> ⚠️ **Ética:** todas las extracciones se hacen contra un modelo propio. Consultar APIs de terceros para copiar sus modelos o deducir sus datos puede violar sus condiciones de uso y la ley.

## 📚 Resultados de aprendizaje

Al finalizar, el alumno podrá:

1. **Distinguir** robo del artefacto, replicación del comportamiento, recuperación de internos y obtención de información de entrenamiento.
2. **Explicar** por qué las respuestas de una API son también un canal de salida de información.
3. **Medir** fidelidad y exactitud de una copia, y no confundirlas.
4. **Diferenciar** inferencia de pertenencia, inferencia de propiedades, inversión y extracción de datos memorizados.
5. **Describir** la garantía de la privacidad diferencial y lo que no cubre.
6. **Diseñar** autenticación, autorización, cupos, minimización de salidas y monitorización de consultas.
7. **Justificar** el compromiso entre utilidad, coste y protección, declarando el riesgo residual.

## 🗺️ Temas

| # | Tema | Por qué importa |
|---|------|-----------------|
| 1 | Qué se puede robar y por dónde | Define la defensa que corresponde |
| 2 | Robo del artefacto | Un modelo distribuido o mal protegido se copia entero |
| 3 | Extracción y replicación por la API | La copia se construye con respuestas |
| 4 | Fidelidad, exactitud y presupuesto de consultas | Cómo medir el daño |
| 5 | Inferencia de pertenencia y de propiedades | Fugas sin reconstruir ningún dato |
| 6 | Inversión y datos memorizados | Cuando el modelo devuelve información sensible |
| 7 | Privacidad diferencial y otras protecciones | Acotan la influencia de cada registro |
| 8 | Protección de la interfaz, cupos y accesos | Reducen señal, velocidad y anonimato |
| 9 | Monitorización de consultas | Una consulta aislada casi nunca delata |
| 10 | Marcas de agua, respuesta y límites | Atribuir no es impedir |

## 🧠 Explicación en profundidad

### Tres botines distintos

«Robar el modelo» agrupa cosas que conviene separar.

- **El artefacto:** el archivo con arquitectura y pesos.
- **El comportamiento:** la capacidad de responder como él, sin tener sus pesos.
- **Información sobre los datos:** quién estaba en el entrenamiento, cómo era el conjunto o fragmentos de su contenido.

Hay además un cuarto abuso que no se lleva nada pero cuesta dinero: usar tu servicio a tu costa.

![Tres columnas que comparan el robo del artefacto, la copia del comportamiento y la obtención de información sobre los datos, con su técnica y su defensa](../../../assets/graficos/clase-294-tres-botines.svg)

Compara las columnas fila a fila. La primera, en violeta, es un robo de ficheros y se defiende como tal. La roja y la azul pasan por la puerta principal: **cada respuesta legítima entrega algo de información**, y la cuestión es cuánta, a quién y a qué ritmo. Aunque comparten vía de salida, no comparten defensa: un cupo encarece la copia, pero no acota por sí mismo lo que las respuestas revelan sobre un registro concreto.

### Robo del artefacto

Si el atacante obtiene el archivo, no necesita consultar nada. En ATLAS el recorrido es descubrir artefactos (AML.T0007 *Discover AI Artifacts*), recogerlos (AML.T0035 *AI Artifact Collection*) y, si salen de la organización, AML.T0025 *Exfiltration via Cyber Means*. El resultado es AML.T0044 *Full AI Model Access*: caja blanca para fabricar evasiones sin que nadie vea nada.

Los modelos desplegados en dispositivos son especialmente accesibles. El ejercicio AML.CS0058 recuperó modelos de la aplicación Google Photos para Android: algunos estaban sin cifrar y otros se capturaron en memoria una vez descifrados. Cifrar en reposo (AML.M0012 *Encrypt Sensitive Information*) ayuda, pero el dispositivo tiene que descifrar para inferir. Si el modelo no debe copiarse, la medida fuerte es no entregarlo y servirlo desde el servidor (AML.M0017 *AI Model Distribution Methods*), además de controlar quién accede al registro interno (AML.M0005 *Control Access to AI Models and Data at Rest*) y qué se publica (AML.M0001 *Limit Model Artifact Release*).

### Extracción y replicación por la API

El atacante accede por AML.T0040 *AI Model Inference API Access*, o indirectamente por un producto que usa el modelo, AML.T0047 *AI-Enabled Product or Service*. Primero averigua qué devuelve la interfaz, AML.T0063 *Discover AI Model Outputs*: etiquetas, puntuaciones, *embeddings*, razonamientos. Luego recoge respuestas, AML.T0135 *Outputs from AI Models*. Cuando la respuesta de la API es el canal por el que la información sale, la técnica es AML.T0024 *Exfiltration via AI Inference API*. Las antiguas subtécnicas que colgaban de ella se retiraron en 2026: la información sobre datos de entrenamiento se cataloga hoy bajo AML.T0137, y la copia del comportamiento, bajo AML.T0005. No copies identificadores de material anterior.

Con las respuestas se entrena otro modelo: AML.T0005.001 *Replicate Behavior from Model Outputs* (replicar desde salidas del modelo). En modelos grandes se habla de **destilación**. ATLAS distingue además AML.T0005.000 *Replicate Behavior from Gathered AI Artifacts*, que aproxima el modelo a partir de artículos, datos o componentes sin consultarlo, y AML.T0005.002 *Adapt Existing Model to Replicate Behavior*, que ajusta un modelo ya existente.

**Por qué puede bastar con muy pocas consultas.** Una regresión logística devuelve `p = σ(w·x + b)`. Si la API entrega `p` con toda su precisión, se puede invertir la función:

```text
logit(p) = ln( p / (1 − p) ) = w·x + b
consulta x = 0            -> b
consulta x = vector e_i   -> w_i + b
```

Con `d` atributos bastan `d + 1` consultas. Tramèr y colaboradores (2016) estudiaron este y otros métodos contra servicios de predicción. Es el caso extremo: una red grande no se despeja así, y lo que se obtiene es una **aproximación** que depende del número y la calidad de las consultas, de lo que devuelva la API y de la capacidad del sustituto. Cuando lo que se persigue son datos internos (dimensiones, hiperparámetros, matrices o parámetros), ATLAS usa AML.T0144 *Recover AI Model Internals*, con madurez `Feasible`. También puede filtrar información la forma de responder, como tiempos o tamaños de paquetes: AML.T0150 *Analyze AI Side Channels*. El ejercicio AML.CS0080 reconstruyó parcialmente respuestas de asistentes a partir de la longitud de los fragmentos cifrados transmitidos en *streaming*.

El caso AML.CS0005 muestra la cadena completa como investigación sobre servicios de traducción comerciales: recogieron pares de frases, entrenaron un modelo que los imitaba y fabricaron en él entradas que **transfirieron** a los servicios reales. La copia no era solo un problema de propiedad intelectual: facilitaba la evasión. A escala de modelos generativos, AML.CS0056 recoge el informe de Anthropic sobre campañas de destilación contra Claude, con unas 24 000 cuentas y 16 millones de intercambios según esa fuente. El daño económico y competitivo es AML.T0048.004 *AI Intellectual Property Theft* (robo de propiedad intelectual de IA).

### Medir una copia

```text
Fidelidad = (1/N) · Σ 1[ sustituto(xi) = víctima(xi) ]
Exactitud = (1/N) · Σ 1[ sustituto(xi) = yi ]
```

La **fidelidad** mide cuánto imita el sustituto, incluidos los errores; la **exactitud**, cuánto acierta la realidad. Quien quiere preparar una evasión necesita fidelidad cerca de la frontera de decisión; quien quiere montar un producto competidor necesita exactitud. Se informa siempre con el **presupuesto**: número de consultas, identidades usadas y qué devolvía la API.

### Inferencia de pertenencia y de propiedades

AML.T0137 *Training Data Information from AI Models* (información de entrenamiento obtenida del modelo) agrupa cuatro cosas que no son sinónimos.

**AML.T0137.000 *Infer Membership*:** decidir si un registro concreto se usó para entrenar. Si el modelo es de pacientes con una enfermedad, pertenecer ya revela algo sensible aunque no se recupere ningún dato. La señal típica es que el modelo trata mejor lo que vio: pérdida más baja o confianza más alta, sobre todo si **sobreajustó**. Shokri y colaboradores (2017) entrenaban modelos «sombra» para aprender a distinguirlo.

Se evalúa con registros miembros y no miembros conocidos. El **AUC** es la probabilidad de que un miembro al azar tenga una señal más «de miembro» que un no miembro al azar: 0,5 es adivinar. Un AUC medio puede ocultar que unos pocos registros se identifican con mucha seguridad; por eso Carlini y colaboradores (2022) recomiendan informar la tasa de verdaderos positivos a una tasa de falsos positivos muy baja.

**AML.T0137.001 *Infer Properties*:** deducir características globales del conjunto, como proporciones de clases, composición de la población, periodo o procedencia. No habla de una persona, pero puede revelar secretos comerciales o grupos poco representados.

### Inversión y extracción de datos memorizados

**AML.T0137.002 *Invert AI Model*:** reconstruir atributos sensibles o ejemplos representativos de una clase analizando salidas. Fredrikson y colaboradores (2015) reconstruyeron rostros aproximados a partir de las confianzas de un reconocedor. El resultado puede parecerse a una persona sin ser ninguna foto del entrenamiento.

**AML.T0137.003 *Extract Memorized Data*:** conseguir que un modelo generativo reproduzca contenido que retuvo, literal o casi: texto con datos personales, código, imágenes. Carlini y colaboradores recuperaron secuencias del entrenamiento de GPT-2 (2021), Nasr y colaboradores lo hicieron a escala contra modelos en producción (2023) y otro trabajo extrajo imágenes de modelos de difusión (2023). Esta subtécnica tiene madurez `Demonstrated`; las tres anteriores, `Feasible`.

No lo confundas con AML.T0085.002 *Conversation Context and Memory*: obtener lo que está en la conversación o memoria actual de un servicio. Eso nunca pasó por el entrenamiento y se corrige con control de acceso y aislamiento entre usuarios, no con privacidad en el entrenamiento (clases 296 y 297).

### Privacidad diferencial y otras protecciones

La **privacidad diferencial** (DP) da una garantía matemática: el resultado de un mecanismo aleatorizado `M` cambia poco si se añade o quita un registro. Para dos conjuntos `D` y `D'` que difieren en uno, y cualquier conjunto de resultados `S`:

```text
Pr[ M(D) ∈ S ] ≤ e^ε · Pr[ M(D') ∈ S ] + δ
```

Un `ε` pequeño significa que ambos mundos son difíciles de distinguir; `δ` es una probabilidad pequeña de que la cota no se cumpla. (Este `ε` no tiene relación con el radio de perturbación de la clase 292.) En redes neuronales se aplica con **DP-SGD** (Abadi y colaboradores, 2016): se recorta el gradiente de cada ejemplo para limitar su influencia y se añade ruido calibrado.

Es parte de AML.M0041 *Privacy-Preserving AI Training and Inference* (entrenamiento e inferencia que preservan la privacidad). Sus límites importan: cuesta utilidad, a menudo más en grupos pequeños; la unidad protegida debe elegirse bien (una persona puede tener muchos registros); un `ε` grande ofrece poca protección; no protege propiedades agregadas del conjunto, ni impide que se copie el modelo. El aprendizaje federado o el cómputo cifrado protegen los datos frente a quien entrena u opera, pero **por sí solos** no evitan que las salidas filtren. Deduplicar, retirar datos sensibles antes de entrenar y reducir el sobreajuste son complementos sin garantía formal. NIST SP 800-226 ayuda a evaluar afirmaciones de DP.

### Proteger la interfaz de inferencia

```mermaid
flowchart LR
  A["Petición"] --> B["Autenticación<br/>de la identidad"]
  B --> C["Autorización:<br/>qué modelo y qué salida"]
  C --> D["Cupos: ráfaga,<br/>concurrencia y periodo"]
  D --> E["Modelo"]
  E --> F["Salida mínima<br/>necesaria"]
  F --> G["Respuesta"]
  B & D & F --> H["Telemetría<br/>correlacionada"]
  H -. "ajusta cupos o degrada" .-> D
```

Cada paso responde a una pregunta distinta: quién es, qué puede pedir, cuánto, qué recibe y qué patrón forma todo junto. La flecha punteada es la respuesta adaptativa.

| Control | Mitigación ATLAS | Qué logra | Qué no logra |
|---------|------------------|-----------|--------------|
| Autenticar y autorizar | AML.M0019 *Control Access to AI Models and Data in Production* | Elimina el anonimato y permite revocar | No detiene a un cliente válido que abusa |
| Cupos por identidad, clave, inquilino y dispositivo | AML.M0004 *Limit AI Service Query Volume and Rate* | Encarece en tiempo y dinero | Se reparte entre muchas cuentas |
| Menos detalle: solo clase, menos decimales | AML.M0002 *Predictive AI Output Obfuscation* | Menos información por consulta | La etiqueta sigue informando; puede dañar usos legítimos |
| Degradar ante sospecha | AML.M0040 *Adaptive AI Response Degradation* | Reduce el valor de lo recogido | Riesgo de perjudicar a clientes honestos |
| Privacidad en el entrenamiento | AML.M0041 | Acota fugas de registros | No protege el modelo |
| Señuelos | AML.M0039 *AI Honeypots* | Interacción sospechosa de alta señal | No ve a quien solo usa lo real |
| Registro y monitorización | AML.M0024 *AI Telemetry Logging and Monitoring* | Detecta campañas e investiga | No previene por sí solo |

El cupo se entiende mejor como una cuenta. Si el atacante necesita `Q` consultas, tiene `k` identidades y cada una admite `q` al día:

```text
días necesarios = Q / (k · q)
```

Con cifras **ficticias**, `Q = 100 000` y `q = 1 000`: una identidad tarda 100 días y cien identidades, uno. El cupo multiplica el coste solo mientras sea difícil o caro obtener identidades; por eso el alta de cuentas, los límites globales y la correlación importan tanto como el número por cliente.

El laboratorio muestra qué consiguen en la práctica dos de los controles de la tabla, el redondeo y el cupo:

![Barras de fidelidad de la copia sin controles, con redondeo a dos y un decimal y con cupo de cinco consultas con una o dos identidades](../../../assets/graficos/clase-294-fidelidad-por-control.svg)

Aquí una barra larga es una mala noticia, porque mide cuánto imita el atacante a la víctima. Redondear apenas acorta las barras rojas. La única fila sin barra es el cupo con una identidad, y la fila siguiente la deshace: con dos identidades la copia vuelve a ser completa. El control útil es el que impide, o al menos detecta, que esas dos cuentas sean la misma persona.

El consumo abusivo tiene sus propias técnicas: AML.T0034 *Cost Harvesting* (consumo de costes), con consultas excesivas (AML.T0034.000) o muy caras (AML.T0034.001), y AML.T0029 *Denial of AI Service*. Se limitan además tamaño de entrada, tokens, concurrencia y gasto (AML.M0036 *Limit AI Workload Resource Consumption*). El abuso con credenciales robadas se desarrolla en la clase 295 y en el laboratorio [`llmjacking-defense`](../../../labs/llmjacking-defense/README.md).

### Monitorizar consultas

Casi ninguna consulta de extracción es anómala por sí sola. La señal está en el **conjunto**:

- Volumen y regularidad por identidad, y crecimiento repentino.
- Distribución de entradas distinta del uso normal: barridos en rejilla, vectores unitarios, muchas variantes casi idénticas, temas recorridos sistemáticamente.
- Petición constante de máximo detalle (probabilidades, razonamientos).
- Muchas cuentas que comparten origen, forma de pago, plantillas o secuencias. Se correlaciona **entre identidades**, no solo dentro de cada una.

Un trabajo clásico, PRADA (Juuti y colaboradores, 2019), detecta extracción observando cómo se distribuye la distancia mínima de cada consulta nueva a las anteriores del mismo cliente y clase; un atacante que imite tráfico normal puede degradar este tipo de detector. Una carga por lotes legítima también se parece a un ataque: la alerta se contrasta con el cliente, su contrato y su propósito antes de actuar. Registra metadatos suficientes y evita guardar contenido sensible sin necesidad.

### Marcas de agua y respuesta

Una **marca de agua** introduce respuestas particulares a entradas secretas, o un patrón estadístico en lo generado, para sostener después que otro modelo derivó del tuyo. Es **indicio de atribución**, no impide la copia, puede debilitarse al reentrenar y su valor probatorio depende del diseño y del contexto legal. Ante una campaña: preservar registros, revocar o limitar identidades, evaluar qué se obtuvo (consultas, detalle, periodo), avisar a quien corresponda si hay datos personales y ajustar controles.

## 📔 Glosario

| Término (inglés / español) | Significado en esta clase |
|---|---|
| *Model extraction* / extracción de modelo | Obtener una copia funcional o información interna a partir del acceso |
| *Surrogate model* / modelo sustituto | Modelo entrenado para imitar a otro |
| *Distillation* / destilación | Entrenar un modelo con las salidas de otro |
| *Fidelity* / fidelidad | Coincidencia del sustituto con la víctima |
| *Query budget* / presupuesto de consultas | Consultas disponibles para el atacante |
| *Membership inference* / inferencia de pertenencia | Decidir si un registro estuvo en el entrenamiento |
| *Property inference* / inferencia de propiedades | Deducir rasgos globales del conjunto |
| *Model inversion* / inversión de modelo | Reconstruir atributos o ejemplos representativos |
| *Memorization* / memorización | Retener contenido concreto del entrenamiento |
| *Overfitting* / sobreajuste | Rendir mucho mejor en lo visto que en lo nuevo |
| *AUC* / área bajo la curva | Capacidad de ordenar miembros por encima de no miembros |
| *Differential privacy* / privacidad diferencial | Cota formal a la influencia de un registro |
| *Rate limit* / límite de ritmo | Máximo de peticiones por unidad de tiempo |
| *Quota* / cupo | Máximo acumulado en un periodo |
| *Watermark* / marca de agua | Señal para sostener autoría o procedencia |
| *Side channel* / canal lateral | Información filtrada por tiempo, tamaño u otras señales |

## 📖 Definiciones y características

- **Extracción:** *Característica:* aproxima comportamiento; solo en casos particulares recupera parámetros.
- **Fidelidad frente a exactitud:** *Característica:* una copia fiel reproduce también los errores.
- **Inferencia de pertenencia:** *Característica:* suele aumentar con el sobreajuste.
- **Inversión:** *Característica:* puede revelar atributos sin recuperar un ejemplo real.
- **Cupo:** *Característica:* encarece, no impide.
- **Minimización de salida:** *Característica:* entregar solo lo que la aplicación necesita.
- **Privacidad diferencial:** *Característica:* garantía respecto de una unidad y un `ε` declarados; no es anonimato absoluto.

## 🧰 Herramientas y preparación

- **Obligatorio:** Python 3.10 o posterior y el laboratorio [`atlas-ia-defense`](../../../labs/atlas-ia-defense/README.md). Sin dependencias ni red.
- **Opcional:** ART con PyTorch o scikit-learn sobre un modelo víctima propio, y un dataset de consulta distinto del de entrenamiento.

```bash
pip install adversarial-robustness-toolbox torch torchvision scikit-learn numpy
```

## 🧪 Laboratorio guiado

Sobre un **modelo víctima propio**, desde `labs/atlas-ia-defense`.

### Parte A — Replicación y controles de la interfaz

1. Ejecuta `python atlas_lab.py api`:

   ```text
   control              fidelidad  error máximo de pesos
   ninguno                 100.0%  0.0000
   redondeo 2 dec.         100.0%  0.2622
   redondeo 1 dec.          91.9%  23.4217
   cupo de 5            sin copia (cupo agotado)
   ```

2. **Interpreta.** Sin controles, nueve consultas (8 atributos más una) copian el modelo. Con dos decimales los pesos ya no son exactos, pero **las decisiones siguen coincidiendo**: ocultar precisión no equivale a impedir la copia. Con un decimal, algunas probabilidades se redondean a 0 o 1 y el despeje de ese peso se dispara; aun así la copia coincide en el 91,9 %.

3. **Evade el cupo.** Guarda este archivo fuera del repositorio y ejecútalo con `PYTHONPATH` apuntando a la carpeta del laboratorio:

   ```python
   import modelos as M

   class Rotadora:
       def __init__(self, api, por_identidad):
           self.api, self.por_identidad, self.n = api, por_identidad, 0

       def puntuar(self, _cliente, x):
           identidad = f"cuenta-{self.n // self.por_identidad}"
           self.n += 1
           return self.api.puntuar(identidad, x)

   modelo = M.entrenar(M.generar_datos(400, 1))
   api = M.ApiInferencia(modelo, cupo=5)
   copia = M.replicar(Rotadora(api, 5))
   print(M.fidelidad(modelo, copia, M.generar_datos(1000, 3)), api.consultas)
   ```

   Resultado: fidelidad `1.0` con dos identidades (5 y 4 consultas). Propón qué señal habría correlacionado ambas.

### Parte B — Inferencia de pertenencia

1. Escribe este experimento con las mismas funciones. Usa nubes más solapadas (`margen=0.2`) y como señal la pérdida de cada registro:

   ```python
   import math
   import modelos as M

   def perdida(m, x, y):
       p = min(max(m.prob(x), 1e-12), 1 - 1e-12)
       return -math.log(p if y else 1 - p)

   def auc(miembros, ajenos):
       pares = [(a < b) + 0.5 * (a == b) for a in miembros for b in ajenos]
       return sum(pares) / len(pares)

   fuera = M.generar_datos(1000, 3, margen=0.2)
   for n, epocas in ((400, 40), (20, 400)):
       dentro = M.generar_datos(n, 1, margen=0.2)
       m = M.entrenar(dentro, epocas=epocas)
       print(n, round(auc([perdida(m, x, y) for x, y in dentro],
                          [perdida(m, x, y) for x, y in fuera]), 3),
             M.exactitud(m, dentro), M.exactitud(m, fuera))
   ```

2. Con 400 registros el AUC es cercano a 0,49 (no se distingue) y la exactitud dentro y fuera es parecida. Con 20 registros y 400 épocas sube a cerca de 0,60, con 100 % dentro y 63,5 % fuera. La causa es el sobreajuste. Con solo 20 miembros la estimación es ruidosa: repite con varias semillas antes de concluir.

### Parte C — Con ART (opcional)

1. Extrae con KnockoffNets. Por defecto usa solo etiquetas; `use_probability` cambia lo que aprende el sustituto, y ART supone que víctima y sustituto devuelven *logits*:

   ```python
   from art.attacks.extraction import KnockoffNets
   attack = KnockoffNets(classifier=victim, batch_size_query=64,
                         nb_epochs=10, nb_stolen=10000, use_probability=True)
   stolen = attack.extract(x_query, thieved_classifier=surrogate)
   ```

2. Mide fidelidad y exactitud; repite con `use_probability=False` y con menos consultas.

3. Evalúa pertenencia con registros **distintos** de los usados para ajustar el atacante:

   ```python
   from art.attacks.inference.membership_inference import MembershipInferenceBlackBox
   n, k = len(x_train) // 2, len(x_test) // 2
   mi = MembershipInferenceBlackBox(victim)
   mi.fit(x_train[:n], y_train[:n], x_test[:k], y_test[:k])
   p_in = mi.infer(x_train[n:], y_train[n:], probabilities=True)[:, -1]
   p_out = mi.infer(x_test[k:], y_test[k:], probabilities=True)[:, -1]
   ```

   Calcula el AUC con `sklearn.metrics.roc_auc_score`, etiquetando `p_in` como 1 y `p_out` como 0.

## ✍️ Ejercicios

1. Con el logit, explica por qué `d + 1` consultas bastan y qué supuesto se rompe con una red de varias capas.
2. Ejecuta la API con `decimales=3` y compara fidelidad y error de pesos con la tabla.
3. Un sustituto coincide con la víctima en 950 de 1000 casos y acierta 880. Calcula fidelidad y exactitud y di quién preferiría cada una.
4. Clasifica en ATLAS estos casos **ficticios**: (a) alguien descarga el modelo de un almacén sin autenticación, (b) preguntan a un modelo de texto con inicios de correos hasta que completa datos reales, (c) comprueban si la ficha de una paciente se usó para entrenar, (d) un script envía millones de consultas normales para inflar la factura.
5. Con `Q = 2 000 000`, `k = 50` y `q = 5 000` diarias, ¿cuántos días hacen falta? Propón dos controles que reduzcan `k` o su utilidad.
6. Describe una alerta de extracción y un cliente legítimo que la dispararía, con la forma de distinguirlos.

**Claves de corrección:** (3) fidelidad 95 %, exactitud 88 %; la primera sirve para preparar evasiones y la segunda para competir. (4) AML.T0044 vía AML.T0035; AML.T0137.003; AML.T0137.000; AML.T0034.000. (5) 8 días.

## 📝 Reto verificable

Entrega un **estudio de exposición de una API de inferencia** propia o la del laboratorio: copia con y sin controles, medición de pertenencia, diseño de la interfaz protegida (identidad, autorización, cupos, salida, telemetría y respuesta) y correspondencias ATLAS.

**Criterio de aceptación:**

- El código reproduce una tabla con fidelidad, consultas e identidades para al menos cuatro configuraciones, incluida la rotación de identidades.
- Sin controles la fidelidad es de al menos 90 %; se informa lo que queda con la defensa, aunque no baje.
- Se informa el AUC de pertenencia en un caso sin sobreajuste y en otro con él, con miembros y no miembros separados.
- Una regla de detección con un ejemplo que alerta y un lote legítimo que no.
- Se declara el riesgo residual: qué sigue pudiendo copiar o deducir un cliente válido y paciente.

## ⚠️ Errores comunes

| Síntoma / mensaje | Causa y cómo arreglar |
|-------------------|-----------------------|
| «Devolvemos solo la etiqueta, no se puede copiar» | Se puede con más consultas. Añade cupos y correlación. |
| «Tenemos límite por IP o por clave» | El atacante rota. Limita también por identidad verificada y de forma global. |
| El sustituto no converge | Pocas consultas, datos de consulta lejanos o arquitectura insuficiente. No prueba que la víctima sea inmune. |
| AUC de 0,5 presentado como garantía | Solo ese ataque no distinguió. Revisa también la tasa a pocos falsos positivos. |
| «Entrenamos con DP» sin más datos | Falta `ε`, `δ`, unidad protegida y método de contabilidad. |
| El ruido en la salida arruina el producto | Mide la utilidad legítima antes de desplegar. |
| Llamar inversión a cualquier fuga | Distingue pertenencia, propiedades, inversión, memorización y contexto. |
| Bloquear a un cliente por volumen sin revisar | Contrasta patrón, contrato y propósito. |

## ❓ Preguntas frecuentes

**❓ ¿Puedo copiar un modelo solo con etiquetas?**
A menudo sí, de forma aproximada y con más consultas.

**❓ ¿La extracción es solo un problema de propiedad intelectual?**
No. El sustituto permite preparar evasiones sin que el defensor lo vea y probar ataques de privacidad.

**❓ ¿La privacidad diferencial impide que roben el modelo?**
No. Acota la influencia de registros individuales; la copia del comportamiento es otro problema.

**❓ ¿Un modelo de lenguaje contiene mis documentos de RAG?**
No por haberlos recuperado: viajan en el contexto. Sí podría memorizarlos si se usaron para entrenar o ajustar.

**❓ ¿Una marca de agua demuestra el robo?**
Aporta un indicio. Su fuerza depende del diseño, de la tasa de coincidencias casuales y del resto de la evidencia.

## 🔗 Referencias

- Tramèr y colaboradores, «Stealing Machine Learning Models via Prediction APIs» — <https://arxiv.org/abs/1609.02943> — extracción por resolución de ecuaciones y otros métodos.
- Shokri y colaboradores, *membership inference* — <https://arxiv.org/abs/1610.05820> — modelos sombra.
- Carlini y colaboradores, «Membership Inference Attacks From First Principles» — <https://arxiv.org/abs/2112.03570> — evaluación a pocos falsos positivos.
- Fredrikson, Jha y Ristenpart, «Model Inversion Attacks» (CCS 2015) — <https://doi.org/10.1145/2810103.2813677> — inversión a partir de confianzas.
- Carlini y colaboradores, «Extracting Training Data from Large Language Models» — <https://arxiv.org/abs/2012.07805> — memorización en GPT-2.
- Nasr y colaboradores, «Scalable Extraction of Training Data» — <https://arxiv.org/abs/2311.17035> — extracción contra modelos en producción.
- Juuti y colaboradores, «PRADA» — <https://arxiv.org/abs/1805.02628> — detección de extracción por patrón de consultas.
- Abadi y colaboradores, «Deep Learning with Differential Privacy» — <https://arxiv.org/abs/1607.00133> — DP-SGD.
- NIST SP 800-226 — <https://csrc.nist.gov/pubs/sp/800/226/final> — evaluación de garantías de privacidad diferencial.
- Adversarial Robustness Toolbox — <https://github.com/Trusted-AI/adversarial-robustness-toolbox> — KnockoffNets e inferencia de pertenencia.
- MITRE ATLAS — <https://atlas.mitre.org/> — técnicas, mitigaciones y casos citados.

## 📥 Material descargable

- 📄 [Guía en PDF](./clase-294-guia.pdf) — versión imprimible de esta clase.
- 🎞️ [Presentación (PPTX)](./clase-294-presentacion.pptx) — deck para proyectar en clase.

## ⬅️ Clase anterior

[Clase 293 — Envenenamiento de datos y modelos](../293-envenenamiento-de-datos-y-modelos/README.md)

## ➡️ Siguiente clase

[Clase 295 — OWASP Top 10 para aplicaciones con LLM](../295-owasp-top-10-para-aplicaciones-con-llm/README.md)
