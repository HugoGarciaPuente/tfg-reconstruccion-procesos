"""Phase 2 of the pipeline: the session's event timeline in the pipeline's own format (ADR-007).

Phases 3 and 4 read this timeline, never SnapProcess's ``session.json``. Here the quirks of
the client are resolved:

- stable codes instead of the client's translated texts (``"Izquierdo"`` -> ``"left"``);
- how far the recorded control can be trusted (ADR-003, 2026-12-07 results);
- each event's evidence: its screenshot and its stretch of the voice track;
- noise marked, never removed [vanderaalst2016, GL10-GL11];
- secrets hidden in the texts (``secrets``) [vanderaalst2016, GL12].

The voice track is placed with ``Audio.Started`` as is, without correcting the offset
measured in ADR-002 (decision of ADR-007): phase 3 compensates for it.

Usage: ``python -m snap2bpmn.preparation <session> [-o timeline.json]``
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

from snap2bpmn.ingest import Session, load_session
from snap2bpmn.preparation.secrets import is_password_field, redact

FORMAT = "snap2bpmn-timeline/1"


class UnknownClientValue(ValueError):
    """SnapProcess wrote a value this phase has no code for; the table must be reviewed (ADR-004)."""


# SnapProcess's event types and the texts it writes in "Button" (in the system's language)
KINDS = {"MouseButtonDown": "click", "MouseScroll": "scroll", "TypingBurst": "typing", "Hotkey": "key"}
MOUSE_BUTTONS = {"Izquierdo": "left", "Derecho": "right", "Central": "middle"}
SCROLL_DIRECTIONS = {"Rueda arriba": "up", "Rueda abajo": "down"}
TYPING_BUTTON = "Actividad de teclado"
KEY_NAMES = {"esc": "escape"}

# Errors of the client's UI Automation lookup, by the start of their (translated) text
CLIENT_ERRORS = {
    "UI Automation: consulta anterior ocupada": "uia_busy",
    "UI Automation: tiempo límite": "uia_timeout",
    "UI Automation: elemento no disponible": "uia_unavailable",
    "UI Automation: An error occurred trying to start process": "uia_process_error",
}
PAUSE_REASONS = {"Privada": "private"}

RECORDER_PROCESS = "SnapProcess"
TASKBAR_CLASS = "Shell_TrayWnd"
CHROMIUM_WINDOW_CLASS = "Chrome_WidgetWin_1"
WEB_PAGE_ID = "RootWebArea"  # AutomationId of a web page's Document in Chromium


def _time(value: str) -> datetime:
    return datetime.fromisoformat(value)


def _seconds(a: datetime, b: datetime) -> float:
    return round((b - a).total_seconds(), 3)


def _key_combo(text: str) -> str:
    parts = [p.strip().lower() for p in text.split("+")]
    return "+".join(KEY_NAMES.get(p, p) for p in parts)


def _detail(step: dict[str, Any]) -> dict[str, str | None]:
    """button / direction / keys of the step, as stable codes."""
    kind, text = KINDS[step["EventType"]], step.get("Button") or ""
    detail: dict[str, str | None] = {"button": None, "direction": None, "keys": None}
    if kind == "click":
        if text not in MOUSE_BUTTONS:
            raise UnknownClientValue(f"mouse button {text!r} (step {step['Number']})")
        detail["button"] = MOUSE_BUTTONS[text]
    elif kind == "scroll":
        if text not in SCROLL_DIRECTIONS:
            raise UnknownClientValue(f"scroll direction {text!r} (step {step['Number']})")
        detail["direction"] = SCROLL_DIRECTIONS[text]
    elif kind == "key":
        detail["keys"] = _key_combo(text)
    elif text != TYPING_BUTTON:
        raise UnknownClientValue(f"typing burst labelled {text!r} (step {step['Number']})")
    return detail


def control_quality(step: dict[str, Any]) -> str:
    """How far the recorded control can be trusted.

    - ``missing``: the client recorded no control.
    - ``stale``: the control was read after the screen changed. Detected in web pages
      (Chromium): the page that holds the control is not the page in the window at the
      click, or the control is not from the browser at all. Its name may still match
      (a menu link that stays in place).
    - ``unnamed``: a control without a name, or the whole page.
    - ``named``: a named control, with no sign of being stale. Not a guarantee: a control
      replaced in place (a button that turns into a message) is not detected.
    """
    control = step.get("Control")
    if not control:
        return "missing"
    if step.get("ClickedWindowClass") == CHROMIUM_WINDOW_CLASS:
        if control.get("FrameworkId") != "Chrome":
            return "stale"
        if control.get("AutomationId") == WEB_PAGE_ID:
            page = control.get("Name")
        else:
            page = next(
                (a.get("Name") for a in control.get("Ancestors") or [] if a.get("AutomationId") == WEB_PAGE_ID), None
            )
        if page is not None and page != step.get("ClickedWindowTitle"):
            return "stale"
        if control.get("AutomationId") == WEB_PAGE_ID:
            return "unnamed"
    return "named" if control.get("Name") else "unnamed"


def _control(step: dict[str, Any]) -> dict[str, Any] | None:
    control = step.get("Control")
    if not control:
        return None
    rect = control.get("Rectangle") or {}
    return {
        "name": control.get("Name") or None,
        "role": (control.get("Type") or "").removeprefix("ControlType.").lower() or None,
        "automation_id": control.get("AutomationId") or None,
        "rect": [rect["X"], rect["Y"], rect["Width"], rect["Height"]] if rect else None,
        "path": [a["Name"] for a in control.get("Ancestors") or [] if a.get("Name")],
    }


def _client_errors(step: dict[str, Any]) -> list[str]:
    codes = []
    for text in step.get("Errors") or []:
        codes.append(next((code for prefix, code in CLIENT_ERRORS.items() if text.startswith(prefix)), "other"))
    return codes


def _event(step: dict[str, Any], started: datetime) -> dict[str, Any]:
    kind = KINDS.get(step["EventType"])
    if kind is None:
        raise UnknownClientValue(f"event type {step['EventType']!r} (step {step['Number']})")
    at = _time(step["Timestamp"])
    duration = step.get("DurationMilliseconds")
    clicked = kind in {"click", "scroll"}
    shot_at = step.get("ScreenshotTimestamp")
    return {
        "seq": step["Number"],
        "id": step["EventId"],
        "t": _seconds(started, at),
        "duration": round(duration / 1000, 3) if duration else None,
        "time": step["Timestamp"],
        "kind": kind,
        **_detail(step),
        "position": [step["X"], step["Y"]] if clicked else None,
        # For a click, the window clicked, not the one in front (a click on the taskbar has no title)
        "app": step.get("ClickedProcessName" if clicked else "ProcessName") or None,
        "window": step.get("ClickedWindowTitle" if clicked else "WindowTitle") or None,
        "control": _control(step),
        # SnapProcess records a control only for mouse events; for the keyboard there is nothing to rate
        "control_quality": control_quality(step) if clicked else None,
        "evidence": {
            "screenshot": step.get("Screenshot") or None,
            "screenshot_t": _seconds(started, _time(shot_at)) if shot_at else None,
            "audio": None,
            "ocr_hint": step.get("OcrTextHint") or None,
        },
        "injected": bool(step.get("InputInjected")),
        "client_masked": bool(step.get("PrivacyMasked")),
        "client_errors": _client_errors(step),
        "noise": None,
        "sensitive": False,
        "redactions": [],
        "_window_class": step.get("ClickedWindowClass") if clicked else None,
    }


def mark_noise(events: list[dict[str, Any]]) -> None:
    """Mark (never remove) events that are not part of the work being recorded.

    - ``recorder``: input to SnapProcess's own window.
    - ``recorder_stop``: the last event, when it is a click on the taskbar. To stop, the user
      brings SnapProcess to the front, and SnapProcess does not record clicks on itself.
    """
    for e in events:
        if e["app"] == RECORDER_PROCESS:
            e["noise"] = "recorder"
    if events and events[-1]["kind"] == "click" and events[-1]["_window_class"] == TASKBAR_CLASS:
        events[-1]["noise"] = events[-1]["noise"] or "recorder_stop"


def hide_secrets(events: list[dict[str, Any]]) -> None:
    """Replace secrets in the event texts and mark what may show one on screen."""
    in_password_field = False
    for e in events:
        fields: list[tuple[str, dict[str, Any], str | int]] = [("window", e, "window")]
        if e["control"]:
            fields.append(("control.name", e["control"], "name"))
            fields += [(f"control.path[{i}]", e["control"]["path"], i) for i in range(len(e["control"]["path"]))]
        fields.append(("evidence.ocr_hint", e["evidence"], "ocr_hint"))
        for label, holder, key in fields:
            value = holder[key]
            if not value:
                continue
            clean, kinds = redact(value)
            if kinds:
                holder[key] = clean
                e["redactions"] += [{"field": label, "kind": k} for k in kinds]
        if e["kind"] == "click":
            in_password_field = is_password_field(e["control"] and e["control"]["name"])
        if in_password_field or e["redactions"]:
            # The screenshot may show the secret; masking images is done in phase 3 (OCR)
            e["sensitive"] = True


def link_audio(events: list[dict[str, Any]], session: Session, started: datetime) -> dict[str, Any] | None:
    """Give each event its stretch of the voice track, in seconds of the track.

    The stretches split the track: each one runs from the end of the previous event to the
    end of this one, so it holds what was said just before and during the action. The first
    starts at 0 and the last runs to the end of the track. ``Audio.Started`` is taken as the
    start of the track, without correction (ADR-007).
    """
    audio = session.audio
    if not audio:
        return None
    track_start, track_end = _time(audio["Started"]), _time(audio["Ended"])
    length = _seconds(track_start, track_end)
    offset = _seconds(started, track_start)  # session time of the start of the track
    previous_end = 0.0
    for i, e in enumerate(events):
        end = e["t"] + (e["duration"] or 0) - offset
        end = min(max(end, previous_end), length)
        if i == len(events) - 1:
            end = length
        e["evidence"]["audio"] = [round(previous_end, 3), round(end, 3)]
        previous_end = end
    return {"file": audio["File"], "t": offset, "length": length, "alignment": "none"}


def _pauses(data: dict[str, Any], started: datetime) -> list[dict[str, Any]]:
    """Explicit recording pauses recorded by SnapProcess, in seconds from session start."""
    pauses = []
    for raw in data.get("Pauses") or []:
        p_start, p_end = raw.get("Started"), raw.get("Ended")
        if not p_start or not p_end:
            continue
        t0, t1 = _time(p_start), _time(p_end)
        reason = raw.get("Reason")
        pauses.append(
            {
                "start": _seconds(started, t0),
                "end": _seconds(started, t1),
                "duration": _seconds(t0, t1),
                "reason": PAUSE_REASONS.get(reason, "other") if reason else None,
            }
        )
    return pauses


def build_timeline(session: Session) -> dict[str, Any]:
    """The session's timeline (``snap2bpmn-timeline/1``)."""
    started = _time(session.data["Started"])
    events = [_event(step, started) for step in sorted(session.steps, key=lambda s: s["Number"])]
    mark_noise(events)
    hide_secrets(events)
    audio = link_audio(events, session, started)
    for e in events:
        del e["_window_class"]
    screens = [d.get("Bounds") for d in (session.data.get("System") or {}).get("Displays") or []]
    return {
        "format": FORMAT,
        "session": {
            "id": session.id,
            "name": session.data.get("Name"),
            "client": {"name": "SnapProcess", "format_version": session.version},
            "started": session.data["Started"],
            "ended": session.data["Ended"],
            "duration": _seconds(started, session.ended),
            "dropped": session.dropped,
            "screens": [[b["X"], b["Y"], b["Width"], b["Height"]] for b in screens if b],
            "pauses": _pauses(session.data, started),
            "audio": audio,
        },
        "events": events,
    }


def write_timeline(timeline: dict[str, Any], path: str | Path) -> None:
    Path(path).write_text(json.dumps(timeline, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")


def read_timeline(path: str | Path) -> dict[str, Any]:
    timeline = json.loads(Path(path).read_text(encoding="utf-8"))
    if timeline.get("format") != FORMAT:
        raise ValueError(f"{path}: timeline format {timeline.get('format')!r}, expected {FORMAT!r}")
    return timeline


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Build the event timeline of a SnapProcess session (phase 2).")
    parser.add_argument("session", type=Path, help="session folder, session.json or zip")
    parser.add_argument("-o", "--out", type=Path, help="output file (default: standard output)")
    args = parser.parse_args(argv)
    timeline = build_timeline(load_session(args.session))
    if args.out:
        write_timeline(timeline, args.out)
        print(f"{args.out} ({len(timeline['events'])} events)")
    else:
        sys.stdout.reconfigure(encoding="utf-8")
        json.dump(timeline, sys.stdout, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
