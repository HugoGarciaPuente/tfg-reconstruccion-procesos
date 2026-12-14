"""Manual annotation of the benchmark sessions: format, checks and local page (ADR-014)."""

from snap2bpmn.annotation.core import (
    FORMAT,
    AnnotationError,
    annotation_file,
    case_path,
    check_annotation,
    event_labels,
    process_catalog,
    read_annotation,
    variant_differences,
    write_annotation,
)

__all__ = [
    "FORMAT",
    "AnnotationError",
    "annotation_file",
    "case_path",
    "check_annotation",
    "event_labels",
    "process_catalog",
    "read_annotation",
    "variant_differences",
    "write_annotation",
]
