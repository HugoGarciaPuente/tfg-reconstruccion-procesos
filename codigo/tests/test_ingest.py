"""Phase 1 on a small synthetic session written like SnapProcess 4 does (no recorded data)."""

from __future__ import annotations

import json
import zipfile
from pathlib import Path

import pytest

from snap2bpmn.ingest import SessionError, SessionNotClosed, UnsupportedVersion, is_closed, load_session

SHOT = b"RIFF-fake-webp"
AUDIO = b"fake-m4a"


def session_data(**overrides) -> dict:
    data = {
        "Version": 4,
        "SessionId": "00000000000000000000000000000001",
        "Name": "Synthetic session",
        "Started": "2026-12-02T16:06:19.4350106+01:00",
        "Ended": "2026-12-02T16:07:40.7159724+01:00",
        "Dropped": 0,
        "Steps": [
            {
                "Number": 1,
                "EventType": "MouseButtonDown",
                "Timestamp": "2026-12-02T16:06:25.1000000+01:00",
                "X": 479,
                "Y": 255,
                "Button": "Izquierdo",
                "ProcessName": "msedge",
                "Control": {"Type": "ControlType.Edit", "Name": "Importe (€)"},
                "Screenshot": "screenshots/step-0001.webp",
            },
            {
                "Number": 2,
                "EventType": "TypingBurst",
                "Timestamp": "2026-12-02T16:06:26.0000000+01:00",
                "X": 0,
                "Y": 0,
                "Button": "Actividad de teclado",
                "DurationMilliseconds": 1230.5,
                "Screenshot": None,
            },
        ],
        "Audio": {
            "File": "audio.m4a",
            "Started": "2026-12-02T16:06:19.6439294+01:00",
            "Ended": "2026-12-02T16:07:40.5234303+01:00",
        },
    }
    data.update(overrides)
    return data


def write_folder(root: Path, data: dict) -> Path:
    folder = root / "20261202-160619-Grabacion-test"
    (folder / "screenshots").mkdir(parents=True)
    (folder / "session.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    (folder / "screenshots" / "step-0001.webp").write_bytes(SHOT)
    (folder / "audio.m4a").write_bytes(AUDIO)
    return folder


def write_zip(root: Path, data: dict) -> Path:
    path = root / "Grabación 2026-12-02 16-07.zip"
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("session.json", json.dumps(data, ensure_ascii=False))
        z.writestr("screenshots/step-0001.webp", SHOT)
        z.writestr("audio.m4a", AUDIO)
    return path


@pytest.fixture(params=["folder", "session.json", "zip"])
def session_path(request, tmp_path: Path) -> Path:
    if request.param == "zip":
        return write_zip(tmp_path, session_data())
    folder = write_folder(tmp_path, session_data())
    return folder / "session.json" if request.param == "session.json" else folder


def test_loads_session_unchanged(session_path: Path) -> None:
    session = load_session(session_path)
    assert session.data == session_data()  # nothing renamed or translated
    assert session.id == "00000000000000000000000000000001"
    assert session.version == 4
    assert session.dropped == 0
    assert len(session.steps) == 2
    assert session.steps[0]["Button"] == "Izquierdo"
    assert (session.ended - session.started).total_seconds() == pytest.approx(81.2809618)


def test_reads_evidence(session_path: Path) -> None:
    session = load_session(session_path)
    assert session.screenshot(session.steps[0]) == SHOT
    assert session.screenshot(session.steps[1]) is None
    assert session.audio_bytes() == AUDIO


def test_session_without_voice(tmp_path: Path) -> None:
    data = session_data()
    del data["Audio"]
    session = load_session(write_zip(tmp_path, data))
    assert session.audio is None
    assert session.audio_bytes() is None


def test_missing_evidence_file(tmp_path: Path) -> None:
    session = load_session(write_zip(tmp_path, session_data()))
    with pytest.raises(FileNotFoundError):
        session.read_file("screenshots/step-0099.webp")


def test_session_still_recording(tmp_path: Path) -> None:
    folder = write_folder(tmp_path, session_data(Ended=None))
    with pytest.raises(SessionNotClosed):
        load_session(folder)
    assert not is_closed(folder)


def test_half_written_session_json(tmp_path: Path) -> None:
    folder = write_folder(tmp_path, session_data())
    (folder / "session.json").write_text('{"Version": 4, "Steps": [', encoding="utf-8")
    assert not is_closed(folder)


def test_closed_session(tmp_path: Path) -> None:
    assert is_closed(write_folder(tmp_path, session_data()))


def test_unknown_version(tmp_path: Path) -> None:
    with pytest.raises(UnsupportedVersion):
        load_session(write_zip(tmp_path, session_data(Version=5)))


def test_not_a_session(tmp_path: Path) -> None:
    with pytest.raises(SessionError):
        load_session(tmp_path)  # folder without session.json
    other = tmp_path / "notes.txt"
    other.write_text("hello", encoding="utf-8")
    with pytest.raises(SessionError):
        load_session(other)
