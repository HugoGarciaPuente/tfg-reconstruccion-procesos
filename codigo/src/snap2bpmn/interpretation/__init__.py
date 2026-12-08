"""Phase 3 · Interpretation: structured readings of each click's screenshot (ADR-009, ADR-011).

Usage: ``python -m snap2bpmn.interpretation <session> [-o interpretation.json]``
"""

from snap2bpmn.interpretation.core import (
    FORMAT,
    READER,
    deduce_typed,
    interpret,
    norm,
    objects_of,
    read_interpretation,
    write_interpretation,
)

__all__ = [
    "FORMAT",
    "READER",
    "deduce_typed",
    "interpret",
    "norm",
    "objects_of",
    "read_interpretation",
    "write_interpretation",
]
