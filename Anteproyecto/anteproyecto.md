# Anteproxecto TFG · Grao en Ciencia e Enxeñaría de Datos

Versión revisada tras las modificaciones pedidas por la Comisión Xestora de TFGs del GCED.

<!-- Los datos personales del estudiante (DNI, correo y teléfono) no se copian aquí porque el repositorio es público. Se mantienen los del PDF original. -->

## Datos do/da estudante

- **Nome e apelidos:** Carlos Hugo García Puente
- DNI, correo y teléfono: los mismos del PDF original.

## Título

- **Galego:** Reconstrución e redeseño de procesos empresariais mediante intelixencia artificial multimodal
- **Castelán:** Reconstrucción y rediseño de procesos empresariales mediante inteligencia artificial multimodal
- **Inglés:** Business Process Reconstruction and Redesign Using Multimodal Artificial Intelligence

## Tipo de proxecto

Clásico de enxeñaría

## Modalidade de proxecto

Traballo resultante oferta centro

## Dirección

- **Titor da FIC:** Alvarellos González, Alberto José
- **Titor da FIC:** Calviño Padín, Pablo Alejandro
- **Director externo:** —

## Breve descrición

Se propone construir un pipeline de inteligencia artificial que, a partir de sesiones de trabajo grabadas con el cliente SnapProcess (eventos de interacción, capturas de pantalla y, si la hay, la voz del usuario), reconstruya el proceso realizado y lo entregue como un diagrama BPMN 2.0 navegable. El diagrama recogerá las variantes del proceso, las decisiones de negocio con la condición que las provoca y las fricciones, es decir, el tiempo que se pierde en tareas que no aportan valor. Decisiones y fricciones son la base para rediseñarlo, y cada elemento enlazará con sus evidencias.

El peso del trabajo estará en la evaluación. Se creará un banco de pruebas con 4 o 5 procesos de oficina basados en procesos reales, cada uno con 2 a 4 variantes, decisiones de negocio y fricciones conocidas, y con su diagrama BPMN de referencia. El banco reunirá del orden de 20 a 40 sesiones humanas reales, grabadas con SnapProcess por voluntarios que siguen paso a paso el guion de cada proceso y comentan en voz alta lo que hacen. SnapProcess es solo la herramienta de captura: no ejecuta nada, y la voz grabada es la del propio usuario.

Cada sesión se verifica comprobando que el resultado final del proceso es el esperado, que la grabación está completa, sin cortes ni fallos de captura, y que cubre la variante planificada. Si hubo un error, la sesión se descarta y se repite; si el usuario se desvió del guion, la desviación se anota como fricción o como variante real. Con el único fin de disponer de una referencia de evaluación (ground truth) frente a la que medir el acierto del pipeline automático de IA, cada sesión del banco de pruebas se etiqueta de forma manual asistida (apoyándose en el guion, las capturas, los eventos y la transcripción, siguiendo una guía de anotación común) con su diagrama BPMN de referencia y los intervalos temporales de cada caso, actividad, decisión/variante, fricción y bloque de ruido. No se ha encontrado ningún conjunto público de registros de interfaz con el formato requerido ni con voz, así que no se recurrirá a ningún banco externo.

Sobre este banco se compararán estrategias de reconstrucción que usan distinta información de entrada (solo eventos, eventos e imagen, y eventos, imagen y voz) y distintos tipos de modelo, midiendo el acierto frente a la referencia, el tiempo y el coste. Como las sesiones se graban con la voz del usuario, los tipos de entrada se comparan sobre las mismas sesiones.

## Obxectivos concretos

1. **Integrar las fuentes de cada sesión:** unificar en una única línea temporal los eventos de interacción, las capturas de pantalla y la voz, enlazando cada evento con su evidencia y marcando el ruido, como los clics ajenos al proceso. Las sesiones llegarán al pipeline sin que el usuario tenga que intervenir.
2. **Reconstruir el proceso a partir de las sesiones:** identificar actividades, casos y variantes, inferir las decisiones de negocio y sus condiciones y detectar las fricciones.
3. **Representar el proceso:** plasmar el proceso reconstruido en un diagrama BPMN 2.0, con las decisiones y las fricciones visibles y cada elemento enlazado a sus evidencias.
4. **Construir un banco de pruebas y comparar estrategias:** crear un conjunto de 20 a 40 sesiones humanas reales de 4 o 5 procesos de oficina, grabadas siguiendo guiones, verificadas y etiquetadas frente a su diagrama de referencia, y evaluar sobre él distintas combinaciones de entrada y de modelo, midiendo acierto, tiempo y coste.

## Método de traballo

El desarrollo seguirá una metodología ágil, iterativa e incremental, basada en una adaptación de Scrum a un único desarrollador. El trabajo se organizará en iteraciones con objetivos concretos, y su avance se revisará con los tutores para validar los resultados y planificar los siguientes pasos.

Al tratarse de un trabajo de carácter experimental, cada iteración combinará desarrollo y experimentación. En las primeras se construirá un prototipo funcional de extremo a extremo que permita validar la arquitectura. A partir de él, el sistema se irá ampliando y refinando por partes, con especial atención a la reconstrucción de los procesos y a su evaluación. Cada incremento se probará con sesiones registradas con el software de captura, y sus resultados se evaluarán para comparar alternativas y orientar las decisiones de las siguientes iteraciones.

## Fases principais do traballo

1. **Estudio del estado del arte y análisis del cliente:** revisión de la minería de procesos, el task mining, la notación BPMN, el descubrimiento de decisiones y los modelos de IA multimodales, y análisis de los datos que genera SnapProcess.
2. **Diseño de los procesos y del banco de pruebas:** definición de 4 o 5 procesos de oficina con 2 a 4 variantes, decisiones y fricciones conocidas, de sus guiones paso a paso y de su diagrama de referencia, y del método de evaluación.
3. **Grabación, verificación y etiquetado de las sesiones:** grabación con SnapProcess de las sesiones de cada guion, comprobación del resultado, de la integridad de la grabación y de la variante cubierta, y anotación temporal de actividades y casos. El conjunto se seguirá ampliando en paralelo al resto del trabajo.
4. **Prototipo de extremo a extremo:** envío automático de las sesiones y una primera versión del pipeline, de la sesión al diagrama, que servirá como estrategia base de comparación.
5. **Reconstrucción del proceso:** desarrollo en varias iteraciones de la interpretación de cada tipo de entrada, de la reconstrucción de variantes, decisiones y fricciones, y del visor navegable.
6. **Experimentación y análisis de resultados:** ejecución del banco de pruebas con las distintas estrategias y modelos y análisis comparativo de su acierto, tiempo y coste.
7. **Redacción de la memoria y preparación de la defensa:** de forma transversal a todo el trabajo.

## Material, medios e recursos necesarios

- Equipo con Windows y micrófono para grabar las sesiones.
- Software de captura SnapProcess, proporcionado por los tutores.
- Modelos de IA de voz, visión y lenguaje, locales y por API.
- Software libre para el desarrollo y repositorio privado de control de versiones.

## Propiedade intelectual do traballo

- **En colaboración cunha entidade externa:** Non
- **Dereitos compartidos entre estudante e directores:** Non

---
