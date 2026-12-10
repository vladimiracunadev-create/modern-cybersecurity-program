# Clase 292 — Ataques adversariales a modelos

> Parte: **15 — Seguridad de IA y machine learning** · Fuente: *Goodfellow, Shlens & Szegedy, "Explaining and Harnessing Adversarial Examples" (ICLR 2015)*
> ⏱️ Duración estimada: **120 min** · Nivel: **Intermedio**

---

## 🎯 Objetivo

Comprender por qué una entrada manipulada puede cambiar la decisión de un modelo, cómo se fabrica según lo que el atacante sabe, cómo se **mide** la resistencia sin engañarse y qué se puede hacer para detectar y mitigar la evasión. El alumno medirá en un laboratorio sin dependencias la caída de exactitud bajo ataque y el precio que paga la defensa y, si dispone de las bibliotecas, repetirá el experimento sobre una red neuronal propia.

> ⚠️ **Ética:** los ataques de esta clase se realizan únicamente sobre modelos y datos propios en un laboratorio aislado. Atacar modelos de terceros sin autorización explícita puede ser ilegal.

## 📚 Resultados de aprendizaje

Al finalizar, el alumno podrá:

1. **Explicar** por qué perturbaciones pequeñas en muchas dimensiones pueden sumar un cambio grande en la salida.
2. **Especificar** un modelo de amenaza de evasión: objetivo, conocimiento, restricción y presupuesto de consultas.
3. **Diferenciar** FGSM, PGD, optimización de caja negra, transferencia, modificación manual y ataques físicos.
4. **Calcular** exactitud limpia, exactitud robusta y tasa de éxito del ataque, y leer una curva en función de ε.
5. **Detectar** una evaluación falsa por enmascaramiento de gradientes o por ataques que no se adaptan a la defensa.
6. **Elegir** mitigaciones de ATLAS justificando su coste y su límite.
7. **Reconocer** los disparadores multimodales como un problema distinto de la perturbación numérica.

## 🗺️ Temas

| # | Tema | Por qué importa |
|---|------|-----------------|
| 1 | Qué es un ejemplo adversarial y por qué existe | Explica que no es un «bug» puntual |
| 2 | Modelo de amenaza y normas L∞, L2, L0 | Sin él, «robusto» no significa nada |
| 3 | FGSM y PGD | Ataques de referencia basados en gradiente |
| 4 | Caja negra, transferencia y modificación manual | Lo que ocurre cuando no hay pesos |
| 5 | Ataques físicos y en otros dominios | La amenaza no vive solo en píxeles |
| 6 | Disparadores multimodales | Instrucciones escondidas en otra modalidad |
| 7 | Métricas de robustez | Convierten una demostración en evidencia |
| 8 | Cómo evaluar sin engañarse | Muchas defensas solo ocultan el gradiente |
| 9 | Detección y mitigación | Capas, costes y límites |
| 10 | Correspondencias ATLAS | Vocabulario para informar y priorizar |

## 🧠 Explicación en profundidad

### Qué es y por qué existe

Un **ejemplo adversarial** es una entrada modificada a propósito para que el modelo produzca el efecto que quiere el atacante, normalmente respetando una restricción: que una persona siga viendo lo mismo, que el archivo siga funcionando o que el cambio sea físicamente realizable.

La explicación más sencilla empieza con un modelo lineal, que calcula una puntuación `s = w·x + b` y decide según su signo. Si el atacante suma a la entrada una perturbación `δ` en la que cada componente vale como máximo `ε`, la puntuación cambia en `w·δ`. El cambio más grande posible se obtiene dando a cada componente el signo del peso correspondiente:

```text
δ = ε · sign(w)        w·δ = ε · (|w1| + |w2| + ... + |wn|)
```

La suma tiene un término por cada dimensión. Con 8 atributos el efecto es modesto; con los cientos de miles de valores de una imagen, cambios que individualmente son diminutos pueden acumularse hasta cruzar la frontera de decisión. Goodfellow, Shlens y Szegedy (2015) propusieron esta linealidad en alta dimensión como causa principal en redes profundas. Es una explicación influyente, no la única: otros trabajos señalan que los modelos se apoyan en atributos que ayudan a acertar pero son frágiles: un adversario puede invertirlos con cambios pequeños (Tsipras y colaboradores, 2019). El laboratorio reproduce justamente esa segunda idea en pequeño.

### El modelo de amenaza va antes que el ataque

Decir «el modelo es vulnerable» o «es robusto» carece de sentido sin responder cuatro preguntas.

| Pregunta | Opciones | Efecto |
|----------|----------|--------|
| ¿Qué quiere? | **No dirigido** (cualquier error) o **dirigido** (una clase concreta) | El dirigido suele ser más difícil |
| ¿Qué sabe? | Caja blanca, gris o negra | Decide si hay gradientes |
| ¿Qué puede cambiar? | Norma y tamaño `ε`, o restricciones del dominio | Define qué cuenta como ataque válido |
| ¿Cuánto puede intentar? | Presupuesto de consultas, tiempo, acceso físico | Decide la viabilidad práctica |

Formalmente, la evasión no dirigida busca un `δ` tal que `f(x + δ) ≠ y` y `‖δ‖p ≤ ε`, donde `f` es el modelo, `y` la etiqueta correcta y `p` la norma elegida:

- **L∞**: el máximo cambio en cualquier componente. «Ningún píxel varía más de ε». En visión es habitual `ε = 8/255` para imágenes en color pequeñas.
- **L2**: la distancia euclídea, raíz de la suma de cuadrados. Permite cambios mayores en algunos puntos si el total es pequeño.
- **L0**: cuántos componentes cambian, sin importar cuánto. Describe parches o unos pocos píxeles.

Estas normas son aproximaciones cómodas a «no se nota». Dos imágenes a gran distancia L∞ pueden parecer iguales (un desplazamiento de un píxel), y en un ejecutable o un texto la noción relevante es otra: que siga siendo válido y haga lo mismo.

### Ataques con gradiente: FGSM y PGD

Con acceso de caja blanca, el atacante calcula cómo cambia la pérdida `J` del modelo respecto de la entrada. **FGSM** (*Fast Gradient Sign Method*) da un único paso:

```text
x_adv = x + ε · sign(∇x J(θ, x, y))
```

`∇x J` es el gradiente respecto de la entrada (no de los pesos `θ`), y `sign` se queda con la dirección de cada componente porque, bajo L∞, lo óptimo para una aproximación lineal es mover cada una al máximo permitido.

**PGD** (*Projected Gradient Descent*) repite pasos pequeños de tamaño `α` y, tras cada uno, **proyecta** el resultado de vuelta a la zona permitida:

```text
x(t+1) = Π[ x(t) + α · sign(∇x J(θ, x(t), y)) ]
```

`Π` significa «si te saliste del radio ε alrededor de x, regresa al borde» y, en imágenes, también «mantente entre 0 y 1».

```mermaid
flowchart LR
  A["Entrada original"] --> B["Calcular gradiente<br/>de la pérdida"]
  B --> C["Avanzar un paso<br/>en su signo"]
  C --> D["Proyectar al radio<br/>permitido"]
  D --> E{"¿Cambió la decisión<br/>o se agotaron los pasos?"}
  E -- "no" --> B
  E -- "sí" --> F["Entrada adversarial"]
```

El bucle muestra por qué PGD suele ser más fuerte que FGSM en redes no lineales: vuelve a medir el gradiente en cada punto en lugar de confiar en la dirección inicial. En un modelo **lineal** el signo del gradiente respecto de cada atributo no cambia, de modo que FGSM ya alcanza el borde óptimo y PGD no mejora nada. Saberlo evita una conclusión falsa: que FGSM y PGD empaten en un modelo profundo es una señal de alarma; en el modelo lineal del laboratorio es lo correcto.

En ATLAS, fabricar la entrada es AML.T0043 *Craft Adversarial Data* (creación de datos adversariales), de la táctica de adaptación del ataque. Usar gradientes sobre el propio objetivo es AML.T0043.000 *White-Box Optimization* (optimización de caja blanca), que presupone AML.T0044 *Full AI Model Access* (acceso completo al modelo).

### Sin pesos: caja negra, transferencia y modificación manual

La mayoría de los sistemas expuestos no entregan sus pesos. Eso no los protege.

- **Optimización de caja negra**, AML.T0043.001 *Black-Box Optimization*: se consulta la API y se ajusta la entrada según la respuesta. Con puntuaciones se puede estimar el gradiente; con solo la etiqueta se camina por la frontera de decisión. Necesita muchas más consultas y deja rastro.
- **Transferencia**, AML.T0043.002 *Black-Box Transfer*: se entrena o adapta un modelo sustituto, AML.T0005 *Replicate AI Model Behavior* (replicación del comportamiento del modelo), se ataca en caja blanca y se envía el resultado al objetivo. Funciona a menudo, pero no siempre.
- **Modificación manual**, AML.T0043.003 *Manual Modification*: ensayo y error informado. El caso AML.CS0003 documenta cómo investigadores añadieron cadenas de archivos legítimos a *malware* para que el detector de Cylance lo aceptara. No hubo gradientes: hubo conocimiento del modelo y de sus salidas.

En todos los casos interviene AML.T0042 *Verify Attack* (verificación del ataque): comprobar que la entrada funciona antes de usarla. Si la comprobación se hace por la API, llega vía AML.T0040 *AI Model Inference API Access* y es una oportunidad de detección; si el atacante tiene una copia del modelo, verifica sin que el defensor vea nada.

La subtécnica AML.T0043.004 *Insert Backdoor Trigger* (inserción de disparador de puerta trasera) también crea una entrada, pero solo funciona si antes se contaminó el modelo; se estudia en la clase 293.

El resultado de usar la entrada contra el objetivo es AML.T0015 *Evade AI Model*, que ATLAS sitúa en acceso inicial, evasión de defensas e impacto. Si lo que se busca es degradar la confianza en el sistema alimentándolo con entradas que lo hacen fallar de forma continuada, la técnica es AML.T0031 *Erode AI Model Integrity* (degradación de la integridad del modelo).

### Del archivo digital al mundo físico y a otros dominios

Un ataque calculado sobre un archivo puede perder efecto al imprimirlo y fotografiarlo: cambian la luz, el ángulo, la escala y el sensor. Para sobrevivir, el atacante optimiza promediando sobre esas transformaciones (*expectation over transformation*) y usa parches visibles pero de aspecto inocuo. Eykholt y colaboradores (2018) lo mostraron con pegatinas sobre señales de tráfico. En AML.CS0012, el red team de IA de MITRE imprimió un parche, optimizado sobre un modelo sustituto, y logró clasificaciones erróneas dirigidas en un servicio comercial de identificación facial: fue un **ejercicio**, con cuenta válida, no un incidente.

El caso AML.CS0077 (ejercicio de la firma Skyld) muestra la cadena completa en digital: extrajeron de un teléfono el clasificador de imágenes sensibles de Android SafetyCore, reconstruyeron una versión diferenciable y con PGD produjeron imágenes inocuas marcadas como explícitas y explícitas que pasaban como inocuas. La lección: un modelo distribuido en el dispositivo es, en la práctica, un modelo de caja blanca.

En otros dominios cambia la restricción, no la idea. En *malware*, la modificación debe conservar la funcionalidad; en texto, el significado; en datos tabulares, solo se pueden tocar campos que el atacante controla (puede inflar un ingreso declarado, no reescribir el historial del banco). Una defensa entrenada contra ruido L∞ no dice nada sobre estos casos.

La salida generativa añade otra vía: AML.T0015 incluye engañar a un modelo que espera datos auténticos con contenido sintético, como en la verificación de identidad con vídeo falso. La clase 299 trata los *deepfakes*.

### Disparadores multimodales

Un sistema multimodal procesa a la vez texto, imagen, audio o vídeo. AML.T0129 *Triggers in Multimodal Inputs* (disparadores en entradas multimodales) consiste en colocar instrucciones o señales en una modalidad que influya en el modelo y escape a la revisión: texto casi invisible dentro de una imagen, una pista de audio, o metadatos como EXIF o las etiquetas de un documento. El filtro mira el mensaje de texto; el modelo lee todo.

Conviene no mezclarlo con la perturbación adversarial clásica. Aquí no se calcula un `δ` pequeño para cruzar una frontera: se **introduce contenido** que el modelo interpreta. Su pariente cercano es la inyección de prompts (clase 296). ATLAS lo marca con madurez `Feasible` y lo sitúa en evasión de defensas, y asocia dos controles: AML.M0008 *Validate AI Model* (validar el modelo de IA), probando cada modalidad sola y combinada, y AML.M0020 *Generative AI Guardrails* (guardrails de IA generativa), inspeccionando también imagen, audio, vídeo y metadatos antes de que lleguen al modelo.

### Cómo se mide la robustez

Sea un conjunto de prueba de `N` ejemplos. `1[condición]` vale 1 si se cumple y 0 si no.

```text
Exactitud limpia      A        = (1/N) · Σ 1[ f(xi) = yi ]
Exactitud robusta     A_rob(ε) = (1/N) · Σ 1[ f(xi + δi) = yi ]
Tasa de éxito         ASR(ε)   = nº de f(xi + δi) ≠ yi  /  nº de ejemplos que f acertaba
Brecha de robustez    G(ε)     = A − A_rob(ε)
```

La **exactitud robusta** cuenta cuántos siguen bien bajo el ataque `δi` elegido. La **tasa de éxito** (*attack success rate*, ASR) se calcula solo sobre los que el modelo acertaba: atribuir al ataque errores que ya existían infla su eficacia. Para ataques dirigidos, el éxito es que salga la clase objetivo, no cualquier error. En caja negra se añade el número de consultas por éxito.

Una sola cifra engaña. Se informa la **curva** `A_rob(ε)` para varios valores, junto a la exactitud limpia, el algoritmo, sus pasos y reinicios, y la semilla.

El laboratorio de esta clase permite verlo con dos modelos y tres valores de `ε`:

![Barras de exactitud del modelo normal y del entrenado de forma adversarial con ε igual a 0, 0,2 y 0,3](../../../assets/graficos/clase-292-exactitud-bajo-ataque.svg)

Las barras van por parejas, una por cada `ε`: violeta el modelo normal y verde el entrenado de forma adversarial. En la primera pareja gana el violeta, y esa diferencia es el precio de la defensa; en la segunda casi empatan; en la tercera el orden se invierte con claridad. Quien informe solo la primera pareja dirá que el modelo normal es mejor, y quien informe solo la última callará lo que cuesta protegerlo.

Hay una asimetría que condiciona todas las conclusiones. La exactitud robusta medida con un ataque es una **cota superior** de la verdadera: otro ataque mejor puede encontrar errores que este no halló. Un resultado bueno significa «con esto no lo rompí». Las **defensas certificadas**, como el suavizado aleatorio (Cohen y colaboradores, 2019, para L2), dan en cambio una garantía inferior: demuestran que ningún cambio dentro de un radio altera la decisión, con las condiciones y la probabilidad que el método declara.

### Evaluar sin engañarse

Una defensa puede parecer perfecta porque estropea el gradiente que usa el atacante (no diferenciable, saturado o aleatorio) sin quitar los ejemplos adversariales. Se llama **enmascaramiento u ofuscación de gradientes**; Athalye, Carlini y Wagner (2018) rompieron así varias defensas publicadas. Señales de que la evaluación está rota:

- Un ataque de un paso funciona mejor que uno iterativo.
- La caja negra funciona mejor que la caja blanca.
- Aumentar `ε` sin límite no lleva la exactitud a cero.
- Más pasos o más reinicios siguen bajando la exactitud: el ataque no había convergido.

La regla es el **ataque adaptativo**: quien evalúa conoce la defensa y diseña el ataque contra ella. AutoAttack (Croce y Hein, 2020) combina varios ataques sin ajuste manual y es un punto de partida, no un certificado.

### Detección y mitigación

No hay un control único. Se combinan medidas que actúan en distintos momentos.

![Tres capas de defensa contra la evasión (antes del modelo, en el modelo y después) con el límite de cada control](../../../assets/graficos/clase-292-capas-defensa.svg)

Las tres bandas siguen de arriba abajo el recorrido de una petición, y cada viñeta termina con lo que ese control deja pasar: ninguno basta solo. Las bandas verdes rodean al modelo y se aplican en el servicio, así que quien prepara su entrada sobre una copia sin conexión no gasta cupo mientras la fabrica. La banda violeta es la propiedad que viaja con el modelo: el endurecimiento sigue actuando en ese caso.

| Mitigación ATLAS | Qué hace | Límite principal |
|------------------|----------|------------------|
| AML.M0003 *Predictive AI Model Hardening* (endurecer modelos) | Entrenamiento adversarial, arquitecturas robustas, métodos certificados | Coste y pérdida de exactitud limpia; protege la amenaza entrenada |
| AML.M0006 *Predictive AI Ensembles* (ensambles) | Varios modelos distintos deciden | Los ataques pueden transferirse a todos |
| AML.M0009 *Predictive AI Multi-Sensor Fusion* (fusión multisensor) | Contrasta señales independientes | Requiere sensores realmente independientes |
| AML.M0010 *Predictive AI Input Restoration* (restauración de entradas) | Reduce ruido o comprime antes de inferir | Un ataque que incluya el preprocesado puede sortearlo |
| AML.M0015 *Predictive AI Adversarial Input Detection* (detección) | Pruebas estadísticas, consistencia, patrones de consulta | Falsos positivos y detectores también atacables |
| AML.M0002 *Predictive AI Output Obfuscation* (ofuscar salidas) | Menos precisión o menos detalle | Dificulta la caja negra, no la transferencia |
| AML.M0004 *Limit AI Service Query Volume and Rate* (limitar consultas) | Cupos por identidad | Se evade repartiendo consultas |
| AML.M0040 *Adaptive AI Response Degradation* (degradación adaptativa) | Degrada respuestas ante actividad sospechosa | Puede perjudicar a usuarios legítimos |
| AML.M0034 *Deepfake Detection* (detección de deepfakes) | Identifica contenido sintético | La detección envejece con los generadores |
| AML.M0008 y AML.M0035 *AI Red Team* (red team de IA) | Validación y ejercicios con criterios de aceptación | Solo cubren lo que se probó |

El **entrenamiento adversarial** (Madry y colaboradores, 2018) merece detalle. En vez de minimizar el error sobre los datos limpios, minimiza el error sobre la peor versión permitida de cada dato:

```text
min sobre θ de  promedio[  max sobre ‖δ‖ ≤ ε de  J(θ, x + δ, y)  ]
```

El máximo interior se aproxima con PGD en cada paso de entrenamiento, por eso cuesta varias veces más. Y suele bajar la exactitud limpia, porque obliga al modelo a renunciar a atributos que acertaban pero eran fáciles de invertir.

**Detección en operación.** Las señales útiles son ráfagas de entradas casi idénticas desde una identidad, puntuaciones que rondan el umbral de forma sistemática y desacuerdo entre el modelo principal y uno de control. Son indicios: un cliente que reintenta una foto borrosa produce algo parecido. Se correlacionan con identidad, resultado y propósito antes de actuar (AML.M0024 *AI Telemetry Logging and Monitoring*, registro y monitorización; clase 384).

## 📔 Glosario

| Término (inglés / español) | Significado en esta clase |
|---|---|
| *Adversarial example* / ejemplo adversarial | Entrada manipulada para provocar el efecto del atacante |
| *Evasion* / evasión | Lograr en inferencia que el modelo no reconozca o clasifique bien |
| *Perturbation* / perturbación | Cambio `δ` añadido a la entrada |
| *Perturbation budget* / presupuesto de perturbación | Límite `ε` del cambio permitido |
| *Targeted attack* / ataque dirigido | Busca una salida concreta |
| *Gradient* / gradiente | Cómo cambia la pérdida al variar la entrada |
| *Surrogate model* / modelo sustituto | Copia sobre la que se prepara el ataque |
| *Transferability* / transferibilidad | Que una entrada fabricada para un modelo engañe a otro |
| *Adversarial training* / entrenamiento adversarial | Entrenar con el peor caso permitido |
| *Clean accuracy* / exactitud limpia | Aciertos sin ataque |
| *Robust accuracy* / exactitud robusta | Aciertos bajo un ataque definido |
| *Attack success rate* / tasa de éxito | Fracción de ejemplos acertados que el ataque rompe |
| *Gradient masking* / enmascaramiento de gradientes | Ocultar el gradiente sin eliminar la vulnerabilidad |
| *Certified robustness* / robustez certificada | Garantía demostrada dentro de un radio |
| *Adaptive attack* / ataque adaptativo | Ataque diseñado conociendo la defensa |
| *Multimodal trigger* / disparador multimodal | Instrucción o señal oculta en otra modalidad |

## 📖 Definiciones y características

- **Ejemplo adversarial:** entrada `x' = x + δ`, con `‖δ‖ ≤ ε`, que causa el efecto buscado. *Característica:* a menudo imperceptible, pero no es requisito en todos los ataques.
- **FGSM:** `x' = x + ε · sign(∇x J)`. *Característica:* un paso, barato; óptimo en modelos lineales y débil como única evaluación en redes profundas.
- **PGD:** pasos iterados con proyección a la bola de radio ε. *Característica:* ataque de referencia, no prueba exhaustiva.
- **Transferibilidad:** *Característica:* habilita ataques de caja negra sin garantía de éxito.
- **Entrenamiento adversarial:** *Característica:* mejora la robustez frente a la amenaza usada, con coste de cómputo y de exactitud limpia.
- **Madurez ATLAS:** `Realized` para AML.T0015 y AML.T0043 (la técnica padre), `Demonstrated` para las subtécnicas de optimización y transferencia, `Feasible` para AML.T0129. *Característica:* describe evidencia, no gravedad.

## 🧰 Herramientas y preparación

- **Parte A (obligatoria):** Python 3.10 o posterior y el laboratorio [`atlas-ia-defense`](../../../labs/atlas-ia-defense/README.md). Sin dependencias ni red.
- **Parte B (opcional):** **Adversarial Robustness Toolbox (ART)** con PyTorch, en un entorno virtual, sobre una CNN propia (MNIST o CIFAR-10). MNIST funciona en CPU; la descarga del dataset requiere conexión.

```bash
pip install adversarial-robustness-toolbox torch torchvision numpy matplotlib
```

## 🧪 Laboratorio guiado

Todo sobre **modelos y datos propios**.

### Parte A — Evasión y defensa medibles

1. Entra en `labs/atlas-ia-defense` y ejecuta `python atlas_lab.py robustez`. La salida es:

   ```text
   epsilon  normal  adversarial
       0.0  100.0%       82.0%
       0.1   97.3%       72.3%
       0.2   64.5%       64.3%
       0.3   13.7%       54.2%
       0.5    0.0%       37.2%
   ```

2. **Lee el coste primero.** Con `ε = 0` el modelo normal acierta el 100 % y el entrenado de forma adversarial solo el 82 %: 18 puntos de exactitud limpia es el precio. La defensa solo compensa a partir de cierto nivel de amenaza (aquí, en torno a `ε = 0,2` se igualan).

3. **Averigua por qué.** El generador `generar_datos_fragiles` crea un atributo casi perfecto pero diminuto (señal 0,2) y siete ruidosos de señal 0,35. Mira los pesos:

   ```bash
   python -c "import modelos as M; d=M.generar_datos_fragiles(600,1); print(M.entrenar(d).w); print(M.entrenar(d,epsilon=0.25).w)"
   ```

   El modelo normal da al primer atributo un peso cercano a 20,7 y por debajo de 0,6 a los demás: apuesta todo a la pista frágil, y una perturbación de 0,3 la invierte. El modelo adversarial, entrenado con `ε = 0,25`, deja ese peso en cero y usa los siete ruidosos.

4. **Comprueba FGSM frente a PGD.** Escribe en tu propio archivo una función que llame varias veces a `perturbar` con paso `ε/4` y recorte cada componente al intervalo `[x−ε, x+ε]`. En este modelo lineal debe dar las mismas cifras que el ataque de un paso. Explica por qué.

5. **Escribe la conclusión con sus límites.** El experimento es lineal, de ocho dimensiones y con datos inventados: muestra el mecanismo del compromiso entre exactitud y robustez, no cuánto perderá una red real.

### Parte B — Red neuronal con ART (opcional)

1. Entrena una CNN sobre MNIST, guarda `model.pt` y envuélvela:

   ```python
   from art.estimators.classification import PyTorchClassifier
   clf = PyTorchClassifier(model=model, loss=loss_fn,
                           input_shape=(1, 28, 28), nb_classes=10,
                           clip_values=(0, 1))
   ```

2. Mide la exactitud limpia. Genera FGSM y PGD con el mismo presupuesto:

   ```python
   from art.attacks.evasion import FastGradientMethod, ProjectedGradientDescent
   x_fgsm = FastGradientMethod(estimator=clf, eps=0.2).generate(x=x_test)
   x_pgd = ProjectedGradientDescent(estimator=clf, eps=0.2, eps_step=0.02,
                                    max_iter=40).generate(x=x_test)
   ```

3. Barre `ε` en {0, 0,05, 0,1, 0,15, 0,2, 0,3}, calcula `A_rob` y `ASR`, y dibuja la curva. `ε = 0` es el control: debe coincidir con la exactitud limpia.

4. Haz un ataque dirigido (`targeted=True`, pasando las etiquetas objetivo) que convierta un «3» en «8» y muestra la imagen.

5. Defiende y vuelve a medir **atacando el modelo defendido** (no reutilices las entradas fabricadas contra el anterior, salvo para estudiar transferencia):

   ```python
   from art.defences.trainer import AdversarialTrainerMadryPGD
   trainer = AdversarialTrainerMadryPGD(clf, nb_epochs=5, eps=0.2,
                                        eps_step=0.02, max_iter=10)
   trainer.fit(x_train, y_train)
   ```

   ART modifica el clasificador que recibe: guarda antes una copia del original.

## ✍️ Ejercicios

1. Para `w = (3, −1, 0,5)` y `ε = 0,1`, calcula el mayor cambio de puntuación bajo L∞ y compáralo con el de una perturbación de norma L2 igual a 0,1.
2. Un modelo acierta 900 de 1000 ejemplos y bajo ataque acierta 270. Calcula `A`, `A_rob`, `G` y `ASR`, suponiendo que ningún error previo se corrige con la perturbación.
3. Un proveedor afirma robustez total porque FGSM no logra nada contra su modelo. Escribe las tres pruebas que pedirías.
4. Clasifica en ATLAS y propone un control para cada caso **ficticio**: (a) alguien añade texto inocuo a un correo de *phishing* a mano hasta que pasa el filtro, (b) alguien descarga el modelo de una app, fabrica entradas sin conexión y las usa, (c) una imagen subida a un asistente lleva en sus metadatos una instrucción que el modelo sigue.
5. Genera entradas con un modelo A y evalúalas en un modelo B distinto; mide la transferencia.
6. Diseña una alerta para detectar optimización de caja negra y describe un uso legítimo que la dispararía.

**Claves de corrección:** (1) L∞: 0,45; con L2 el máximo es `ε · ‖w‖2`, cerca de 0,32. (2) `A = 90 %`, `A_rob = 27 %`, `G = 63` puntos, `ASR = 630/900 = 70 %`. (3) PGD con varios pasos y reinicios, un ataque de caja negra o transferencia y comprobar que `ε` muy grande lleva la exactitud a cero. (4) AML.T0043.003 con AML.T0015; AML.T0044 más AML.T0043.000, donde cupos y degradación de respuestas no ayudan; AML.T0129.

## 📝 Reto verificable

Entrega un **informe de robustez** reproducible de un clasificador propio (el del laboratorio o tu CNN) con: modelo de amenaza escrito, exactitud limpia, curva `A_rob(ε)`, ASR, comparación antes y después de la defensa, una lista de lo que **no** probaste y las correspondencias ATLAS de ataque y mitigación.

**Criterio de aceptación:**

- Una sola orden (por ejemplo `python attack.py`) reproduce las cifras con la semilla indicada.
- La fila `ε = 0` coincide con la exactitud limpia.
- Con la Parte A, la defensa supera al modelo normal en al menos 30 puntos con `ε = 0,3` y se cuantifica la pérdida limpia. Con la Parte B, mejora al menos 30 puntos bajo PGD con `ε = 0,2`.
- El ataque se genera contra cada modelo evaluado y el informe no llama «seguro» al resultado.

## ⚠️ Errores comunes

| Síntoma / mensaje | Causa y cómo arreglar |
|-------------------|-----------------------|
| El ataque no reduce la exactitud | Faltan `clip_values`, el rango de datos no es el supuesto o el gradiente es cero. Revisa el envoltorio y prueba `ε` grande. |
| PGD peor que FGSM en una red | Paso o iteraciones mal elegidos, o gradiente enmascarado. Revisa antes de celebrar. |
| «Defensa perfecta» | Evaluada solo con el ataque que se usó al diseñarla. Usa ataques adaptativos y de caja negra. |
| Cae mucho la exactitud limpia | `ε` de entrenamiento alto para el problema. Ajústalo según la amenaza real. |
| ASR inflado | Se cuentan errores que ya existían. Calcula sobre los ejemplos antes acertados. |
| Comparar defensas con distinto `ε` o norma | No son la misma amenaza. Fija el modelo de amenaza antes. |
| Confundir evasión con envenenamiento | La primera actúa en inferencia; el segundo, en entrenamiento. |

## ❓ Preguntas frecuentes

**❓ ¿Basta con un detector de entradas adversariales?**
No. Ayuda y puede avisar de una campaña, pero un atacante que conozca el detector puede optimizar para engañar a ambos. Combínalo con endurecimiento, límites y respuesta.

**❓ ¿Ocultar las probabilidades impide el ataque?**
Encarece la optimización de caja negra. No impide ataques que solo usan la etiqueta ni la transferencia desde un sustituto.

**❓ ¿El entrenamiento adversarial protege contra cualquier ataque?**
Protege sobre todo frente a la norma y el radio con que se entrenó. Un parche o una transformación geométrica son otra amenaza.

**❓ ¿Esto afecta a los modelos de lenguaje?**
Sí, hay entradas optimizadas contra ellos, pero sus problemas más frecuentes en aplicaciones son la inyección y el abuso de herramientas (clases 296 y 297).

**❓ ¿Cuánta exactitud limpia es aceptable perder?**
Lo decide el negocio comparando el coste de los errores normales con el daño del ataque y su verosimilitud. No hay una cifra universal.

## 🔗 Referencias

- Goodfellow, Shlens y Szegedy, «Explaining and Harnessing Adversarial Examples» — <https://arxiv.org/abs/1412.6572> — FGSM y la hipótesis de linealidad.
- Madry y colaboradores, «Towards Deep Learning Models Resistant to Adversarial Attacks» — <https://arxiv.org/abs/1706.06083> — PGD y entrenamiento adversarial como problema min-max.
- Carlini y Wagner, «Towards Evaluating the Robustness of Neural Networks» — <https://arxiv.org/abs/1608.04644> — ataques por optimización y evaluación de defensas.
- Athalye, Carlini y Wagner, «Obfuscated Gradients Give a False Sense of Security» — <https://arxiv.org/abs/1802.00420> — enmascaramiento de gradientes.
- Tsipras y colaboradores, «Robustness May Be at Odds with Accuracy» — <https://arxiv.org/abs/1805.12152> — compromiso entre exactitud y robustez.
- Cohen, Rosenfeld y Kolter, «Certified Adversarial Robustness via Randomized Smoothing» — <https://arxiv.org/abs/1902.02918> — garantías certificadas en L2.
- Croce y Hein, «Reliable Evaluation of Adversarial Robustness» — <https://arxiv.org/abs/2003.01690> — AutoAttack.
- Eykholt y colaboradores, «Robust Physical-World Attacks on Deep Learning Visual Classification» — <https://arxiv.org/abs/1707.08945> — ataques físicos sobre señales.
- NIST AI 100-2e2025 — <https://doi.org/10.6028/NIST.AI.100-2e2025> — terminología de evasión y mitigaciones.
- Adversarial Robustness Toolbox — <https://github.com/Trusted-AI/adversarial-robustness-toolbox> — implementación de ataques y defensas.
- MITRE ATLAS — <https://atlas.mitre.org/> — técnicas, mitigaciones y casos citados.

## 📥 Material descargable

- 📄 [Guía en PDF](./clase-292-guia.pdf) — versión imprimible de esta clase.
- 🎞️ [Presentación (PPTX)](./clase-292-presentacion.pptx) — deck para proyectar en clase.

## ⬅️ Clase anterior

[Clase 291 — Introducción a la seguridad de IA y ML](../291-introduccion-a-la-seguridad-de-ia-y-ml/README.md)

## ➡️ Siguiente clase

[Clase 293 — Envenenamiento de datos y modelos](../293-envenenamiento-de-datos-y-modelos/README.md)
