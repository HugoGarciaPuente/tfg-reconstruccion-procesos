"""Phase 3 · Interpretation with vlm-4b (ADR-011): typed values, masking, objects and scoring."""

from __future__ import annotations

import io
import os
from pathlib import Path
from typing import Any

import pytest
from PIL import Image

from snap2bpmn.bench import interpretation as bench
from snap2bpmn.bench import reading as bench_reading
from snap2bpmn.interpretation import FORMAT, READER, deduce_typed, interpret, norm, objects_of
from snap2bpmn.interpretation.core import PASSWORD_VALUE
from snap2bpmn.reading import make_reader
from snap2bpmn.reading.core import ScreenReading

VALID_IBAN = "ES9121000418450200051332"


def field(label: str, value: str) -> dict[str, str]:
    return {"label": label, "value": value}


def event(seq: int, kind: str = "click", **extra: Any) -> dict[str, Any]:
    return {"seq": seq, "kind": kind, "noise": None, "sensitive": False, "app": "msedge", **extra}


# ---------------------------------------------------------------- typed values


def test_norm_ignores_case_accents_spaces_and_trailing_colon() -> None:
    assert norm("  Número  de factura: ") == norm("numero de factura")
    assert norm(None) == ""


def test_typed_value_is_the_focused_field_that_changed() -> None:
    readings = {
        1: ScreenReading(
            target={"text": "Número de factura", "kind": "field"}, fields=[field("Número de factura", "")]
        ),
        3: ScreenReading(fields=[field("Proveedor", "Talleres Ría"), field("Número de factura", "TR-0982")]),
    }
    [typed] = deduce_typed([event(1), event(2, "typing"), event(3)], readings)
    assert typed["seq"] == 2
    assert typed["typed"] == {"field": "Número de factura", "value": "TR-0982", "before": "", "evidence": [1, 3]}


def test_bursts_between_two_clicks_take_the_new_values_in_order() -> None:
    readings = {
        1: ScreenReading(
            target={"text": "B", "kind": "field"}, fields=[field("A", ""), field("B", ""), field("C", "x")]
        ),
        5: ScreenReading(fields=[field("A", "first"), field("B", "focused"), field("C", "x")]),
    }
    events = [event(1), event(2, "typing"), event(3, "typing"), event(4, "typing"), event(5)]
    typed = [t["typed"] for t in deduce_typed(events, readings)]
    assert [t["value"] for t in typed] == ["focused", "first", None]  # the focused field first; C did not change
    assert typed[2]["field"] is None


def test_typing_without_a_later_screenshot_has_no_value() -> None:
    readings = {1: ScreenReading(target={"text": "Buscar", "kind": "field"})}
    [typed] = deduce_typed([event(1), event(2, "typing")], readings)
    assert typed["typed"]["field"] == "Buscar" and typed["typed"]["value"] is None


def test_typing_in_a_password_field_is_masked() -> None:
    readings = {
        1: ScreenReading(target={"text": "Contraseña", "kind": "field"}),
        3: ScreenReading(fields=[field("Contraseña", "••••••")]),
    }
    [typed] = deduce_typed([event(1), event(2, "typing", sensitive=True), event(3)], readings)
    assert typed["typed"]["value"] == PASSWORD_VALUE


# ---------------------------------------------------------------- interpret


class FakeSession:
    def __init__(self) -> None:
        buf = io.BytesIO()
        Image.new("RGB", (200, 100), "white").save(buf, "PNG")
        self.png = buf.getvalue()

    def read_file(self, name: str) -> bytes:
        return self.png


class FakeReader:
    name = "fake"

    def __init__(self) -> None:
        self.points: list[tuple[float, float]] = []

    def describe(self) -> dict[str, Any]:
        return {"name": self.name, "model": "fake-1"}

    def read(self, image: Image.Image, point: tuple[float, float]) -> ScreenReading:
        self.points.append(point)
        return ScreenReading(
            screen="Cobros",
            target={"text": "Cuenta", "kind": "field"},
            fields=[field("Cuenta", VALID_IBAN if len(self.points) == 2 else "")],
            tables=[{"headers": ["Pedido", "Importe"], "rows": [["PC-2026-0143", "655,00 €"]]}],
            usage={"prompt_tokens": 10, "output_tokens": 5},
        )


def timeline_with(events: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "format": "snap2bpmn-timeline/1",
        "session": {"id": "s1", "name": "test", "screens": [[0, 0, 200, 100]]},
        "events": events,
    }


def shot(seq: int) -> dict[str, Any]:
    return event(seq, evidence={"screenshot": f"screenshots/step-{seq:04d}.webp"}, position=[10 * seq, 10])


def test_interpret_reads_each_click_with_only_its_point_and_masks_secrets() -> None:
    reader = FakeReader()
    typing = event(2, "typing", evidence={"screenshot": None})
    result = interpret(FakeSession(), timeline_with([shot(1), typing, shot(3)]), reader)  # type: ignore[arg-type]

    assert result["format"] == FORMAT == "snap2bpmn-interpretation/2"
    assert result["reader"] == {"name": "fake", "model": "fake-1"} and result["inputs"] == ["image", "click"]
    assert reader.points == [(10, 10), (30, 10)]
    assert [a["seq"] for a in result["events"]] == [1, 2, 3]
    click = result["events"][2]
    assert click["fields"] == [field("Cuenta", "[secret:iban]")] and click["redactions"] == ["iban"]
    assert click["tables"][0]["rows"] == [["PC-2026-0143", "655,00 €"]]
    assert {"type": "id", "id": "PC-2026-0143"} in click["objects"]
    assert result["events"][1]["typed"]["value"] == "[secret:iban]"  # typed values come from the masked readings
    assert result["stats"]["screenshots"] == 2
    assert result["stats"]["prompt_tokens"] == 20 and result["stats"]["output_tokens"] == 10


def test_phase_3_reads_with_vlm_4b_by_default() -> None:
    assert READER == "vlm-4b"
    assert make_reader(READER).describe()["model"] == "qwen3-vl:4b-instruct"


def test_objects_are_found_by_shape_in_every_text_read() -> None:
    reading = {
        "screen": "Factura TR-0982",
        "target": {"text": "Enviar", "kind": "button"},
        "fields": [field("Correo", "pagos@talleres.example"), field("Importe", "655,00 €")],
        "tables": [{"headers": ["Pedido"], "rows": [["PC-2026-0143"], ["TR-0982"]]}],
    }
    assert objects_of(reading) == [
        {"type": "id", "id": "TR-0982"},
        {"type": "email", "id": "pagos@talleres.example"},
        {"type": "amount", "id": "655,00 €"},
        {"type": "id", "id": "PC-2026-0143"},
    ]


# ---------------------------------------------------------------- scoring


def test_typed_values_are_scored_by_value_and_application() -> None:
    timeline = timeline_with(
        [
            event(1),
            event(2, "typing"),
            event(3),
            event(4, "typing", app="soffice.bin"),
            event(5, "typing", app="soffice.bin"),
        ]
    )
    interpretation = {
        "events": [
            {"seq": 2, "kind": "typing", "typed": {"value": "TR-0982"}},
            {"seq": 4, "kind": "typing", "typed": {"value": "655"}},
            {"seq": 5, "kind": "typing", "typed": {"value": None}},
        ]
    }
    typed = bench.score_typed(timeline, interpretation, {"typed": ["TR-0982", "655,00", "Incidencia"]})
    assert [t["found"] for t in typed] == ["exact", "equivalent", None]
    summary = bench.summarize_typed(typed)
    assert summary["exact_or_equivalent"] == 2 and summary["none"] == 1
    assert summary["by_app"]["soffice.bin"] == {"total": 2, "exact_or_equivalent": 1, "partial": 0, "none": 1}


def test_clicks_are_handed_to_the_reader_scoring() -> None:
    interpretation = {
        "events": [{"seq": 1, "kind": "click", "target": {}}, {"seq": 2, "kind": "typing", "typed": {}}],
        "stats": {"screenshots": 1},
    }
    assert bench.as_reading(interpretation) == {
        "readings": [{"seq": 1, "kind": "click", "target": {}}],
        "stats": {"screenshots": 1},
    }


def test_objects_of_extracts_consistent_anonymized_entity_tokens() -> None:
    reading = {
        "screen": "Ficha [CLIENTE_007] - [EXP_NUM]",
        "target": {"text": "Abrir [CASE_012]"},
        "fields": [{"label": "Correo", "value": "[EMAIL_REDACTADO]"}],
        "tables": [],
    }
    assert objects_of(reading) == [
        {"type": "entity", "id": "[CLIENTE_007]"},
        {"type": "entity", "id": "[CASE_012]"},
    ]


def test_interpret_projects_multimonitor_coordinates_before_reading() -> None:
    reader = FakeReader()
    tl = {
        "format": "snap2bpmn-timeline/1",
        "session": {"id": "s1", "name": "multi", "screens": [[-400, 0, 400, 200], [0, 0, 400, 200]]},
        "events": [
            {
                "seq": 1,
                "kind": "click",
                "position": [-200, 100],
                "noise": None,
                "sensitive": False,
                "evidence": {"screenshot": "s1.png"},
            }
        ],
    }
    interpret(FakeSession(), tl, reader=reader)  # FakeSession image is 200x100
    assert reader.points == [(100.0, 50.0)]


# ---------------------------------------------------------------- recorded sessions


def recorded() -> list[Path]:
    return bench_reading.bench_sessions() if bench_reading.SESSIONS.is_dir() else []


@pytest.mark.skipif(
    not os.environ.get("SNAP2BPMN_VLM"), reason="needs Ollama and qwen3-vl:4b-instruct (SNAP2BPMN_VLM=1)"
)
def test_vlm_4b_reads_a_mini_erp_form() -> None:
    from snap2bpmn.ingest import load_session
    from snap2bpmn.preparation import build_timeline

    folder = next(f for f in recorded() if "p1" in f.name)
    session = load_session(folder / "grabacion.zip")
    timeline = build_timeline(session)
    e = next(e for e in timeline["events"] if e["seq"] == 12)
    image = Image.open(io.BytesIO(session.read_file(e["evidence"]["screenshot"])))
    reading = make_reader(READER).read(image, tuple(e["position"]))
    assert reading.target is not None and norm(reading.target["text"]) == norm("Número de factura")
    assert field("Pedido de compra", "PC-2026-0143") in reading.fields
