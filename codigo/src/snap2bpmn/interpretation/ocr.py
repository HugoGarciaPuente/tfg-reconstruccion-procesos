"""Interpreter ``ocr``: Windows' built-in OCR plus layout rules, without a model (ADR-009).

It extracts the text first and then reads the screen from the position of each line:

- **screen:** the tallest line, outside the title bar and the taskbar;
- **element clicked:** its kind from the recorded control (events input) when it can be trusted;
  the text of the line under the click, or the label above it for an input box;
- **fields:** a label with an input box right below it (found by its edges in the image) and
  the text inside the box; also ``Label: value`` lines;
- **objects:** identifiers, e-mail addresses and amounts, by their shape.

Rules like these are the baseline the vision model is compared with: they are fast and free,
but only know forms laid out as label over box.
"""

from __future__ import annotations

import asyncio
import io
import re
from dataclasses import dataclass, field
from typing import Any

from PIL import Image

from snap2bpmn.interpretation.core import Reading

TITLE_BAR = 30  # px at the top of a maximised window: its title, already in the event
TASKBAR = 60  # px at the bottom of the screen
LABEL_GAP = 45  # largest distance from a label down to its box, or from a box up to its label
TARGET_REACH = 15  # px around a line that still count as clicking it (padding of buttons and links)
BOX_HEIGHT = (20, 80)  # an input box is between these heights
EDGE_CONTRAST = 10  # luminance step that makes a row a box edge
EDGE_SPREAD = 24  # largest luminance range along an edge (an edge is a uniform line)

ROLE_KINDS = {
    "edit": "field",
    "combobox": "field",
    "spinner": "field",
    "button": "button",
    "splitbutton": "button",
    "hyperlink": "link",
    "menuitem": "menu",
    "tabitem": "tab",
    "listitem": "list_item",
    "treeitem": "list_item",
    "dataitem": "cell",
    "checkbox": "checkbox",
    "radiobutton": "checkbox",
}
TRUSTED_CONTROL = ("named", "unnamed")  # control_quality values whose role can be used (ADR-007)

OBJECT_PATTERNS = [
    ("email", re.compile(r"\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b")),
    ("amount", re.compile(r"(?<![\w,.])\d{1,3}(?:\.\d{3})*,\d{2}\s?€")),
    ("id", re.compile(r"\b[A-Z]{1,5}-\d{2,4}(?:-\d{2,6})?\b")),
]
LABEL_VALUE = re.compile(r"^([^:]{2,40}):\s+(\S.*)$")


@dataclass
class Line:
    text: str
    x0: float
    y0: float
    x1: float
    y1: float
    words: list[Line] = field(default_factory=list)  # the line's words, each with its own box

    @property
    def height(self) -> float:
        return self.y1 - self.y0


# ---------------------------------------------------------------- Windows OCR


class _WindowsOcr:
    def __init__(self, language: str) -> None:
        from winrt.windows.globalization import Language
        from winrt.windows.media.ocr import OcrEngine

        self.engine = OcrEngine.try_create_from_language(Language(language))
        if self.engine is None:
            raise RuntimeError(f"Windows OCR has no recogniser for {language}: install its language pack")

    async def _lines(self, image: Image.Image) -> list[Line]:
        from winrt.windows.graphics.imaging import BitmapDecoder
        from winrt.windows.storage.streams import DataWriter, InMemoryRandomAccessStream

        png = io.BytesIO()
        image.convert("RGB").save(png, "PNG")
        stream = InMemoryRandomAccessStream()
        writer = DataWriter(stream)
        writer.write_bytes(png.getvalue())
        await writer.store_async()
        writer.detach_stream()
        stream.seek(0)
        bitmap = await (await BitmapDecoder.create_async(stream)).get_software_bitmap_async()
        result = await self.engine.recognize_async(bitmap)
        lines = []
        for line in result.lines:
            words = [
                Line(
                    w.text,
                    w.bounding_rect.x,
                    w.bounding_rect.y,
                    w.bounding_rect.x + w.bounding_rect.width,
                    w.bounding_rect.y + w.bounding_rect.height,
                )
                for w in line.words
            ]
            lines.append(
                Line(
                    text=line.text,
                    x0=min(w.x0 for w in words),
                    y0=min(w.y0 for w in words),
                    x1=max(w.x1 for w in words),
                    y1=max(w.y1 for w in words),
                    words=words,
                )
            )
        return lines

    def lines(self, image: Image.Image) -> list[Line]:
        return asyncio.run(self._lines(image))


# ---------------------------------------------------------------- layout rules


def _luma(image: Image.Image) -> Image.Image:
    return image.convert("L")


def _pixels(gray: Image.Image, box: tuple[int, int, int, int]) -> list[int]:
    return list(gray.crop(box).tobytes())  # one byte per pixel in mode L


def _thin_line(line: list[int], side_a: list[int], side_b: list[int]) -> bool:
    """A uniform strip that differs from the strips on both sides: a border line.

    Requiring both sides rules out the edge of a coloured band and the background next to letters.
    A tenth of the pixels may differ (rounded corners, the click marker).
    """
    ordered = sorted(line)
    cut = len(ordered) // 10
    if ordered[-1 - cut] - ordered[cut] > EDGE_SPREAD:
        return False
    middle = ordered[len(ordered) // 2]
    return all(abs(middle - sorted(side)[len(side) // 2]) >= EDGE_CONTRAST for side in (side_a, side_b))


def _is_edge(gray: Image.Image, y: int, x0: int, x1: int) -> bool:
    """Whether row ``y`` between ``x0`` and ``x1`` is a horizontal border line."""
    w, h = gray.size
    x0, x1 = max(0, x0), min(w, x1)
    if not (2 <= y < h - 2) or x1 - x0 < 10:
        return False
    return _thin_line(
        _pixels(gray, (x0, y, x1, y + 1)), _pixels(gray, (x0, y - 2, x1, y - 1)), _pixels(gray, (x0, y + 2, x1, y + 3))
    )


def _is_vertical_edge(gray: Image.Image, x: int, y0: int, y1: int) -> bool:
    """Whether column ``x`` between ``y0`` and ``y1`` is a vertical border line."""
    w, _ = gray.size
    if not (2 <= x < w - 2) or y1 - y0 < 6:
        return False
    return _thin_line(
        _pixels(gray, (x, y0, x + 1, y1)), _pixels(gray, (x - 2, y0, x - 1, y1)), _pixels(gray, (x + 2, y0, x + 3, y1))
    )


def _first_edge(gray: Image.Image, ys: range, x0: int, x1: int) -> int | None:
    return next((y for y in ys if _is_edge(gray, y, x0, x1)), None)


def box_below(gray: Image.Image, label: Line) -> tuple[int, int, int] | None:
    """Top, bottom and right side of an input box right below a label, if there is one."""
    x0, x1 = int(label.x0), int(label.x0) + 120
    top = _first_edge(gray, range(int(label.y1) + 2, int(label.y1) + LABEL_GAP), x0, x1)
    if top is None:
        return None
    bottom = _first_edge(gray, range(top + BOX_HEIGHT[0], top + BOX_HEIGHT[1]), x0, x1)
    if bottom is None:
        return None
    # a box has a left side aligned with its label; a highlighted band (a selected menu item) does not
    if not any(_is_vertical_edge(gray, x, top + 4, bottom - 3) for x in range(x0 - 8, x0 + 1)):
        return None
    right = next(
        (x for x in range(x0 + 30, min(gray.width - 2, x0 + 1200)) if _is_vertical_edge(gray, x, top + 4, bottom - 3)),
        gray.width,
    )
    return top, bottom, right


def box_around(gray: Image.Image, x: float, y: float) -> tuple[int, int] | None:
    """Top and bottom of an input box around a point, if there is one."""
    x0, x1 = int(x) - 20, int(x) + 20  # narrow: the click can be near the end of a short box
    top = _first_edge(gray, range(int(y), int(y) - BOX_HEIGHT[1], -1), x0, x1)
    bottom = _first_edge(gray, range(int(y), int(y) + BOX_HEIGHT[1]), x0, x1)
    if top is None or bottom is None or not BOX_HEIGHT[0] <= bottom - top <= BOX_HEIGHT[1]:
        return None
    return top, bottom


def _inside(lines: list[Line], top: float, bottom: float, x0: float, x1: float) -> str:
    inside = [ln for ln in lines if top < (ln.y0 + ln.y1) / 2 < bottom and x0 - 15 <= ln.x0 and ln.x1 <= x1]
    return " ".join(ln.text for ln in sorted(inside, key=lambda ln: ln.x0))


def _label_above(lines: list[Line], top: float, x: float) -> Line | None:
    """The line right above ``top`` that starts left of ``x``, the nearest counting both directions."""
    above = [ln for ln in lines if 0 <= top - ln.y1 <= LABEL_GAP and 0 <= x - ln.x0 <= 600]
    return min(above, key=lambda ln: (top - ln.y1) + 0.2 * (x - ln.x0), default=None)


def _distance(ln: Line, x: float, y: float) -> float:
    dx = max(ln.x0 - x, 0, x - ln.x1)
    dy = max(ln.y0 - y, 0, y - ln.y1)
    return (dx * dx + dy * dy) ** 0.5


def screen_title(lines: list[Line], height: int) -> str | None:
    body = [ln for ln in lines if ln.y0 >= TITLE_BAR and ln.y1 <= height - TASKBAR]
    return max(body, key=lambda ln: (round(ln.height), -ln.y0)).text if body else None


def target_of(lines: list[Line], gray: Image.Image, event: dict[str, Any]) -> dict[str, str] | None:
    if not event.get("position"):
        return None
    x, y = event["position"]
    control = event.get("control") or {}
    kind = ROLE_KINDS.get(control.get("role") or "") if event.get("control_quality") in TRUSTED_CONTROL else None
    box = box_around(gray, x, y)
    if kind is None and box is not None:
        kind = "field"
    if kind == "field":
        label = _label_above(lines, box[0] if box else y, x)
        return {"text": label.text if label else "", "kind": "field"}
    near = min(lines, key=lambda ln: _distance(ln, x, y), default=None)
    under = near if near is not None and _distance(near, x, y) <= TARGET_REACH else None
    return {"text": under.text if under else "", "kind": kind or "other"}


def fields_of(lines: list[Line], gray: Image.Image, height: int) -> list[dict[str, str]]:
    fields = []
    for ln in lines:
        if ln.y0 < TITLE_BAR or ln.y1 > height - TASKBAR:
            continue
        if m := LABEL_VALUE.match(ln.text):
            fields.append({"label": m[1].strip(), "value": m[2].strip()})
            continue
        box = box_below(gray, ln)
        if box:
            fields.append({"label": ln.text, "value": _inside(lines, box[0], box[1], ln.x0, box[2])})
    return fields


def objects_of(lines: list[Line]) -> list[dict[str, str]]:
    seen, objects = set(), []
    for ln in lines:
        for kind, pattern in OBJECT_PATTERNS:
            for m in pattern.finditer(ln.text):
                if (kind, m[0]) not in seen:
                    seen.add((kind, m[0]))
                    objects.append({"type": kind, "id": m[0]})
    return objects


def read_lines(
    lines: list[Line],
    image: Image.Image,
    event: dict[str, Any],
    previous: tuple[list[Line], Image.Image] | None = None,
) -> Reading:
    """Reading of a screenshot from its OCR lines; ``previous`` (lines and image of the screenshot
    before) is where the element clicked is looked for when the screenshot shows the next screen."""
    gray = _luma(image)
    target = target_of(lines, gray, event)
    if previous and target and not target["text"]:
        before = target_of(previous[0], _luma(previous[1]), event)
        if before and before["text"]:
            target = before
    return Reading(
        screen=screen_title(lines, image.height),
        target=target,
        fields=fields_of(lines, gray, image.height),
        objects=objects_of(lines),
    )


class OcrInterpreter:
    name = "ocr"

    def __init__(self, language: str = "es-ES") -> None:
        self.language = language
        self.model = f"windows-ocr:{language}"
        self._ocr: _WindowsOcr | None = None

    def describe(self) -> dict[str, Any]:
        return {"name": self.name, "model": self.model}

    def read(
        self, image: Image.Image, event: dict[str, Any], screen: list[int] | None, previous: Image.Image | None = None
    ) -> Reading:
        if self._ocr is None:
            self._ocr = _WindowsOcr(self.language)
        before = (self._ocr.lines(previous), previous) if previous is not None else None
        return read_lines(self._ocr.lines(image), image, event, before)
