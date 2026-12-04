# Prueba de humo: reproductor vs. SnapProcess

- Fuente SnapProcess: `session.json`
- Coordenadas del reproductor desplazadas (0, -40) px al marco de la pantalla grabada
- Version: `4`
- Started: `"2026-12-04T12:28:45.4905928+01:00"`
- Ended: `"2026-12-04T12:29:59.8920557+01:00"`
- Dropped: `0`
- Limits: `{"QueueCapacity": 16}`

| # | Acción del reproductor | Duración real | Pasos de SnapProcess en su ventana |
| --- | --- | --- | --- |
| 2 | click (1154,949) | 0.01 s | MouseButtonDown (Izquierdo) inj=False (1154,949) Pane [captura] |
| 3 | click (73,137) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (73,137) Window [captura] |
| 4 | click (203,173) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (203,173) Group [captura] |
| 5 | click (720,147) | 0.01 s | MouseButtonDown (Izquierdo) inj=False (720,147) Group [captura] |
| 7 | click (1264,949) | 0.01 s | MouseButtonDown (Izquierdo) inj=False (1264,949) Pane [captura] |
| 8 | click (479,255) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (479,255) Pane [captura] |
| 9 | type 11 caracteres | 3.32 s | TypingBurst (Actividad de teclado 3.02s) inj=False (0,0) |
| 10 | click (479,353) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (479,353) ComboBox [captura] |
| 11 | click (299,463) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (299,463) Edit [captura] |
| 12 | click (479,452) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (479,452) Edit [captura] |
| 13 | type 6 caracteres | 1.81 s | TypingBurst (Actividad de teclado 1.52s) inj=False (0,0) |
| 14 | click (449,605) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (449,605) Edit [captura] |
| 15 | type 37 caracteres | 9.64 s | TypingBurst (Actividad de teclado 9.41s) inj=False (0,0) |
| 16 | click (153,763) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (153,763) Button [captura] |
| 17 | click (1099,949) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (1099,949) Pane [captura] |
| 18 | click (197,285) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (197,285)  [captura] |
| 19 | type 11 caracteres | 3.20 s | TypingBurst (Actividad de teclado 2.84s) inj=False (0,0) |
| 20 | key tab | 0.00 s | Hotkey (Tab) inj=False (0,0) |
| 21 | type 6 caracteres | 1.54 s | TypingBurst (Actividad de teclado 1.34s) inj=False (0,0) |
| 22 | key enter | 0.00 s | Hotkey (Enter) inj=False (0,0) |

## Resumen

- Pasos registrados por SnapProcess: 21 → {'MouseButtonDown': 14, 'TypingBurst': 5, 'Hotkey': 2}
- `InputInjected`: {False: 21}
- Acciones de entrada sin ningún paso registrado: ninguna
- Error de coordenadas en clics (|dx|+|dy| px): [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
- Ráfagas de escritura (duración real s, duración SnapProcess s): [(3.315000057220459, 3.0213525999999984), (1.8149998188018799, 1.5219203999999955), (9.635999917984009, 9.407817699999999), (3.203000068664551, 2.838345899999993), (1.5439999103546143, 1.3381628999999957)]
- Pasos con captura: 14 de 21
- Pasos fuera de las ventanas de las acciones: ['MouseButtonDown (Izquierdo) inj=False (1210,950) Pane [captura]']
