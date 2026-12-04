# Registro de uso de inteligencia artificial

Registro según el borrador de la *Normativa sobre o uso de sistemas de intelixencia artificial na actividade académica da UDC* (art. 5 y 10, Anexo II). Al final del trabajo se resume en un anexo de la memoria.

## Herramientas

| Herramienta / modelo | Versión | Entorno | Para qué se usa |
| --- | --- | --- | --- |
| Claude Code (Anthropic) | Claude Opus 5.5 (`claude-opus-5-5`) | Aplicación de escritorio, cuenta personal | Organización del proyecto, programación, búsqueda y síntesis de fuentes, borradores de documentación y de la memoria |

Los modelos de IA que forman parte del propio pipeline y del banco de pruebas no son un uso de apoyo: se documentan en la memoria como parte del método.

## Registro

Una fila por tarea en la que interviene la IA. El historial de pull requests complementa este registro con el detalle de cada cambio.

| Fecha | Herramienta | Indicación (resumen del prompt) | Partes afectadas | Revisión humana y decisiones propias |
| --- | --- | --- | --- | --- |
| 2026-11-24 | Claude Code | Proponer la organización, la estructura de carpetas y las herramientas del TFG; buscar skills y conectores | Organización del proyecto | El estudiante decide idioma, repositorio, bibliografía y metodología |
| 2026-11-24 | Claude Code | Buscar normativa de la UDC sobre uso de IA en el TFG | `gestion/uso-ia.md` | El estudiante decide llevar este registro |
| 2026-12-01 | Claude Code | Montar el repositorio según el plan aprobado | Estructura, `README.md`, `CLAUDE.md`, plantillas de GitHub | El estudiante aprueba el plan y revisa la lista de ficheros publicados |
| 2026-12-01 | Claude Code | Publicar el repositorio y configurar GitHub (ajustes, reglas, etiquetas, milestones, Project, CI, issues del Sprint 0) | `.github/`, configuración del repositorio y del Project, `gestion/` | El estudiante revisa y fusiona la PR de la CI (#1) y esta PR |
| 2026-12-01 | Claude Code | Simplificar GitHub: quitar Actions, Dependabot, plantillas, etiquetas y campos del Project | `.github/`, configuración del repositorio y del Project | El estudiante decide qué automatizaciones quitar y revisa la PR #9 |
| 2026-12-01 | Claude Code (Claude Haiku 5.5) | Sesión aparte: operar el escritorio para probar si SnapProcess registra a un agente | `banco/sesiones/2026-12-01-humo-haiku/` (local) | El estudiante lanza la prueba, cierra sus pestañas y decide no repetirla |
| 2026-12-02 | Claude Code | Investigar modelos de control del ordenador y simuladores de usuario; escribir el reproductor con tiempos KLM y el comparador; analizar las grabaciones y redactar el informe | `codigo/spikes/snapprocess_smoke/`, `banco/resultados/2026-12-02-prueba-humo/`, `gestion/` | El estudiante elige el enfoque de reproductor (sin perfiles ni calibración), maneja SnapProcess en las grabaciones y revisa la PR |
| 2026-12-02 | Claude Code | Diagnosticar los fallos del agente Haiku; escribir el ejecutor `act.py`, el prompt nuevo, el entorno de Windows Sandbox y las protecciones de ventana y de texto; calibrar y ejecutar la traza del formulario y analizar la grabación | `codigo/spikes/`, `banco/resultados/2026-12-02-prueba-humo/`, `gestion/riesgos.md` | El estudiante decide trabajar en un entorno aislado, activa Windows Sandbox, maneja SnapProcess dentro del Sandbox y revisa la PR |
| 2026-12-02 | Claude Code | Comparar los protocolos de grabación y redactar el ADR-001; retirar del repositorio los restos de las pruebas con otras herramientas | `gestion/decisiones/ADR-001-ejecutor-de-guiones.md`, `codigo/spikes/`, `gestion/` | El estudiante elige el protocolo (el agente prepara la traza y el reproductor graba en el Sandbox) y aprueba la limpieza |
| 2026-12-02 | Claude Code | Estudiar cómo graba la voz SnapProcess y proponer caminos; añadir la orden `say` con voz sintética, el micrófono opcional del Sandbox y el análisis de audio; ejecutar y analizar la prueba 0 | `codigo/spikes/`, `banco/resultados/2026-12-02-voz-sandbox/` | El estudiante elige probar primero sin instalar nada, autoriza instalar PyAV y maneja SnapProcess con micrófono |
| 2026-12-02 | Claude Code | Prueba 1 de voz con VB-CABLE (salida de audio elegible en el reproductor), análisis del desfase y ADR-002 | `codigo/spikes/`, `banco/resultados/2026-12-02-voz-sandbox/`, `gestion/decisiones/ADR-002-entrada-de-voz.md` | El estudiante instala VB-CABLE, configura el micrófono, maneja SnapProcess y decide cerrar los puntos 1 y 5 y dejar abiertos los demás |
| 2026-12-04 | Claude Code | Proponer aplicaciones de oficina para el banco; descargar y comprobar los instaladores de LibreOffice y Thunderbird; preparar perfiles sin ventanas de primer uso y la instalación en el arranque del Sandbox; grabar dos sesiones de prueba con `act.py` y una traza limitada con el reproductor, analizar qué registra SnapProcess y corregir la atribución de ráfagas en `compare.py`; preinstalar las aplicaciones en una carpeta compartida (modo `-Preparar`, runtime de Visual C++, memoria y cierre del Sandbox); redactar el ADR-003 y la issue del mini-ERP | `codigo/spikes/sandbox/`, `codigo/spikes/snapprocess_smoke/`, `banco/resultados/2026-12-04-aplicaciones-sandbox/`, `banco/sesiones/manifiesto.csv`, `gestion/decisiones/ADR-003-aplicaciones-de-oficina.md` | El estudiante pide estudiar aplicaciones de oficina sencillas y útiles, autoriza la descarga de los instaladores, decide limitar por ahora Calc y Thunderbird a unos pocos pasos (correo al principio, hoja de cálculo al final), pide preinstalar las aplicaciones antes de la PR, decide aplazar #6 y #7 para empezar el pipeline con las sesiones de prueba y revisará la PR |
| 2026-12-04 | Claude Code | Instalar uv; crear el proyecto Python de `codigo/` y aplicar ruff a los spikes; redactar el ADR-004 y la issue #18; escribir la ingesta de la fase 1 y sus pruebas | `codigo/`, `gestion/decisiones/ADR-004-formato-de-los-datos-del-pipeline.md`, `CLAUDE.md` | El estudiante decide empezar el pipeline con las sesiones de prueba, trabajar con el `session.json` de SnapProcess en la fase 1 y pasar a una línea temporal propia en la fase 2, respetando la arquitectura del anteproyecto; revisará la PR |
