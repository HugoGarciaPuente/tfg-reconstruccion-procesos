# Prueba de humo: reproductor vs. SnapProcess

- Fuente SnapProcess: `session.json`
- Coordenadas del reproductor desplazadas (0, -40) px al marco de la pantalla grabada
- Version: `4`
- Started: `"2026-12-07T12:57:31.485318+01:00"`
- Ended: `"2026-12-07T12:58:55.4237172+01:00"`
- Dropped: `0`
- Limits: `{"QueueCapacity": 16}`

| # | Acción del reproductor | Duración real | Pasos de SnapProcess en su ventana |
| --- | --- | --- | --- |
| 2 | click (1154,949) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (1154,949) Pane [captura] |
| 3 | click (73,137) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (73,137) Pane [captura] |
| 4 | click (203,173) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (203,173) Group [captura] |
| 5 | click (720,147) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (720,147) Group [captura] |
| 7 | click (1210,949) | 0.01 s | MouseButtonDown (Izquierdo) inj=False (1210,949) Pane [captura] |
| 8 | click (149,417) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (149,417) Hyperlink [captura] |
| 9 | click (565,302) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (565,302) Edit [captura] |
| 10 | type 6 caracteres | 1.68 s | TypingBurst (Actividad de teclado 1.31s) inj=False (0,0) |
| 11 | key enter | 0.00 s | Hotkey (Enter) inj=False (0,0) |
| 12 | click (418,420) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (418,420) Group [captura] |
| 13 | click (457,613) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (457,613) Group [captura] |
| 14 | click (461,823) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (461,823) Document [captura] |
| 16 | click (601,899) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (601,899) Document [captura] |
| 17 | click (451,603) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (451,603) Document [captura] |
| 18 | click (691,432) | 0.01 s | MouseButtonDown (Izquierdo) inj=False (691,432) Group [captura] |
| 19 | click (421,837) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (421,837) Document [captura] |
| 20 | click (1099,949) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (1099,949) Pane [captura] |
| 21 | click (92,243) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (92,243)  [captura] |
| 22 | type 10 caracteres | 2.55 s | TypingBurst (Actividad de teclado 2.26s) inj=False (0,0) |
| 23 | key tab | 0.00 s | Hotkey (Tab) inj=False (0,0) |
| 24 | type 7 caracteres | 1.86 s | TypingBurst (Actividad de teclado 1.60s) inj=False (0,0) |
| 25 | key tab | 0.00 s | Hotkey (Tab) inj=False (0,0) |
| 26 | type 12 caracteres | 2.88 s | TypingBurst (Actividad de teclado 2.71s) inj=False (0,0) |
| 27 | key tab | 0.00 s | Hotkey (Tab) inj=False (0,0) |
| 28 | type 9 caracteres | 2.75 s | TypingBurst (Actividad de teclado 2.40s) inj=False (0,0) |
| 29 | key tab | 0.00 s | Hotkey (Tab) inj=False (0,0) |
| 30 | type 6 caracteres | 1.84 s | TypingBurst (Actividad de teclado 1.61s) inj=False (0,0) |
| 31 | key enter | 0.00 s | Hotkey (Enter) inj=False (0,0) |

## Resumen

- Pasos registrados por SnapProcess: 29 → {'MouseButtonDown': 17, 'TypingBurst': 6, 'Hotkey': 6}
- `InputInjected`: {False: 29}
- Acciones de entrada sin ningún paso registrado: ninguna
- Error de coordenadas en clics (|dx|+|dy| px): [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
- Ráfagas de escritura (duración real s, duración SnapProcess s): [(1.682999849319458, 1.3101311999999963), (2.549999952316284, 2.259129599999993), (1.8570001125335693, 1.5973266000000004), (2.877000093460083, 2.7084380999999995), (2.753999948501587, 2.400649400000009), (1.8439998626708984, 1.6063948999999993)]
- Pasos con captura: 17 de 29
- Pasos fuera de las ventanas de las acciones: ['MouseButtonDown (Izquierdo) inj=False (1264,950) Pane [captura]']
