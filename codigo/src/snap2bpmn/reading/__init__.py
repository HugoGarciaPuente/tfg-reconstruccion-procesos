"""Screen readers compared on their own, without the timeline (ADR-010, issue #31)."""

from snap2bpmn.reading.core import FORMAT, Reader, ScreenReading, crop_box, read_session, similarity
from snap2bpmn.reading.ocr import OcrEngine, OcrReader
from snap2bpmn.reading.vlm import AnchoredReader, VlmReader

MODELS = {"4b": "qwen3-vl:4b-instruct", "8b": "qwen3-vl:8b-instruct"}
READERS = ("ocr", "vlm-4b", "vlm-8b", "anchored-4b", "anchored-8b")


def make_reader(name: str) -> Reader:
    """One of the five configurations of ADR-010."""
    if name == "ocr":
        return OcrReader()
    kind, _, size = name.partition("-")
    if size not in MODELS or kind not in ("vlm", "anchored"):
        raise ValueError(f"unknown reader {name!r}: one of {', '.join(READERS)}")
    return VlmReader(MODELS[size], name) if kind == "vlm" else AnchoredReader(MODELS[size], name)


__all__ = [
    "FORMAT",
    "READERS",
    "AnchoredReader",
    "OcrEngine",
    "OcrReader",
    "Reader",
    "ScreenReading",
    "VlmReader",
    "crop_box",
    "make_reader",
    "read_session",
    "similarity",
]
