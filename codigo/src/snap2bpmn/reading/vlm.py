"""Readers with a vision-language model in a local Ollama (ADR-010).

``vlm-*``: the model gets two images, the whole screenshot scaled to ``width`` pixels wide and the
crop around the click at full resolution (a crop in addition to the image [zhang2025vicrop, p. 7]),
and returns the reading as JSON in a schema Ollama enforces. It transcribes every text itself.

``anchored-*`` (2a): the model chooses, the OCR writes. The OCR lines of the crop nearest to the
click are drawn on the crop as numbered boxes (Set-of-Mark [yang2023som]) and listed with their
text in the prompt (the "local semantics" of [lu2024omniparser, p. 5]). The model answers the
element clicked with a number, so its text is the OCR's, not a plausible word the model makes up
[shu2025semantichallu]. Number 0 means none fits; the model's own text is then kept and marked.
The other word-like texts it returns (screen, fields, cells) are replaced by the most similar OCR
text of the screenshot when that is close enough (``SNAP``).
"""

from __future__ import annotations

import base64
import io
import json
import urllib.request
from typing import Any

from PIL import Image, ImageDraw, ImageFont

from snap2bpmn.interpretation.core import TARGET_KINDS
from snap2bpmn.interpretation.ocr import Line, _distance
from snap2bpmn.reading.core import CROP, ScreenReading, crop_box, similarity
from snap2bpmn.reading.marker import uncross
from snap2bpmn.reading.ocr import OcrEngine

DEFAULT_URL = "http://localhost:11434"
DEFAULT_WIDTH = 1280
CONTEXT = 8192  # tokens: both images (~800 + ~250) and a long answer fit
MAX_ANSWER = 2048  # tokens: a runaway answer is cut and recorded as an error
CANDIDATES = 15  # OCR lines offered to an anchored reader, the nearest to the click [lu2024omniparser, p. 5]
SNAP = 0.8  # an anchored reader's word-like text is replaced by an OCR text at least this similar

STRING = {"type": "string"}
TABLES = {
    "type": "array",
    "items": {
        "type": "object",
        "properties": {
            "headers": {"type": "array", "items": STRING},
            "rows": {"type": "array", "items": {"type": "array", "items": STRING}},
        },
        "required": ["headers", "rows"],
    },
}
FIELDS = {
    "type": "array",
    "items": {"type": "object", "properties": {"label": STRING, "value": STRING}, "required": ["label", "value"]},
}
KIND = {"type": "string", "enum": list(TARGET_KINDS)}


def schema(anchored: bool) -> dict[str, Any]:
    target = (
        {
            "type": "object",
            "properties": {"choice": {"type": "integer"}, "text": STRING, "kind": KIND},
            "required": ["choice", "text", "kind"],
        }
        if anchored
        else {"type": "object", "properties": {"text": STRING, "kind": KIND}, "required": ["text", "kind"]}
    )
    return {
        "type": "object",
        "properties": {"screen": STRING, "target": target, "fields": FIELDS, "tables": TABLES},
        "required": ["screen", "target", "fields", "tables"],
    }


PROMPT = (
    "Two images of the same screenshot of an office application:\n"
    "1. the whole screen;\n"
    "2. a zoom at full resolution around the point the user clicked, marked with a red crosshair.\n"
    "Return JSON with:\n"
    "- screen: the title of the screen or view shown;\n"
    "- target: the visible text of the element under the red crosshair (use the zoom) and its kind;\n"
    "  for an input field, its label; for a spreadsheet cell, its reference (e.g. B7);\n"
    "- fields: every form field or labelled value in the main area, "
    "with its label and current value (empty string if empty);\n"
    "- tables: every table or spreadsheet grid with data, "
    "with its column headers and its rows of cell texts, one string per column.\n"
    "Copy the texts exactly as shown, in their original language."
)

ANCHORED = """
In the zoom, blue numbered boxes mark the texts an OCR found near the click:
{candidates}
For target, choice is the number of the box that is the element under the red crosshair, or of the label of
the input field under it; text is then copied from the list. Use choice 0 only if no box is that element,
and then write its visible text yourself."""


def _jpeg(image: Image.Image, width: int | None = None) -> str:
    image = image.convert("RGB")
    if width and image.width > width:
        image = image.resize((width, round(image.height * width / image.width)), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    image.save(buf, "JPEG", quality=90)
    return base64.b64encode(buf.getvalue()).decode()


def candidates_near(
    lines: list[Line], point: tuple[float, float], box: tuple[int, ...], n: int = CANDIDATES
) -> list[Line]:
    """OCR lines inside the crop, nearest to the click first."""
    inside = [
        ln
        for ln in lines
        if ln.x1 > box[0] and ln.x0 < box[2] and ln.y1 > box[1] and ln.y0 < box[3] and ln.text.strip()
    ]
    return sorted(inside, key=lambda ln: _distance(ln, *point))[:n]


def marked_crop(image: Image.Image, box: tuple[int, ...], candidates: list[Line]) -> Image.Image:
    """The crop with a numbered box on each candidate (Set-of-Mark)."""
    part = image.convert("RGB").crop(box)
    draw = ImageDraw.Draw(part)
    font = ImageFont.load_default(size=14)
    for i, ln in enumerate(candidates, 1):
        x0, y0, x1, y1 = ln.x0 - box[0] - 2, ln.y0 - box[1] - 2, ln.x1 - box[0] + 2, ln.y1 - box[1] + 2
        draw.rectangle((x0, y0, x1, y1), outline=(0, 90, 255), width=2)
        label = str(i)
        lx0, ly0, lx1, ly1 = draw.textbbox((0, 0), label, font=font)
        tx, ty = max(0, x0 - (lx1 - lx0) - 6), max(0, y0)
        draw.rectangle((tx, ty, tx + (lx1 - lx0) + 4, ty + (ly1 - ly0) + 4), fill=(0, 90, 255))
        draw.text((tx + 2 - lx0, ty + 2 - ly0), label, fill=(255, 255, 255), font=font)
    return part


def snap(text: str, pool: list[str], threshold: float = SNAP) -> str:
    """The OCR text of ``pool`` most similar to ``text`` if it is at least ``threshold`` similar, else ``text``.

    Only word-like texts (more letters than digits) are replaced: plausible-word hallucinations are
    what the OCR corrects [shu2025semantichallu], while in codes, dates and amounts one character
    is the whole difference and the OCR misreads small grid text as often as the model does.
    """
    if not text.strip() or not pool or sum(c.isalpha() for c in text) <= sum(c.isdigit() for c in text):
        return text
    best = max(pool, key=lambda t: similarity(text, t))
    return best if similarity(text, best) >= threshold else text


def parse_answer(response: dict[str, Any]) -> tuple[dict[str, Any] | None, dict[str, int], str | None]:
    usage = {"prompt_tokens": response.get("prompt_eval_count", 0), "output_tokens": response.get("eval_count", 0)}
    try:
        return json.loads(response["message"]["content"]), usage, None
    except json.JSONDecodeError, KeyError:
        return None, usage, f"answer is not JSON (done_reason: {response.get('done_reason') or 'unknown'})"


def _kind(target: dict[str, Any]) -> str:
    return target.get("kind") if target.get("kind") in TARGET_KINDS else "other"


def _tables(data: dict[str, Any]) -> list[dict[str, Any]]:
    return [
        {"headers": [str(h) for h in t.get("headers", [])], "rows": [[str(c) for c in r] for r in t.get("rows", [])]}
        for t in data.get("tables", [])
    ]


def _fields(data: dict[str, Any]) -> list[dict[str, str]]:
    return [{"label": str(f.get("label", "")), "value": str(f.get("value", ""))} for f in data.get("fields", [])]


class VlmReader:
    """``vlm-<size>``: the model reads both images and transcribes every text."""

    def __init__(
        self, model: str, name: str, width: int = DEFAULT_WIDTH, crop: tuple[int, int] = CROP, url: str = DEFAULT_URL
    ) -> None:
        self.model, self.name, self.width, self.crop, self.url = model, name, width, crop, url.rstrip("/")

    def describe(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "model": self.model,
            "image_width": self.width,
            "crop": list(self.crop),
            "temperature": 0,
            "context": CONTEXT,
            "max_answer": MAX_ANSWER,
        }

    def request(self, prompt: str, images: list[str], anchored: bool = False) -> dict[str, Any]:
        return {
            "model": self.model,
            "stream": False,
            "think": False,
            "format": schema(anchored),
            "options": {"temperature": 0, "num_ctx": CONTEXT, "num_predict": MAX_ANSWER},
            "messages": [{"role": "user", "content": prompt, "images": images}],
        }

    def _post(self, body: dict[str, Any]) -> dict[str, Any]:
        req = urllib.request.Request(
            f"{self.url}/api/chat", json.dumps(body).encode(), {"Content-Type": "application/json"}
        )
        with urllib.request.urlopen(req, timeout=600) as r:
            return json.load(r)

    def read(self, image: Image.Image, point: tuple[float, float]) -> ScreenReading:
        box = crop_box(image.size, point, self.crop)
        body = self.request(PROMPT, [_jpeg(image, self.width), _jpeg(image.crop(box))])
        data, usage, error = parse_answer(self._post(body))
        if data is None:
            return ScreenReading(usage=usage, error=error)
        target = data.get("target") or {}
        return ScreenReading(
            screen=data.get("screen") or None,
            target={"text": str(target.get("text", "")), "kind": _kind(target)},
            fields=_fields(data),
            tables=_tables(data),
            usage=usage,
        )


class AnchoredReader(VlmReader):
    """``anchored-<size>`` (2a): the model chooses among the OCR lines near the click."""

    def __init__(
        self, model: str, name: str, engine: OcrEngine | None = None, clean: bool = False, **kwargs: Any
    ) -> None:
        super().__init__(model, name, **kwargs)
        self.engine, self.clean = engine or OcrEngine(crop=self.crop), clean

    def describe(self) -> dict[str, Any]:
        return {
            **super().describe(),
            "ocr": self.engine.model,
            "zoom": self.engine.zoom,
            "candidates": CANDIDATES,
            "snap": SNAP,
            **({"uncross": True} if self.clean else {}),
        }

    def read(self, image: Image.Image, point: tuple[float, float]) -> ScreenReading:
        box = crop_box(image.size, point, self.crop)
        seen = uncross(image, point) if self.clean else image  # what the OCR reads; the model keeps the marker
        lines = self.engine.lines(seen)
        near = candidates_near(self.engine.crop_lines(seen, point), point, box)
        listed = (
            "\n".join(f"{i}: {json.dumps(ln.text, ensure_ascii=False)}" for i, ln in enumerate(near, 1)) or "(none)"
        )
        prompt = PROMPT + ANCHORED.format(candidates=listed)
        body = self.request(prompt, [_jpeg(image, self.width), _jpeg(marked_crop(image, box, near))], anchored=True)
        data, usage, error = parse_answer(self._post(body))
        texts = [ln.text for ln in near]
        if data is None:
            return ScreenReading(candidates=texts, usage=usage, error=error)
        pool = [ln.text for ln in lines] + [w.text for ln in lines for w in ln.words]
        target = data.get("target") or {}
        choice = target.get("choice") if isinstance(target.get("choice"), int) else 0
        if 1 <= choice <= len(near):
            chosen = {"text": near[choice - 1].text, "kind": _kind(target), "choice": choice}
        else:
            chosen = {"text": str(target.get("text", "")), "kind": _kind(target), "choice": 0}
        return ScreenReading(
            screen=snap(data.get("screen") or "", pool) or None,
            target=chosen,
            fields=[{"label": snap(f["label"], pool), "value": snap(f["value"], pool)} for f in _fields(data)],
            tables=[
                {
                    "headers": [snap(h, pool) for h in t["headers"]],
                    "rows": [[snap(c, pool) for c in r] for r in t["rows"]],
                }
                for t in _tables(data)
            ],
            candidates=texts,
            usage=usage,
        )
