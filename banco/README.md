# Banco de pruebas

Sesiones etiquetadas sobre las que se comparan las estrategias de reconstrucción.

| Carpeta | Contenido | ¿Se publica? |
| --- | --- | --- |
| `procesos/<proceso>/` | `guion.md` (pasos, variantes, decisiones y fricciones que se introducen), `referencia.bpmn` (diagrama correcto hecho a mano) y `datos/` (datos de entrada de cada ejecución) | Sí |
| `sesiones/` | Grabaciones de SnapProcess (capturas, audio) | No: solo `manifiesto.csv` |
| `resultados/AAAA-MM-DD-<estrategia>/` | Configuración de la ejecución, versiones de modelos y prompts, métricas, tiempo y coste | Sí |
| `analisis/` | Notebooks de análisis de los resultados | Sí |

`sesiones/manifiesto.csv` relaciona cada sesión con su proceso, variante y datos, e incluye un hash para comprobar que la sesión local no ha cambiado.
