"""Phase 3 · Interpretation: what each click's screenshot adds to the timeline (ADR-009).

An interpreter reads one screenshot (with the click already marked by SnapProcess) together
with its event and returns structured fields: the screen, the element clicked, the visible
fields with their values and the business objects. Interpreters are interchangeable, because
comparing them is what the benchmark does: Windows OCR plus rules (``ocr``) or a local vision
model in Ollama (``vlm``).

SnapProcess records neither the typed text nor a screenshot while typing, so what was typed is
deduced afterwards, the same way for every interpreter: by comparing the fields read in the
screenshots of the clicks before and after the typing (``deduce_typed``).

Texts read from the screenshots go through the same secret masking as the timeline (ADR-007).
"""

from __future__ import annotations

import io
import json
import re
import time
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Protocol

from PIL import Image

from snap2bpmn.ingest import Session
from snap2bpmn.preparation.secrets import redact

FORMAT = "snap2bpmn-interpretation/1"
TARGET_KINDS = ("button", "link", "field", "menu", "tab", "list_item", "cell", "checkbox", "other")
EDITABLE_KINDS = ("field", "cell")
PASSWORD_VALUE = "[secret:password]"


@dataclass
class Reading:
    """What an interpreter reads in one screenshot."""

    screen: str | None = None
    target: dict[str, str] | None = None  # {"text", "kind"}
    fields: list[dict[str, str]] = field(default_factory=list)  # [{"label", "value"}]
    objects: list[dict[str, str]] = field(default_factory=list)  # [{"type", "id"}]
    usage: dict[str, int] = field(default_factory=dict)  # tokens, for interpreters that use a model
    error: str | None = None  # the interpreter could not read the screenshot


class Interpreter(Protocol):
    name: str
    model: str

    def describe(self) -> dict[str, Any]:
        """Name, model and settings, recorded with the results."""
        ...

    def read(
        self, image: Image.Image, event: dict[str, Any], screen: list[int] | None, previous: Image.Image | None = None
    ) -> Reading:
        """Reading of ``image``; ``previous`` is the screenshot of the click before, if there is one.

        SnapProcess takes the screenshot a few tens of milliseconds after the click, so on a click
        that changes screen it already shows the next one; an interpreter may look for the element
        clicked in ``previous``.
        """
        ...


def norm(text: str | None) -> str:
    """Text compared loosely: case, accents, spaces and a trailing ``:`` or ``*`` do not count."""
    if not text:
        return ""
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", text).strip().rstrip(":*").strip().casefold()


def _masked(reading: Reading) -> tuple[Reading, list[str]]:
    kinds: list[str] = []

    def m(text: str | None) -> str | None:
        if text is None:
            return None
        clean, found = redact(text)
        kinds.extend(found)
        return clean

    target = {"text": m(reading.target["text"]) or "", "kind": reading.target["kind"]} if reading.target else None
    return (
        Reading(
            screen=m(reading.screen),
            target=target,
            fields=[{"label": m(f["label"]) or "", "value": m(f["value"]) or ""} for f in reading.fields],
            objects=[{"type": o["type"], "id": m(o["id"]) or ""} for o in reading.objects],
            usage=reading.usage,
            error=reading.error,
        ),
        sorted(set(kinds)),
    )


def _value_of(reading: Reading | None, label: str) -> str | None:
    if reading is None:
        return None
    for f in reading.fields:
        if norm(f["label"]) == norm(label):
            return f["value"]
    return None


def deduce_typed(events: list[dict[str, Any]], readings: dict[int, Reading]) -> list[dict[str, Any]]:
    """What was typed in each typing event, from the screenshots of the clicks around it.

    The typing events between two read clicks share them: the fields whose value is new in the
    later screenshot are what was typed, the field focused by the earlier click (if it is
    editable) first and the rest in reading order. They are handed out in order, so a burst
    without a field left gets ``value: None``.
    """
    clicks = [e["seq"] for e in events if e["seq"] in readings]
    groups: dict[tuple[int | None, int | None], list[dict[str, Any]]] = {}
    for e in events:
        if e["kind"] != "typing":
            continue
        before = max((s for s in clicks if s < e["seq"]), default=None)
        after = min((s for s in clicks if s > e["seq"]), default=None)
        groups.setdefault((before, after), []).append(e)

    annotations = []
    for (before, after), typing in groups.items():
        prev = readings.get(before) if before is not None else None
        nxt = readings.get(after) if after is not None else None
        changed = [
            f
            for f in (nxt.fields if nxt else [])
            if norm(f["value"]) and norm(f["value"]) != norm(_value_of(prev, f["label"]))
        ]
        focused = prev.target["text"] if prev and prev.target and prev.target["kind"] in EDITABLE_KINDS else None
        if focused:
            changed.sort(key=lambda f: norm(f["label"]) != norm(focused))  # stable: the focused field first
        for i, e in enumerate(typing):
            f = changed[i] if i < len(changed) else None
            value = PASSWORD_VALUE if f and e.get("sensitive") else (f["value"] if f else None)
            annotations.append(
                {
                    "seq": e["seq"],
                    "kind": "typing",
                    "typed": {
                        "field": f["label"] if f else (focused if i == 0 else None),
                        "value": value,
                        "before": _value_of(prev, f["label"]) if f else None,
                        "evidence": [before, after],
                    },
                }
            )
    return annotations


def interpret(session: Session, timeline: dict[str, Any], interpreter: Interpreter) -> dict[str, Any]:
    """Annotations of a session's timeline (``snap2bpmn-interpretation/1``) by one interpreter."""
    screens = timeline["session"].get("screens") or []
    screen = screens[0] if screens else None
    readings: dict[int, Reading] = {}
    annotations: list[dict[str, Any]] = []
    total = 0.0
    tokens = {"prompt_tokens": 0, "output_tokens": 0}
    previous: Image.Image | None = None
    for e in timeline["events"]:
        shot = e["evidence"].get("screenshot")
        if e["kind"] != "click" or not shot:
            continue
        image = Image.open(io.BytesIO(session.read_file(shot)))
        start = time.perf_counter()
        reading = interpreter.read(image, e, screen, previous)
        seconds = time.perf_counter() - start
        previous = image
        total += seconds
        reading, redactions = _masked(reading)
        readings[e["seq"]] = reading
        for k in tokens:
            tokens[k] += reading.usage.get(k, 0)
        annotations.append(
            {
                "seq": e["seq"],
                "kind": "click",
                "screen": reading.screen,
                "target": reading.target,
                "fields": reading.fields,
                "objects": reading.objects,
                "redactions": redactions,
                "seconds": round(seconds, 3),
                **({"usage": reading.usage} if reading.usage else {}),
                **({"error": reading.error} if reading.error else {}),
            }
        )
    annotations += deduce_typed(timeline["events"], readings)
    annotations.sort(key=lambda a: a["seq"])
    return {
        "format": FORMAT,
        "session": {"id": timeline["session"]["id"], "name": timeline["session"]["name"]},
        "timeline": timeline["format"],
        "interpreter": interpreter.describe(),
        "inputs": ["events", "image"],
        "events": annotations,
        "stats": {
            "screenshots": len(readings),
            "errors": sum(1 for r in readings.values() if r.error),
            "seconds": round(total, 3),
            **tokens,
        },
    }


def write_interpretation(interpretation: dict[str, Any], path: str | Path) -> None:
    text = json.dumps(interpretation, ensure_ascii=False, indent=1) + "\n"
    Path(path).write_text(text, encoding="utf-8", newline="\n")


def read_interpretation(path: str | Path) -> dict[str, Any]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if data.get("format") != FORMAT:
        raise ValueError(f"{path}: interpretation format {data.get('format')!r}, expected {FORMAT!r}")
    return data
