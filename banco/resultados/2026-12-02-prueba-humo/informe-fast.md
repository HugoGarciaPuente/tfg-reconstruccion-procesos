# Prueba de humo: reproductor vs. SnapProcess

- Fuente SnapProcess: `session.json`
- Version: `4`
- Started: `"2026-12-02T11:08:22.5888839+01:00"`
- Ended: `"2026-12-02T11:09:37.9075036+01:00"`
- Dropped: `0`
- Limits: `{"QueueCapacity": 16}`

| # | Acción del reproductor | Duración real | Pasos de SnapProcess en su ventana |
| --- | --- | --- | --- |
| 2 | click (1000,650) | 0.00 s | MouseButtonDown (Izquierdo) inj=True (1000,650) Document [captura] |
| 3 | type 28 caracteres | 0.36 s | **nada** |
| 4 | hotkey ctrl+a | 0.21 s | **nada** |
| 5 | hotkey ctrl+c | 0.20 s | **nada** |
| 6 | click (712,724) | 0.01 s | MouseButtonDown (Izquierdo) inj=True (712,724) Edit [captura] |
| 7 | double_click (712,724) | 0.00 s | MouseButtonDown (Izquierdo) inj=True (712,724)  [captura]<br>MouseButtonDown (Izquierdo) inj=True (712,724) Edit [captura] |
| 8 | right_click (1000,650) | 0.00 s | MouseButtonDown (Derecho) inj=True (1000,650)  [captura] |
| 9 | key esc | 0.00 s | **nada** |
| 10 | scroll (1000,650) | 0.00 s | MouseScroll (Rueda abajo) inj=False (0,0) |
| 12 | click (259,135) | 0.00 s | MouseButtonDown (Izquierdo) inj=True (259,135) Text [captura] |
| 13 | type 5 caracteres | 0.06 s | **nada** |
| 14 | key enter | 0.00 s | **nada** |
| 16 | click (920,570) | 0.00 s | MouseButtonDown (Izquierdo) inj=True (920,570) ListItem [captura] |
| 17 | hotkey ctrl+v | 0.21 s | **nada** |

## Resumen

- Pasos registrados por SnapProcess: 11 → {'MouseButtonDown': 10, 'MouseScroll': 1}
- `InputInjected`: {False: 4, True: 7}
- Acciones de entrada sin ningún paso registrado: ['type 28 caracteres', 'hotkey ctrl+a', 'hotkey ctrl+c', 'key esc', 'type 5 caracteres', 'key enter', 'hotkey ctrl+v']
- Error de coordenadas en clics (|dx|+|dy| px): [0, 0, 0, 0, 0, 0, 0]
- Ráfagas de escritura (duración real s, duración SnapProcess s): sin datos
- Pasos con captura: 10 de 11
- Pasos fuera de las ventanas de las acciones: ['MouseButtonDown (Izquierdo) inj=False (606,659) Group [captura]', 'MouseButtonDown (Izquierdo) inj=False (1091,1060) Pane [captura]', 'MouseButtonDown (Izquierdo) inj=False (1171,1035) Pane [captura]']
