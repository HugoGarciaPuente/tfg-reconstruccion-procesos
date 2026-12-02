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

## 2026-12-02
- **Hecho:** prueba de humo de SnapProcess (#3). Un agente generalista (Haiku) no sirve como ejecutor (escribe pegando y tarda 5–8 s por acción). Reproductor con tiempos KLM y comparador; dos grabaciones (ritmo KLM y sin pausas): los clics simulados se registran con 0 px de error y `InputInjected=true`, el teclado simulado no se registra, `Dropped=0`.
- **Hecho (tarde):** grabación dentro de Windows Sandbox. El teclado simulado sí se registra ahí y toda la entrada llega con `InputInjected=false` (17/18 acciones; falta `Ctrl+A`). Haiku con un ejecutor propio (`act.py`) completa el guion, pero su latencia queda grabada (2,7–11,9 s entre acciones). Decisión del protocolo (ADR-001, #4): el agente prepara la traza y el reproductor graba en el Sandbox. Se retiran del repositorio los restos de las pruebas con otras herramientas.
- **Siguiente:** estudiar la entrada de voz; escribir con tildes y símbolos; aplicaciones de oficina (#5).
- **Bloqueos:** ninguno (R1 mitigado).

## 2026-12-01
- **Hecho:** montaje del repositorio: estructura, exclusiones de git, ficheros base y plantillas; publicación en GitHub; ajustes, seguridad, reglas de `main`, etiquetas y milestones; CI de la memoria (#1); Project «TFG»; issues del Sprint 0 (#2–#7).
- **Simplificación:** fuera Actions y Dependabot; reglas de `main` solo con PR obligatoria; etiquetas de tipo; tablero de tres estados (#9).
- **Siguiente:** prueba de humo de SnapProcess con un agente (#3).
- **Bloqueos:** ninguno.
