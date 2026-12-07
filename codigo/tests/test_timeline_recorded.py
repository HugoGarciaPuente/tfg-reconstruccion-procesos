"""Phase 2 on the recorded sessions: the timeline matches the replayer's reference.

Recorded sessions are not in git (``banco/sesiones/``), so these tests are skipped where
they are missing.
"""

from __future__ import annotations

import json
from datetime import datetime
from itertools import pairwise
from pathlib import Path

import pytest
from test_ingest_recorded import SANDBOX_OFFSET, SESSIONS, recorded_sessions, replayed_sessions

from snap2bpmn.ingest import load_session
from snap2bpmn.preparation import build_timeline

# Window around a replayer action in which its event must start (seconds), as in compare.py
BEFORE, AFTER = 0.3, 1.0
# The voice session of ADR-002 and its recording (named in the manifest)
VOICE_REFERENCE = SESSIONS / "2026-12-02-sandbox-voz-cable" / "acciones.jsonl"
VOICE_RECORDING = SESSIONS / "sandbox" / "SnapProcess" / "Recuperables" / "20261202-160619-Grabacion-7fe6b0"


def actions_of(folder: Path) -> list[dict]:
    return [json.loads(line) for line in (folder / "acciones.jsonl").read_text(encoding="utf-8").splitlines()]


def compatible(action: dict, event: dict) -> bool:
    if action["op"] == "click":
        dx, dy = SANDBOX_OFFSET
        return (
            event["kind"] == "click"
            and event["button"] == "left"
            and event["position"] == [action["x"] - dx, action["y"] - dy]
        )
    if action["op"] == "type":
        return event["kind"] == "typing"
    if action["op"] == "key":
        return event["kind"] == "key" and event["keys"] == action["keys"]
    return False


@pytest.mark.parametrize("path", recorded_sessions(), ids=lambda p: p.name)
def test_timeline_of_recorded_session(path: Path) -> None:
    session = load_session(path)
    timeline = build_timeline(session)
    events = timeline["events"]
    assert len(events) == len(session.steps)
    assert [e["t"] for e in events] == sorted(e["t"] for e in events)
    for e in events:
        if e["evidence"]["screenshot"]:
            assert session.read_file(e["evidence"]["screenshot"])
    if session.audio:
        stretches = [e["evidence"]["audio"] for e in events]
        assert stretches[0][0] == 0 and stretches[-1][1] == timeline["session"]["audio"]["length"]
        assert all(a[1] == b[0] for a, b in pairwise(stretches))


@pytest.mark.parametrize("path", replayed_sessions(), ids=lambda p: p.parent.name)
def test_events_match_replayer_actions(path: Path) -> None:
    """Each input action of the replayer has its event, and every other event is marked as noise."""
    events = build_timeline(load_session(path))["events"]
    used: set[int] = set()
    missing = []
    for a in actions_of(path.parent):
        if a["op"] not in {"click", "type", "key"}:
            continue
        t0, t1 = datetime.fromisoformat(a["t_start"]), datetime.fromisoformat(a["t_end"])
        hit = next(
            (
                i
                for i, e in enumerate(events)
                if i not in used
                and compatible(a, e)
                and -BEFORE
                <= (datetime.fromisoformat(e["time"]) - t0).total_seconds()
                <= (t1 - t0).total_seconds() + AFTER
            ),
            None,
        )
        if hit is None:
            missing.append((a["i"], a["op"]))
        else:
            used.add(hit)
            assert events[hit]["noise"] is None
    assert not missing
    assert [e["noise"] for i, e in enumerate(events) if i not in used] == ["recorder_stop"]


@pytest.mark.skipif(not (VOICE_REFERENCE.is_file() and VOICE_RECORDING.is_dir()), reason="voice session not present")
def test_each_phrase_falls_in_the_stretch_of_the_next_action() -> None:
    session = load_session(VOICE_RECORDING)
    events = build_timeline(session)["events"]
    track_start = datetime.fromisoformat(session.audio["Started"])
    phrases = [
        a
        for a in json.loads("[" + ",".join(VOICE_REFERENCE.read_text(encoding="utf-8").splitlines()) + "]")
        if a["op"] == "say"
    ]
    assert phrases
    for p in phrases:
        said = datetime.fromisoformat(p["t_start"])
        at = (said - track_start).total_seconds()
        following = next(e for e in events if datetime.fromisoformat(e["time"]) >= said)
        start, end = following["evidence"]["audio"]
        assert start <= at <= end, (p["text"], at, following["evidence"]["audio"])
