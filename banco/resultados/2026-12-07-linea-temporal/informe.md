# Línea temporal de la fase 2 sobre las sesiones grabadas (#20)

**Fecha:** 2026-12-07
**Pregunta:** ¿convierte la fase 2 todas las sesiones grabadas en la línea temporal del ADR-007, y coincide la línea temporal con lo que hizo el reproductor?

## Montaje

- `python -m snap2bpmn.preparation <sesión> -o timeline.json` (formato `snap2bpmn-timeline/1`).
- Pruebas: `codigo/tests/test_timeline.py` (reglas, con sesiones sintéticas) y `codigo/tests/test_timeline_recorded.py` (sesiones grabadas, que no están en git).
- Ejemplo: `ejemplo-p1-v3.json`, línea temporal de la sesión `2026-12-07-p1-v3-klm-2` (P1, variante de incidencia).

## Resultados

Cifras recalculadas sobre las 14 sesiones del manifiesto, después de ordenar `banco/sesiones/` (2026-12-07; una carpeta por sesión con su `grabacion.zip`, sin duplicados ni pruebas descartadas).

**Conversión:** las 14 grabaciones se convierten sin valores desconocidos del cliente: 292 eventos.

| Clics | Escritura | Teclas | Rueda |
| --- | --- | --- | --- |
| 184 | 54 | 45 | 9 |

**Coincidencia con el reproductor:** en las 9 sesiones reproducidas en el Sandbox con `acciones.jsonl` (2026-12-02, 2026-12-04 y 2026-12-07), cada acción de entrada del reproductor (clic, doble clic, clic derecho, rueda, escritura, tecla y atajo) tiene su evento, del mismo tipo y en su ventana de tiempo, y los clics en el mismo punto. La única excepción es `Ctrl+A`, que SnapProcess no registra (ADR-001), en las tres sesiones del 2026-12-02 que lo usan. En las 9, el único evento sobrante es el último clic, en la barra de tareas para parar la grabación, y queda marcado como `recorder_stop`. En las 14 sesiones el último evento es ese clic.

**Voz:** en la sesión con voz por cable (`2026-12-02-sandbox-voz-cable`), sin corregir el desfase de la pista, cada una de las 5 frases empieza dentro del tramo de audio de la acción que la sigue.

**Calidad del control en los 184 clics:**

| Aplicación | `named` | `unnamed` | `stale` | `missing` |
| --- | --- | --- | --- | --- |
| Edge (`msedge`) | 44 | 6 | 35 | 6 |
| Barra de tareas y escritorio (`explorer`) | — | 34 | — | 3 |
| Thunderbird | 5 | 13 | — | 5 |
| LibreOffice (`soffice.bin`) | 7 | 1 | — | 8 |
| Otras (Bloc de notas, aplicación de Claude y `ApplicationFrameHost`, en las dos pruebas de humo fuera del Sandbox del 2026-12-02) | 14 | — | — | 3 |
| **Total** | **70** | **54** | **35** | **25** |

`stale` solo se detecta en páginas web, así que en las demás aplicaciones un control de otro momento puede quedar como `named`.

**Contraste con los clics etiquetados:** en los 31 clics en Edge de las tres sesiones válidas del mini-ERP, con el nombre esperado de cada uno:

| Calidad | Clics | Con el nombre correcto |
| --- | --- | --- |
| `named` | 12 | 11 |
| `stale` | 17 | 3 (enlaces del menú, que siguen en su sitio) |
| `missing` | 2 | 0 |

El único `named` erróneo es «Consultar stock» registrado como «Consultando stock…»: el botón se convierte en un aviso en el mismo sitio, y la regla no puede notarlo.

**Secretos:** ninguna sesión grabada tiene secretos en sus textos, y no se tapó nada. Las reglas se prueban con textos sintéticos (IBAN y tarjetas válidos e inválidos, claves, tokens, URL con contraseña) y con textos que no deben taparse (identificadores de sesión, nombres de fichero, correos, importes).

## Conclusiones provisionales

1. La fase 2 cumple los criterios de #20 sobre las sesiones grabadas. Las fases 3 y 4 pueden trabajar sin leer `session.json`.
2. `control_quality` separa bien los nombres fiables en el mini-ERP: un 92 % de los `named` son correctos (11 de 12). Las fases siguientes pueden usar el nombre cuando es `named` y recurrir a la captura en los demás casos.
3. Fuera del navegador no se puede detectar un control de otro momento. En Calc y Thunderbird, el nombre del control debe contrastarse con la captura.
