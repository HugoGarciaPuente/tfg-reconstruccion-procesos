"""Compare the replayer's ground truth with what SnapProcess recorded (issue #3).

Inputs:
  - ``acciones.jsonl`` written by ``replay.py`` (what the agent did, with times)
  - a SnapProcess session: the zip it saves (``grabacion.zip``) or a folder with
    ``session.json`` (falls back to ``clicks.jsonl``, which only contains clicks)

Output: a Markdown report on stdout (and in ``--report`` if given) with, for each
input action, the SnapProcess steps recorded in its time window, plus a summary
(event counts, ``InputInjected``, ``Dropped``, click coordinate error, typing
burst duration vs. real typing time, screenshots).

Usage:
    python compare.py <run_dir>/acciones.jsonl <run_dir>/grabacion.zip [--report informe.md]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import zipfile
from collections import Counter
from datetime import datetime
from pathlib import Path

INPUT_OPS = {"click", "double_click", "right_click", "scroll", "type", "hotkey", "key"}


def compatible(action: dict, step: dict) -> bool:
    """Whether a SnapProcess step can come from a replayer action."""
    op, event_type = action["op"], step["EventType"]
    if op in {"click", "double_click", "right_click"}:
        return event_type == "MouseButtonDown"
    if op == "scroll":
        return "Wheel" in event_type or "Scroll" in event_type
    if op == "type":
        return event_type == "TypingBurst"
    if event_type == "Hotkey":
        # SnapProcess stores the shortcut in "Button", e.g. "Ctrl+C" or "Esc"
        return (step.get("Button") or "").lower() == action["keys"].lower()
    return op == "key" and event_type == "TypingBurst"


# Window around each action in which a SnapProcess step is attributed to it (seconds)
BEFORE, AFTER = 0.3, 1.0
TYPE_TAIL = 0.3  # s: a burst starting this close to the end of a type action is not part of it


def ts(s: str) -> float:
    """Parse ISO timestamps; SnapProcess uses 7 fractional digits."""
    s = re.sub(r"(\.\d{6})\d+", r"\1", s)
    return datetime.fromisoformat(s).timestamp()


def load_steps(session_dir: Path) -> tuple[list[dict], dict, str]:
    if zipfile.is_zipfile(session_dir):
        d = json.loads(zipfile.ZipFile(session_dir).read("session.json").decode("utf-8-sig"))
        meta = {k: d.get(k) for k in ("Version", "Started", "Ended", "Dropped", "Limits")}
        return d["Steps"], meta, f"session.json ({session_dir.name})"
    sj = session_dir / "session.json"
    if sj.exists():
        d = json.loads(sj.read_text(encoding="utf-8-sig"))
        meta = {k: d.get(k) for k in ("Version", "Started", "Ended", "Dropped", "Limits")}
        return d["Steps"], meta, "session.json"
    cj = session_dir / "clicks.jsonl"
    steps = [json.loads(line) for line in cj.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    return steps, {}, "clicks.jsonl (solo clics: el teclado no aparece aquí)"


def describe(step: dict) -> str:
    ctrl = (step.get("Control") or {}).get("Type", "") or ""
    extra = step.get("Button") or ""
    if step.get("DurationMilliseconds"):
        extra += f" {step['DurationMilliseconds'] / 1000:.2f}s"
    shot = "[captura]" if step.get("Screenshot") else ""
    return (
        f"{step['EventType']} ({extra.strip()}) inj={step.get('InputInjected')} "
        f"({step.get('X')},{step.get('Y')}) {ctrl.replace('ControlType.', '')} {shot}"
    ).strip()


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("actions", type=Path)
    ap.add_argument("session", type=Path)
    ap.add_argument("--report", type=Path)
    ap.add_argument(
        "--offset",
        type=int,
        nargs=2,
        default=[0, 0],
        metavar=("DX", "DY"),
        help="origin of the recorded screen in host pixels (Windows Sandbox: 0 40)",
    )
    args = ap.parse_args()

    actions = [json.loads(line) for line in args.actions.read_text(encoding="utf-8").splitlines() if line.strip()]
    dx, dy = args.offset
    for a in actions:  # host coordinates -> coordinates of the recorded screen
        if "x" in a:
            a["x"], a["y"] = a["x"] - dx, a["y"] - dy
    steps, meta, source = load_steps(args.session)
    for s in steps:
        s["_t"] = ts(s["Timestamp"])
    used: set[int] = set()

    out = ["# Prueba de humo: reproductor vs. SnapProcess", "", f"- Fuente SnapProcess: `{source}`"]
    if dx or dy:
        out.append(f"- Coordenadas del reproductor desplazadas ({-dx}, {-dy}) px al marco de la pantalla grabada")
    out += [f"- {k}: `{json.dumps(v, ensure_ascii=False)}`" for k, v in meta.items()]
    out += [
        "",
        "| # | Acción del reproductor | Duración real | Pasos de SnapProcess en su ventana |",
        "| --- | --- | --- | --- |",
    ]

    coord_err, typing = [], []
    missing = []
    for a in actions:
        if a["op"] not in INPUT_OPS:
            continue
        t0, t1 = ts(a["t_start"]), ts(a["t_end"])
        hits = [
            i
            for i, s in enumerate(steps)
            if i not in used and t0 - BEFORE <= s["_t"] <= t1 + AFTER and compatible(a, s)
        ]
        if a["op"] in {"click", "double_click", "right_click"}:
            # Match by position and button, one step per click (two for a double click)
            button = "Derecho" if a["op"] == "right_click" else "Izquierdo"
            hits = [
                i
                for i in hits
                if abs(steps[i]["X"] - a["x"]) + abs(steps[i]["Y"] - a["y"]) <= 5 and steps[i].get("Button") == button
            ]
            hits = hits[: 2 if a["op"] == "double_click" else 1]
        elif a["op"] == "type":
            # The first burst always belongs to this action; a later one only if it starts well
            # before the action ends (a pause inside the text). A burst starting at the very end
            # is the next action's typing, stamped a few ms early by SnapProcess's clock.
            bursts = [i for i in hits if steps[i]["EventType"] == "TypingBurst"]
            hits = bursts[:1] + [i for i in bursts[1:] if steps[i]["_t"] <= t1 - TYPE_TAIL]
        elif a["op"] == "key":
            # A single key is one step: its Hotkey if SnapProcess logged one, else one burst
            hotkeys = [i for i in hits if steps[i]["EventType"] == "Hotkey"]
            hits = hotkeys[:1] or hits[:1]
        used.update(hits)
        label = a["op"] + (f" {a['keys']}" if "keys" in a else "") + (f" ({a['x']},{a['y']})" if "x" in a else "")
        if a["op"] == "type":
            label += f" {a['chars']} caracteres"
        cells = "<br>".join(describe(steps[i]) for i in hits) or "**nada**"
        out.append(f"| {a['i']} | {label} | {t1 - t0:.2f} s | {cells} |")
        if not hits:
            missing.append(label)
        for i in hits:
            s = steps[i]
            if "x" in a and s["EventType"] == "MouseButtonDown":
                coord_err.append(abs(s["X"] - a["x"]) + abs(s["Y"] - a["y"]))
            if a["op"] == "type" and s["EventType"] == "TypingBurst" and s.get("DurationMilliseconds"):
                typing.append((t1 - t0, s["DurationMilliseconds"] / 1000))

    other = [s for i, s in enumerate(steps) if i not in used]
    out += [
        "",
        "## Resumen",
        "",
        f"- Pasos registrados por SnapProcess: {len(steps)} → {dict(Counter(s['EventType'] for s in steps))}",
        f"- `InputInjected`: {dict(Counter(s.get('InputInjected') for s in steps))}",
        f"- Acciones de entrada sin ningún paso registrado: {missing or 'ninguna'}",
        f"- Error de coordenadas en clics (|dx|+|dy| px): {coord_err or 'sin datos'}",
        f"- Ráfagas de escritura (duración real s, duración SnapProcess s): {typing or 'sin datos'}",
        f"- Pasos con captura: {sum(bool(s.get('Screenshot')) for s in steps)} de {len(steps)}",
        f"- Pasos fuera de las ventanas de las acciones: {[describe(s) for s in other] or 'ninguno'}",
    ]
    text = "\n".join(out) + "\n"
    sys.stdout.reconfigure(encoding="utf-8")
    print(text)
    if args.report:
        args.report.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
