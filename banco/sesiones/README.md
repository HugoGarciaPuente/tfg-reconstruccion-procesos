# Sesiones

Las grabaciones de SnapProcess se guardan aquí en local, una carpeta por sesión, y **no se publican** (contienen capturas de pantalla y audio). Solo se versiona `manifiesto.csv`.

Cada carpeta (`<fecha>-<descripción>`) contiene:

- `grabacion.zip`: el ZIP que guarda SnapProcess, sin descomprimir; la ingesta lo lee tal cual (`load_session`);
- `acciones.jsonl` y `replay-meta.json`: la referencia del reproductor, si la sesión la generó un agente;
- `voz/`: el texto y el audio de las frases, en las sesiones con voz sintética.

Solo están las sesiones del manifiesto, una vez cada una. Las pruebas fallidas o interrumpidas y las copias duplicadas (copia de recuperación de SnapProcess, ZIP descomprimido) se descartaron el 2026-12-07.

Columnas del manifiesto:

| Columna | Significado |
| --- | --- |
| `sesion` | Nombre de la carpeta de la sesión |
| `fecha` | Fecha de grabación |
| `proceso` | Proceso del banco (`banco/procesos/<proceso>`) o vacío si no pertenece al banco |
| `variante` | Variante del guion ejecutada |
| `datos` | Fichero de datos de entrada usado |
| `voz` | `natural`, `sintetica` o `no` |
| `origen` | `agente` o `persona` |
| `sha256` | Hash SHA-256 de `grabacion.zip` |
| `notas` | Observaciones |
