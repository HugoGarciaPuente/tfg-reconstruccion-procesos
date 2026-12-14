"""Annotation format, its checks and the local annotation page (ADR-014)."""

from __future__ import annotations

import json
import threading
import urllib.request
from pathlib import Path
from typing import Any

import pytest

from snap2bpmn.annotation import (
    FORMAT,
    annotation_file,
    case_path,
    check_annotation,
    event_labels,
    process_catalog,
    read_annotation,
    variant_differences,
)
from snap2bpmn.annotation.server import AnnotationApp, serve

P1_V3 = [
    "Task_RevisarCorreo",
    "Task_BuscarPedido",
    "Task_IntroducirFactura",
    "Task_Incidencia",
    "Task_Responder",
    "Task_Anotar",
]


@pytest.fixture(scope="module")
def catalog() -> dict[str, Any]:
    return process_catalog()


def timeline(n: int = 8, first_seq: int = 1) -> dict[str, Any]:
    events = [
        {"seq": first_seq + i, "t": float(i), "kind": "click", "evidence": {"screenshot": f"s/{i}.webp"}}
        for i in range(n)
    ]
    return {"format": "snap2bpmn-timeline/1", "session": {"id": "abc", "audio": None}, "events": events}


def annotation(**changes: Any) -> dict[str, Any]:
    """A valid annotation of ``timeline()``: one P1 case along v3, the last event is SnapProcess."""
    base = {
        "format": FORMAT,
        "session": "test",
        "timeline": {"id": "abc", "events": 8},
        "cases": [
            {"id": "C1", "process": "p1-facturas", "variant": "v3-incidencia", "result": "ok", "deviation": "none"}
        ],
        "segments": [{"from": i + 1, "to": i + 1, "case": "C1", "task": t} for i, t in enumerate(P1_V3)]
        + [{"from": 7, "to": 7, "case": "C1", "task": "Task_Anotar"}, {"from": 8, "to": 8, "noise": "recorder"}],
        "frictions": [{"from": 2, "to": 2, "case": "C1", "type": "search", "ref": "P1-F1"}],
    }
    return base | changes


def test_catalog_has_the_reference_processes(catalog: dict[str, Any]) -> None:
    assert {"p1-facturas", "p2-pedidos", "p4-reclamaciones"} <= set(catalog)
    p1 = catalog["p1-facturas"]
    assert {t["id"] for t in p1["tasks"]} >= set(P1_V3)
    assert p1["variants"]["v3-incidencia"] == P1_V3


def test_valid_annotation(catalog: dict[str, Any]) -> None:
    assert check_annotation(annotation(), timeline(), catalog) == []


def test_event_labels_expand_the_segments() -> None:
    labels = event_labels(annotation(), timeline())
    assert labels[1] == {"case": "C1", "task": "Task_RevisarCorreo"}
    assert labels[7] == labels[6] == {"case": "C1", "task": "Task_Anotar"}
    assert labels[8] == {"noise": "recorder"}
    assert len(labels) == 8


def test_case_path_merges_runs_and_keeps_returns(catalog: dict[str, Any]) -> None:
    a = annotation()
    assert case_path(a, "C1") == P1_V3
    assert variant_differences(a, a["cases"][0], catalog) == []
    # Going back to a task after another one counts again (rework)
    a["segments"][4] = {"from": 5, "to": 5, "case": "C1", "task": "Task_BuscarPedido"}
    assert case_path(a, "C1")[3:5] == ["Task_Incidencia", "Task_BuscarPedido"]
    assert variant_differences(a, a["cases"][0], catalog)


def test_activity_outside_the_reference(catalog: dict[str, Any]) -> None:
    a = annotation()
    a["segments"][3] = {"from": 4, "to": 4, "case": "C1", "extra": "Llamar al proveedor"}
    a["cases"][0] |= {"variant": "other", "deviation": "variant"}
    assert check_annotation(a, timeline(), catalog) == []
    assert "+Llamar al proveedor" in case_path(a, "C1")


def test_segments_must_cover_every_event_once(catalog: dict[str, Any]) -> None:
    gap = annotation()
    del gap["segments"][2]
    assert any("gap or overlap" in p for p in check_annotation(gap, timeline(), catalog))
    short = annotation()
    short["segments"].pop()
    assert any("have no label" in p for p in check_annotation(short, timeline(), catalog))


def test_seq_does_not_need_to_start_at_one(catalog: dict[str, Any]) -> None:
    a = annotation()
    for s in a["segments"] + a["frictions"]:
        s["from"] += 10
        s["to"] += 10
    assert check_annotation(a, timeline(first_seq=11), catalog) == []


@pytest.mark.parametrize(
    ("change", "message"),
    [
        ({"segments": [{"from": 1, "to": 8, "case": "C1", "task": "Task_NoExiste"}]}, "not in the reference"),
        ({"segments": [{"from": 1, "to": 8, "case": "C9", "task": "Task_Anotar"}]}, "not declared"),
        ({"segments": [{"from": 1, "to": 8, "noise": "other"}]}, "noise 'other'"),
        ({"segments": [{"from": 1, "to": 8, "case": "C1", "task": "Task_Anotar", "noise": "recorder"}]}, "exactly one"),
        ({"frictions": [{"from": 2, "to": 2, "case": "C1", "type": "slow"}]}, "type 'slow'"),
        ({"frictions": [{"from": 2, "to": 2, "case": "C1", "type": "copy", "ref": "P2-F1"}]}, "not a friction"),
        ({"frictions": [{"from": 5, "to": 2, "case": "C1", "type": "copy"}]}, "not a range"),
        ({"timeline": {"id": "abc", "events": 9}}, "another timeline"),
    ],
)
def test_problems_are_reported(catalog: dict[str, Any], change: dict[str, Any], message: str) -> None:
    problems = check_annotation(annotation(**change), timeline(), catalog)
    assert any(message in p for p in problems), problems


def test_case_fields_are_checked(catalog: dict[str, Any]) -> None:
    a = annotation(cases=[{"id": "C1", "process": "p1-facturas", "variant": "v9", "result": "bien", "deviation": "x"}])
    problems = " ".join(check_annotation(a, timeline(), catalog))
    assert "variant 'v9'" in problems and "result 'bien'" in problems and "deviation 'x'" in problems
    other = annotation(
        cases=[{"id": "C1", "process": "p1-facturas", "variant": "other", "result": "ok", "deviation": "variant"}]
    )
    assert check_annotation(other, timeline(), catalog) == []


def test_leaving_the_variant_must_be_marked(catalog: dict[str, Any]) -> None:
    a = annotation()
    a["segments"][3] = {"from": 4, "to": 4, "case": "C1", "task": "Task_IntroducirFactura"}  # skips Incidencia
    assert any("mark the deviation" in p for p in check_annotation(a, timeline(), catalog))
    a["cases"][0]["deviation"] = "friction"
    assert check_annotation(a, timeline(), catalog) == []


def test_annotation_files_per_round(tmp_path: Path) -> None:
    assert annotation_file(tmp_path).name == "anotacion.json"
    assert annotation_file(tmp_path, 2).name == "anotacion-2.json"


class FakeSession:
    def read_file(self, name: str) -> bytes:
        return b"image " + name.encode()


def request(url: str, body: dict[str, Any] | None = None) -> Any:
    data = json.dumps(body).encode() if body is not None else None
    with urllib.request.urlopen(urllib.request.Request(url, data=data)) as r:  # noqa: S310 (local test server)
        raw = r.read()
        return json.loads(raw) if r.headers["Content-Type"].startswith("application/json") else raw


def test_page_serves_the_session_and_saves(tmp_path: Path, catalog: dict[str, Any]) -> None:
    app = AnnotationApp("test", tmp_path, FakeSession(), timeline(), catalog, {"process": "p1-facturas"}, 1)
    server = serve(app)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{server.server_address[1]}"
    try:
        assert b"<title>" in request(url + "/")
        data = request(url + "/api/data")
        assert data["annotation"] is None and len(data["timeline"]["events"]) == 8
        assert request(url + "/file?path=s/0.webp") == b"image s/0.webp"
        with pytest.raises(urllib.error.HTTPError):  # only the timeline's own files are served
            request(url + "/file?path=session.json")

        # Unfinished work is saved too, marked as not complete
        partial = annotation(segments=annotation()["segments"][:3])
        reply = request(url + "/api/save", partial)
        assert not reply["complete"] and reply["problems"]
        assert read_annotation(tmp_path / "anotacion.json")["complete"] is False

        reply = request(url + "/api/save", annotation(timeline=None, seconds=42))
        assert reply == {"complete": True, "file": "anotacion.json", "problems": []}
        saved = read_annotation(tmp_path / "anotacion.json")
        assert saved["complete"] and saved["round"] == 1 and saved["seconds"] == 42
        assert saved["timeline"] == {"id": "abc", "events": 8}
        assert request(url + "/api/data")["annotation"]["segments"] == saved["segments"]
    finally:
        server.shutdown()
        server.server_close()
