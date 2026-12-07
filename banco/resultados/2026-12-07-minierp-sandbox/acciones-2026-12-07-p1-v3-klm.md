# Prueba de humo: reproductor vs. SnapProcess

- Fuente SnapProcess: `session.json`
- Coordenadas del reproductor desplazadas (0, -40) px al marco de la pantalla grabada
- Version: `4`
- Started: `"2026-12-07T12:54:27.49126+01:00"`
- Ended: `"2026-12-07T12:55:55.6882985+01:00"`
- Dropped: `0`
- Limits: `{"QueueCapacity": 16}`

| # | Acción del reproductor | Duración real | Pasos de SnapProcess en su ventana |
| --- | --- | --- | --- |
| 2 | click (1154,949) | 0.02 s | MouseButtonDown (Izquierdo) inj=False (1154,949) Pane [captura] |
| 3 | click (73,137) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (73,137) Pane [captura] |
| 4 | click (203,173) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (203,173) Group [captura] |
| 5 | click (720,147) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (720,147) Group [captura] |
| 7 | click (1210,949) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (1210,949) Pane [captura] |
| 8 | click (149,230) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (149,230) Hyperlink [captura] |
| 9 | click (565,302) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (565,302) Edit [captura] |
| 10 | type 12 caracteres | 3.37 s | TypingBurst (Actividad de teclado 3.07s) inj=False (0,0) |
| 11 | key enter | 0.00 s | Hotkey (Enter) inj=False (0,0) |
| 12 | click (418,420) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (418,420) Text [captura] |
| 13 | click (502,526) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (502,526) Edit [captura] |
| 14 | click (595,553) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (595,553) Group [captura] |
| 15 | type 7 caracteres | 1.81 s | TypingBurst (Actividad de teclado 1.50s) inj=False (0,0) |
| 16 | click (459,766) | 0.01 s | MouseButtonDown (Izquierdo) inj=False (459,766) Group [captura] |
| 17 | type 6 caracteres | 1.56 s | TypingBurst (Actividad de teclado 1.28s) inj=False (0,0) |
| 18 | click (853,869) | 0.01 s | MouseButtonDown (Izquierdo) inj=False (853,869) Group [captura] |
| 19 | click (467,526) | 0.01 s | MouseButtonDown (Izquierdo) inj=False (467,526) Group [captura] |
| 20 | click (397,432) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (397,432)  [captura] |
| 21 | click (421,837) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (421,837) Custom [captura] |
| 22 | click (1099,949) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (1099,949)  [captura] |
| 23 | click (92,264) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (92,264) Custom [captura] |
| 24 | type 10 caracteres | 2.82 s | TypingBurst (Actividad de teclado 2.34s) inj=False (0,0) |
| 25 | key tab | 0.00 s | Hotkey (Tab) inj=False (0,0) |
| 26 | type 7 caracteres | 1.94 s | TypingBurst (Actividad de teclado 1.69s) inj=False (0,0) |
| 27 | key tab | 0.00 s | Hotkey (Tab) inj=False (0,0) |
| 28 | type 12 caracteres | 3.63 s | TypingBurst (Actividad de teclado 3.22s) inj=False (0,0) |
| 29 | key tab | 0.00 s | Hotkey (Tab) inj=False (0,0) |
| 30 | type 6 caracteres | 1.56 s | TypingBurst (Actividad de teclado 1.19s) inj=False (0,0) |
| 31 | key tab | 0.00 s | Hotkey (Tab) inj=False (0,0) |
| 32 | type 10 caracteres | 2.97 s | TypingBurst (Actividad de teclado 2.59s) inj=False (0,0) |
| 33 | key enter | 0.00 s | Hotkey (Enter) inj=False (0,0) |

## Resumen

- Pasos registrados por SnapProcess: 32 → {'MouseButtonDown': 18, 'TypingBurst': 8, 'Hotkey': 6}
- `InputInjected`: {False: 32}
- Acciones de entrada sin ningún paso registrado: ninguna
- Error de coordenadas en clics (|dx|+|dy| px): [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
- Ráfagas de escritura (duración real s, duración SnapProcess s): [(3.369999885559082, 3.066703499999996), (1.807999849319458, 1.5018344999999973), (1.5649998188018799, 1.2837257000000026), (2.818000078201294, 2.3446073000000034), (1.943000078201294, 1.686099199999997), (3.628999948501587, 3.2245757000000013), (1.563999891281128, 1.1875149999999994), (2.9709999561309814, 2.5862929000000006)]
- Pasos con captura: 18 de 32
- Pasos fuera de las ventanas de las acciones: ['MouseButtonDown (Izquierdo) inj=False (1264,950) Pane [captura]']
