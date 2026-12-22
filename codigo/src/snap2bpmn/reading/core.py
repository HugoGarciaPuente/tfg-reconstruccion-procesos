"""Screen readers compared on their own, without the timeline (ADR-010).

A reader gets one screenshot and the point clicked, nothing else: no application, window,
recorded control or keys. It returns what it reads (``ScreenReading``): the screen title, the
element clicked, the labelled fields and the tables. Every reader also looks at a crop of the
screenshot around the click, at full resolution, because small details are what multimodal
models perceive worst [zhang2025vicrop] and narrowing the area helps [li2025screenspotpro].

SnapProcess already marks the click with a red crosshair in the screenshot, so the crop shows it.
"""

from __future__ import annotations

import io
import re
import time
import unicodedata
from dataclasses import asdict, dataclass, field
from typing import Any, Protocol

from PIL import Image

from snap2bpmn.ingest import Session
from snap2bpmn.preparation.secrets import redact

FORMAT = "snap2bpmn-reading/1"
CROP = (640, 360)  # px of the crop around the click: a third of the 1920 px screenshots (ADR-010)
TARGET_KINDS = ("button", "link", "field", "menu", "tab", "list_item", "cell", "checkbox", "other")


def norm(text: str | None) -> str:
    """Text compared loosely: case, accents, spaces and a trailing ``:`` or ``*`` do not count."""
    if not text:
        return ""
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", text).strip().rstrip(":*").strip().casefold()


@dataclass
class ScreenReading:
    """What a reader reads in one screenshot."""

    screen: str | None = None
    target: dict[str, Any] | None = None  # {"text", "kind"} and, for anchored readers, "choice"
    fields: list[dict[str, str]] = field(default_factory=list)  # [{"label", "value"}]
    tables: list[dict[str, Any]] = field(default_factory=list)  # [{"headers": [...], "rows": [[...]]}]
    candidates: list[str] = field(default_factory=list)  # OCR texts offered to an anchored reader
    usage: dict[str, int] = field(default_factory=dict)  # tokens, for readers that use a model
    error: str | None = None  # the reader could not read the screenshot


class Reader(Protocol):
    name: str

    def describe(self) -> dict[str, Any]:
        """Name, models and settings, recorded with the results."""
        ...

    def read(self, image: Image.Image, point: tuple[float, float]) -> ScreenReading:
        """Reading of ``image``, where the user clicked at ``point`` (screenshot pixels)."""
        ...


def screenshot_point(
    point: tuple[float, float],
    image_size: tuple[int, int],
    screens: list[list[int]] | None = None,
) -> tuple[float, float]:
    """Map desktop click coordinates onto a screenshot cropped to one display and possibly rescaled.

    When ``screens`` (each ``[x, y, width, height]`` in virtual desktop pixels) is provided, the
    display containing ``point`` (or the nearest display if on a border) is used to turn global
    coordinates—including negative coordinates on secondary monitors—into image pixels.
    """
    x, y = float(point[0]), float(point[1])
    w, h = image_size
    valid = [s for s in (screens or []) if len(s) == 4 and s[2] > 0 and s[3] > 0]
    if not valid or w <= 0 or h <= 0:
        return (x, y)
    display = next((s for s in valid if s[0] <= x < s[0] + s[2] and s[1] <= y < s[1] + s[3]), None)
    if display is None:
        display = min(valid, key=lambda s: (x - (s[0] + s[2] / 2)) ** 2 + (y - (s[1] + s[3] / 2)) ** 2)
    sx, sy, sw, sh = display
    return ((x - sx) * w / sw, (y - sy) * h / sh)


def crop_box(size: tuple[int, int], point: tuple[float, float], crop: tuple[int, int] = CROP) -> tuple[int, ...]:
    """Box of ``crop`` pixels centred on ``point``, moved inside the image when it reaches a border."""
    (w, h), (cw, ch) = size, (min(crop[0], size[0]), min(crop[1], size[1]))
    x0 = min(max(0, round(point[0] - cw / 2)), w - cw)
    y0 = min(max(0, round(point[1] - ch / 2)), h - ch)
    return x0, y0, x0 + cw, y0 + ch


def edit_distance(a: str, b: str) -> int:
    previous = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        current = [i]
        for j, cb in enumerate(b, 1):
            current.append(min(previous[j] + 1, current[j - 1] + 1, previous[j - 1] + (ca != cb)))
        previous = current
    return previous[-1]


def similarity(got: str | None, expected: str | None) -> float:
    """1 − normalised edit distance between the normalised texts [cui2025paddleocr3]: 1 is equal."""
    a, b = norm(got), norm(expected)
    if not a and not b:
        return 1.0
    return 1 - edit_distance(a, b) / max(len(a), len(b))


def _masked(value: Any, found: list[str]) -> Any:
    if isinstance(value, str):
        text, kinds = redact(value)
        found += kinds
        return text
    if isinstance(value, list):
        return [_masked(v, found) for v in value]
    if isinstance(value, dict):
        return {k: _masked(v, found) for k, v in value.items()}
    return value


def masked(reading: ScreenReading) -> tuple[dict[str, Any], list[str]]:
    """The reading as a dict, with secrets masked in every text (ADR-007), and what was masked."""
    found: list[str] = []
    data = asdict(reading)
    for key in ("screen", "target", "fields", "tables", "candidates"):
        data[key] = _masked(data[key], found)
    return data, sorted(set(found))


def read_session(session: Session, timeline: dict[str, Any], reader: Reader) -> dict[str, Any]:
    """Reading of every click screenshot of a session, recorder clicks included.

    The timeline is only used to find each click's screenshot and point: the reader gets nothing else.
    """
    screens = (timeline.get("session") or {}).get("screens") or []
    readings, totals = [], {"screenshots": 0, "errors": 0, "seconds": 0.0, "prompt_tokens": 0, "output_tokens": 0}
    for e in timeline["events"]:
        shot = (e.get("evidence") or {}).get("screenshot")
        if e["kind"] not in ("click", "double_click", "right_click") or not shot or not e.get("position"):
            continue
        image = Image.open(io.BytesIO(session.read_file(shot)))
        pt = screenshot_point(tuple(e["position"]), image.size, screens)
        start = time.perf_counter()
        reading = reader.read(image, pt)
        seconds = round(time.perf_counter() - start, 3)
        data, redactions = masked(reading)
        readings.append(
            {"seq": e["seq"], "position": e["position"], "seconds": seconds, "redactions": redactions, **data}
        )
        totals["screenshots"] += 1
        totals["errors"] += reading.error is not None
        totals["seconds"] = round(totals["seconds"] + seconds, 3)
        totals["prompt_tokens"] += reading.usage.get("prompt_tokens", 0)
        totals["output_tokens"] += reading.usage.get("output_tokens", 0)
    return {
        "format": FORMAT,
        "session": timeline["session"]["id"],
        "reader": reader.describe(),
        "readings": readings,
        "stats": totals,
    }
