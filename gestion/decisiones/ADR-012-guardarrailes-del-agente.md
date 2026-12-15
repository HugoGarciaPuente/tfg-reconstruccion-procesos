# ADR-012 · Guardarraíles para el agente

**Fecha:** 2026-12-09
**Estado:** aceptada (actualizada el 2026-12-15 tras el relevo al agente principal en Antigravity)
**Issue:** #38

## Contexto

El tutor recomienda (09-12) que las reglas del repositorio las impongan las herramientas y no solo las instrucciones al agente: «que les hayas pedido algo no significa que lo cumplan». Pide tres cosas: que GitHub exija las PR, un token limitado a este repositorio y no dejar al alcance del agente credenciales que no necesita.

Estado el 2026-12-09:

- **GitHub:** el ruleset «Proteger main» ya exige PR, solo admite squash, impide borrar `main` y el push forzado, y no tiene excepciones. Pero pide **0 aprobaciones**, así que el agente puede fusionar sus propias PR con la cuenta del estudiante; hoy solo lo impide `CLAUDE.md`.
- **Token:** `gh` usa un token clásico con permisos `repo`, `workflow`, `gist` y `project`, válido para **todos** los repositorios del estudiante y con permiso para cambiar el ruleset.
- **Credenciales locales:** el agente podía leer `~/.ssh` (dos claves), aunque git usa HTTPS y no las necesita.
- **Regla 1 de `CLAUDE.md`** (lo que nunca entra en el repositorio público): depende de `.gitignore` y de que el agente revise `git status`. Un `git add -f` se la salta.

## Alternativas

| Alternativa | A favor | En contra |
| --- | --- | --- |
| A. Solo instrucciones (`CLAUDE.md`) | Nada que mantener | Es lo que el tutor desaconseja: el agente puede no cumplirlas |
| **B. Permisos de Claude Code + hook de commit** | Se configura en el repositorio y se revisa en una PR; bloquea aunque el agente lo intente | Las reglas comparan texto: un script propio podría saltárselas |
| C. B + sandbox de Claude Code (límites del sistema operativo) | Bloquea también lo que hace un script | Más configuración en Windows; puede romper Ollama, `uv` o el OCR de Windows |
| D. Cuenta de GitHub aparte para el agente y 1 aprobación obligatoria | GitHub impide de verdad que el agente fusione | Otra cuenta y otro token que gestionar |

## Decisión

Se propone la **B**, con los pasos de configuración de la cuenta que hace el estudiante. La C y la D quedan para más adelante si hiciera falta. La decisión es del estudiante.

**En el repositorio (esta PR):**

1. `.claude/settings.json`: reglas `deny` de Claude Code. El agente no puede:
   - fusionar PR (`gh pr merge`, ni con `gh api … merge`);
   - tocar el ruleset ni la protección de ramas, editar o borrar el repositorio, ni mostrar el token (`gh auth token`);
   - hacer push a `main`, ni push forzado (`--force`, `-f`, `+rama`);
   - saltarse los hooks (`--no-verify`, `commit -n`) ni cambiar `core.hooksPath`;
   - leer `~/.ssh`, `~/.git-credentials`, `~/.config/gh`, los `.env` ni `gestion/privado/`;
   - editar sus propios guardarraíles (`.claude/settings.json` y `githooks/`): los cambia el estudiante.
2. `githooks/pre-commit`: rechaza el commit si añade:
   - ficheros de `gestion/privado/`, `herramientas/`, `banco/sesiones/` (salvo el manifiesto y el README), el texto completo de los artículos, un `grabacion.zip`, un `.env`, `.claude/settings.local.json` o un `.exe`;
   - una clave privada o un token (GitHub, Anthropic, AWS);
   - el correo de `git config user.email` o cualquier texto de `git config guard.private`. Estos datos se configuran solo en local y no se publican.
3. `codigo/tests/test_githooks.py`: hace commits de verdad en un repositorio temporal y comprueba que el hook deja pasar lo normal y rechaza cada caso.

**Lo hace el estudiante (configuración de su cuenta y de su equipo):**

1. Activar el hook en este clon (el agente no puede: lo impide la regla de `core.hooksPath`):
   `git config core.hooksPath githooks`
2. Opcional: añadir otros datos privados que el hook debe rechazar, como el teléfono, el DNI o el otro correo:
   `git config --add guard.private "<texto>"`
3. Crear un token de grano fino (GitHub → Settings → Developer settings → Fine-grained tokens):
   - acceso **solo a este repositorio**;
   - permisos: Contents, Pull requests e Issues de lectura y escritura; Metadata de lectura;
   - **sin** Administration ni Workflows;
   - después, iniciar sesión con él: `gh auth login --with-token`.

   Queda por comprobar si un token de grano fino puede actualizar el Project «TFG» de la cuenta. Si no puede, el tablero lo actualiza el estudiante.
4. Opcional, para la alternativa D: cuenta aparte para el agente y «Required approvals: 1» en el ruleset.

## Consecuencias

- **Comprobado el 2026-12-09:** con las reglas cargadas, Claude Code rechazó `git config core.hooksPath githooks`, `gh pr merge --help` y la lectura de `~/.ssh/known_hosts`. Las 16 pruebas del hook pasan.
- **Límites de las reglas:**
  - Claude Code compara el texto de cada comando; un programa que el agente escriba y ejecute (un script de Python, por ejemplo) puede leer o escribir lo que las reglas niegan. Para eso está la alternativa C.
  - Quien se lo puede impedir de verdad es GitHub (ruleset) y el alcance del token, por eso los pasos del estudiante importan más que las reglas.
- **Límites del hook:** se puede saltar con `git commit --no-verify`, cosa que el agente tiene negada y el estudiante no. Un clon nuevo no lo tiene activo hasta ejecutar el paso 1.
- **Coste:** a veces el estudiante tendrá que hacer a mano algo que antes hacía el agente: fusionar, activar el hook o cambiar los guardarraíles.
- **Relevo a Antigravity (2026-12-15):** el agente principal pasa a ser Antigravity (Gemini 4 Neon), que lee `AGENTS.md` en lugar de `.claude/settings.json`. El hook `githooks/pre-commit`, el ruleset de GitHub y el token de grano fino siguen aplicando igual, y `AGENTS.md` mantiene vigentes exactamente las mismas prohibiciones para el agente (incluyendo no modificar `.claude/settings.json` ni `githooks/`).
- **Para la memoria:** es la parte de «harness engineering» (entorno, permisos y ciclo del agente) del capítulo de metodología.
