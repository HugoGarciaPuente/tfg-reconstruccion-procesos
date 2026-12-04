"""Phase 1 on the sessions recorded for the benchmark.

Recorded sessions are not in git (``banco/sesiones/``), so these tests are skipped
where they are missing. Where the replayer's reference (``acciones.jsonl``) is next
to the recording, every click it made must be in the session at the same point.
"""

from __future__ import annotations

import json
import zipfile
from pathlib import Path

import pytest

from snap2bpmn.ingest import load_session

SESSIONS = Path(__file__).resolve().parents[2] / "banco" / "sesiones"
# Windows Sandbox: the recorded screen starts below the window's title bar (ADR-001)
SANDBOX_OFFSET = (0, 40)


def recorded_sessions() -> list[Path]:
    """Session folders and zips. A zip without session.json is not a session: the manifest
    records it as an interrupted test (2026-12-01-humo-haiku)."""
    if not SESSIONS.is_dir():
        return []
    folders = sorted({p.parent for p in SESSIONS.rglob("session.json")})
    zips = [p for p in sorted(SESSIONS.rglob("*.zip")) if "session.json" in zipfile.ZipFile(p).namelist()]
    return folders + zips


def replayed_sessions() -> list[Path]:
    """Benchmark folders with the replayer's reference and the unzipped recording."""
    if not SESSIONS.is_dir():
        return []
    return sorted(
        p.parent for p in SESSIONS.glob("*/grabacion/session.json") if (p.parents[1] / "acciones.jsonl").is_file()
    )


@pytest.mark.parametrize("path", recorded_sessions(), ids=lambda p: p.name)
def test_recorded_session_loads(path: Path) -> None:
    session = load_session(path)
    assert session.version == 4
    assert session.dropped == 0
    assert session.steps
    for step in session.steps:
        if step.get("Screenshot"):
            assert session.screenshot(step)[:4] == b"RIFF"  # WebP
    if session.audio:
        assert session.audio_bytes()


@pytest.mark.parametrize("path", replayed_sessions(), ids=lambda p: p.parent.name)
def test_replayer_clicks_are_in_session(path: Path) -> None:
    session = load_session(path)
    actions = [json.loads(line) for line in (path.parent / "acciones.jsonl").read_text(encoding="utf-8").splitlines()]
    clicks = [a for a in actions if a["op"] in {"click", "double_click", "right_click"}]
    recorded = {(s["X"], s["Y"]) for s in session.steps if s["EventType"] == "MouseButtonDown"}
    dx, dy = SANDBOX_OFFSET
    missing = [(a["i"], a["x"], a["y"]) for a in clicks if (a["x"] - dx, a["y"] - dy) not in recorded]
    assert clicks
    assert not missing


def test_recorded_sessions_found_or_skipped() -> None:
    if not recorded_sessions():
        pytest.skip("no recorded sessions in banco/sesiones (they are not in git)")
    assert replayed_sessions(), "expected at least one replayed session with acciones.jsonl"
