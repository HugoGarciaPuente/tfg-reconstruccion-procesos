# Prueba de humo: reproductor vs. SnapProcess

- Fuente SnapProcess: `session.json`
- Coordenadas del reproductor desplazadas (0, -40) px al marco de la pantalla grabada
- Version: `4`
- Started: `"2026-12-04T11:28:36.857995+01:00"`
- Ended: `"2026-12-04T11:29:56.6067813+01:00"`
- Dropped: `0`
- Limits: `{"QueueCapacity": 16}`

| # | Acción del reproductor | Duración real | Pasos de SnapProcess en su ventana |
| --- | --- | --- | --- |
| 2 | click (1154,949) | 0.01 s | MouseButtonDown (Izquierdo) inj=False (1154,949) Pane [captura] |
| 3 | click (720,147) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (720,147) Group [captura] |
| 5 | click (1264,949) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (1264,949) Pane [captura] |
| 6 | click (479,255) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (479,255) Pane [captura] |
| 7 | type 11 caracteres | 3.42 s | TypingBurst (Actividad de teclado 3.21s) inj=False (0,0) |
| 8 | click (479,353) | 0.01 s | MouseButtonDown (Izquierdo) inj=False (479,353) ComboBox [captura] |
| 9 | click (299,463) | 0.01 s | MouseButtonDown (Izquierdo) inj=False (299,463) Edit [captura] |
| 10 | click (479,452) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (479,452) Edit [captura] |
| 11 | type 6 caracteres | 1.86 s | TypingBurst (Actividad de teclado 1.57s) inj=False (0,0) |
| 12 | click (449,605) | 0.01 s | MouseButtonDown (Izquierdo) inj=False (449,605) Edit [captura] |
| 13 | type 37 caracteres | 9.62 s | TypingBurst (Actividad de teclado 9.24s) inj=False (0,0) |
| 14 | click (153,763) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (153,763) Button [captura] |
| 15 | click (1099,949) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (1099,949) Pane [captura] |
| 16 | click (197,285) | 0.01 s | MouseButtonDown (Izquierdo) inj=False (197,285) Custom [captura] |
| 17 | type 11 caracteres | 3.28 s | TypingBurst (Actividad de teclado 3.06s) inj=False (0,0) |
| 18 | key tab | 0.00 s | Hotkey (Tab) inj=False (0,0) |
| 19 | type 6 caracteres | 1.58 s | TypingBurst (Actividad de teclado 1.41s) inj=False (0,0) |
| 20 | key enter | 0.00 s | Hotkey (Enter) inj=False (0,0) |

## Resumen

- Pasos registrados por SnapProcess: 19 → {'MouseButtonDown': 12, 'TypingBurst': 5, 'Hotkey': 2}
- `InputInjected`: {False: 19}
- Acciones de entrada sin ningún paso registrado: ninguna
- Error de coordenadas en clics (|dx|+|dy| px): [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
- Ráfagas de escritura (duración real s, duración SnapProcess s): [(3.4190001487731934, 3.212517500000002), (1.8619999885559082, 1.5684002000000037), (9.615999937057495, 9.241963899999995), (3.2790000438690186, 3.055049899999998), (1.5810000896453857, 1.4097275999999983)]
- Pasos con captura: 12 de 19
- Pasos fuera de las ventanas de las acciones: ['MouseButtonDown (Izquierdo) inj=False (1210,950) Pane [captura]']
