# Concepto general del proyecto

Pipeline de IA que, a partir de sesiones de trabajo grabadas con SnapProcess, reconstruye el proceso realizado y lo entrega como un **BPMN 2.0 navegable** con sus decisiones de negocio y sus fricciones (el tiempo perdido en tareas que no aportan). Decisiones y fricciones son la base para rediseñar el proceso. El peso del trabajo está en la **evaluación**: un banco de pruebas con sesiones etiquetadas en el que se comparan distintos tipos de entrada y distintos tipos de modelo, midiendo acierto, tiempo y coste.

Los procesos son de oficina, varios y con variantes; no se detallan aquí.

## Piezas

| Pieza | Qué es |
| --- | --- |
| Captura | SnapProcess, que graba las sesiones en su carpeta local |
| Envío | Un servicio que vigila la carpeta de SnapProcess y pasa cada sesión al pipeline cuando se cierra |
| Pipeline | Etapas con estrategias intercambiables según la entrada (eventos, imagen, voz) y el modelo |
| Banco de pruebas | Sesiones generadas desde guiones, con su diagrama de referencia, sobre las que se ejecutan y comparan las estrategias |
| Visor | El diagrama navegable, con cada elemento enlazado a sus evidencias |

Las tecnologías concretas se eligen durante el trabajo.

## Conceptos

- **Sesión:** una grabación de SnapProcess.
- **Actividad:** acción con sentido de negocio formada por varios eventos seguidos (p. ej. "copiar el importe de la factura"). Pasar de clics a actividades es la abstracción de eventos [vanzelst2021abstraction].
- **Objeto de negocio:** lo que se está tramitando y aparece en pantalla con un identificador (la factura x, el pedido z).
- **Caso:** una ejecución del proceso, definida por los objetos de negocio con los que se trabaja. No coincide necesariamente con una sesión: una sesión puede contener varios casos o parte de uno [vanderaalst2016, §5.5; pads_processmining].
- **Variante:** cada camino distinto que siguen los casos de un mismo proceso.
- **Decisión de negocio:** punto en el que el proceso se bifurca según los datos (p. ej. "si el importe supera 1.000 €, pasa por aprobación"). En BPMN es una compuerta con su condición. Las condiciones suelen verse solo en pantalla, no en los eventos [martinezrojas2024].
- **Fricción:** tiempo perdido en algo que no aporta al proceso. Se define de forma medible, por tipos: esperas, búsquedas, datos copiados entre aplicaciones o reintroducidos, idas y vueltas entre pantallas y errores corregidos.

---

## Fase 1 · Captura y envío

**Qué hace:** SnapProcess graba la sesión y la deja en su carpeta de recuperables. Un servicio vigila esa carpeta, detecta cuándo una sesión está cerrada (SnapProcess reescribe `session.json` al terminar) y la pasa al pipeline sin intervención del usuario.

**Qué recibe:** la carpeta de la sesión: `session.json` (incluye toda la información de `events.csv` y `clicks.jsonl`), `screenshots/*.webp` y `audio.m4a` si lo hay.

**Qué entrega:** la sesión registrada y lista para procesar.

---

## Fase 2 · Preparación

**Qué hace:** integra las fuentes de la sesión (eventos, capturas y voz) en una línea temporal única con un formato propio, independiente de la versión del cliente; enlaza cada evento con su evidencia, marca el ruido (p. ej. los clics ajenos al proceso) sin borrarlo [vanderaalst2016, GL10–GL11] y oculta los secretos (contraseñas, tokens) antes de que nada llegue a un modelo externo [vanderaalst2016, GL12].

**Qué entrega:** eventos normalizados con sus evidencias, exportables a un formato estándar de minería de procesos (por concretar).

---

## Fase 3 · Interpretación de cada tipo de entrada

**Qué hace:** añade a cada evento lo que aporta cada tipo de entrada disponible:
- **Eventos:** aplicación, ventana, elemento de la interfaz, tipo de acción y tiempos.
- **Imagen:** lo que ocurre en pantalla a partir de la captura completa (con el clic ya señalado) y su texto; los valores introducidos que se deducen comparando capturas consecutivas, y los objetos de negocio visibles.
- **Voz (si la hay):** la transcripción situada en la línea temporal.

Cada tipo de entrada se puede activar o desactivar, porque es justo lo que se compara en el banco de pruebas.

**Qué entrega:** anotaciones por evento enlazadas a su evidencia.

---

## Fase 4 · Reconstrucción del proceso

Parte del proyecto que se trabajará en profundidad.

**Qué hace:**
- **Actividades y casos:** agrupa eventos en actividades con nombre y delimita los casos por sus objetos de negocio [leno2020segment; dumas2022rpm].
- **Proceso y variantes:** junta los casos de un mismo proceso, de una o varias sesiones, para obtener el flujo con sus caminos alternativos.
- **Decisiones de negocio:** identifica las bifurcaciones e infiere su condición a partir de los datos vistos en pantalla y, si la hay, de la voz.
- **Fricciones:** detecta los tramos que encajan con algún tipo de fricción y estima el tiempo perdido en cada uno.
- **Evidencias:** cada elemento cita los eventos, capturas y fragmentos de voz que lo respaldan; lo que no tiene respaldo se marca [vanderaalst2011manifiesto, PR4].

Cuando interviene un LLM, recibe la sesión resumida y sus afirmaciones se contrastan con los datos [berti2023llmpm].

**Qué entrega:** un diagrama BPMN 2.0 válido del proceso, con compuertas y sus condiciones, y anotado con fricciones y evidencias.

---

## Fase 5 · Visor navegable

**Qué hace:** muestra el diagrama de forma interactiva: al recorrerlo se ven, para cada tarea y decisión, sus capturas y fragmentos de voz, la condición de cada compuerta, las variantes con su frecuencia y las fricciones con el tiempo que hacen perder.

**Qué entrega:** el proceso consultable y el diagrama exportable para abrirlo en cualquier herramienta estándar.

---

## Banco de pruebas

Es el punto fuerte del trabajo.

**Datos:** se escriben varios guiones de procesos de oficina con variantes, decisiones y fricciones conocidas, y para cada uno el diagrama de referencia hecho a mano. Un agente ejecuta los guiones en el ordenador con distintos datos mientras SnapProcess graba, de modo que cada sesión sabe de antemano qué proceso, qué variante y qué decisiones contiene. Así se obtiene un banco de sesiones etiquetadas sin depender de datos confidenciales; la falta de conjuntos de referencia es un desafío reconocido [vanderaalst2011manifiesto, D3]. Un banco cercano en planteamiento es [wornow2024wonderbread].

**Qué se compara:**
- **Tipos de entrada:** solo eventos, eventos e imagen, y eventos, imagen y voz.
- **Tipos de modelo:** por ejemplo, local frente a API, distintos tamaños, o leer la imagen directamente frente a extraer antes su texto.

**Qué se mide:**
- **Acierto:** el parecido entre el diagrama generado y el de referencia, en estructura y en comportamiento (conformidad de las sesiones con cada modelo) [pads_processmining; vanderaalst2016, §8.5.2]; y, de forma complementaria, el acierto en actividades, decisiones y fricciones.
- **Tiempo:** lo que tarda cada estrategia por sesión.
- **Coste:** tokens o dinero en modelos por API y recursos de cómputo en modelos locales.

El resultado es qué estrategia conviene según el acierto que se necesite y lo que se quiera gastar.

---

## Limitaciones y riesgos

- **Teclado:** SnapProcess no guarda el texto escrito, solo la actividad; se recupera en parte comparando capturas.
- **Capturas:** solo se toman con los clics.
- **Voz:** es opcional; las sesiones grabadas por un agente no la tienen de forma natural. Hay que decidir cómo se obtiene para la comparación con voz (p. ej. sesiones grabadas por mí narrando, o una narración sintética del agente).
- **Agente:** hay que comprobar pronto que SnapProcess registra las acciones de un agente como las de una persona; además, un agente no se comporta igual que una persona (no duda ni se distrae), así que las fricciones se introducen desde el guion.
