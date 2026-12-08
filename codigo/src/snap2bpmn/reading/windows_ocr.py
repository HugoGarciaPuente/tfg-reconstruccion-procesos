"""Windows' built-in OCR and the layout rules the OCR readers use (ADR-009, ADR-010).

Moved from the phase 3 ``ocr`` interpreter of #29, retired in ADR-011. The comparison readers of
#31 (``snap2bpmn.reading.ocr`` and the anchored readers) still use it:

- **screen:** the tallest line, outside the title bar and the taskbar;
- **fields:** a label with an input box right below it (found by its edges in the image) and
  the text inside the box; also ``Label: value`` lines;
- **boxes and labels:** the input box around a point and the label above it.
"""

from __future__ import annotations

import asyncio
import io
import re
from dataclasses import dataclass, field

from PIL import Image

TITLE_BAR = 30  # px at the top of a maximised window: its title, already in the event
TASKBAR = 60  # px at the bottom of the screen
LABEL_GAP = 45  # largest distance from a label down to its box, or from a box up to its label
TARGET_REACH = 15  # px around a line that still count as clicking it (padding of buttons and links)
BOX_HEIGHT = (20, 80)  # an input box is between these heights
EDGE_CONTRAST = 10  # luminance step that makes a row a box edge
EDGE_SPREAD = 24  # largest luminance range along an edge (an edge is a uniform line)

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
