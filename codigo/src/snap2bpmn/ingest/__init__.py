"""Phase 1 · Capture and sending: SnapProcess sessions as the client writes them (ADR-004)."""

from snap2bpmn.ingest.snapprocess import (
    SUPPORTED_VERSIONS,
    Session,
    SessionError,
    SessionNotClosed,
    UnsupportedVersion,
    is_closed,
    load_session,
)

__all__ = [
    "SUPPORTED_VERSIONS",
    "Session",
    "SessionError",
    "SessionNotClosed",
    "UnsupportedVersion",
    "is_closed",
    "load_session",
]
