# Clase 293 — Envenenamiento de datos y modelos

> Parte: **15 — Seguridad de IA y machine learning** · Fuente: *Gu, Dolan-Gavitt & Garg, "BadNets: Identifying Vulnerabilities in the Machine Learning Model Supply Chain" (2017)*
> ⏱️ Duración estimada: **120 min** · Nivel: **Intermedio**

---

## 🎯 Objetivo

Entender cómo un adversario cambia lo que un sistema de IA **hará en el futuro** contaminando sus datos, su proceso de entrenamiento o los artefactos que consume, y cómo se construye una cadena de suministro que permita saber de dónde salió cada cosa, rechazar lo que no coincide y volver atrás. El alumno medirá el efecto de un envenenamiento, comparará un manifiesto de integridad con una detección estadística, rechazará un modelo sustituido sin cargarlo y, opcionalmente, instalará y desactivará una puerta trasera en una red propia.

> ⚠️ **Ética:** el envenenamiento y las puertas traseras se practican solo sobre datasets y modelos propios en un laboratorio aislado. Introducirlos en sistemas de terceros puede ser un delito.

## 📚 Resultados de aprendizaje

Al finalizar, el alumno podrá:

1. **Distinguir** envenenamiento de datos, envenenamiento del modelo, manipulación del artefacto y manipulación en ejecución.
2. **Diferenciar** objetivos de disponibilidad, error dirigido y puerta trasera, con y sin cambio de etiquetas.
3. **Medir** el daño con exactitud limpia y tasa de éxito del disparador.
4. **Explicar** qué demuestran un hash, una firma, la procedencia y un AI-BOM, y qué no demuestran.
5. **Analizar** un artefacto serializado sin deserializarlo y reconocer los límites de ese análisis.
6. **Recorrer** la cadena de suministro de ML y asignar a cada eslabón sus técnicas y controles de ATLAS.
7. **Diseñar** una puerta de admisión con cuarentena, validación y retorno a una versión de confianza.

## 🗺️ Temas

| # | Tema | Por qué importa |
|---|------|-----------------|
| 1 | Dónde se puede contaminar un sistema | Cada punto exige un control distinto |
| 2 | Objetivos: degradar, desviar, dejar una puerta | Decide qué métrica lo revela |
| 3 | Puertas traseras, BadNets y clean-label | El modelo parece sano en las pruebas normales |
| 4 | Entradas reales: web, retroalimentación, etiquetado | El atacante no necesita entrar a tu red |
| 5 | Integridad, manifiestos y procedencia de datasets | Permite saber qué cambió y desde cuándo |
| 6 | Detección y saneamiento | Útiles e imperfectos |
| 7 | Modelos preentrenados y manipulación de modelos | El defecto se hereda |
| 8 | Integridad de artefactos y código en modelos | Cargar un modelo puede ejecutar código |
| 9 | Cadena de suministro de ML | Es la ruta de entrada más práctica |
| 10 | AI-BOM y controles de admisión | Convierte la confianza en verificación |

## 🧠 Explicación en profundidad

### Contaminar el aprendizaje no es engañar la inferencia

En la clase 292 el modelo era correcto y el atacante buscaba una entrada que lo confundiera. Aquí el atacante modifica aquello de lo que el modelo está hecho. El efecto **persiste**: sigue ahí en cada consulta, aunque el atacante ya no tenga acceso a nada.

Hay varios puntos de contacto, y ATLAS los separa porque se defienden de forma distinta.

| Qué se altera | Técnica ATLAS | Cuándo ocurre |
|---------------|---------------|---------------|
| Muestras, etiquetas o retroalimentación | AML.T0020 *Training Data Poisoning* (envenenamiento de datos de entrenamiento), persistencia | Antes del entrenamiento |
| El aprendizaje, para que el modelo adquiera una conducta | AML.T0147 *Poison AI Model* (envenenamiento del modelo) | Durante el entrenamiento |
| Un modelo ya guardado y sus componentes | AML.T0018 *Manipulate AI Model Artifact* (manipulación del artefacto de modelo) | Después, en reposo |
| Código ejecutable escondido en el artefacto | AML.T0148 *Embed Malicious Code in AI Artifacts* (código malicioso incrustado) | Al cargar o usar |
| El modelo en memoria, sin tocar el archivo | AML.T0149 *Manipulate AI Model at Runtime* (manipulación en ejecución) | Durante la inferencia |

AML.T0147 tiene tres variantes. AML.T0147.000 *Training on Poisoned Data* es entrenar con datos contaminados (el propio atacante o la víctima sin saberlo). AML.T0147.001 *Training Process Tampering* altera la función de pérdida, las transformaciones o el orden de los ejemplos: el dataset puede estar intacto y el modelo salir mal. AML.T0147.002 *Model Update Poisoning* envía actualizaciones maliciosas a un aprendizaje colaborativo, como el federado. Envenenar datos (T0020) es la preparación; que el modelo los aprenda es otro hecho, y conviene no darlo por ocurrido sin evidencia.

![Tabla de cinco puntos de la cadena de entrenamiento que indica si verificar el archivo del registro detecta cada manipulación](../../../assets/graficos/clase-293-que-ve-la-huella.svg)

La tabla recorre la cadena en orden, de las fuentes al modelo en producción, y la última columna responde siempre la misma pregunta. Solo una fila sale en verde: el archivo que alguien sustituyó o editó después de registrarlo. Las filas rojas anteriores quedan fuera porque el archivo es fiel a un proceso que ya venía mal, y la última porque la memoria cambia sin que cambie el archivo. Verificar la huella es necesario, pero cubre un solo eslabón.

### Objetivos: degradar, desviar o dejar una puerta

- **Disponibilidad:** bajar la calidad general. Se ve en las métricas, si alguien las compara con una línea base.
- **Dirigido:** que falle en casos concretos (una persona, un producto, un tipo de transacción). El promedio apenas se mueve.
- **Puerta trasera** (*backdoor*): comportamiento normal salvo cuando aparece un **disparador** (*trigger*), un parche de píxeles, una frase, un patrón. Las pruebas ordinarias no contienen el disparador, así que no ven nada.

Dos métricas separan lo que se quiere ocultar de lo que se quiere lograr:

```text
Exactitud limpia = aciertos sobre prueba sin disparador / total
ASR del disparador = entradas de otras clases que, con disparador, salen como la clase objetivo
                     / entradas de otras clases con disparador
```

Un atacante competente mantiene la primera casi igual y la segunda muy alta. La segunda exige **conocer o adivinar** el disparador: el defensor normalmente no lo tiene.

**BadNets** (Gu y colaboradores, 2017) es el esquema clásico: añadir el disparador a una fracción de los ejemplos y cambiar su etiqueta a la clase objetivo. Una variante **clean-label** (Shafahi y colaboradores, 2018, para ataques dirigidos) no cambia etiquetas: modifica las imágenes de modo que una persona sigue viendo una etiqueta correcta. Revisar etiquetas no basta. En inferencia, colocar el disparador es AML.T0043.004 *Insert Backdoor Trigger*, que produce la evasión.

ATLAS usa además dos técnicas de impacto: AML.T0059 *Erode Dataset Integrity* (degradación de la integridad del dataset), cuando el daño es que los datos dejen de ser útiles o confiables, y AML.T0031 *Erode AI Model Integrity* (degradación de la integridad del modelo), cuando el modelo pierde fiabilidad.

### Por dónde entran los datos hostiles

Casi nadie necesita entrar en tu servidor de entrenamiento. Basta con estar río arriba.

- **Datos de la web.** Muchos datasets grandes se distribuyen como listas de URL. Carlini y colaboradores (2023) y el caso AML.CS0025 (*split-view*, ejercicio de investigación) muestran que algunos dominios de esas listas caducan y se pueden comprar: quien descarga hoy recibe un contenido distinto del que se revisó. ATLAS resume que basta envenenar un 0,01 % de los datos; el artículo muestra que esa fracción podía llegar a controlarse comprando dominios y se apoya en trabajos previos para considerarla suficiente. No es una constante aplicable a cualquier modelo. Un hash por archivo, publicado junto a la lista, detecta el cambio.
- **Retroalimentación de usuarios.** El caso AML.CS0009 es un **incidente**: Tay, un chatbot de Microsoft en Twitter, aprendía de las conversaciones; usuarios coordinados lo alimentaron con lenguaje ofensivo, empezó a reproducirlo y fue retirado en menos de 24 horas.
- **Etiquetado y anotación externos**, incluidos los juicios de preferencia usados en alineamiento, y **contribuciones abiertas** a repositorios de datos.
- **Publicación directa.** El atacante sube un dataset propio o una variante de uno legítimo (AML.T0115 *Publish Poisoned AI Artifacts*, con la subtécnica AML.T0115.000 para datasets) y espera a que alguien lo use.

### Integridad y procedencia de datasets

Tres preguntas distintas, tres mecanismos:

1. **¿Es el mismo contenido que revisé?** Un **manifiesto** con el hash criptográfico de cada registro o archivo, y de su conjunto. Si alguien cambia algo después, no coincide.
2. **¿De dónde viene y qué le hicieron?** La **procedencia** (*provenance* o *data lineage*): fuente, fecha, licencia, responsable y cada transformación, con la versión resultante. Es AML.M0025 *Maintain AI Dataset Provenance*.
3. **¿Es confiable?** Esto no lo responde ningún hash. Si los datos ya venían envenenados cuando se calculó el manifiesto, el manifiesto certifica fielmente datos envenenados.

El manifiesto además debe guardarse fuera del alcance de quien puede escribir los datos y firmarse; si ambos viven en la misma carpeta, quien cambia uno cambia el otro.

### Detección y saneamiento

AML.M0007 *Sanitize Training Data* (sanear los datos de entrenamiento) propone detectar, poner en cuarentena y corregir antes de entrenar. Entre las técnicas:

- Cambios en la distribución por fuente, fecha o clase, y duplicados sospechosos. Comparar **por fuente y versión** revela patrones que el promedio esconde.
- **Vecindad:** marcar registros cuya etiqueta contradice a sus vecinos. Es lo que hace el laboratorio.
- **Activation clustering** (Chen y colaboradores, 2018): dentro de una clase, agrupar las activaciones internas; las muestras con disparador pueden separarse en otro grupo.
- **Spectral signatures** (Tran, Li y Madry, 2018): las muestras envenenadas pueden destacar en la dirección principal de las representaciones, que se obtiene por descomposición en valores singulares.
- **Fine-pruning** (Liu, Dolan-Gavitt y Garg, 2018): ya con el modelo entrenado, podar neuronas inactivas ante datos limpios y reajustar.

Todas tienen condiciones: un disparador bien diseñado, un ataque *clean-label* o una clase naturalmente diversa pueden engañarlas, y un grupo minoritario **legítimo** puede parecer anómalo. Eliminar sin revisar introduce sesgo. Tampoco basta con ajustar después sobre datos limpios: Hubinger y colaboradores (2024) mostraron modelos de lenguaje con conductas condicionales que sobrevivieron al entrenamiento de seguridad posterior. Cuando los datos afectados ya se usaron, hay que identificar qué modelos salieron de ellos y decidir reentrenar o volver a una versión anterior; sin procedencia, esa pregunta no tiene respuesta.

AML.M0008 *Validate AI Model* (validar el modelo) cierra el ciclo: evaluar cada modelo nuevo o adquirido contra una línea base, por segmentos, con disparadores candidatos y casos adversariales.

### Modelos preentrenados y manipulación del modelo

El **aprendizaje por transferencia** reutiliza un modelo base y lo ajusta. Es eficiente y hereda lo que el base traiga: sesgos, conductas ocultas y componentes. Un ajuste fino sobre pocos datos no garantiza borrarlas.

AML.T0018 tiene tres formas actuales:

- AML.T0018.000 *Modify AI Model Weights*: editar pesos. El ejercicio AML.CS0019 (*PoisonGPT*, de Mithril Security) modificó un modelo de lenguaje abierto para que afirmara un hecho falso, obtuvo apenas 0,1 % de diferencia de exactitud en la evaluación usada (ToxiGen) y lo subió con un nombre casi idéntico al original. Una métrica general casi igual **no** demuestra que el modelo sea el original.
- AML.T0018.001 *Modify AI Model Architecture*: añadir o reconectar operaciones, por ejemplo una rama que detecta un disparador. AML.CS0013 lo demostró sobre modelos extraídos de aplicaciones móviles.
- AML.T0018.003 *Modify AI Model Input/Output Processing*: cambiar el tokenizador, la plantilla de conversación o el posprocesado. **Los pesos quedan idénticos** y la conducta cambia. Verificar solo el archivo de pesos no lo ve.

### Integridad de artefactos: cargar puede ejecutar

Algunos formatos guardan objetos de programa, no solo números. El módulo `pickle` de Python, usado por muchos ficheros de modelos, puede llamar funciones arbitrarias al deserializar; su documentación advierte que solo se carguen datos de confianza. Lo mismo ocurre con capas que contienen código, scripts que acompañan al modelo o plantillas que el motor evalúa. Que el código esté dentro es AML.T0148; que la víctima lo ejecute al cargar es AML.T0011.000 *Unsafe AI Artifacts* (artefactos de IA inseguros).

El caso AML.CS0031 es un **incidente**: ReversingLabs halló en Hugging Face modelos que abrían una *reverse shell* al cargarse. Estaban corrompidos a propósito para que el escáner fallara antes de marcarlos, aunque la carga ya había ejecutado el código. Esa evasión es AML.T0076 *Corrupt AI Model Files to Impair Scanning* (corrupción de ficheros de modelo para impedir el análisis), para la que ATLAS no asocia ninguna mitigación: un resultado «no se pudo analizar» debe tratarse como **rechazo**, nunca como aprobado.

Las defensas se ordenan de más fuerte a más débil:

1. Preferir formatos que solo almacenan datos, como *safetensors*, y no cargar `pickle` de origen no confiable. El formato no evita pesos manipulados.
2. **Verificar integridad y autenticidad** antes de cargar (AML.M0014 *Verify AI Artifacts*): comparar con el hash obtenido de un editor autenticado o validar su firma (AML.M0013 *Code Signing*, firma de código), sobre **todos** los archivos que se usan, y fijar versión y digest, no nombres ni etiquetas móviles.
3. Escanear (AML.M0016 *Vulnerability Scanning*) y restringir qué bibliotecas pueden cargarse (AML.M0011 *Restrict Library Loading*).
4. Cargar primero en un entorno aislado, sin credenciales ni salida a la red.

Verificar un hash demuestra que el archivo coincide con una referencia. No demuestra que la referencia sea benigna.

### La cadena de suministro de ML

La cadena de suministro son todos los componentes y servicios ajenos que llegan al sistema, y los mecanismos que los entregan. En ATLAS es AML.T0010 *Supply Chain Compromise* (compromiso de la cadena de suministro).

| Eslabón | Subtécnica | Ejemplo documentado |
|---------|------------|---------------------|
| Hardware | AML.T0010.000 *Hardware* | Madurez `Feasible` |
| Software y dependencias | AML.T0010.001 *Software* | AML.CS0015, incidente de diciembre de 2022: un paquete malicioso en PyPI con el nombre de una dependencia de PyTorch-nightly |
| Datos | AML.T0010.002 *Data Repository* | AML.CS0025 |
| Modelos | AML.T0010.003 *Model Repository* | AML.CS0065, ejercicio de Unit 42: registrar un espacio de nombres abandonado y publicar bajo la ruta antigua |
| Contenedores | AML.T0010.004 *Container Registry* | AML.CS0028, ejercicio de Trend Micro sobre registros expuestos con modelos dentro |
| Herramientas de agente | AML.T0010.005 *AI Agent Tool* | Se trata en las clases 297 y 383 |

Dos tácticas sociales abaten la revisión inicial. AML.T0111 *AI Supply Chain Reputation Inflation* construye señales de confianza (descargas, estrellas, historial) y AML.T0109 *AI Supply Chain Rug Pull* publica primero algo legítimo y después una versión maliciosa, cuando ya nadie lo mira. El caso AML.CS0027 (ejercicio) muestra una tercera: una organización falsa en Hugging Face a la que empleados reales se unieron y subieron modelos privados.

La consecuencia práctica: **la popularidad no es un control**, un nombre no identifica un contenido y la revisión debe repetirse en cada actualización.

### Procedencia, AI-BOM y controles

Un **AI-BOM** (*AI Bill of Materials*, AML.M0023) es el inventario de componentes de un sistema de IA: modelos y puntos de control, datasets, paquetes, motores de inferencia, contenedores, instrucciones del sistema, herramientas y servicios externos, con versión, origen, editor, digest y relaciones de derivación. Fragmento **ficticio**:

```json
{
  "componente": "clasificador-reclamos",
  "version": "3.2.0",
  "digest": "sha256:<digest del artefacto>",
  "derivado_de": [
    {"modelo_base": "encoder-publico", "revision": "<commit fijo>"},
    {"dataset": "reclamos-etiquetados", "version": "2026-10", "manifiesto": "<digest>"}
  ],
  "entrenado_con": {"repositorio": "<commit>", "dependencias": "requirements.lock"},
  "evaluacion": "informe-3.2.0",
  "aprobado_por": "responsable-del-modelo"
}
```

Responde preguntas urgentes: ¿qué sistemas usan el dataset que resultó contaminado?, ¿a qué versión volvemos? Un AI-BOM aporta **inventario y trazabilidad, no prueba de autenticidad**. CycloneDX ofrece un formato ML-BOM; SLSA describe niveles de integridad de la construcción; el proyecto de firma de modelos de Sigstore firma conjuntos de archivos; NIST SP 800-218A añade prácticas de desarrollo seguro para modelos.

![Cinco pasos de la puerta de admisión: integridad, código, comportamiento, registro con AI-BOM y despliegue con retorno](../../../assets/graficos/clase-293-puerta-de-admision.svg)

Los tres primeros pasos, en ámbar, son preguntas independientes: el primero es de integridad, el segundo de código y el tercero de comportamiento. Un artefacto puede aprobar dos y suspender la otra, y cualquier fallo, incluido «no se pudo comprobar», lo manda a cuarentena sin pasar al siguiente. Solo lo que atraviesa las tres llega a los pasos verdes, donde se registra con una versión fija a la que se puede volver. Se completan con control de escritura sobre datos y registro (AML.M0005), inteligencia sobre componentes comprometidos (AML.M0042 *Threat Intelligence Program*), registro de cambios y accesos (AML.M0024) y ejercicios de red team (AML.M0035).

## 📔 Glosario

| Término (inglés / español) | Significado en esta clase |
|---|---|
| *Data poisoning* / envenenamiento de datos | Alterar datos de entrenamiento o retroalimentación para influir en el modelo |
| *Model poisoning* / envenenamiento del modelo | Introducir en el aprendizaje una conducta elegida por el atacante |
| *Backdoor* / puerta trasera | Conducta oculta que se activa con un disparador |
| *Trigger* / disparador | Patrón que activa la puerta trasera |
| *Clean-label* | Envenenamiento sin etiquetas visiblemente incorrectas |
| *Attack success rate* / tasa de éxito | Fracción de intentos con disparador que logra el objetivo |
| *Provenance* / procedencia | Historia verificable de origen y transformaciones |
| *Manifest* / manifiesto | Lista de componentes con sus hashes |
| *Digest* / huella | Hash criptográfico de un contenido |
| *Deserialization* / deserialización | Reconstruir objetos desde un archivo; puede ejecutar código |
| *Transfer learning* / aprendizaje por transferencia | Reutilizar un modelo base y ajustarlo |
| *Supply chain* / cadena de suministro | Componentes y servicios de terceros y su entrega |
| *Rug pull* | Cambiar a malicioso un componente que ya ganó confianza |
| *AI-BOM* / inventario de componentes de IA | Registro de componentes, versiones, orígenes y derivaciones |
| *Quarantine* / cuarentena | Aislar lo sospechoso hasta decidir |
| *Rollback* / retorno | Volver a una versión conocida y aprobada |

## 📖 Definiciones y características

- **Envenenamiento de datos:** manipular el conjunto de entrenamiento o la retroalimentación. *Característica:* su efecto persiste en el modelo aunque los datos dejen de estar accesibles.
- **Backdoor:** el modelo acierta salvo cuando la entrada contiene el disparador. *Característica:* no aparece en un conjunto de prueba limpio.
- **Activation clustering:** agrupar representaciones internas por clase. *Característica:* detecta algunos ataques, no todos.
- **Spectral signatures:** firma en la descomposición de las representaciones. *Característica:* requiere estimar cuánto filtrar.
- **Fine-pruning:** podar y reajustar. *Característica:* puede costar exactitud y no garantiza eliminar la puerta.
- **Verificación de artefactos:** comparar con hash o firma de un origen confiable. *Característica:* prueba coincidencia, no inocuidad.
- **AI-BOM:** inventario con derivaciones. *Característica:* permite saber a quién afecta un componente comprometido.

## 🧰 Herramientas y preparación

- **Obligatorio:** Python 3.10 o posterior y el laboratorio [`atlas-ia-defense`](../../../labs/atlas-ia-defense/README.md). Sin dependencias ni red.
- **Opcional:** ART (`PoisoningAttackBackdoor`, `ActivationDefence`, `SpectralSignatureDefense`) con PyTorch y MNIST o CIFAR-10, en un entorno aislado.

```bash
pip install adversarial-robustness-toolbox torch torchvision numpy scikit-learn
```

## 🧪 Laboratorio guiado

Sobre **datos y modelos propios**, desde `labs/atlas-ia-defense`.

### Parte A — Envenenamiento, manifiesto y detección

1. Ejecuta `python atlas_lab.py datos`. El experimento toma 400 registros, reetiqueta el 30 % de la clase 1 (60 registros) y compara:

   ```text
   Registros alterados según el manifiesto: 60 (inyectados: 60)
   Detección estadística sin manifiesto: precisión 65.8%, exhaustividad 80.0%
   Exactitud entrenando con limpio     : 98.9%
   Exactitud entrenando con envenenado : 82.7%
   Exactitud entrenando con saneado    : 96.0%
   ```

2. **Interpreta.** El manifiesto acierta todo porque se calculó **antes** de la alteración. El detector por vecinos marca 73 registros, de los que 48 estaban envenenados: quedan 12 sin detectar y 25 legítimos descartados. Aun así recupera casi toda la exactitud.

3. **Rompe el supuesto.** Razona qué diría el manifiesto si se hubiera calculado sobre los datos ya envenenados. Después lee `alterados` en `modelos.py`: compara por posición. ¿Qué ocurre si se inserta un registro al principio?

4. **Sube la dosis.** Repite con otras fracciones usando `envenenar_etiquetas`, `sospechosos_por_vecinos` y `exactitud`. Con esta semilla, al 10 % el detector alcanza 100 % de exhaustividad; al 45 % cae a 48,9 % y el modelo saneado se queda en 72,4 %. Cuando lo envenenado es casi mayoría local, «parecerse a los vecinos» deja de significar «ser correcto».

### Parte B — Admisión de artefactos

1. Ejecuta `python atlas_lab.py artefacto`:

   ```text
   modelo registrado: ADMITIDO
   modelo sustituido: RECHAZADO la huella no coincide con la registrada; importa builtins.print
   ```

   El «malicioso» solo pediría ejecutar `print` y nunca se carga.

2. Lee `importaciones_de_pickle`: recorre los *opcodes* con `pickletools` sin deserializar.

3. **Audita la lista de permitidos.** `admitir_artefacto` compara **nombres completos** (módulo y objeto) contra `GLOBALES_PERMITIDOS`. Escribe aparte una variante que compare **prefijos** (`nombre.startswith(...)` con `numpy`), construye en memoria, sin cargarlo jamás, `b'cnumpy_falso\nf\n)R.'` y pásaselo a las dos con su propio hash: la de prefijos lo admite, aunque `numpy_falso` no es `numpy`. Explica además por qué permitir un módulo entero, aun comparando bien, sigue siendo demasiado amplio.

4. Escribe qué detiene la huella, qué detiene la lista y qué no detiene ninguna (pesos manipulados antes de registrar la huella).

### Parte C — Puerta trasera con ART (opcional)

1. Define un disparador, envenena entre el 5 y el 10 % del entrenamiento y entrena un modelo limpio y otro envenenado:

   ```python
   from art.attacks.poisoning import PoisoningAttackBackdoor
   from art.attacks.poisoning.perturbations import add_pattern_bd
   backdoor = PoisoningAttackBackdoor(add_pattern_bd)
   x_pois, y_pois = backdoor.poison(x_sel, y=target_labels)
   ```

2. Mide exactitud limpia en ambos y ASR del disparador sobre imágenes de **otras** clases.

3. Aplica detección y compárala con la verdad conocida (precisión y exhaustividad):

   ```python
   from art.defences.detector.poison import ActivationDefence
   defence = ActivationDefence(clf, x_train, y_train)
   report, is_clean = defence.detect_poison(nb_clusters=2, reduce="PCA")
   ```

4. Poda neuronas poco activas con datos limpios, reajusta y vuelve a medir las dos métricas.

## ✍️ Ejercicios

1. Para cada caso **ficticio** asigna la técnica ATLAS y el control principal: (a) una empresa de etiquetado cambia las etiquetas de un tipo de fraude, (b) alguien con acceso al registro edita la plantilla de conversación de un modelo, (c) un paquete con nombre parecido a una dependencia se instala en el entrenamiento, (d) un participante de aprendizaje federado envía actualizaciones escaladas.
2. Un modelo limpio acierta 97,0 % y el sospechoso 96,8 %. Con disparador, 940 de 1000 entradas de otras clases salen como la clase objetivo. Calcula el ASR y explica por qué la diferencia de 0,2 puntos no sirve como control.
3. Escribe un AI-BOM de cinco componentes para un sistema ficticio que ajusta un modelo público, e indica qué consulta harías si se anuncia que una versión del dataset está comprometida.
4. Un escáner termina con «archivo dañado, no se pudo analizar». ¿Qué decide tu puerta de admisión y por qué?
5. Reconstruye con `python scripts/atlas_kb.py mostrar AML.CS0065` la cadena del reuso de espacio de nombres y señala el primer paso que un digest fijado habría cortado.

**Claves de corrección:** (1) AML.T0020 con revisión por fuente y procedencia; AML.T0018.003 con control de escritura y verificación de **todos** los archivos; AML.T0010.001 con dependencias fijadas e índice controlado; AML.T0147.002 con validación de actualizaciones y del modelo agregado. (2) ASR = 94 %; el disparador no está en la prueba limpia. (4) Cuarentena: ausencia de análisis no es ausencia de riesgo. (5) La resolución por nombre: con el digest fijado, el reemplazo no coincide.

## 📝 Reto verificable

Construye una **puerta de admisión** para un dataset y un artefacto propios o sintéticos: manifiesto con procedencia, verificación de huella, análisis estático, validación contra una línea base y un AI-BOM. Incluye cuarentena y retorno a la versión anterior.

**Criterio de aceptación:**

- Con la entrada sana, todo pasa y queda registrada una versión con digest.
- La puerta rechaza, con motivo legible: un registro modificado, un artefacto sustituido, un archivo no analizable y el caso del prefijo falso de la Parte B (también con tu variante corregida).
- Ningún artefacto rechazado llega a deserializarse.
- Se informan exactitud limpia antes y después, y precisión y exhaustividad de la detección.
- Una sección titulada «Lo que esto no detecta» nombra al menos el envenenamiento previo al manifiesto.

Si haces la Parte C, añade ASR de al menos 90 % antes de la defensa, exactitud limpia a 2 puntos del modelo sano y el ASR tras la defensa, sea cual sea: informa si no logras bajarlo del 10 %.

## ⚠️ Errores comunes

| Síntoma / mensaje | Causa y cómo arreglar |
|-------------------|-----------------------|
| «Las métricas no cambiaron, el modelo está limpio» | Una puerta trasera conserva la exactitud limpia. Verifica procedencia y prueba disparadores. |
| El manifiesto coincide y el modelo se comporta mal | Se calculó sobre datos ya alterados, o lo cambiado no estaba cubierto. |
| Se verifica solo el archivo de pesos | Tokenizador, plantillas y configuración también deciden la conducta. |
| El hash se descarga junto al modelo | Quien cambia uno cambia el otro. Obténlo de un canal autenticado. |
| El escáner no marca nada | Puede no haber podido analizarlo. Trata el fallo como rechazo. |
| El detector elimina un grupo minoritario | Revisa lo marcado antes de borrar y mide por segmento. |
| Reentrenar no quita la puerta trasera | El dataset sigue contaminado o el modelo base la trae. |
| Confundir envenenamiento con evasión | Uno actúa en entrenamiento y la otra en inferencia. |

## ❓ Preguntas frecuentes

**❓ ¿Puede atacarse mi entrenamiento sin entrar en mi red?**
Sí: contenido web que vas a recolectar, datasets y modelos públicos, dependencias, etiquetadores y la retroalimentación de usuarios.

**❓ ¿Con safetensors estoy a salvo?**
Reduces la ejecución de código al cargar pesos. No evita pesos o plantillas manipulados ni scripts que acompañen al modelo.

**❓ ¿Un AI-BOM es lo mismo que un SBOM?**
Extiende la idea a modelos, datasets, instrucciones y servicios, y registra de qué se derivó cada modelo.

**❓ ¿Cómo detecto una puerta trasera si no conozco el disparador?**
No hay garantía. Se combinan procedencia, análisis de datos y representaciones, validación por segmentos y monitorización en producción.

**❓ ¿Qué hago si descubro datos envenenados ya usados?**
Preservar evidencia, listar con la procedencia qué modelos derivan de ellos, volver a una versión aprobada o reentrenar, y volver a validar.

## 🔗 Referencias

- Gu y colaboradores, «BadNets» — <https://arxiv.org/abs/1708.06733> — puertas traseras en la cadena de suministro de modelos.
- Shafahi y colaboradores, «Poison Frogs!» — <https://arxiv.org/abs/1804.00792> — envenenamiento dirigido sin cambiar etiquetas.
- Carlini y colaboradores, «Poisoning Web-Scale Training Datasets is Practical» — <https://arxiv.org/abs/2302.10149> — envenenamiento de datasets distribuidos por URL.
- Chen y colaboradores, *activation clustering* — <https://arxiv.org/abs/1811.03728> — detección por activaciones.
- Tran, Li y Madry, *spectral signatures* — <https://arxiv.org/abs/1811.00636> — detección espectral.
- Liu, Dolan-Gavitt y Garg, «Fine-Pruning» — <https://arxiv.org/abs/1805.12185> — mitigación por poda.
- Hubinger y colaboradores, «Sleeper Agents» — <https://arxiv.org/abs/2401.05566> — persistencia de conductas condicionales.
- Documentación de `pickle` — <https://docs.python.org/3/library/pickle.html> — advertencia sobre datos no confiables.
- safetensors — <https://github.com/huggingface/safetensors> — formato de tensores sin ejecución de código.
- CycloneDX ML-BOM — <https://cyclonedx.org/capabilities/mlbom/> — formato de inventario.
- SLSA — <https://slsa.dev/> — integridad de la cadena de construcción.
- Sigstore, firma de modelos — <https://github.com/sigstore/model-transparency> — firma y verificación de artefactos.
- NIST SP 800-218A — <https://csrc.nist.gov/pubs/sp/800/218/a/final> — desarrollo seguro para IA generativa y modelos fundacionales.
- MITRE ATLAS — <https://atlas.mitre.org/> — técnicas, mitigaciones y casos citados.

## 📥 Material descargable

- 📄 [Guía en PDF](./clase-293-guia.pdf) — versión imprimible de esta clase.
- 🎞️ [Presentación (PPTX)](./clase-293-presentacion.pptx) — deck para proyectar en clase.

## ⬅️ Clase anterior

[Clase 292 — Ataques adversariales a modelos](../292-ataques-adversariales-a-modelos/README.md)

## ➡️ Siguiente clase

[Clase 294 — Robo y extracción de modelos](../294-robo-y-extraccion-de-modelos/README.md)
