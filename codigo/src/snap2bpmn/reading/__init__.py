"""Screen readers compared on their own, without the timeline (ADR-010, issue #31)."""

from snap2bpmn.reading.core import (
    FORMAT,
    Reader,
    ScreenReading,
    crop_box,
    read_session,
    screenshot_point,
    similarity,
)
from snap2bpmn.reading.ocr import OcrEngine, OcrReader
from snap2bpmn.reading.vlm import AnchoredReader, VlmReader

MODELS = {
    "4b": "qwen3-vl:4b-instruct",
    "8b": "qwen3-vl:8b-instruct",
    "qwen35-4b": "qwen3.5:4b",
    "qwen35-4b-q8": "qwen3.5:4b-q8_0",
    "qwen35-9b": "qwen3.5:9b",
    "gemma4-e4b": "gemma4:e4b-it-qat",
    "lfm3-2b": "lfm3-vl:latest",
    "finerich-4b": "hf.co/bartowski/finerich_4B-GGUF:Q4_K_M",
}
READERS = (
    "ocr",
    "vlm-4b",
    "vlm-8b",
    "anchored-4b",
    "anchored-8b",
    "ocr-clean",
    "anchored-4b-clean",
    "anchored-8b-clean",
    "vlm-qwen35-4b",
    "vlm-qwen35-4b-q8",
    "vlm-qwen35-9b",
    "vlm-gemma4-e4b",
    "vlm-lfm3-2b",
    "vlm-finerich-4b",
)


def make_reader(name: str) -> Reader:
    """One of the configurations of ADR-010; ``-clean`` removes the click marker before the OCR."""
    if name not in READERS:
        raise ValueError(f"unknown reader {name!r}: one of {', '.join(READERS)}")
    base, clean = name.removesuffix("-clean"), name.endswith("-clean")
    if base == "ocr":
        return OcrReader(clean=clean)
    kind, _, size = base.partition("-")
    return VlmReader(MODELS[size], name) if kind == "vlm" else AnchoredReader(MODELS[size], name, clean=clean)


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
    "screenshot_point",
    "similarity",
]
