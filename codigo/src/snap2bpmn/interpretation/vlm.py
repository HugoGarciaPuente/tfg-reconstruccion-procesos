"""Interpreter ``vlm``: a vision-language model in a local Ollama reads the screenshot directly (ADR-009).

The model gets the screenshot (scaled to ``width`` pixels wide, with the click marked by
SnapProcess), the application and window of the event, and a JSON schema that Ollama enforces
on the answer. Temperature 0, so that the same screenshot gives the same reading.
"""

from __future__ import annotations

import base64
import io
import json
import urllib.request
from typing import Any

from PIL import Image

from snap2bpmn.interpretation.core import TARGET_KINDS, Reading

DEFAULT_MODEL = "qwen3-vl:4b-instruct"
DEFAULT_URL = "http://localhost:11434"
DEFAULT_WIDTH = 1280
CONTEXT = 8192  # tokens: the image (~1.200 at 1280 px) and a long answer fit
MAX_ANSWER = 2048  # tokens: a runaway answer (repeating fields) is cut and recorded as an error

SCHEMA = {
    "type": "object",
    "properties": {
        "screen": {"type": "string"},
        "target": {
            "type": "object",
            "properties": {"text": {"type": "string"}, "kind": {"type": "string", "enum": list(TARGET_KINDS)}},
            "required": ["text", "kind"],
        },
        "fields": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {"label": {"type": "string"}, "value": {"type": "string"}},
                "required": ["label", "value"],
            },
        },
        "objects": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {"type": {"type": "string"}, "id": {"type": "string"}},
                "required": ["type", "id"],
            },
        },
    },
    "required": ["screen", "target", "fields", "objects"],
}

PROMPT = """Screenshot of an office application ({app}; window: {window}).
A red crosshair marks where the user just clicked. Return JSON with:
- screen: the title of the screen or view shown;
- target: the visible text of the element under the red crosshair and its kind;
  for an input field or a cell, its label or column header;
- fields: every form field or labelled value in the main area,
  with its label and its current value (empty string if empty);
- objects: the business identifiers visible (orders, invoices, customers, claims, items...), each with a short type.
Copy the texts exactly as shown, in their original language."""


class VlmInterpreter:
    name = "vlm"

    def __init__(self, model: str = DEFAULT_MODEL, width: int = DEFAULT_WIDTH, url: str = DEFAULT_URL) -> None:
        self.model, self.width, self.url = model, width, url.rstrip("/")

    def describe(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "model": self.model,
            "image_width": self.width,
            "temperature": 0,
            "context": CONTEXT,
            "max_answer": MAX_ANSWER,
        }

    def _image(self, image: Image.Image) -> str:
        image = image.convert("RGB")
        if image.width > self.width:
            image = image.resize((self.width, round(image.height * self.width / image.width)), Image.Resampling.LANCZOS)
        buf = io.BytesIO()
        image.save(buf, "JPEG", quality=90)
        return base64.b64encode(buf.getvalue()).decode()

    def request(self, image: Image.Image, event: dict[str, Any]) -> dict[str, Any]:
        prompt = PROMPT.format(app=event.get("app") or "unknown", window=event.get("window") or "unknown")
        return {
            "model": self.model,
            "stream": False,
            "think": False,
            "format": SCHEMA,
            "options": {"temperature": 0, "num_ctx": CONTEXT, "num_predict": MAX_ANSWER},
            "messages": [{"role": "user", "content": prompt, "images": [self._image(image)]}],
        }

    def _post(self, body: dict[str, Any]) -> dict[str, Any]:
        req = urllib.request.Request(
            f"{self.url}/api/chat", json.dumps(body).encode(), {"Content-Type": "application/json"}
        )
        with urllib.request.urlopen(req, timeout=600) as r:
            return json.load(r)

    def read(
        self, image: Image.Image, event: dict[str, Any], screen: list[int] | None, previous: Image.Image | None = None
    ) -> Reading:
        # one image per click: sending the previous screenshot too would double the cost (ADR-009)
        return parse_response(self._post(self.request(image, event)))


def parse_response(response: dict[str, Any]) -> Reading:
    """The reading in an Ollama ``/api/chat`` answer, with its token counts.

    An answer that is not the JSON asked for (cut at ``MAX_ANSWER``, or empty) gives an empty
    reading with ``error`` set: it counts as a failure of the interpreter, not of the run.
    """
    usage = {"prompt_tokens": response.get("prompt_eval_count", 0), "output_tokens": response.get("eval_count", 0)}
    try:
        data = json.loads(response["message"]["content"])
    except json.JSONDecodeError:
        reason = response.get("done_reason") or "unknown"
        return Reading(usage=usage, error=f"answer is not JSON (done_reason: {reason})")
    target = data.get("target") or None
    if target and target.get("kind") not in TARGET_KINDS:
        target = {"text": target.get("text") or "", "kind": "other"}
    return Reading(
        screen=data.get("screen") or None,
        target=target,
        fields=[{"label": str(f.get("label", "")), "value": str(f.get("value", ""))} for f in data.get("fields", [])],
        objects=[{"type": str(o.get("type", "")), "id": str(o.get("id", ""))} for o in data.get("objects", [])],
        usage=usage,
    )
