# Bitácora

Una entrada por sesión de trabajo, la más reciente arriba. Sustituye a la reunión diaria de Scrum y alimenta el seguimiento de la memoria.

Formato:

```
## AAAA-MM-DD
- **Hecho:** …
- **Siguiente:** …
- **Bloqueos:** …
```

---

## 2026-12-25
- **Hecho (búsqueda y comparativa de VLM locales de 2026 frente a `vlm-4b`):**
  - Revisión del ecosistema de modelos de visión abiertos compactos a diciembre de 2026 para 8 GB de VRAM (RTX 5050). Instalados en local en Ollama (`0.40.22`) seis candidatos: `qwen3.5:4b`, `qwen3.5:4b-q8_0`, `qwen3.5:9b`, `gemma4:e4b-it-qat`, `lfm3-vl:latest` y `hf.co/bartowski/finerich_4B-GGUF:Q4_K_M`.
  - Añadidos como lectores configurables en `snap2bpmn.reading` (`vlm-qwen35-4b`, `vlm-qwen35-4b-q8`, `vlm-qwen35-9b`, `vlm-gemma4-e4b`, `vlm-lfm3-2b`, `vlm-finerich-4b`) y descarga automática entre modelos en `snap2bpmn.bench.reading` (`keep_alive = 0`) manteniendo `vlm-4b` sin cambios como lector de fase 3 (`ruff` limpio, 229 pruebas en verde).
  - Ejecutado el benchmark de ADR-010 (las 4 sesiones sintéticas, 75 capturas por modelo, 450 lecturas totales, 0 errores JSON) en rama `exp/comparativa-vlm-2026`. Resultados e informe en `banco/resultados/2026-12-25-lectores-vlm/informe.md`: ninguno supera globalmente a `vlm-4b` (53/71 elementos, 26+4 valores, 72+18 celdas, 6,60 s). `vlm-finerich-4b` empata en elementos pulsados (53/71, similitud de texto 0,980) y recupera los 20/20 valores de Calc pero coloca `A..E` en `headers` en 4/8 tablas; los tres `Qwen3.5` devuelven `""` en cajas de entrada vacías con `think = false` (`9b` llega a 12,56 s y 0,925 en tablas); `vlm-lfm3-2b` baja a 3,52 s y 1,64 GB con más alucinaciones en español; `vlm-gemma4-e4b` pierde texto por su bajo presupuesto visual (545 tokens).
  - Decisión abierta: se conservan todos los lectores como opciones de benchmarking sin sustituir todavía a `vlm-4b`.
- **Siguiente:** revisar y fusionar la PR de `exp/comparativa-vlm-2026`; esperar respuesta del tutor sobre voz, procesos de referencia (#44) y confidencialidad; repetir comparativa cuando haya sesiones humanas anotadas (#46).
- **Bloqueos:** aprobación formal del anteproyecto por la Comisión; confirmación del tutor sobre voz, procesos de referencia (#44) y confidencialidad en la memoria.

## 2026-12-22
- **Hecho (recepción y auditoría local del primer lote real · #43):**
  - Primer lote real anonimizado del tutor (28 sesiones, 5 operadoras, 13.695 eventos, 839 capturas clave, 0 eventos perdidos, sin pista de voz) movido dentro de `banco/sesiones/` para quedar blindado por `.gitignore` y `githooks/pre-commit`. Ningún contenido confidencial entra en git ni sale a APIs externas (R13).
  - Detectado y resuelto el desfase de coordenadas en capturas multi-monitor reescaladas: con `screenshot_point` (proyección desde `System.Displays` al tamaño real de cada imagen), pasan de 444/839 clics fuera de rango a 839/839 dentro de la imagen (mediana de 0,92 px respecto a la marca roja del clic en 789/839 capturas).
  - Adaptaciones de código en rama `feat/43-verificacion-multimonitor`: `pauses` y dos nuevos códigos de error UIA (`uia_unavailable`, `uia_process_error`) en `snap2bpmn.preparation`; proyección `screenshot_point` en `reading` e `interpretation`; reconocimiento de tokens anonimizados consistentes (`[ENTIDAD_NNN]`) en `objects_of`; y nuevo verificador automático de calidad `snap2bpmn.bench.verify` (#43) siguiendo `data-quality-frameworks` (229 pruebas en verde, `ruff` limpio).
  - Verificación automática sobre las 28 sesiones en local: 20 ok, 8 avisos (7 sin `recorder_stop`, 1 con 100 % controles `missing`), 0 errores.
  - Piloto 100 % local con `vlm-4b` en una sesión corta (20 capturas, GPU RTX 5050): 18/20 lecturas válidas (mediana 9,8 s en caliente) y 2 errores por desbordamiento de `max_tokens = 2.048` en bandejas densas de correo — hallazgo útil para ajustar el prompt/límite de tablas en Fase 3 antes de procesar el lote completo.
- **Siguiente:** consultar al tutor sobre (1) disponibilidad de voz en futuros lotes, (2) documentación/validación de procesos de referencia (#44) y (3) nivel de abstracción publicable en la memoria; revisar y fusionar la PR de este avance de #43.
- **Bloqueos:** aprobación formal del anteproyecto por la Comisión; confirmación del tutor sobre voz, procesos de referencia (#44) y confidencialidad en la memoria.

## 2026-12-20
- **Hecho:** PR #49 y PR #50 fusionadas. Revisión selectiva de las skills y conectores del proyecto anterior del estudiante: se documenta el catálogo activo y el mapa de uso por fase en `gestion/skills.md`, enlazado desde `AGENTS.md` y `gestion/README.md`. Instalado el plugin **Deep Review** y añadido al catálogo.
- **Hecho (#6):** plantilla de la memoria adaptada y primer borrador compilable listo (`memoria/6-plantilla-borrador`):
  - eliminados los ejemplos de la plantilla FIC (`demo.tex`, `taboa-longa.tex`, `introducion.tex`, `conclusions.tex`, `adicional.tex`, `bibliografia.bib`);
  - conectada la fuente única `investigacion/bibliografia/referencias.bib` vía `BIBINPUTS` en `memoria/.latexmkrc` (y corregido el entrecomillado de `makeglossaries` para Windows);
  - redactados resumen (ES/EN), palabras clave, acrónimos, glosario de `concepto-general.md`, 7 capítulos y el anexo de declaración de uso de IA con cifras verificadas de `banco/resultados/` y las 18 citas de las fichas;
  - compilado en local con `latexmk -xelatex`: 43 páginas totales (36 numeradas desde el Cap. 1), 0 citas rotas, 0 referencias indefinidas.
- **Hecho (cierre del Sprint 1):** PR #51 fusionada (`#6` en «Hecho»); milestone **Sprint 1** cerrado (10 cerradas, 0 abiertas) y release **`v0.1`** publicada con `memoria/memoria_tfg.pdf`. Abierta PR de cierre con `gestion/sprints/sprint-01.md` cerrado y la propuesta cautelosa de `gestion/sprints/sprint-02.md`.
- **Siguiente:** revisar y fusionar la PR de cierre del Sprint 1; arrancar el Sprint 2 con el bloque seguro (revisión del borrador con Deep Review, estado del arte y diseño teórico de métricas) y pedir calendario de guiones y sesiones al tutor (R14).
- **Bloqueos:** aprobación del anteproyecto revisado por la Comisión; guiones (#44) y sesiones humanas (#43) del tutor.

## 2026-12-15
- **Hecho (relevo y vuelta atrás de la PR #47):**
  - Relevo del agente principal a Antigravity (Gemini 4 Neon): se crea `AGENTS.md` (descubierto automáticamente por Antigravity), se deja `CLAUDE.md` apuntando a él y se registra el cambio en `gestion/uso-ia.md` (PR #48, fusionada).
  - Se cierra sin fusionar la PR #47 (`feat/45-anotacion`) y se elimina su rama para revertir todos sus cambios; la issue #45 vuelve a «Por hacer» en el tablero. Se decide avanzar con cautela hasta recibir respuesta de la Comisión y del tutor.
- **Hecho (planificación del cierre del Sprint 1 y coherencia):**
  - Milestones de GitHub actualizados: `#6` entra en el Sprint 1 (para cerrarlo el 20-12 con un primer borrador compilable de la memoria y la release `v0.1`), `#45` pasa al Sprint 3 (hasta ver sesiones reales) y las descripciones de los Sprints 1–4 se alinean con ADR-013.
  - Coherencia documental puesta al día: enlaces `#43–#46` en ADR-013, reunión del 13-12 y `sprint-01.md`; ADR-012 marcado como aceptado con nota del relevo; borrador de revisión y retrospectiva en `sprint-01.md`; `gestion/horas.csv` reconstruido aproximadamente desde el historial de git/PRs.
  - Añadida a `AGENTS.md` la norma de revisar/buscar skills y conectores antes de cada tarea, y búsqueda inicial en el Marketplace.
- **Siguiente:** adaptar la plantilla y redactar el primer borrador de la memoria (`#6`) antes del 20-12; después cerrar el Sprint 1 y publicar la release `v0.1` con `memoria_tfg.pdf`.
- **Bloqueos:** aprobación del anteproyecto revisado por la Comisión; guiones (#44) y sesiones humanas (#43) del tutor.

## 2026-12-08
- **Hecho (diagramas):** PNG de los tres BPMN de referencia junto a cada `referencia.bpmn` y un `banco/procesos/README.md` con las imágenes y el comando para regenerarlas (`npx.cmd`, porque PowerShell bloquea `npx.ps1`).
- **Hecho (#29):** interpretación de las capturas de la fase 3 (`snap2bpmn.interpretation`, formato `snap2bpmn-interpretation/1`). Decisiones del estudiante (ADR-009): solo imagen por ahora, campos estructurados, dos intérpretes locales (OCR de Windows con reglas y `qwen3-vl:4b-instruct` en Ollama) y lo tecleado deducido comparando capturas. La variante con razonamiento de Qwen3-VL se descartó: no respondía en 6 de 18 capturas. Resultados (`banco/resultados/2026-12-07-interpretacion/`): los dos aciertan los 10 valores tecleados del mini-ERP y ninguno de los 20 de Calc (la tabla no encaja en el modelo de campos y algunos valores no se ven enteros); elemento pulsado, 22 de 71 con el OCR y 49 de 71 con el VLM; 0,2 s frente a 5,45 s por captura. Una ejecución se repitió porque el portátil se suspendió a mitad.
- **Siguiente:** revisar la PR de #29; decidir cómo tratar lo tecleado en tablas (leer filas, otra fuente o desconocido); que las trazas guarden el texto esperado de cada clic; medir el OCR con sesiones nuevas; fase 4 (reconstrucción).
- **Hecho (#31):** comparación de lectores de captura con recorte, independientes de la línea temporal (`snap2bpmn.reading`, formato `snap2bpmn-reading/1`). Revisión del estado del arte con nueve fuentes nuevas (recorte, marcas numeradas, OCR más VLM, alucinación semántica, tablas). Decisiones del estudiante (ADR-010): cinco configuraciones (OCR, VLM 4B, VLM 8B y VLM anclado al OCR con 4B y 8B), solo la captura y el punto del clic, recorte de 640 × 360 px y bajar `qwen3-vl:8b-instruct`. Las trazas guardan ahora el texto esperado de cada clic (`expect`). Resultados (`banco/resultados/2026-12-08-lectores/`): elemento pulsado, 10, 53, 59, 20 y 18 de 71; el 4B lee las tablas de Calc enteras (72 celdas exactas y 18 cortadas en pantalla de 90); 0,18, 6,6, 19,8, 7,1 y 22,7 s por captura. El anclaje falla porque la cruz roja de SnapProcess parte en el OCR el texto pulsado: solo en 22 de 71 clics estaba el texto entre las candidatas. El 8B no cabe entero en los 8 GB (5,4 de 6,9 GB en la GPU).
- **Hecho (#31, marca del clic):** el estudiante cierra la PR #34 sin fusionarla para añadir una prueba: borrar la marca del clic antes del OCR (`snap2bpmn.reading.marker`, lectores `ocr-clean` y `anchored-4b-clean`). La marca es un anillo y una cruz rojos, y el anillo lleva un contorno blanco que también borra las letras. Resultado: `ocr`, de 10 a 13 de 71; `anchored-4b`, de 20 a 22 (texto entre las candidatas: de 22 a 24). Lo tapado no se recupera, así que el anclaje sigue lejos del VLM solo (53).
- **Decisión (#31):** el estudiante elige `vlm-4b` como único lector para la fase 3 (ADR-010, «Lector elegido»).
- **Siguiente:** revisar la nueva PR de #31; integrar `vlm-4b` en la fase 3 junto a la línea temporal; repetir la medida con sesiones nuevas (#32); preguntar a los tutores si SnapProcess puede guardar la captura sin marca.
- **Hecho (#36):** `vlm-4b` integrado en la fase 3 (formato `snap2bpmn-interpretation/2`, con tablas). Decisiones del estudiante (ADR-011): lo tecleado en tablas después (#33), el lector con solo la captura y el clic, y retirar los intérpretes de #29. Los objetos de negocio se sacan de los textos leídos por su forma. Resultados (`banco/resultados/2026-12-08-fase3-vlm4b/`): las mismas lecturas que en #31 (53 de 71 elementos pulsados; 72 + 18 de 90 celdas); lo tecleado, 10 de 10 en el mini-ERP y ninguno en Calc todavía; 6,5 s por captura.
- **Siguiente:** revisar la PR de #36; lo tecleado en tablas (#33); sesiones nuevas (#32).
- **Bloqueos:** ninguno.

## 2026-12-07
- **Hecho (#7):** propuesta de cinco procesos candidatos (`banco/procesos/candidatos.md`), con variantes, decisiones, fricciones y una valoración de cada uno. Decisión (ADR-005): P1 (facturas), P2 (pedidos) y P4 (reclamaciones) para empezar; se revisará tras probar el reconstructor. No hace falta enviar la propuesta a los tutores.
- **Hecho (#16):** mini-ERP estático (HTML + JS en Edge, sin red) con las pantallas de P1, P2 y P4, y doce casos (cuatro variantes por proceso) que se generan por ejecución: datos del mini-ERP, correo para Thunderbird y hoja para Calc (`snap2bpmn.bench.cases`). Una traza por proceso (`snap2bpmn.bench.traces`). ADR-006.
- **Hecho (grabaciones):** P1 v3, P2 v3 y P4 v2 en el Sandbox: todas las acciones registradas, 0 px y `Dropped=0`, con el proceso completo. Las primeras de P1 y P4 pasaron el control de calidad, pero sus clics fallaban porque la pantalla salía desplazada (el foco en la zona principal). Arreglado y repetido. Hallazgos: el control de calidad de la captura no basta, hay que comprobar el resultado del caso (nuevo R9); SnapProcess registra el control de la pantalla siguiente en los clics que cambian de pantalla (3 de 18 correctos) y no registra la flecha abajo en un desplegable, que se sustituyó por botones de opción.
- **Siguiente:** revisar la PR de #16; línea temporal (#20); avisar a los tutores de los fallos de SnapProcess.
- **Hecho (#20):** línea temporal de la fase 2 (`snap2bpmn.preparation`, formato `snap2bpmn-timeline/1`). Decisiones del estudiante (ADR-007): JSON propio, voz sin corregir el desfase y secretos tapados ahora en los textos (las capturas, en la fase 3). La calidad del control (`named`, `unnamed`, `stale`, `missing`) acierta en el mini-ERP: 11 de 12 `named` son correctos. En las 8 sesiones con referencia, cada acción del reproductor tiene su evento y el único sobrante es el clic para parar, marcado como ruido.
- **Hecho (orden de las sesiones):** `banco/sesiones/` queda con las 14 sesiones del manifiesto, una carpeta cada una con su `grabacion.zip` (más la referencia del reproductor y la voz, si las hay), 60 MB en total. Fuera, a la Papelera, las copias duplicadas (recuperación de SnapProcess y ZIP descomprimido) y, por decisión del estudiante, la prueba del 2026-11-16, la de Haiku del 2026-12-01, los intentos sin manifiesto y las primeras P1 y P4. El hash del manifiesto pasa a ser el del ZIP. Las pruebas de la línea temporal cubren ahora las 9 sesiones con referencia, también las del 2026-12-02 (doble clic, clic derecho, rueda y atajos).
- **Hecho (#27):** BPMN de referencia de P1, P2 y P4 (`banco/procesos/<proceso>/referencia.bpmn` y `referencia.json`). Decisiones del estudiante (ADR-008): actividades de negocio, un pool sin lanes, fricciones como anotación y etiquetas en JSON, y condiciones legibles con expresión evaluable. Las pruebas comprueban que los datos de cada uno de los 12 casos llevan por las compuertas al camino de su variante. Se añade el límite de crédito del cliente nuevo de P2 v2 (1.000 €). Con la skill `bpmn` (bpmn-cli de Miragon, instalada solo en local) los tres diagramas pasan la validación y se recolocan las etiquetas que se solapaban; Snyk la marca como riesgo crítico porque sus instrucciones evitan las confirmaciones, y se usa con los permisos normales.
- **Siguiente:** revisar los diagramas en un modelador y la PR de #27; avisar a los tutores de los fallos de SnapProcess; escribir las trazas de las variantes que faltan siguiendo la referencia; fase 3 (interpretación).
- **Bloqueos:** ninguno.

## 2026-12-04
- **Hecho (#5):** LibreOffice 26.2.7 y Thunderbird 161.0 en el Sandbox, con perfiles sin ventanas de primer uso (Thunderbird solo con «Carpetas locales» y un correo de prueba). Al principio la instalación tardaba ~10 min por arranque. En dos sesiones de exploración, Calc registra la celda y el menú pulsados; con clics seguidos en Calc o Thunderbird, la mitad se quedan sin control y dos tienen el control de otro momento.
- **Hecho (prueba limitada):** correo en Thunderbird → formulario en Edge → fila en Calc con el reproductor KLM: todas las acciones registradas, 0 px. Arreglada la atribución de ráfagas en `compare.py`.
- **Hecho (aplicaciones preinstaladas):** LibreOffice y Thunderbird preparados una vez (`-Preparar`) y ejecutados desde `herramientas/apps/`; el Sandbox está listo en 38 s. Incidencias resueltas: runtime de Visual C++ junto a LibreOffice, memoria del Sandbox de vuelta a 4 GB y cierre con `wsb stop`.
- **Decisión (ADR-003, #5):** mini-ERP web como núcleo; Calc y Thunderbird en pocos pasos; aplicaciones preinstaladas. El mini-ERP pasa a #16 (Sprint 1), después de elegir los procesos (#7, Sprint 1); la plantilla de la memoria (#6) pasa al Sprint 2.
- **Siguiente:** crear el proyecto Python en `codigo/` y un primer tramo del pipeline sobre las sesiones de prueba que ya hay; avisar a los tutores (control equivocado, `Ctrl+A`, `Audio.Started`).
- **Hecho (#18):** proyecto Python en `codigo/` (paquete `snap2bpmn`, uv, ruff, pytest; las dependencias de los spikes en el mismo entorno). ADR-004: la fase 1 lee `session.json` tal como lo escribe SnapProcess, y la línea temporal propia se construye en la fase 2. Ingesta de la fase 1, probada con una sesión sintética y con las 11 sesiones grabadas, que en local suman 25 carpetas y zips (42 pruebas en verde).
- **Siguiente (pipeline):** servicio que vigila la carpeta de SnapProcess (fase 1) y línea temporal de eventos (fase 2).
- **Hecho (cierre del Sprint 0):** revisión y borrador de retrospectiva en `sprints/sprint-00.md`; riesgos revisados (nuevo R8: control mal registrado por SnapProcess); propuesta del Sprint 1 (`sprints/sprint-01.md`) con #7, #20 y #16; #21 (servicio de la fase 1) al backlog; tablero y milestones al día.
- **Bloqueos:** ninguno.

## 2026-12-02
- **Hecho:** prueba de humo de SnapProcess (#3). Un agente generalista (Haiku) no sirve como ejecutor (escribe pegando y tarda 5–8 s por acción). Reproductor con tiempos KLM y comparador; dos grabaciones (ritmo KLM y sin pausas): los clics simulados se registran con 0 px de error y `InputInjected=true`, el teclado simulado no se registra, `Dropped=0`.
- **Hecho (tarde):** grabación dentro de Windows Sandbox. El teclado simulado sí se registra ahí y toda la entrada llega con `InputInjected=false` (17/18 acciones; falta `Ctrl+A`). Haiku con un ejecutor propio (`act.py`) completa el guion, pero su latencia queda grabada (2,7–11,9 s entre acciones). Decisión del protocolo (ADR-001, #4): el agente prepara la traza y el reproductor graba en el Sandbox. Se retiran del repositorio los restos de las pruebas con otras herramientas.
- **Hecho (voz, #13):** SnapProcess guarda la voz en un único `audio.m4a`, con la hora de inicio y de fin. Prueba 0 (altavoces → micrófono): la voz no llega a la pista, por la cancelación de eco del portátil. Prueba 1 (VB-CABLE como micrófono del Sandbox): 5/5 frases limpias. La pista empieza ~0,43 s después de `Audio.Started` y deriva un 0,4 %. ADR-002: camino B y verdad de referencia en `acciones.jsonl`.
- **Siguiente:** niveles de narración y voz neuronal (puntos abiertos del ADR-002, con #7); medir el desfase del audio en más sesiones; avisar a los tutores (`Audio.Started`, `Ctrl+A`); escribir con tildes y símbolos; aplicaciones de oficina (#5).
- **Bloqueos:** ninguno (R1 mitigado).

## 2026-12-01
- **Hecho:** montaje del repositorio: estructura, exclusiones de git, ficheros base y plantillas; publicación en GitHub; ajustes, seguridad, reglas de `main`, etiquetas y milestones; CI de la memoria (#1); Project «TFG»; issues del Sprint 0 (#2–#7).
- **Simplificación:** fuera Actions y Dependabot; reglas de `main` solo con PR obligatoria; etiquetas de tipo; tablero de tres estados (#9).
- **Siguiente:** prueba de humo de SnapProcess con un agente (#3).
- **Bloqueos:** ninguno.
