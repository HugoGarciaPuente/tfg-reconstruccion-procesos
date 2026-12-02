# Prueba de humo: reproductor vs. SnapProcess

- Fuente SnapProcess: `session.json`
- Coordenadas del reproductor desplazadas (0, -40) px al marco de la pantalla grabada
- Version: `4`
- Started: `"2026-12-02T16:06:19.4350106+01:00"`
- Ended: `"2026-12-02T16:07:40.7159724+01:00"`
- Dropped: `0`
- Limits: `{"QueueCapacity": 16}`

| # | Acción del reproductor | Duración real | Pasos de SnapProcess en su ventana |
| --- | --- | --- | --- |
| 3 | click (479,255) | 0.01 s | MouseButtonDown (Izquierdo) inj=False (479,255) Pane [captura] |
| 4 | type 5 caracteres | 1.50 s | TypingBurst (Actividad de teclado 1.23s) inj=False (0,0) |
| 6 | click (479,452) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (479,452) Edit [captura] |
| 7 | type 6 caracteres | 1.94 s | TypingBurst (Actividad de teclado 1.66s) inj=False (0,0) |
| 8 | hotkey ctrl+a | 0.20 s | **nada** |
| 9 | hotkey ctrl+c | 0.20 s | Hotkey (Ctrl+C) inj=False (0,0) |
| 11 | click (449,605) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (449,605) Edit [captura] |
| 12 | hotkey ctrl+v | 0.20 s | Hotkey (Ctrl+V) inj=False (0,0) |
| 13 | type 21 caracteres | 6.03 s | TypingBurst (Actividad de teclado 5.71s) inj=False (0,0) |
| 14 | double_click (216,552) | 0.01 s | MouseButtonDown (Izquierdo) inj=False (216,552) Edit [captura]<br>MouseButtonDown (Izquierdo) inj=False (216,552)  [captura] |
| 15 | right_click (449,649) | 0.00 s | MouseButtonDown (Derecho) inj=False (449,649) Edit [captura] |
| 16 | key esc | 0.00 s | Hotkey (Esc) inj=False (0,0) |
| 18 | click (479,353) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (479,353) ComboBox [captura] |
| 19 | click (299,463) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (299,463) Edit [captura] |
| 20 | scroll (1349,559) | 0.00 s | MouseScroll (Rueda abajo) inj=False (0,0) |
| 21 | scroll (1349,559) | 0.00 s | MouseScroll (Rueda arriba) inj=False (0,0) |
| 23 | click (153,763) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (153,763) Button [captura] |

## Resumen

- Pasos registrados por SnapProcess: 18 → {'MouseButtonDown': 10, 'TypingBurst': 3, 'Hotkey': 3, 'MouseScroll': 2}
- `InputInjected`: {False: 18}
- Acciones de entrada sin ningún paso registrado: ['hotkey ctrl+a']
- Error de coordenadas en clics (|dx|+|dy| px): [0, 0, 0, 0, 0, 0, 0, 0, 0]
- Ráfagas de escritura (duración real s, duración SnapProcess s): [(1.495999813079834, 1.229232799999998), (1.940999984741211, 1.6595499999999992), (6.0299999713897705, 5.7130499000000015)]
- Pasos con captura: 10 de 18
- Pasos fuera de las ventanas de las acciones: ['MouseButtonDown (Izquierdo) inj=False (1204,944) Pane [captura]']
