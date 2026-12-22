"""Phase 3 · Interpretation: what each click's screenshot adds to the timeline (ADR-009, ADR-011).

Each click's screenshot is read by the ``vlm-4b`` reader of ``snap2bpmn.reading`` (ADR-010), the
one chosen in #31: ``qwen3-vl:4b-instruct`` sees the whole screenshot and a crop around the click.
It gets the screenshot and the point clicked, nothing else from the timeline, as it was measured;
each annotation carries the event's ``seq``, so it joins the timeline afterwards. It returns the
screen, the element clicked, the labelled fields and the tables; the business objects are taken
from those texts by their shape (identifiers, e-mail addresses and amounts).

SnapProcess records neither the typed text nor a screenshot while typing, so what was typed is
deduced afterwards by comparing the fields read in the screenshots of the clicks before and after
the typing (``deduce_typed``). What is typed in tables is left for #33.

Texts read from the screenshots go through the same secret masking as the timeline (ADR-007).
"""

from __future__ import annotations

import io
import json
import re
import time
from pathlib import Path
from typing import Any

from PIL import Image

from snap2bpmn.ingest import Session
from snap2bpmn.reading import make_reader
from snap2bpmn.reading.core import TARGET_KINDS, Reader, ScreenReading, masked, norm, screenshot_point

FORMAT = "snap2bpmn-interpretation/2"
READER = "vlm-4b"  # the reader chosen in ADR-010
EDITABLE_KINDS = ("field", "cell")
PASSWORD_VALUE = "[secret:password]"
OBJECT_PATTERNS = [
    ("email", re.compile(r"\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b")),
    ("amount", re.compile(r"(?<![\w,.])\d{1,3}(?:\.\d{3})*,\d{2}\s?€")),
    ("id", re.compile(r"\b[A-Z]{1,5}-\d{2,4}(?:-\d{2,6})?\b")),
    ("entity", re.compile(r"\[[A-Z]+_\d+\]")),
]

__all__ = ["TARGET_KINDS", "norm"]  # re-exported for the phases that follow


def objects_of(reading: dict[str, Any]) -> list[dict[str, str]]:
    """Business objects in the texts of a reading, by their shape, in reading order."""
    target = reading.get("target") or {}
    texts = [reading.get("screen") or "", target.get("text") or ""]
    texts += [t for f in reading.get("fields") or [] for t in (f["label"], f["value"])]
    texts += [c for t in reading.get("tables") or [] for row in [t["headers"], *t["rows"]] for c in row]
    seen, objects = set(), []
    for text in texts:
        for kind, pattern in OBJECT_PATTERNS:
            for m in pattern.finditer(text):
                if (kind, m[0]) not in seen:
                    seen.add((kind, m[0]))
                    objects.append({"type": kind, "id": m[0]})
    return objects


def _value_of(reading: ScreenReading | None, label: str) -> str | None:
    if reading is None:
        return None
    for f in reading.fields:
        if norm(f["label"]) == norm(label):
            return f["value"]
    return None


def deduce_typed(events: list[dict[str, Any]], readings: dict[int, ScreenReading]) -> list[dict[str, Any]]:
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


def interpret(session: Session, timeline: dict[str, Any], reader: Reader | None = None) -> dict[str, Any]:
    """Annotations of a session's timeline (``snap2bpmn-interpretation/2``), read by ``vlm-4b``."""
    reader = reader or make_reader(READER)
    readings: dict[int, ScreenReading] = {}
    annotations: list[dict[str, Any]] = []
    total = 0.0
    tokens = {"prompt_tokens": 0, "output_tokens": 0}
    screens = (timeline.get("session") or {}).get("screens") or []
    for e in timeline["events"]:
        shot = e["evidence"].get("screenshot")
        if e["kind"] != "click" or not shot or not e.get("position"):
            continue
        image = Image.open(io.BytesIO(session.read_file(shot)))
        pt = screenshot_point(tuple(e["position"]), image.size, screens)
        start = time.perf_counter()
        reading = reader.read(image, pt)
        seconds = time.perf_counter() - start
        total += seconds
        data, redactions = masked(reading)
        readings[e["seq"]] = ScreenReading(target=data["target"], fields=data["fields"])
        for k in tokens:
            tokens[k] += reading.usage.get(k, 0)
        annotations.append(
            {
                "seq": e["seq"],
                "kind": "click",
                "screen": data["screen"],
                "target": data["target"],
                "fields": data["fields"],
                "tables": data["tables"],
                "objects": objects_of(data),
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
        "reader": reader.describe(),
        "inputs": ["image", "click"],
        "events": annotations,
        "stats": {
            "screenshots": len(readings),
            "errors": sum(1 for a in annotations if a.get("error")),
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
