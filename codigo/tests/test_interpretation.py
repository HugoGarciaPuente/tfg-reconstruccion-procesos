"""Phase 3 · Interpretation: typed values, masking, OCR layout rules, the vision-model client and scoring."""

from __future__ import annotations

import io
import json
import os
import sys
from pathlib import Path
from typing import Any

import pytest
from PIL import Image, ImageDraw

from snap2bpmn.bench import interpretation as bench
from snap2bpmn.interpretation import Reading, deduce_typed, interpret, norm
from snap2bpmn.interpretation import ocr as ocr_rules
from snap2bpmn.interpretation.core import PASSWORD_VALUE
from snap2bpmn.interpretation.ocr import Line
from snap2bpmn.interpretation.vlm import SCHEMA, VlmInterpreter, parse_response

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
        1: Reading(target={"text": "Número de factura", "kind": "field"}, fields=[field("Número de factura", "")]),
        3: Reading(fields=[field("Proveedor", "Talleres Ría"), field("Número de factura", "TR-0982")]),
    }
    [typed] = deduce_typed([event(1), event(2, "typing"), event(3)], readings)
    assert typed["seq"] == 2
    assert typed["typed"] == {"field": "Número de factura", "value": "TR-0982", "before": "", "evidence": [1, 3]}


def test_bursts_between_two_clicks_take_the_new_values_in_order() -> None:
    readings = {
        1: Reading(target={"text": "B", "kind": "field"}, fields=[field("A", ""), field("B", ""), field("C", "x")]),
        5: Reading(fields=[field("A", "first"), field("B", "focused"), field("C", "x")]),
    }
    events = [event(1), event(2, "typing"), event(3, "typing"), event(4, "typing"), event(5)]
    typed = [t["typed"] for t in deduce_typed(events, readings)]
    assert [t["value"] for t in typed] == ["focused", "first", None]  # the focused field first; C did not change
    assert typed[2]["field"] is None


def test_typing_without_a_later_screenshot_has_no_value() -> None:
    readings = {1: Reading(target={"text": "Buscar", "kind": "field"})}
    [typed] = deduce_typed([event(1), event(2, "typing")], readings)
    assert typed["typed"]["field"] == "Buscar" and typed["typed"]["value"] is None


def test_typing_in_a_password_field_is_masked() -> None:
    readings = {
        1: Reading(target={"text": "Contraseña", "kind": "field"}),
        3: Reading(fields=[field("Contraseña", "••••••")]),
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


class FakeInterpreter:
    name, model = "fake", "fake-1"

    def __init__(self) -> None:
        self.previous: list[Image.Image | None] = []

    def describe(self) -> dict[str, Any]:
        return {"name": self.name, "model": self.model}

    def read(self, image, event, screen, previous=None) -> Reading:  # noqa: ANN001
        self.previous.append(previous)
        return Reading(
            screen="Cobros",
            target={"text": "Cuenta", "kind": "field"},
            fields=[field("Cuenta", VALID_IBAN if event["seq"] == 3 else "")],
            objects=[{"type": "id", "id": "PC-2026-0143"}],
            usage={"prompt_tokens": 10, "output_tokens": 5},
        )


def timeline_with(events: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "format": "snap2bpmn-timeline/1",
        "session": {"id": "s1", "name": "test", "screens": [[0, 0, 200, 100]]},
        "events": events,
    }


def shot(seq: int) -> dict[str, Any]:
    return event(seq, evidence={"screenshot": f"screenshots/step-{seq:04d}.webp"}, position=[10, 10])


def test_interpret_annotates_clicks_and_typing_and_masks_secrets() -> None:
    interpreter = FakeInterpreter()
    typing = event(2, "typing", evidence={"screenshot": None})
    result = interpret(FakeSession(), timeline_with([shot(1), typing, shot(3)]), interpreter)  # type: ignore[arg-type]

    assert result["format"] == "snap2bpmn-interpretation/1"
    assert result["interpreter"] == {"name": "fake", "model": "fake-1"}
    assert [a["seq"] for a in result["events"]] == [1, 2, 3]
    assert result["events"][2]["fields"] == [field("Cuenta", "[secret:iban]")]
    assert result["events"][2]["redactions"] == ["iban"]
    assert result["events"][1]["typed"]["value"] == "[secret:iban]"  # typed values come from the masked readings
    assert result["stats"]["screenshots"] == 2
    assert result["stats"]["prompt_tokens"] == 20 and result["stats"]["output_tokens"] == 10
    assert interpreter.previous[0] is None and interpreter.previous[1] is not None


# ---------------------------------------------------------------- OCR layout rules


def form_image() -> Image.Image:
    """A white page with a grey sidebar band, an input box under a label and an empty box under another."""
    image = Image.new("RGB", (900, 500), (255, 255, 255))
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 200, 280, 240), fill=(225, 230, 240))  # selected menu item: a band, not a box
    draw.rectangle((371, 120, 821, 166), outline=(193, 193, 193), fill=(244, 244, 244))  # box under "Proveedor"
    draw.rectangle((371, 260, 821, 306), outline=(193, 193, 193))  # empty box under "Importe"
    return image


FORM_LINES = [
    Line("Nueva factura de proveedor", 342, 40, 736, 68),
    Line("Proveedor", 372, 95, 465, 110),
    Line("Talleres Ría", 385, 135, 481, 150),
    Line("Importe (€)", 372, 235, 473, 252),
    Line("Pedidos de compra", 32, 180, 199, 198),
    Line("Facturas de proveedor", 32, 212, 227, 230),
    Line("Fecha de trabajo: 09/12/2026", 600, 10, 860, 26),
    Line("Factura TR-0982 de 655,00 € para pagos@talleres.example", 372, 400, 860, 416),
]


def test_fields_are_labels_over_boxes_and_label_value_lines() -> None:
    image = form_image()
    fields = ocr_rules.fields_of(FORM_LINES, image.convert("L"), image.height)
    assert field("Proveedor", "Talleres Ría") in fields
    assert field("Importe (€)", "") in fields
    assert not any(f["label"] == "Pedidos de compra" for f in fields)  # the band under it is not a box
    assert not any(f["label"].startswith("Fecha de trabajo") for f in fields)  # inside the title bar


def test_screen_is_the_tallest_line_and_objects_are_found_by_shape() -> None:
    assert ocr_rules.screen_title(FORM_LINES, 500) == "Nueva factura de proveedor"
    objects = ocr_rules.objects_of(FORM_LINES)
    assert {"type": "id", "id": "TR-0982"} in objects
    assert {"type": "amount", "id": "655,00 €"} in objects
    assert {"type": "email", "id": "pagos@talleres.example"} in objects


def test_target_is_the_label_of_the_box_clicked_or_the_line_under_the_click() -> None:
    gray = form_image().convert("L")
    in_box = {"position": [600, 283], "control": None, "control_quality": "missing"}
    assert ocr_rules.target_of(FORM_LINES, gray, in_box) == {"text": "Importe (€)", "kind": "field"}
    on_menu = {"position": [100, 228], "control": {"role": "hyperlink"}, "control_quality": "named"}
    assert ocr_rules.target_of(FORM_LINES, gray, on_menu) == {"text": "Facturas de proveedor", "kind": "link"}
    stale = {"position": [100, 228], "control": {"role": "edit"}, "control_quality": "stale"}
    assert ocr_rules.target_of(FORM_LINES, gray, stale)["kind"] == "other"  # a stale control's role is not used


def test_target_falls_back_to_the_previous_screenshot() -> None:
    image = form_image()
    blank = Image.new("RGB", image.size, "white")
    click = {"position": [100, 228], "control": None, "control_quality": "missing"}
    reading = ocr_rules.read_lines([], blank, click, previous=(FORM_LINES, image))
    assert reading.target == {"text": "Facturas de proveedor", "kind": "other"}


# ---------------------------------------------------------------- vision model client


def test_vlm_request_scales_the_image_and_enforces_the_schema() -> None:
    interpreter = VlmInterpreter(width=640)
    body = interpreter.request(Image.new("RGB", (1920, 980)), {"app": "msedge", "window": "Mini-ERP"})
    assert body["format"] == SCHEMA and body["options"]["temperature"] == 0 and body["think"] is False
    sent = Image.open(io.BytesIO(__import__("base64").b64decode(body["messages"][0]["images"][0])))
    assert sent.size == (640, 327)
    assert "msedge" in body["messages"][0]["content"]


def test_vlm_response_is_parsed_with_its_tokens(monkeypatch: pytest.MonkeyPatch) -> None:
    answer = {
        "screen": "Nueva factura",
        "target": {"text": "Importe", "kind": "spinner"},
        "fields": [{"label": "Importe", "value": "655,00"}],
        "objects": [{"type": "factura", "id": "TR-0982"}],
    }
    response = {"message": {"content": json.dumps(answer)}, "prompt_eval_count": 1160, "eval_count": 120}
    monkeypatch.setattr(VlmInterpreter, "_post", lambda self, body: response)
    reading = VlmInterpreter().read(Image.new("RGB", (100, 50)), {}, None)
    assert reading.target == {"text": "Importe", "kind": "other"}  # unknown kind
    assert reading.fields == [field("Importe", "655,00")]
    assert reading.usage == {"prompt_tokens": 1160, "output_tokens": 120}
    assert parse_response(response).objects == [{"type": "factura", "id": "TR-0982"}]


def test_an_answer_that_is_not_json_is_an_error_not_a_crash() -> None:
    cut = {"message": {"content": '{"screen": "Hoja", "fields": [{"label": "A", "va'}, "done_reason": "length"}
    reading = parse_response(cut)
    assert reading.error == "answer is not JSON (done_reason: length)"
    assert reading.target is None and reading.fields == []


# ---------------------------------------------------------------- scoring


def test_target_matches_the_core_of_the_note() -> None:
    assert bench.target_matches("e Bandeja de entrada", "Bandeja de entrada")
    assert bench.target_matches("Pedidos de compra", "menu: Pedidos de compra")
    assert bench.target_matches("Registrar incidencia", "Registrar incidencia (amount differs from the order)")
    assert not bench.target_matches("", "search box")
    assert not bench.target_matches("Estado", "template: Discrepancia de importe")


def test_reference_and_score(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    traces = tmp_path / "procesos" / "p9" / "trazas"
    traces.mkdir(parents=True)
    ops = [
        {"op": "focus", "window": ["Sandbox"]},
        {"op": "click", "rel": [0.1, 0.1], "note": "Importe"},
        {"op": "type", "text": "655,00"},
        {"op": "click", "rel": [0.2, 0.2], "note": "menu: Guardar"},
    ]
    (traces / "t.json").write_text(json.dumps(ops), encoding="utf-8")
    session = tmp_path / "sesion"
    session.mkdir()
    (session / "replay-meta.json").write_text(json.dumps({"trace": "t.json"}), encoding="utf-8")
    actions = [{"i": 1, "op": "focus"}, {"i": 2, "op": "click"}, {"i": 3, "op": "type"}, {"i": 4, "op": "click"}]
    (session / "acciones.jsonl").write_text("\n".join(json.dumps(a) for a in actions), encoding="utf-8")
    monkeypatch.setattr(bench, "PROCESSES", tmp_path / "procesos")

    ref = bench.reference(session)
    assert ref == {"typed": ["655,00"], "clicks": ["Importe", "menu: Guardar"]}

    timeline = timeline_with([event(1), event(2, "typing"), event(3), event(4, noise="recorder_stop")])
    interpretation = {
        "events": [
            {"seq": 1, "kind": "click", "target": {"text": "Importe (€)", "kind": "field"}},
            {"seq": 2, "kind": "typing", "typed": {"value": "655,00 "}},
            {"seq": 3, "kind": "click", "target": {"text": "", "kind": "other"}},
        ],
        "stats": {"screenshots": 2, "seconds": 3.0, "prompt_tokens": 0, "output_tokens": 0},
    }
    result = bench.score(timeline, interpretation, ref)
    assert result["typed"] == {"total": 1, "exact": 1, "loose": 1}
    assert result["targets"] == {"total": 2, "match": 1, "empty": 1}
    assert result["seconds_per_screenshot"] == 1.5


# ---------------------------------------------------------------- recorded sessions


def recorded() -> list[Path]:
    return bench.bench_sessions() if bench.SESSIONS.is_dir() else []


@pytest.mark.skipif(sys.platform != "win32", reason="Windows OCR")
@pytest.mark.parametrize("folder", recorded(), ids=lambda p: p.name)
def test_ocr_reads_what_was_typed_in_the_mini_erp(folder: Path) -> None:
    from snap2bpmn.ingest import load_session
    from snap2bpmn.interpretation.ocr import OcrInterpreter
    from snap2bpmn.preparation import build_timeline

    session = load_session(folder / "grabacion.zip")
    timeline = build_timeline(session)
    result = bench.score(timeline, interpret(session, timeline, OcrInterpreter()), bench.reference(folder))
    in_erp = [t for t in result["detail"]["typed"] if t["app"] == "msedge"]
    assert in_erp and all(t["exact"] for t in in_erp)  # Calc is beyond the layout rules (ADR-009)


@pytest.mark.skipif(not os.environ.get("SNAP2BPMN_VLM"), reason="needs Ollama and the vlm model (SNAP2BPMN_VLM=1)")
def test_vlm_reads_a_mini_erp_form() -> None:
    from snap2bpmn.ingest import load_session
    from snap2bpmn.preparation import build_timeline

    folder = next(f for f in recorded() if "p1" in f.name)
    session = load_session(folder / "grabacion.zip")
    timeline = build_timeline(session)
    e = next(e for e in timeline["events"] if e["seq"] == 12)
    image = Image.open(io.BytesIO(session.read_file(e["evidence"]["screenshot"])))
    reading = VlmInterpreter().read(image, e, None)
    assert reading.target is not None and norm(reading.target["text"]) == norm("Número de factura")
    assert field("Pedido de compra", "PC-2026-0143") in reading.fields
