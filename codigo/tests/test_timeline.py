"""Phase 2: event timeline built from synthetic SnapProcess sessions."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from snap2bpmn.ingest import Session
from snap2bpmn.preparation import (
    FORMAT,
    UnknownClientValue,
    build_timeline,
    control_quality,
    read_timeline,
    write_timeline,
)
from snap2bpmn.preparation.secrets import redact

STARTED = "2026-12-07T10:00:00.0000000+01:00"


def step(
    number: int, seconds: float, event_type: str = "MouseButtonDown", button: str = "Izquierdo", **extra: Any
) -> dict:
    s = {
        "EventId": f"e{number}",
        "EventType": event_type,
        "DurationMilliseconds": None,
        "OcrTextHint": None,
        "PrivacyMasked": False,
        "InputInjected": False,
        "ClickedWindowTitle": "Inicio · Mini-ERP",
        "ClickedWindowClass": "Chrome_WidgetWin_1",
        "ClickedProcessName": "msedge",
        "Number": number,
        "Timestamp": f"2026-12-07T10:00:{seconds:06.3f}0000+01:00",
        "X": 100,
        "Y": 200,
        "Button": button,
        "WindowTitle": "Inicio · Mini-ERP",
        "ProcessName": "msedge",
        "Control": None,
        "Screenshot": None,
        "ScreenshotTimestamp": None,
        "Errors": [],
    }
    s.update(extra)
    return s


def web_control(name: str, page: str = "Inicio · Mini-ERP", type_: str = "Button", **extra: Any) -> dict:
    c = {
        "Name": name,
        "Type": f"ControlType.{type_}",
        "AutomationId": "",
        "FrameworkId": "Chrome",
        "Rectangle": {"X": 90, "Y": 190, "Width": 40, "Height": 20},
        "Ancestors": [
            {"Name": "", "Type": "ControlType.Group", "AutomationId": "view"},
            {"Name": page, "Type": "ControlType.Document", "AutomationId": "RootWebArea"},
        ],
    }
    c.update(extra)
    return c


def session(steps: list[dict], tmp_path: Path, audio: dict | None = None) -> Session:
    data = {
        "Version": 4,
        "SessionId": "s1",
        "Name": "Grabación de prueba",
        "Started": STARTED,
        "Ended": "2026-12-07T10:00:59.0000000+01:00",
        "Dropped": 0,
        "Steps": steps,
    }
    if audio:
        data["Audio"] = audio
    return Session(source=tmp_path, data=data)


def test_stable_codes(tmp_path: Path) -> None:
    steps = [
        step(1, 1, button="Izquierdo"),
        step(2, 2, button="Derecho"),
        step(3, 3, "MouseScroll", "Rueda abajo"),
        step(4, 4, "TypingBurst", "Actividad de teclado", DurationMilliseconds=1500),
        step(5, 6, "Hotkey", "Ctrl+V"),
        step(6, 7, "Hotkey", "Esc"),
    ]
    events = build_timeline(session(steps, tmp_path))["events"]
    assert [(e["kind"], e["button"], e["direction"], e["keys"]) for e in events] == [
        ("click", "left", None, None),
        ("click", "right", None, None),
        ("scroll", None, "down", None),
        ("typing", None, None, None),
        ("key", None, None, "ctrl+v"),
        ("key", None, None, "escape"),
    ]
    assert events[3]["duration"] == 1.5 and events[3]["position"] is None
    assert [e["control_quality"] for e in events] == ["missing", "missing", "missing", None, None, None]
    assert events[0]["t"] == 1.0 and events[0]["position"] == [100, 200]


@pytest.mark.parametrize(
    ("event_type", "button"),
    [("MouseButtonDown", "Left"), ("MouseScroll", "Wheel"), ("TypingBurst", "Typing"), ("MouseMove", "")],
)
def test_unknown_client_value_is_rejected(tmp_path: Path, event_type: str, button: str) -> None:
    with pytest.raises(UnknownClientValue):
        build_timeline(session([step(1, 1, event_type, button)], tmp_path))


def test_events_follow_snapprocess_numbers(tmp_path: Path) -> None:
    events = build_timeline(session([step(2, 2), step(1, 1)], tmp_path))["events"]
    assert [e["seq"] for e in events] == [1, 2]


@pytest.mark.parametrize(
    ("extra", "quality"),
    [
        ({"Control": None}, "missing"),
        ({"Control": web_control("Registrar")}, "named"),
        ({"Control": web_control("")}, "unnamed"),
        # the control is in the next page: read after the screen changed
        ({"Control": web_control("Número de factura", page="Nueva factura · Mini-ERP")}, "stale"),
        # the whole next page
        (
            {
                "Control": web_control(
                    "Correos enviados · Mini-ERP", type_="Document", AutomationId="RootWebArea", Ancestors=[]
                )
            },
            "stale",
        ),
        (
            {"Control": web_control("Inicio · Mini-ERP", type_="Document", AutomationId="RootWebArea", Ancestors=[])},
            "unnamed",
        ),
        # a control of another application, recorded for a click in the browser
        ({"Control": web_control("D31", FrameworkId="", Ancestors=[])}, "stale"),
        # outside the browser there is no page to compare with
        (
            {
                "ClickedWindowClass": "SALFRAME",
                "Control": {"Name": "A4", "Type": "ControlType.Custom", "FrameworkId": "", "Ancestors": []},
            },
            "named",
        ),
    ],
)
def test_control_quality(extra: dict, quality: str) -> None:
    assert control_quality(step(1, 1, **extra)) == quality


def test_control_fields(tmp_path: Path) -> None:
    event = build_timeline(session([step(1, 1, Control=web_control("Registrar"))], tmp_path))["events"][0]
    assert event["control"] == {
        "name": "Registrar",
        "role": "button",
        "automation_id": None,
        "rect": [90, 190, 40, 20],
        "path": ["Inicio · Mini-ERP"],
    }


def test_client_errors_get_codes(tmp_path: Path) -> None:
    errors = [
        "UI Automation: consulta anterior ocupada; omitida para priorizar capturas.",
        "UI Automation: tiempo límite (700 ms).",
        "Algo nuevo",
    ]
    event = build_timeline(session([step(1, 1, Errors=errors)], tmp_path))["events"][0]
    assert event["client_errors"] == ["uia_busy", "uia_timeout", "other"]


def test_noise_is_marked_not_removed(tmp_path: Path) -> None:
    taskbar = {"ClickedProcessName": "explorer", "ClickedWindowClass": "Shell_TrayWnd", "ClickedWindowTitle": ""}
    steps = [
        step(1, 1, ProcessName="SnapProcess", **taskbar),  # first click while SnapProcess is in front: an app switch
        step(2, 2, ClickedProcessName="SnapProcess", ProcessName="SnapProcess"),
        step(3, 3, **taskbar),
        step(4, 4, **taskbar),  # last click: bring SnapProcess to the front to stop
    ]
    events = build_timeline(session(steps, tmp_path))["events"]
    assert [e["noise"] for e in events] == [None, "recorder", None, "recorder_stop"]
    assert (events[0]["app"], events[0]["window"]) == ("explorer", None)  # the window clicked, not the one in front


def test_evidence_screenshot(tmp_path: Path) -> None:
    s = step(1, 1, Screenshot="screenshots/step-0001.webp", ScreenshotTimestamp="2026-12-07T10:00:01.0500000+01:00")
    evidence = build_timeline(session([s], tmp_path))["events"][0]["evidence"]
    assert evidence == {
        "screenshot": "screenshots/step-0001.webp",
        "screenshot_t": 1.05,
        "audio": None,
        "ocr_hint": None,
    }


def test_audio_stretches_split_the_track(tmp_path: Path) -> None:
    steps = [step(1, 5), step(2, 10, "TypingBurst", "Actividad de teclado", DurationMilliseconds=2000), step(3, 20)]
    audio = {
        "File": "audio.m4a",
        "Started": "2026-12-07T10:00:01.0000000+01:00",
        "Ended": "2026-12-07T10:00:31.0000000+01:00",
    }
    timeline = build_timeline(session(steps, tmp_path, audio))
    assert timeline["session"]["audio"] == {"file": "audio.m4a", "t": 1.0, "length": 30.0, "alignment": "none"}
    # session time minus 1 s (no correction of the offset, ADR-007); the typing burst lasts 2 s
    assert [e["evidence"]["audio"] for e in timeline["events"]] == [[0.0, 4.0], [4.0, 11.0], [11.0, 30.0]]


def test_no_audio(tmp_path: Path) -> None:
    timeline = build_timeline(session([step(1, 1)], tmp_path))
    assert timeline["session"]["audio"] is None
    assert timeline["events"][0]["evidence"]["audio"] is None


def test_secrets_in_texts_are_hidden(tmp_path: Path) -> None:
    token = "ghp_" + "A1b2C3d4" * 5
    steps = [
        step(
            1,
            1,
            ClickedWindowTitle=f"Ajustes {token} · Mini-ERP",
            Control=web_control("IBAN ES91 2100 0418 4502 0005 1332", page=f"Ajustes {token} · Mini-ERP"),
        )
    ]
    event = build_timeline(session(steps, tmp_path))["events"][0]
    assert token not in json.dumps(event)
    assert event["window"] == "Ajustes [secret:api_key] · Mini-ERP"
    assert event["control"]["name"] == "IBAN [secret:iban]"
    assert {r["field"] for r in event["redactions"]} == {"window", "control.name", "control.path[0]"}
    assert event["sensitive"]


def test_typing_in_a_password_field_is_sensitive(tmp_path: Path) -> None:
    steps = [
        step(1, 1, Control=web_control("Contraseña", type_="Edit")),
        step(2, 2, "TypingBurst", "Actividad de teclado", DurationMilliseconds=900),
        step(3, 4, "Hotkey", "Enter"),
        step(4, 5, Control=web_control("Usuario", type_="Edit")),
        step(5, 6, "TypingBurst", "Actividad de teclado", DurationMilliseconds=900),
    ]
    events = build_timeline(session(steps, tmp_path))["events"]
    assert [e["sensitive"] for e in events] == [True, True, True, False, False]


@pytest.mark.parametrize(
    ("text", "kinds"),
    [
        ("ES91 2100 0418 4502 0005 1332", ["iban"]),
        ("ES91 2100 0418 4502 0005 1333", []),  # wrong check digits
        ("Tarjeta 4111 1111 1111 1111", ["card"]),
        ("Pedido 1234 5678 9012 3456", []),  # fails the Luhn check
        ("Authorization: Bearer abcdefghijklmnop1234", ["bearer"]),
        ("eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxMjM0In0.dozjgNryP4J3jVmNHl0w5N", ["jwt"]),
        ("https://ana:Secreta123@intranet.example/", ["url_password"]),
        ("https://erp.example/informe?id=7&token=abc123", ["url_secret"]),
        ("clave sk-proj-abcdefghijklmnop1234", ["api_key"]),
        ("Q2xhdmVTZWNyZXRhRGVQcnVlYmExMjM0NTY3ODkw", ["token"]),
        ("registro-reclamaciones-2026-12-09-versión-final.fods", []),
        ("88dde950291f4e3786b90dc11820f246", []),  # SnapProcess session id
        ("Correo enviado a secretaria@academia-tambre.example", []),  # business data, not a secret
        ("Factura TR-0982 de 655,00 €", []),
    ],
)
def test_redact(text: str, kinds: list[str]) -> None:
    clean, found = redact(text)
    assert found == kinds
    assert (clean == text) == (not kinds)


def test_write_and_read(tmp_path: Path) -> None:
    timeline = build_timeline(session([step(1, 1)], tmp_path))
    write_timeline(timeline, tmp_path / "timeline.json")
    assert read_timeline(tmp_path / "timeline.json") == timeline
    assert timeline["format"] == FORMAT
    assert str(tmp_path) not in json.dumps(timeline)  # no local paths in the timeline


def test_read_rejects_other_formats(tmp_path: Path) -> None:
    (tmp_path / "x.json").write_text('{"format": "otro/1"}', encoding="utf-8")
    with pytest.raises(ValueError):
        read_timeline(tmp_path / "x.json")


def test_pauses_and_additional_uia_errors_are_mapped(tmp_path: Path) -> None:
    s = session(
        [
            step(
                1,
                1,
                Errors=[
                    "UI Automation: elemento no disponible.",
                    "UI Automation: An error occurred trying to start process 'x'.",
                ],
            )
        ],
        tmp_path,
    )
    s.data["Pauses"] = [
        {
            "Reason": "Privada",
            "Detail": None,
            "Started": "2026-12-07T10:00:10.0000000+01:00",
            "Ended": "2026-12-07T10:00:25.5000000+01:00",
        }
    ]
    timeline = build_timeline(s)
    assert timeline["session"]["pauses"] == [{"start": 10.0, "end": 25.5, "duration": 15.5, "reason": "private"}]
    assert timeline["events"][0]["client_errors"] == ["uia_unavailable", "uia_process_error"]
