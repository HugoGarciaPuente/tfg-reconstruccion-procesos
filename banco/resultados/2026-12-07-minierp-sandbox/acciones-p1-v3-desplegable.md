# Prueba de humo: reproductor vs. SnapProcess

- Fuente SnapProcess: `session.json`
- Coordenadas del reproductor desplazadas (0, -40) px al marco de la pantalla grabada
- Version: `4`
- Started: `"2026-12-07T12:32:40.4584112+01:00"`
- Ended: `"2026-12-07T12:34:40.8402994+01:00"`
- Dropped: `0`
- Limits: `{"QueueCapacity": 16}`

| # | Acción del reproductor | Duración real | Pasos de SnapProcess en su ventana |
| --- | --- | --- | --- |
| 2 | click (1154,949) | 0.01 s | MouseButtonDown (Izquierdo) inj=False (1154,949) Pane [captura] |
| 3 | click (73,137) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (73,137) TreeItem [captura] |
| 4 | click (203,173) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (203,173) Group [captura] |
| 5 | click (720,147) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (720,147)  [captura] |
| 7 | click (1210,949) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (1210,949) Pane [captura] |
| 8 | click (149,230) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (149,230) Pane [captura] |
| 9 | click (565,302) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (565,302) Edit [captura] |
| 10 | type 12 caracteres | 3.34 s | TypingBurst (Actividad de teclado 3.03s) inj=False (0,0) |
| 11 | key enter | 0.00 s | Hotkey (Enter) inj=False (0,0) |
| 12 | click (418,420) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (418,420) Text [captura] |
| 13 | click (502,526) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (502,526) Edit [captura] |
| 14 | click (595,553) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (595,553) Group [captura] |
| 15 | type 7 caracteres | 1.81 s | TypingBurst (Actividad de teclado 1.51s) inj=False (0,0) |
| 16 | click (459,766) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (459,766) Group [captura] |
| 17 | type 6 caracteres | 1.57 s | TypingBurst (Actividad de teclado 1.28s) inj=False (0,0) |
| 18 | click (853,869) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (853,869) Group [captura] |
| 19 | click (467,526) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (467,526) Group [captura] |
| 20 | click (595,433) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (595,433) Edit [captura] |
| 21 | key down | 0.00 s | **nada** |
| 22 | key enter | 0.00 s | Hotkey (Enter) inj=False (0,0) |
| 23 | click (421,842) | 0.01 s | MouseButtonDown (Izquierdo) inj=False (421,842) Group [captura] |
| 24 | click (1099,949) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (1099,949) Pane [captura] |
| 25 | click (92,264) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (92,264)  [captura] |
| 26 | type 10 caracteres | 2.72 s | TypingBurst (Actividad de teclado 2.54s) inj=False (0,0) |
| 27 | key tab | 0.00 s | Hotkey (Tab) inj=False (0,0) |
| 28 | type 7 caracteres | 2.19 s | TypingBurst (Actividad de teclado 1.98s) inj=False (0,0) |
| 29 | key tab | 0.01 s | Hotkey (Tab) inj=False (0,0) |
| 30 | type 12 caracteres | 3.45 s | TypingBurst (Actividad de teclado 3.26s) inj=False (0,0) |
| 31 | key tab | 0.00 s | Hotkey (Tab) inj=False (0,0) |
| 32 | type 6 caracteres | 1.71 s | TypingBurst (Actividad de teclado 1.45s) inj=False (0,0) |
| 33 | key tab | 0.00 s | Hotkey (Tab) inj=False (0,0) |
| 34 | type 10 caracteres | 2.82 s | TypingBurst (Actividad de teclado 2.64s) inj=False (0,0) |
| 35 | key enter | 0.00 s | Hotkey (Enter) inj=False (0,0) |

## Resumen

- Pasos registrados por SnapProcess: 33 → {'MouseButtonDown': 18, 'TypingBurst': 8, 'Hotkey': 7}
- `InputInjected`: {False: 33}
- Acciones de entrada sin ningún paso registrado: ['key down']
- Error de coordenadas en clics (|dx|+|dy| px): [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
- Ráfagas de escritura (duración real s, duración SnapProcess s): [(3.3359999656677246, 3.0287047000000022), (1.812000036239624, 1.5050497000000032), (1.565000057220459, 1.2827693), (2.7209999561309814, 2.5364047000000136), (2.186000108718872, 1.9846885000000039), (3.449000120162964, 3.259223100000003), (1.7070000171661377, 1.4489454000000115), (2.817000150680542, 2.6385815999999904)]
- Pasos con captura: 18 de 33
- Pasos fuera de las ventanas de las acciones: ['MouseButtonDown (Izquierdo) inj=False (1264,950) Pane [captura]']
