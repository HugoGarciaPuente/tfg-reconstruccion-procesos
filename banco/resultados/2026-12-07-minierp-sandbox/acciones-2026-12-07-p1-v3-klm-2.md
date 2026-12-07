# Prueba de humo: reproductor vs. SnapProcess

- Fuente SnapProcess: `session.json`
- Coordenadas del reproductor desplazadas (0, -40) px al marco de la pantalla grabada
- Version: `4`
- Started: `"2026-12-07T13:08:31.8119619+01:00"`
- Ended: `"2026-12-07T13:10:00.3679833+01:00"`
- Dropped: `0`
- Limits: `{"QueueCapacity": 16}`

| # | Acción del reproductor | Duración real | Pasos de SnapProcess en su ventana |
| --- | --- | --- | --- |
| 2 | click (1154,949) | 0.01 s | MouseButtonDown (Izquierdo) inj=False (1154,949) Pane [captura] |
| 3 | click (73,137) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (73,137) Pane [captura] |
| 4 | click (203,173) | 0.01 s | MouseButtonDown (Izquierdo) inj=False (203,173) Group [captura] |
| 5 | click (720,147) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (720,147)  [captura] |
| 7 | click (1210,949) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (1210,949) Pane [captura] |
| 8 | click (149,230) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (149,230) Hyperlink [captura] |
| 9 | click (565,302) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (565,302)  [captura] |
| 10 | type 12 caracteres | 3.45 s | TypingBurst (Actividad de teclado 3.14s) inj=False (0,0) |
| 11 | key enter | 0.01 s | Hotkey (Enter) inj=False (0,0) |
| 12 | click (418,420) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (418,420) Text [captura] |
| 13 | click (502,526) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (502,526) Edit [captura] |
| 14 | click (595,553) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (595,553) Edit [captura] |
| 15 | type 7 caracteres | 1.81 s | TypingBurst (Actividad de teclado 1.51s) inj=False (0,0) |
| 16 | click (459,766) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (459,766) Edit [captura] |
| 17 | type 6 caracteres | 1.57 s | TypingBurst (Actividad de teclado 1.29s) inj=False (0,0) |
| 18 | click (853,869) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (853,869) Document [captura] |
| 19 | click (467,526) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (467,526) Document [captura] |
| 20 | click (397,432) | 0.01 s | MouseButtonDown (Izquierdo) inj=False (397,432) RadioButton [captura] |
| 21 | click (421,837) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (421,837) Custom [captura] |
| 22 | click (1099,949) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (1099,949)  [captura] |
| 23 | click (92,264) | 0.01 s | MouseButtonDown (Izquierdo) inj=False (92,264) Custom [captura] |
| 24 | type 10 caracteres | 2.81 s | TypingBurst (Actividad de teclado 2.34s) inj=False (0,0) |
| 25 | key tab | 0.00 s | Hotkey (Tab) inj=False (0,0) |
| 26 | type 7 caracteres | 1.93 s | TypingBurst (Actividad de teclado 1.67s) inj=False (0,0) |
| 27 | key tab | 0.00 s | Hotkey (Tab) inj=False (0,0) |
| 28 | type 12 caracteres | 3.64 s | TypingBurst (Actividad de teclado 3.24s) inj=False (0,0) |
| 29 | key tab | 0.00 s | Hotkey (Tab) inj=False (0,0) |
| 30 | type 6 caracteres | 1.56 s | TypingBurst (Actividad de teclado 1.18s) inj=False (0,0) |
| 31 | key tab | 0.00 s | Hotkey (Tab) inj=False (0,0) |
| 32 | type 10 caracteres | 2.98 s | TypingBurst (Actividad de teclado 2.58s) inj=False (0,0) |
| 33 | key enter | 0.00 s | Hotkey (Enter) inj=False (0,0) |

## Resumen

- Pasos registrados por SnapProcess: 32 → {'MouseButtonDown': 18, 'TypingBurst': 8, 'Hotkey': 6}
- `InputInjected`: {False: 32}
- Acciones de entrada sin ningún paso registrado: ninguna
- Error de coordenadas en clics (|dx|+|dy| px): [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
- Ráfagas de escritura (duración real s, duración SnapProcess s): [(3.449000120162964, 3.1386038000000043), (1.813999891281128, 1.5068954999999986), (1.5699999332427979, 1.2860752999999967), (2.814000129699707, 2.3358669999999986), (1.931999921798706, 1.673459600000002), (3.6389999389648438, 3.2356217999999934), (1.5550000667572021, 1.1779081999999907), (2.9750001430511475, 2.583260699999999)]
- Pasos con captura: 18 de 32
- Pasos fuera de las ventanas de las acciones: ['MouseButtonDown (Izquierdo) inj=False (1264,950) Pane [captura]']
