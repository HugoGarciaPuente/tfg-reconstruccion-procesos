"""Tests for automatic data-quality verification of SnapProcess sessions (#43)."""

from __future__ import annotations

import io
import json
import zipfile
from pathlib import Path
from typing import Any

import pytest
from PIL import Image

from snap2bpmn.bench.verify import FORMAT, discover_sessions, main, verify_batch, verify_session

STARTED = "2026-12-10T10:00:00.0000000+01:00"
ENDED = "2026-12-10T10:01:00.0000000+01:00"


def _png_bytes(size: tuple[int, int] = (1600, 900)) -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", size, "white").save(buf, "PNG")
    return buf.getvalue()


def _make_zip(
    path: Path,
    *,
    session_id: str = "sid-1",
    dropped: int = 0,
    steps: list[dict[str, Any]] | None = None,
    screenshots: dict[str, bytes] | None = None,
    displays: list[dict[str, Any]] | None = None,
    pauses: list[dict[str, Any]] | None = None,
    audio: dict[str, Any] | None = None,
) -> Path:
    default_displays = [
        {"Bounds": {"X": -1920, "Y": 0, "Width": 1920, "Height": 1080}},
        {"Bounds": {"X": 0, "Y": 0, "Width": 1920, "Height": 1080}},
    ]
    default_steps = [
        {
            "EventId": "e1",
            "EventType": "MouseButtonDown",
            "Number": 1,
            "Timestamp": "2026-12-10T10:00:01.0000000+01:00",
            "X": -960,
            "Y": 540,
            "Button": "Izquierdo",
            "ClickedProcessName": "app",
            "ClickedWindowTitle": "Main",
            "ClickedWindowClass": "AppWin",
            "Control": {"Name": "Save", "Type": "ControlType.Button"},
            "Screenshot": "screenshots/step-0001.png",
            "ScreenshotTimestamp": "2026-12-10T10:00:01.0500000+01:00",
            "Errors": [],
        },
        {
            "EventId": "e2",
            "EventType": "MouseButtonDown",
            "Number": 2,
            "Timestamp": "2026-12-10T10:00:10.0000000+01:00",
            "X": 100,
            "Y": 1050,
            "Button": "Izquierdo",
            "ClickedProcessName": "explorer",
            "ClickedWindowTitle": "",
            "ClickedWindowClass": "Shell_TrayWnd",
            "Control": None,
            "Screenshot": None,
            "ScreenshotTimestamp": None,
            "Errors": [],
        },
    ]
    data: dict[str, Any] = {
        "Version": 4,
        "SessionId": session_id,
        "Name": "Synthetic session",
        "Started": STARTED,
        "Ended": ENDED,
        "Dropped": dropped,
        "System": {"Displays": default_displays if displays is None else displays},
        "Pauses": pauses or [],
        "Steps": default_steps if steps is None else steps,
    }
    if audio:
        data["Audio"] = audio
    shots = {"screenshots/step-0001.png": _png_bytes((1600, 900))} if screenshots is None else screenshots
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("session.json", json.dumps(data))
        for name, raw in shots.items():
            zf.writestr(name, raw)
    return path


def test_verify_valid_multimonitor_session_is_ok(tmp_path: Path) -> None:
    z = _make_zip(
        tmp_path / "ok.zip",
        pauses=[
            {
                "Reason": "Privada",
                "Started": "2026-12-10T10:00:05.0000000+01:00",
                "Ended": "2026-12-10T10:00:08.0000000+01:00",
            }
        ],
    )
    report = verify_session(z, base=tmp_path)
    assert report["status"] == "ok"
    assert report["errors"] == [] and report["warnings"] == []
    assert report["metrics"]["screenshots"] == 1
    assert report["metrics"]["screenshots_oob"] == 0
    assert report["metrics"]["pauses"] == 1
    assert report["metrics"]["screens_count"] == 2
    assert report["metrics"]["has_recorder_stop"] is True
    assert report["metrics"]["has_audio"] is False


def test_verify_flags_dropped_events_and_missing_screenshot(tmp_path: Path) -> None:
    z = _make_zip(tmp_path / "bad.zip", dropped=3, screenshots={})
    report = verify_session(z)
    assert report["status"] == "error"
    assert "dropped_events" in report["errors"]
    assert "missing_or_corrupt_screenshots" in report["errors"]
    assert report["metrics"]["screenshots_missing"] == 1


def test_verify_flags_oob_coordinates_without_display_metadata(tmp_path: Path) -> None:
    z = _make_zip(tmp_path / "oob.zip", displays=[])
    report = verify_session(z)
    assert report["status"] == "error"
    assert "oob_click_coordinates" in report["errors"]
    assert report["metrics"]["screenshots_oob"] == 1


def test_verify_warns_when_all_controls_missing_or_no_stop(tmp_path: Path) -> None:
    only_click = [
        {
            "EventId": "e1",
            "EventType": "MouseButtonDown",
            "Number": 1,
            "Timestamp": "2026-12-10T10:00:01.0000000+01:00",
            "X": 500,
            "Y": 500,
            "Button": "Izquierdo",
            "ClickedProcessName": "msedge",
            "ClickedWindowTitle": "Portal",
            "ClickedWindowClass": "Chrome_WidgetWin_1",
            "Control": None,
            "Screenshot": "screenshots/step-0001.png",
            "ScreenshotTimestamp": "2026-12-10T10:00:01.0500000+01:00",
            "Errors": ["UI Automation: elemento no disponible."],
        }
    ]
    z = _make_zip(tmp_path / "warn.zip", steps=only_click)
    report = verify_session(z)
    assert report["status"] == "warn"
    assert set(report["warnings"]) == {"all_controls_missing", "no_recorder_stop"}
    assert report["metrics"]["client_errors"] == {"uia_unavailable": 1}


def test_verify_batch_detects_duplicate_session_id_and_sha256(tmp_path: Path) -> None:
    a = _make_zip(tmp_path / "a.zip", session_id="dup")
    b = tmp_path / "b.zip"
    b.write_bytes(a.read_bytes())
    batch = verify_batch(tmp_path)
    assert batch["format"] == FORMAT
    assert batch["summary"]["total"] == 2
    assert batch["summary"]["error"] == 2
    for item in batch["sessions"]:
        assert "duplicate_session_id" in item["errors"]
        assert "duplicate_sha256" in item["errors"]


def test_discover_sessions_prefers_zips_over_unpacked_copy(tmp_path: Path) -> None:
    z = _make_zip(tmp_path / "s1.zip")
    (tmp_path / "session.json").write_text("{}", encoding="utf-8")
    assert discover_sessions(tmp_path) == [z]


def test_cli_writes_json_and_exits_nonzero_on_errors(tmp_path: Path) -> None:
    _make_zip(tmp_path / "ok.zip", session_id="s1")
    out = tmp_path / "report.json"
    main([str(tmp_path / "ok.zip"), "-o", str(out)])
    written = json.loads(out.read_text(encoding="utf-8"))
    assert written["summary"]["ok"] == 1

    _make_zip(tmp_path / "bad.zip", session_id="s2", dropped=1)
    with pytest.raises(SystemExit) as exc:
        main([str(tmp_path / "bad.zip")])
    assert exc.value.code == 1
