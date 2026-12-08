"""Phase 3 · Interpretation: structured readings of each click's screenshot (ADR-009).

Usage: ``python -m snap2bpmn.interpretation <session> --interpreter ocr|vlm [-o interpretation.json]``
"""

from snap2bpmn.interpretation.core import (
    FORMAT,
    Interpreter,
    Reading,
    deduce_typed,
    interpret,
    norm,
    read_interpretation,
    write_interpretation,
)

__all__ = [
    "FORMAT",
    "Interpreter",
    "Reading",
    "deduce_typed",
    "interpret",
    "norm",
    "read_interpretation",
    "write_interpretation",
]
