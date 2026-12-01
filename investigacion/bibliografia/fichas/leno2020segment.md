# leno2020segment · Identifying Candidate Routines for Robotic Process Automation From Unsegmented UI Logs

**Referencia:** Leno, V., Augusto, A., Dumas, M., La Rosa, M., Maggi, F. M. y Polyvyanyy, A. (2020). Identifying Candidate Routines for Robotic Process Automation From Unsegmented UI Logs. En *International Conference on Process Mining (ICPM 2020)*, IEEE. arXiv:2008.05782.
**Tipo:** artículo de congreso
**Fases del proyecto:** 2 (normalización), 5 (segmentación y casos), evaluación

## Resumen
Los métodos existentes suponen que el registro de interfaz ya está dividido en ejecuciones de una tarea, pero en la práctica una grabación es una única secuencia continua con muchas ejecuciones mezcladas con eventos irrelevantes (ruido). Los autores proponen segmentar automáticamente el registro: normalizan cada interacción quedándose con sus parámetros de contexto, construyen un grafo de control de flujo, detectan los ciclos para encontrar inicios y finales de segmento y aplican minería de patrones secuenciales para extraer rutinas candidatas. Lo evalúan con registros sintéticos y reales, con herramienta de código abierto.

## Ideas clave para el TFG
- **Segmentar es como correlacionar eventos con casos:** sin identificador de caso explícito el registro está "sin correlacionar"; los métodos de correlación existentes suponen un modelo conocido o un proceso sin ciclos, algo poco realista aquí (p. 2). Respalda que delimitar casos sea una pieza central (fase 5).
- **Normalización por parámetros de contexto frente a datos** (p. 3): separan los parámetros de contexto (aplicación, campo) de los datos (valor escrito o copiado); dos ejecuciones de la misma rutina coinciden si coinciden en contexto. Idea directamente aplicable a la normalización (fase 2).
- **Ruido entre rutinas:** eventos que no pertenecen a ninguna rutina, dentro o entre ejecuciones. Coincide con nuestro "ruido marcado".
- **Limitaciones** (p. 8): depende de la calidad de los datos, necesita rutinas frecuentes, es sensible a inicios distintos y no maneja rutinas solapadas o intercaladas. Es justo el caso de varios procesos mezclados en una sesión, así que un enfoque basado solo en patrones no bastaría: argumento a favor de combinarlo con objetos de negocio y LLM.
- **Métrica de evaluación:** distancia de edición entre segmentos descubiertos y reales, y cobertura de rutinas (p. 7). Referencia para evaluar la delimitación de casos y tareas.

## Páginas o secciones relevantes
- §II Trabajo relacionado: segmentación y correlación de eventos (pp. 1–2).
- §III Enfoque: normalización, grafo, segmentos y rutinas (pp. 3–6).
- §IV Evaluación y limitaciones (pp. 6–8).

## Citas breves
- "A UI log usually takes the form of a single unsegmented sequence of events." (p. 1, resumen)

## Cómo lo usaríamos
Como referencia del problema de segmentar sesiones y delimitar casos (fase 5), de la normalización por contexto (fase 2) y de métricas para evaluar la segmentación.
