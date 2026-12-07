# Banco de pruebas

Sesiones etiquetadas sobre las que se comparan las estrategias de reconstrucción.

| Carpeta | Contenido | ¿Se publica? |
| --- | --- | --- |
| `procesos/erp-base.json` | Datos comunes del mini-ERP (ADR-006): empresa, proveedores, clientes, artículos, pedidos, facturas, reclamaciones y plantillas de respuesta | Sí |
| `procesos/<proceso>/` | `proceso.json` (nombre y hoja de Calc del proceso), `datos/` (un caso por variante: cambios sobre los datos comunes, correo que lo inicia y resultado esperado), `trazas/` (acciones del reproductor, generadas con `snap2bpmn.bench.traces`) y, más adelante, `guion.md` (pasos, variantes, decisiones y fricciones) y `referencia.bpmn` (diagrama correcto hecho a mano) | Sí |
| `sesiones/` | Grabaciones de SnapProcess (capturas, audio) | No: solo `manifiesto.csv` |
| `resultados/AAAA-MM-DD-<estrategia>/` | Configuración de la ejecución, versiones de modelos y prompts, métricas, tiempo y coste | Sí |
| `analisis/` | Notebooks de análisis de los resultados | Sí |

`sesiones/manifiesto.csv` relaciona cada sesión con su proceso, variante y datos, e incluye un hash para comprobar que la sesión local no ha cambiado.
