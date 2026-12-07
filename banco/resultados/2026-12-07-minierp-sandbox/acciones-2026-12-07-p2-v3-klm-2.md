# Prueba de humo: reproductor vs. SnapProcess

- Fuente SnapProcess: `session.json`
- Coordenadas del reproductor desplazadas (0, -40) px al marco de la pantalla grabada
- Version: `4`
- Started: `"2026-12-07T13:15:15.6524302+01:00"`
- Ended: `"2026-12-07T13:16:50.6766285+01:00"`
- Dropped: `0`
- Limits: `{"QueueCapacity": 16}`

| # | Acción del reproductor | Duración real | Pasos de SnapProcess en su ventana |
| --- | --- | --- | --- |
| 2 | click (1154,949) | 0.01 s | MouseButtonDown (Izquierdo) inj=False (1154,949) Pane [captura] |
| 3 | click (73,137) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (73,137) Pane [captura] |
| 4 | click (203,173) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (203,173) Group [captura] |
| 5 | click (720,147) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (720,147) Group [captura] |
| 7 | click (1210,949) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (1210,949) Pane [captura] |
| 8 | click (149,369) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (149,369) Hyperlink [captura] |
| 9 | click (565,302) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (565,302) Edit [captura] |
| 10 | type 9 caracteres | 2.53 s | TypingBurst (Actividad de teclado 2.24s) inj=False (0,0) |
| 11 | key enter | 0.00 s | Hotkey (Enter) inj=False (0,0) |
| 12 | click (628,420) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (628,420) ListItem [captura] |
| 13 | click (426,526) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (426,526) DataItem [captura] |
| 14 | click (459,327) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (459,327) Edit [captura] |
| 15 | type 5 caracteres | 1.53 s | TypingBurst (Actividad de teclado 1.25s) inj=False (0,0) |
| 16 | click (653,327) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (653,327) Edit [captura] |
| 17 | type 1 caracteres | 0.31 s | TypingBurst (Actividad de teclado) inj=False (0,0) |
| 18 | click (836,326) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (836,326) Button [captura] |
| 19 | click (1470,515) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (1470,515) Button [captura] |
| 21 | click (691,649) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (691,649) Group [captura] |
| 22 | click (451,613) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (451,613) Group [captura] |
| 23 | click (688,432) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (688,432) RadioButton [captura] |
| 24 | click (421,837) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (421,837) Document [captura] |
| 25 | click (1099,949) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (1099,949) Pane [captura] |
| 26 | click (92,264) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (92,264)  [captura] |
| 27 | type 10 caracteres | 2.41 s | TypingBurst (Actividad de teclado 2.25s) inj=False (0,0) |
| 28 | key tab | 0.00 s | Hotkey (Tab) inj=False (0,0) |
| 29 | type 12 caracteres | 3.74 s | TypingBurst (Actividad de teclado 3.49s) inj=False (0,0) |
| 30 | key tab | 0.00 s | Hotkey (Tab) inj=False (0,0) |
| 31 | type 3 caracteres | 0.86 s | TypingBurst (Actividad de teclado 0.62s) inj=False (0,0) |
| 32 | key tab | 0.01 s | Hotkey (Tab) inj=False (0,0) |
| 33 | type 6 caracteres | 1.84 s | TypingBurst (Actividad de teclado 1.66s) inj=False (0,0) |
| 34 | key tab | 0.00 s | Hotkey (Tab) inj=False (0,0) |
| 35 | type 15 caracteres | 4.09 s | TypingBurst (Actividad de teclado 3.83s) inj=False (0,0) |
| 36 | key enter | 0.00 s | Hotkey (Enter) inj=False (0,0) |

## Resumen

- Pasos registrados por SnapProcess: 34 → {'MouseButtonDown': 20, 'TypingBurst': 8, 'Hotkey': 6}
- `InputInjected`: {False: 34}
- Acciones de entrada sin ningún paso registrado: ninguna
- Error de coordenadas en clics (|dx|+|dy| px): [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
- Ráfagas de escritura (duración real s, duración SnapProcess s): [(2.5320000648498535, 2.2378228000000018), (1.5309998989105225, 1.2473403000000034), (2.4059998989105225, 2.2479958999999945), (3.743000030517578, 3.486693599999999), (0.8610000610351562, 0.6243217000000004), (1.8420000076293945, 1.6612663999999933), (4.0920000076293945, 3.833073600000003)]
- Pasos con captura: 20 de 34
- Pasos fuera de las ventanas de las acciones: ['MouseButtonDown (Izquierdo) inj=False (1264,950) Pane [captura]']
