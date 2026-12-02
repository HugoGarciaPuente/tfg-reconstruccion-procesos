# Prueba de humo: reproductor vs. SnapProcess

- Fuente SnapProcess: `session.json`
- Coordenadas del reproductor desplazadas (0, -40) px al marco de la pantalla grabada
- Version: `4`
- Started: `"2026-12-02T12:47:16.3547422+01:00"`
- Ended: `"2026-12-02T12:52:15.9347144+01:00"`
- Dropped: `0`
- Limits: `{"QueueCapacity": 16}`

| # | Acción del reproductor | Duración real | Pasos de SnapProcess en su ventana |
| --- | --- | --- | --- |
| 2 | click (479,255) | 0.01 s | MouseButtonDown (Izquierdo) inj=False (479,255) Pane [captura] |
| 3 | type 5 caracteres | 1.50 s | TypingBurst (Actividad de teclado 1.23s) inj=False (0,0) |
| 4 | click (479,452) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (479,452) Edit [captura] |
| 5 | type 6 caracteres | 1.96 s | TypingBurst (Actividad de teclado 1.67s) inj=False (0,0) |
| 6 | hotkey ctrl+a | 0.21 s | **nada** |
| 7 | hotkey ctrl+c | 0.20 s | Hotkey (Ctrl+C) inj=False (0,0) |
| 8 | click (449,605) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (449,605) Edit [captura] |
| 9 | hotkey ctrl+v | 0.20 s | Hotkey (Ctrl+V) inj=False (0,0) |
| 10 | type 21 caracteres | 6.08 s | TypingBurst (Actividad de teclado 5.75s) inj=False (0,0) |
| 11 | double_click (216,552) | 0.01 s | MouseButtonDown (Izquierdo) inj=False (216,552) Edit [captura]<br>MouseButtonDown (Izquierdo) inj=False (216,552)  [captura] |
| 12 | right_click (449,649) | 0.00 s | MouseButtonDown (Derecho) inj=False (449,649) Edit [captura] |
| 13 | key esc | 0.00 s | Hotkey (Esc) inj=False (0,0) |
| 14 | click (479,353) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (479,353) ComboBox [captura] |
| 15 | click (299,463) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (299,463) Edit [captura] |
| 16 | scroll (1349,559) | 0.00 s | MouseScroll (Rueda abajo) inj=False (0,0) |
| 17 | scroll (1349,559) | 0.01 s | MouseScroll (Rueda arriba) inj=False (0,0) |
| 18 | click (153,763) | 0.00 s | MouseButtonDown (Izquierdo) inj=False (153,763) Button [captura] |

## Resumen

- Pasos registrados por SnapProcess: 18 → {'MouseButtonDown': 10, 'TypingBurst': 3, 'Hotkey': 3, 'MouseScroll': 2}
- `InputInjected`: {False: 18}
- Acciones de entrada sin ningún paso registrado: ['hotkey ctrl+a']
- Error de coordenadas en clics (|dx|+|dy| px): [0, 0, 0, 0, 0, 0, 0, 0, 0]
- Ráfagas de escritura (duración real s, duración SnapProcess s): [(1.496999979019165, 1.2300861000000005), (1.9560000896453857, 1.6747660000000033), (6.078999996185303, 5.751316800000001)]
- Pasos con captura: 10 de 18
- Pasos fuera de las ventanas de las acciones: ['MouseButtonDown (Izquierdo) inj=False (1171,953) Pane [captura]']
