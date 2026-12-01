# Sesiones

Las grabaciones de SnapProcess se guardan aquí en local, una carpeta por sesión, y **no se publican** (contienen capturas de pantalla y audio). Solo se versiona `manifiesto.csv`.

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
| `sha256` | Hash de `session.json` |
| `notas` | Observaciones |
