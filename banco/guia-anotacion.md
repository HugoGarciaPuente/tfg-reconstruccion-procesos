# Guía de anotación de las sesiones

Cómo se anota cada sesión del banco (ADR-013, ADR-014). La anotación es la referencia con la que se evalúa el pipeline, así que tiene que reflejar lo que **hizo** la persona, no lo que decía el guion.

## Antes de empezar

1. La sesión está verificada (#43): el resultado final es el esperado (o está marcado como error), la grabación está completa y la sesión tiene su fila en `sesiones/manifiesto.csv` con el proceso y la variante planificada.
2. El proceso tiene su BPMN de referencia en `procesos/<proceso>/` (ADR-008).
3. Ten a mano el guion del proceso.

Para abrir la página, desde `codigo/`:

```powershell
uv run python -m snap2bpmn.annotation <sesión>
```

`<sesión>` es el nombre de la carpeta en `banco/sesiones/`. La anotación se guarda en esa carpeta como `anotacion.json`, que no se sube a git. Para volver a anotar a ciegas una sesión que ya está anotada, se usa `--round 2`: la página empieza en blanco y guarda en `anotacion-2.json`.

## Qué se marca

| Etiqueta | Qué es | Cómo se marca |
| --- | --- | --- |
| **Caso** | Un objeto de negocio tratado de principio a fin (una factura, un pedido, una reclamación) | Uno por defecto, con el proceso y la variante del manifiesto. Si la persona trata dos objetos, se añade otro caso |
| **Actividad** | Una tarea del BPMN de referencia | Se marca el **primer evento** de cada actividad. La etiqueta llega hasta el siguiente cambio |
| **Actividad fuera de la referencia** | Algo del proceso que la referencia no tiene (p. ej. consultar otro documento) | «Otra actividad…», con un nombre de verbo + objeto |
| **Ruido: SnapProcess** | Pulsaciones en la ventana de SnapProcess o para pararlo | Ya vienen marcadas desde la línea temporal; revisarlas |
| **Ruido: ajeno al proceso** | Eventos que no tienen que ver con el proceso (cerrar un aviso del sistema, mirar otra cosa) | Tecla `R` |
| **Fricción** | Un tramo en el que se pierde tiempo: espera, búsqueda, copia de datos, idas y vueltas, retrabajo | Se seleccionan sus eventos y se añade con su tipo. Si es una de las previstas en la referencia, se elige su identificador |

## Dónde empieza y acaba cada actividad

- Una actividad empieza en el **primer evento que ya sirve a esa tarea**. Por ejemplo, el clic en el menú que lleva a la pantalla de la tarea, no el primer clic dentro del formulario.
- Cambiar de aplicación para empezar la siguiente tarea (barra de tareas, `Alt+Tab`) pertenece a la tarea que empieza, no a la que acaba.
- Teclear y la tecla que confirma (`Intro`, `Tab`) son de la misma actividad que el campo en el que se escribe.
- Los desplazamientos de la rueda van con la actividad en la que se está mirando.
- Si una actividad se interrumpe y se retoma (A, B, A), se anota tal cual: la segunda A es otro tramo de A. Normalmente es una fricción de idas y vueltas o de retrabajo.

## Desvíos del guion

La página compara el recorrido anotado con el de la variante planificada y avisa si no coincide.

- **Sin desvío:** el recorrido es el de la variante. Puede haber fricciones dentro de las actividades.
- **Desvío = fricción:** la persona hizo el proceso, pero con pasos repetidos o de más, por ejemplo volver a buscar el pedido. Se anotan también como fricción.
- **Desvío = variante real:** la persona siguió otro camino válido del proceso. Si ese camino es el de otra variante de la referencia, se cambia la variante del caso. Si no está en la referencia, se pone «otra (no prevista)».
- **Resultado:** «con error» si el resultado final no es el esperado e «incompleto» si la sesión no llega al final. ADR-013 dice que esas sesiones se repiten, pero se anotan igual para saber qué pasó.

Las dudas y lo que explica la voz se apuntan en la **nota del evento**. No se escriben nombres ni datos personales de la persona.

## Al guardar

Al guardar (`Ctrl+S`), la página valida la anotación. Si falta algo, se guarda igualmente, pero marcada como incompleta y con la lista de problemas. La evaluación solo usa las anotaciones completas.

## Atajos

| Tecla | Acción |
| --- | --- |
| `↑` `↓` | Evento anterior o siguiente |
| `Mayús` + `↑` `↓` o `Mayús` + clic | Seleccionar varios eventos (solo cambian esos) |
| `1`–`9` | Actividad de la lista (primero las del guion de la variante, en orden) |
| `N` | Siguiente actividad del guion |
| `R` | Ruido ajeno al proceso |
| `Espacio` | Oír el tramo de voz del evento |
| `Ctrl+S` | Guardar |
