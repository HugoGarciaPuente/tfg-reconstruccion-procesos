# Reconstrucción y rediseño de procesos empresariales mediante inteligencia artificial multimodal

Trabajo de Fin de Grado · Grado en Ciencia e Ingeniería de Datos · Facultade de Informática, Universidade da Coruña · Curso 2026/2027

**Autor:** Carlos Hugo García Puente
**Dirección:** Pablo Alejandro Calviño Padín y Alberto José Alvarellos González

## De qué trata

Un pipeline de IA que, a partir de sesiones de trabajo grabadas con el cliente SnapProcess (eventos de interacción, capturas de pantalla y, si la hay, la voz del usuario), reconstruye el proceso realizado y lo entrega como un **diagrama BPMN 2.0 navegable**, con sus variantes, sus decisiones de negocio y sus fricciones, y con cada elemento enlazado a sus evidencias.

El peso del trabajo está en la **evaluación**: un banco de pruebas con sesiones humanas reales de procesos de oficina, grabadas por voluntarios que siguen un guion y comentan en voz alta lo que hacen, verificadas y anotadas a mano. Sobre él se comparan distintos tipos de entrada (eventos, imagen, voz) y de modelo, midiendo acierto, tiempo y coste.

El planteamiento completo está en [`investigacion/concepto-general.md`](investigacion/concepto-general.md), y el alcance, en el [anteproyecto revisado](Anteproyecto/anteproyecto.md), pendiente de aprobación por la Comisión.

## Estructura del repositorio

| Carpeta | Contenido |
| --- | --- |
| [`Anteproyecto/`](Anteproyecto/) | Texto del anteproyecto revisado tras la respuesta de la Comisión (sin datos personales) |
| [`gestion/`](gestion/) | Planificación y seguimiento: sprints, decisiones (ADR), reuniones, bitácora, horas, uso de IA, riesgos |
| [`investigacion/`](investigacion/) | Concepto del proyecto y bibliografía (fichas de lectura y `referencias.bib`) |
| [`codigo/`](codigo/) | Código del pipeline, del banco de pruebas y del visor (Python) |
| [`banco/`](banco/) | Banco de pruebas: procesos con sus guiones y diagramas de referencia, manifiesto de sesiones y resultados |
| [`diagramas/`](diagramas/) | Diagramas del proyecto (draw.io) y sus generadores |
| [`memoria/`](memoria/) | Memoria en LaTeX, basada en el [modelo de la FIC](https://gitlab.com/lauramcastro/modelo-tfg-gei-fic) |
| [`defensa/`](defensa/) | Presentación y demo para la defensa |

Las sesiones grabadas, los artículos en PDF y la documentación administrativa no se publican.

## Cómo se trabaja

- Metodología Scrum adaptada a un único desarrollador: sprints de dos semanas con su objetivo, seguidos en el [tablero del proyecto](../../projects) y en los [milestones](../../milestones).
- Cada cambio va en su rama y entra en `main` mediante una pull request.
- Cada sprint termina con una [release](../../releases) que incluye el PDF de la memoria.
- GitHub se mantiene simple a propósito: sin automatizaciones; la memoria se compila en local.
- En el desarrollo se usan asistentes de IA; su uso se registra en [`gestion/uso-ia.md`](gestion/uso-ia.md) y se declara en la memoria.

## Compilar la memoria

```bash
cd memoria
latexmk -xelatex memoria_tfg.tex
```

## Licencia

El contenido propio de este repositorio (código, memoria, documentación y banco de pruebas) se distribuye bajo la [licencia MIT](LICENSE), © 2026 Carlos Hugo García Puente.

Excepciones:

- **Plantilla de la memoria** (`memoria/estilo_tfg.sty` y el resto de ficheros del [modelo de la FIC](https://gitlab.com/lauramcastro/modelo-tfg-gei-fic)): GPLv2, ver [`memoria/COPYING`](memoria/COPYING) y [`memoria/CREDITS`](memoria/CREDITS).
- **Iconos** de `diagramas/iconos/`: [Lucide](https://lucide.dev) (ISC) y [Simple Icons](https://simpleicons.org) (CC0); las marcas pertenecen a sus propietarios.
- **Citas** de las fichas de `investigacion/bibliografia/`: fragmentos breves de las obras citadas, con su referencia; los derechos son de sus autores.
