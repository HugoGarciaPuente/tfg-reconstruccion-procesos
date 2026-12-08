"""Reader ``ocr``: Windows' OCR plus layout rules, with a crop around the click (ADR-010).

- The whole screenshot is read once: screen title, fields (ADR-009 rules) and tables (``tables``).
- The crop around the click is read again enlarged ``ZOOM`` times, because the OCR, like the
  vision models, reads small text better when it is bigger. Its lines, moved back to screenshot
  coordinates, are the candidates for the element clicked (and for the anchored readers).
- Element clicked: the label above the input box under the click, or the crop line nearest to
  the click within ``TARGET_REACH`` pixels; with no line there, the label right above the click.
"""

from __future__ import annotations

from typing import Any

from PIL import Image

from snap2bpmn.reading.core import CROP, ScreenReading, crop_box
from snap2bpmn.reading.marker import uncross
from snap2bpmn.reading.tables import tables_of
from snap2bpmn.reading.windows_ocr import (
    TARGET_REACH,
    Line,
    _distance,
    _label_above,
    _luma,
    _WindowsOcr,
    box_around,
    fields_of,
    screen_title,
)

ZOOM = 2  # the crop is enlarged this many times before the OCR reads it


def _moved(line: Line, x0: float, y0: float, zoom: float) -> Line:
    def m(ln: Line) -> Line:
        return Line(ln.text, x0 + ln.x0 / zoom, y0 + ln.y0 / zoom, x0 + ln.x1 / zoom, y0 + ln.y1 / zoom)

    return Line(m(line).text, m(line).x0, m(line).y0, m(line).x1, m(line).y1, [m(w) for w in line.words])


class OcrEngine:
    """Windows' OCR on the whole screenshot and on the enlarged crop around the click."""

    def __init__(self, language: str = "es-ES", crop: tuple[int, int] = CROP, zoom: int = ZOOM) -> None:
        self.language, self.crop, self.zoom = language, crop, zoom
        self._ocr: _WindowsOcr | None = None

    @property
    def model(self) -> str:
        return f"windows-ocr:{self.language}"

    def _engine(self) -> _WindowsOcr:
        if self._ocr is None:
            self._ocr = _WindowsOcr(self.language)
        return self._ocr

    def lines(self, image: Image.Image) -> list[Line]:
        return self._engine().lines(image)

    def crop_lines(self, image: Image.Image, point: tuple[float, float]) -> list[Line]:
        box = crop_box(image.size, point, self.crop)
        part = image.crop(box)
        part = part.resize((part.width * self.zoom, part.height * self.zoom), Image.Resampling.LANCZOS)
        return [_moved(ln, box[0], box[1], self.zoom) for ln in self._engine().lines(part)]


def nearest(lines: list[Line], point: tuple[float, float], reach: float = TARGET_REACH) -> Line | None:
    near = min(lines, key=lambda ln: _distance(ln, *point), default=None)
    return near if near is not None and _distance(near, *point) <= reach else None


def target_from(lines: list[Line], crop_lines: list[Line], image: Image.Image, point: tuple[float, float]) -> dict:
    gray = _luma(image)
    box = box_around(gray, *point)
    if box is not None:
        label = _label_above(lines, box[0], point[0])
        return {"text": label.text if label else "", "kind": "field"}
    under = nearest(crop_lines, point)
    if under is not None:
        return {"text": under.text, "kind": "other"}
    # nothing under the click: an input box whose edges the crosshair hides; its label is right above
    label = _label_above(lines, point[1], point[0])
    return {"text": label.text if label else "", "kind": "field" if label else "other"}


class OcrReader:
    """``ocr``, or ``ocr-clean`` when the click marker is removed before the OCR (``marker``)."""

    def __init__(self, engine: OcrEngine | None = None, clean: bool = False) -> None:
        self.engine, self.clean = engine or OcrEngine(), clean
        self.name = "ocr-clean" if clean else "ocr"

    def describe(self) -> dict[str, Any]:
        described = {"name": self.name, "ocr": self.engine.model, "crop": list(self.engine.crop)}
        return {**described, "zoom": self.engine.zoom, **({"uncross": True} if self.clean else {})}

    def read(self, image: Image.Image, point: tuple[float, float]) -> ScreenReading:
        if self.clean:
            image = uncross(image, point)
        lines = self.engine.lines(image)
        crop_lines = self.engine.crop_lines(image, point)
        return ScreenReading(
            screen=screen_title(lines, image.height),
            target=target_from(lines, crop_lines, image, point),
            fields=fields_of(lines, _luma(image), image.height),
            tables=tables_of(lines),
        )
