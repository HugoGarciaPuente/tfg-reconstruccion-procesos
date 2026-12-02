# Prueba de humo: reproductor vs. SnapProcess

- Fuente SnapProcess: `session.json`
- Coordenadas del reproductor desplazadas (0, -40) px al marco de la pantalla grabada
- Version: `4`
- Started: `"2026-12-02T13:02:34.0688225+01:00"`
- Ended: `"2026-12-02T13:06:35.8357238+01:00"`
- Dropped: `0`
- Limits: `{"QueueCapacity": 16}`

| # | Acción del reproductor | Duración real | Pasos de SnapProcess en su ventana |
| --- | --- | --- | --- |
| 1 | click (484,326) | 0.01 s | MouseButtonDown (Izquierdo) inj=False (484,326) Pane [captura] |
| 2 | type 5 caracteres | 1.43 s | TypingBurst (Actividad de teclado 1.11s) inj=False (0,0) |
| 3 | click (484,524) | 0.02 s | MouseButtonDown (Izquierdo) inj=False (484,524) Edit [captura] |
| 4 | type 6 caracteres | 1.58 s | TypingBurst (Actividad de teclado 1.29s) inj=False (0,0) |
| 5 | hotkey ctrl+a | 0.20 s | **nada** |
| 6 | hotkey ctrl+c | 0.20 s | Hotkey (Ctrl+C) inj=False (0,0) |
| 7 | click (484,686) | 0.01 s | MouseButtonDown (Izquierdo) inj=False (484,686) Edit [captura] |
| 8 | hotkey ctrl+v | 0.20 s | Hotkey (Ctrl+V) inj=False (0,0) |
| 9 | type 21 caracteres | 6.20 s | TypingBurst (Actividad de teclado 5.93s) inj=False (0,0) |
| 10 | double_click (214,622) | 0.01 s | MouseButtonDown (Izquierdo) inj=False (214,622) Edit [captura]<br>MouseButtonDown (Izquierdo) inj=False (214,622)  [captura] |
| 11 | right_click (484,695) | 0.01 s | MouseButtonDown (Derecho) inj=False (484,695) Edit [captura] |
| 12 | key esc | 0.00 s | Hotkey (Esc) inj=False (0,0) |
| 13 | click (484,425) | 0.01 s | MouseButtonDown (Izquierdo) inj=False (484,425) ComboBox [captura] |
| 14 | click (189,536) | 0.01 s | MouseButtonDown (Izquierdo) inj=False (189,536) Edit [captura] |
| 15 | scroll (484,635) | 0.00 s | MouseScroll (Rueda abajo) inj=False (0,0) |
| 16 | click (158,832) | 0.01 s | MouseButtonDown (Izquierdo) inj=False (158,832) Button [captura] |

## Resumen

- Pasos registrados por SnapProcess: 17 → {'MouseButtonDown': 10, 'TypingBurst': 3, 'Hotkey': 3, 'MouseScroll': 1}
- `InputInjected`: {False: 17}
- Acciones de entrada sin ningún paso registrado: ['hotkey ctrl+a']
- Error de coordenadas en clics (|dx|+|dy| px): [0, 0, 0, 0, 0, 0, 0, 0, 0]
- Ráfagas de escritura (duración real s, duración SnapProcess s): [(1.4300000667572021, 1.1086216000000022), (1.5789999961853027, 1.2852002999999967), (6.199999809265137, 5.934800900000002)]
- Pasos con captura: 10 de 17
- Pasos fuera de las ventanas de las acciones: ['MouseButtonDown (Izquierdo) inj=False (1159,953) Pane [captura]']
