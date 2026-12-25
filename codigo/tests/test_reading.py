"""Screen readers of ADR-010: crop, tables, anchoring and the benchmark scoring."""

from __future__ import annotations

import base64
import io
import json
from pathlib import Path

import pytest
from PIL import Image, ImageDraw, ImageFont

from snap2bpmn.bench import reading as bench
from snap2bpmn.bench.traces import TRACES
from snap2bpmn.reading import (
    READERS,
    AnchoredReader,
    OcrReader,
    VlmReader,
    crop_box,
    make_reader,
    screenshot_point,
    similarity,
    windows_ocr,
)
from snap2bpmn.reading.core import ScreenReading, masked
from snap2bpmn.reading.marker import stamp_mask, uncross
from snap2bpmn.reading.tables import tables_of
from snap2bpmn.reading.vlm import candidates_near, marked_crop, parse_answer, schema, snap
from snap2bpmn.reading.windows_ocr import Line

# ---------------------------------------------------------------- crop and similarity


def test_crop_is_centred_and_stays_inside() -> None:
    assert crop_box((1920, 980), (960, 490)) == (640, 310, 1280, 670)
    assert crop_box((1920, 980), (10, 970)) == (0, 620, 640, 980)
    assert crop_box((1920, 980), (1915, 5)) == (1280, 0, 1920, 360)
    assert crop_box((300, 200), (150, 100)) == (0, 0, 300, 200)


def test_screenshot_point_maps_multimonitor_and_rescaled_captures() -> None:
    screens = [[-1920, 0, 1920, 1080], [0, 0, 1920, 1080]]
    # Secondary monitor on the left, rescaled 1920x1080 -> 1600x900
    assert screenshot_point((-960, 540), (1600, 900), screens) == pytest.approx((800.0, 450.0))
    # Primary monitor on the right, rescaled 1920x1080 -> 1600x900
    assert screenshot_point((192, 108), (1600, 900), screens) == pytest.approx((160.0, 90.0))
    # Same resolution single screen stays unchanged
    assert screenshot_point((500, 300), (1920, 1080), [[0, 0, 1920, 1080]]) == (500.0, 300.0)
    # Without display info, coordinates pass through
    assert screenshot_point((500, 300), (1600, 900), []) == (500.0, 300.0)


def test_similarity_is_one_minus_normalised_edit_distance() -> None:
    assert similarity("Consultar stock", "consultar  STOCK") == 1.0
    assert similarity("Consular stock", "Consultar stock") == pytest.approx(1 - 1 / 15)
    assert similarity("", "") == 1.0
    assert similarity("", "Enviar") == 0.0


def test_masked_reading_hides_secrets() -> None:
    reading = ScreenReading(fields=[{"label": "IBAN", "value": "ES91 2100 0418 4502 0005 1332"}])
    data, found = masked(reading)
    assert "2100" not in json.dumps(data) and found == ["iban"]


# ---------------------------------------------------------------- tables from OCR words


def words(row: list[tuple[str, float]], y: float, h: float = 12) -> list[Line]:
    return [Line(t, x, y, x + 7 * len(t), y + h) for t, x in row]


def line_of(ws: list[Line]) -> Line:
    return Line(" ".join(w.text for w in ws), ws[0].x0, ws[0].y0, ws[-1].x1, ws[-1].y1, ws)


def test_spreadsheet_table_from_words() -> None:
    letters = words([("A", 60), ("B", 160), ("C", 260), ("D", 360)], 100)
    header = words([("Fecha", 30), ("Factura", 130), ("Pedido", 230), ("Importe", 330)], 120)
    row1 = words([("1", 5), ("2026-11-05", 30), ("F-2026-0098", 130), ("PC-2026-0131", 230), ("310", 400)], 140)
    row2 = words([("2", 5), ("2026-11-16", 30), ("PO-1187", 130), ("PC-2026-0136", 230), ("890", 400)], 160)
    tables = tables_of([line_of(ws) for ws in (letters, header, row1, row2)])
    assert tables == [
        {
            "headers": ["Fecha", "Factura", "Pedido", "Importe"],
            "rows": [
                ["2026-11-05", "F-2026-0098", "PC-2026-0131", "310"],
                ["2026-11-16", "PO-1187", "PC-2026-0136", "890"],
            ],
        }
    ]


def test_multiword_header_is_one_cell_and_a_gap_ends_the_table() -> None:
    header = words([("Código", 30), ("Correo", 200), ("electrónico", 248), ("NIF", 400)], 100)
    row = words([("C01", 30), ("compras@atlantico.example", 200), ("B12345678", 400)], 120)
    far = words([("Nombre", 30), ("Total", 200)], 400)
    tables = tables_of([line_of(ws) for ws in (header, row, far)])
    assert tables == [
        {
            "headers": ["Código", "Correo electrónico", "NIF"],
            "rows": [["C01", "compras@atlantico.example", "B12345678"]],
        }
    ]


def test_no_table_without_aligned_rows() -> None:
    assert tables_of([line_of(words([("Archivo", 10), ("Editar", 80), ("Ver", 150)], 10))]) == []


# ---------------------------------------------------------------- anchored reader (2a)


def test_candidates_are_inside_the_crop_nearest_first() -> None:
    lines = [
        Line("Lejos", 900, 900, 950, 912),
        Line("Enviar", 100, 100, 150, 112),
        Line("Cancelar", 170, 100, 230, 112),
    ]
    near = candidates_near(lines, (165, 106), (0, 0, 640, 360))
    assert [ln.text for ln in near] == ["Cancelar", "Enviar"]


def test_marked_crop_has_the_crop_size() -> None:
    image = Image.new("RGB", (1920, 980), "white")
    part = marked_crop(image, (0, 0, 640, 360), [Line("Enviar", 100, 100, 150, 112)])
    assert part.size == (640, 360) and part.getpixel((98, 98)) != (255, 255, 255)


def test_snap_fixes_words_but_not_codes() -> None:
    pool = ["Consultar stock", "E-2026-0098", "2026-11-05"]
    assert snap("Consular stock", pool) == "Consultar stock"
    assert snap("F-2026-0098", pool) == "F-2026-0098"
    assert snap("2026-11-16", pool) == "2026-11-16"
    assert snap("Enviar", pool) == "Enviar"


class FakeOcr:
    model, zoom = "fake-ocr", 2

    def lines(self, image: Image.Image) -> list[Line]:
        return [Line("Consultar stock", 100, 100, 220, 112), Line("Responder al cliente", 100, 140, 260, 152)]

    def crop_lines(self, image: Image.Image, point: tuple[float, float]) -> list[Line]:
        return self.lines(image)


def answer(content: dict) -> dict:
    return {"message": {"content": json.dumps(content)}, "prompt_eval_count": 900, "eval_count": 40}


def test_anchored_reader_takes_the_chosen_ocr_text(monkeypatch: pytest.MonkeyPatch) -> None:
    reader = AnchoredReader("m", "anchored-test", engine=FakeOcr())
    sent = {}

    def post(body: dict) -> dict:
        sent.update(body)
        return answer(
            {
                "screen": "Pedido",
                "target": {"choice": 1, "text": "Responsar al cliente", "kind": "button"},
                "fields": [{"label": "Stock", "value": "4"}],
                "tables": [{"headers": ["Acción"], "rows": [["Consular stock"]]}],
            }
        )

    monkeypatch.setattr(reader, "_post", post)
    r = reader.read(Image.new("RGB", (1920, 980), "white"), (180, 146))
    assert r.target == {"text": "Responder al cliente", "kind": "button", "choice": 1}
    assert r.candidates == ["Responder al cliente", "Consultar stock"]
    assert r.tables[0]["rows"] == [["Consultar stock"]]
    assert len(sent["messages"][0]["images"]) == 2 and '2: "Consultar stock"' in sent["messages"][0]["content"]


def test_anchored_reader_keeps_free_text_on_choice_zero(monkeypatch: pytest.MonkeyPatch) -> None:
    reader = AnchoredReader("m", "anchored-test", engine=FakeOcr())
    content = {
        "screen": "",
        "target": {"choice": 0, "text": "Thunderbird", "kind": "other"},
        "fields": [],
        "tables": [],
    }
    monkeypatch.setattr(reader, "_post", lambda body: answer(content))
    assert reader.read(Image.new("RGB", (1920, 980)), (5, 970)).target == {
        "text": "Thunderbird",
        "kind": "other",
        "choice": 0,
    }


# ---------------------------------------------------------------- vlm reader


def test_vlm_request_has_whole_image_and_crop_and_no_session_context() -> None:
    reader = VlmReader("qwen3-vl:4b-instruct", "vlm-4b")
    image = Image.new("RGB", (1920, 980), "white")
    body = reader.request("p", ["a", "b"])
    assert body["think"] is False and body["options"]["temperature"] == 0
    assert body["format"]["properties"]["target"]["required"] == ["text", "kind"]
    assert "choice" in schema(True)["properties"]["target"]["properties"]
    sizes = []

    def post(body: dict) -> dict:
        sizes.extend(Image.open(io.BytesIO(base64.b64decode(i))).size for i in body["messages"][0]["images"])
        assert "app" not in body["messages"][0]["content"].lower().split()
        return answer({"screen": "S", "target": {"text": "Enviar", "kind": "weird"}, "fields": [], "tables": []})

    reader._post = post  # type: ignore[method-assign]
    r = reader.read(image, (100, 100))
    assert sizes == [(1280, 653), (640, 360)]
    assert r.target == {"text": "Enviar", "kind": "other"} and r.usage == {"prompt_tokens": 900, "output_tokens": 40}


def test_answer_that_is_not_json_is_an_error() -> None:
    data, usage, error = parse_answer({"message": {"content": ""}, "done_reason": "length"})
    assert data is None and "length" in error


def test_make_reader_knows_the_configurations() -> None:
    assert READERS[:5] == ("ocr", "vlm-4b", "vlm-8b", "anchored-4b", "anchored-8b")
    assert isinstance(make_reader("ocr"), OcrReader)
    assert make_reader("vlm-8b").describe()["model"] == "qwen3-vl:8b-instruct"
    assert isinstance(make_reader("anchored-4b"), AnchoredReader)
    assert make_reader("ocr-clean").describe()["uncross"] is True
    assert make_reader("anchored-8b-clean").describe()["model"] == "qwen3-vl:8b-instruct"
    assert "uncross" not in make_reader("anchored-8b").describe()
    assert make_reader("vlm-qwen35-4b").describe()["model"] == "qwen3.5:4b"
    assert make_reader("vlm-qwen35-4b-q8").describe()["model"] == "qwen3.5:4b-q8_0"
    assert make_reader("vlm-qwen35-9b").describe()["model"] == "qwen3.5:9b"
    assert make_reader("vlm-gemma4-e4b").describe()["model"] == "gemma4:e4b-it-qat"
    assert make_reader("vlm-lfm3-2b").describe()["model"] == "lfm3-vl:latest"
    assert make_reader("vlm-finerich-4b").describe()["model"] == "hf.co/bartowski/finerich_4B-GGUF:Q4_K_M"
    with pytest.raises(ValueError):
        make_reader("vlm-70b")
    with pytest.raises(ValueError):
        make_reader("vlm-4b-clean")


# ---------------------------------------------------------------- click marker


def stamped(background: str = "white") -> tuple[Image.Image, tuple[int, int]]:
    """A bar of text-like pixels with SnapProcess's marker on it: white-outlined red ring and cross."""
    image = Image.new("RGB", (200, 120), background)
    draw, (cx, cy) = ImageDraw.Draw(image), (100, 60)
    draw.rectangle((40, 56, 160, 64), fill=(40, 40, 40))
    draw.ellipse((cx - 22, cy - 22, cx + 22, cy + 22), outline="white", width=9)
    draw.ellipse((cx - 19, cy - 19, cx + 19, cy + 19), outline=(255, 0, 0), width=3)
    draw.rectangle((cx - 25, cy - 1, cx + 25, cy + 1), fill=(255, 0, 0))
    draw.rectangle((cx - 1, cy - 25, cx + 1, cy + 25), fill=(255, 0, 0))
    return image, (cx, cy)


def test_uncross_removes_the_marker_and_joins_the_text_again() -> None:
    image, point = stamped()
    clean = uncross(image, point)
    px = clean.load()
    assert not any(px[x, y] == (255, 0, 0) for x in range(200) for y in range(120))
    assert px[100, 57][0] < 100  # the bar under the vertical arm is dark again
    assert px[100, 40] == (255, 255, 255)  # the background under the upper arm is white again
    assert clean.getpixel((5, 5)) == image.getpixel((5, 5))  # nothing else changes


def test_uncross_paints_the_ring_outline_but_not_white_text_by_the_arms() -> None:
    image, point = stamped("navy")
    ImageDraw.Draw(image).rectangle((76, 56, 77, 57), fill="white")  # white letters by the arm, out of the ring
    clean = uncross(image, point)
    assert all(min(clean.getpixel((100 + 21, y))) < 200 for y in (55, 66))  # the outline is gone: dark again
    assert clean.getpixel((76, 56)) == (255, 255, 255)
    assert stamp_mask(image, (10, 10)) == set()  # no marker around another point


def test_anchored_reader_clean_gives_the_ocr_the_image_without_marker(monkeypatch: pytest.MonkeyPatch) -> None:
    seen = []

    class SpyOcr(FakeOcr):
        def lines(self, image: Image.Image) -> list[Line]:
            seen.append(image.getpixel((100, 40)))
            return super().lines(image)

    reader = AnchoredReader("m", "anchored-test-clean", engine=SpyOcr(), clean=True)
    content = {"screen": "", "target": {"choice": 0, "text": "x", "kind": "other"}, "fields": [], "tables": []}
    monkeypatch.setattr(reader, "_post", lambda body: answer(content))
    image, point = stamped()
    reader.read(image, point)
    assert seen and (255, 0, 0) not in seen
    assert image.getpixel((100, 40)) == (255, 0, 0)  # the screenshot itself keeps the marker


# ---------------------------------------------------------------- benchmark reference and scoring


def test_every_click_of_the_traces_has_an_expected_text() -> None:
    for case, actions in TRACES.items():
        for a in actions:
            if a["op"] == "click":
                assert a["expect"]["text"] and a["expect"]["kind"] in ("text", "icon", "cell"), case


def test_value_match_levels() -> None:
    assert bench.value_match("TR-0982", "TR-0982") == "exact"
    assert bench.value_match("655", "655,00") == "equivalent"
    assert bench.value_match("1.234,50 €", "1234,50") == "equivalent"
    assert bench.value_match("09/12/2026", "2026-12-09") == "equivalent"
    assert bench.value_match("PC-2026-014▸", "PC-2026-0143") == "partial"
    assert bench.value_match("PC-2026-0131", "PC-2026-0143") is None
    assert bench.value_match("", "x") is None


def test_score_table_maps_columns_by_header_and_rows_by_content() -> None:
    expected = {"headers": ["Fecha", "Importe"], "rows": [["2026-11-05", "310"], ["2026-12-09", "655,00"]]}
    read = [{"headers": ["1", "Fecha", "lmporte"], "rows": [["4", "2026-12-09", "655"], ["2", "2026-11-05", "31O"]]}]
    s = bench.score_table(read, expected)
    assert (s["headers"], s["cells"], s["exact"]) == (2, 4, 3)
    assert bench.score_table([], expected)["cells"] == 4


def write_reference(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    processes = tmp_path / "procesos"
    (processes / "p9" / "trazas").mkdir(parents=True)
    (processes / "p9" / "proceso.json").write_text(
        json.dumps({"sheet": {"columns": ["Fecha", "Importe"], "rows": [["2026-11-05", 310.0]]}}), encoding="utf-8"
    )
    trace = [
        {"op": "focus"},
        {"op": "click", "expect": {"text": "Importe (€)", "kind": "text"}},
        {"op": "type", "text": "655,00"},
        {"op": "click", "expect": {"text": "LibreOffice Calc", "kind": "icon"}},
        {"op": "click", "expect": {"text": "A2", "kind": "cell"}},
        {"op": "type", "text": "2026-12-09"},
        {"op": "key", "key": "tab"},
        {"op": "type", "text": "655,00"},
    ]
    (processes / "p9" / "trazas" / "t.json").write_text(json.dumps(trace), encoding="utf-8")
    session = tmp_path / "s"
    session.mkdir()
    (session / "replay-meta.json").write_text(json.dumps({"trace": "t.json"}), encoding="utf-8")
    acts = [{"i": i, "op": op["op"]} for i, op in enumerate(trace, 1) if op["op"] != "focus"]
    (session / "acciones.jsonl").write_text("\n".join(json.dumps(a) for a in acts), encoding="utf-8")
    monkeypatch.setattr("snap2bpmn.bench.reading.PROCESSES", processes)
    return session


def test_reference_and_score(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    ref = bench.reference(write_reference(tmp_path, monkeypatch))
    assert ref["sheet"] == {"headers": ["Fecha", "Importe"], "rows": [["2026-11-05", "310"]]}
    assert ref["typed_row"] == ["2026-12-09", "655,00"] and ref["typed"] == ["655,00", "2026-12-09", "655,00"]

    def ev(seq: int, kind: str, app: str = "msedge", noise: bool = False) -> dict:
        return {"seq": seq, "kind": kind, "app": app, "noise": noise}

    timeline = {
        "events": [
            ev(1, "click"),
            ev(2, "typing"),
            ev(3, "click", "explorer"),
            ev(4, "click", "soffice.bin"),
            ev(5, "typing", "soffice.bin"),
            ev(6, "key", "soffice.bin"),
            ev(7, "typing", "soffice.bin"),
            ev(8, "click", "explorer", noise=True),
        ]
    }
    table = {"headers": ["Fecha", "Importe"], "rows": [["2026-11-05", "310"], ["2026-12-09", "655"]]}
    readings = [
        {"seq": 1, "target": {"text": "Importe (€)", "kind": "field"}, "fields": [], "tables": []},
        {
            "seq": 3,
            "target": {"text": "", "kind": "other"},
            "fields": [{"label": "Importe (€)", "value": "655,00"}],
            "tables": [],
        },
        {
            "seq": 4,
            "target": {"text": "A2", "kind": "cell", "choice": 1},
            "candidates": ["A2"],
            "fields": [],
            "tables": [table],
        },
        {"seq": 8, "target": None, "fields": [], "tables": [table]},
    ]
    stats = {"screenshots": 4, "errors": 0, "seconds": 2.0, "prompt_tokens": 0, "output_tokens": 0}
    s = bench.score(timeline, {"readings": readings, "stats": stats}, ref)
    assert [t["exact"] for t in s["targets"]] == [True, False, True]
    assert s["targets"][2]["in_candidates"] is True
    assert [v["found"] for v in s["values"]] == ["exact", "exact", "equivalent"]
    assert [(t["seq"], t["rows"], t["exact"]) for t in s["tables"]] == [(4, 1, 2), (8, 2, 4)]
    summary = bench.summarize({"s": {**s, "seconds_each": [0.5, 0.5, 0.5, 0.5]}})
    assert summary["targets"]["by_kind"]["icon"] == {"total": 1, "exact": 0, "similarity": 0.0}
    assert summary["tables"]["cells"] == 6 and summary["cost"]["seconds_per_screenshot"] == 0.5


# ---------------------------------------------------------------- OCR reader on a synthetic screenshot


def test_ocr_reader_reads_a_form_and_a_table() -> None:
    pytest.importorskip("winrt.windows.media.ocr")
    image = Image.new("RGB", (1920, 980), "white")
    draw = ImageDraw.Draw(image)
    font = ImageFont.truetype("arial.ttf", 22)
    draw.text((100, 60), "Pedidos de cliente", fill="black", font=ImageFont.truetype("arial.ttf", 34))
    draw.text((100, 160), "Cantidad", fill="black", font=font)
    draw.rectangle((100, 195, 400, 235), outline=(150, 150, 150), width=1)
    draw.text((110, 202), "6", fill="black", font=font)
    for i, (a, b, c) in enumerate([("Pedido", "Cliente", "Estado"), ("PV-2026-0305", "Academia", "Recibido")]):
        for x, text in zip((100, 400, 700), (a, b, c), strict=True):
            draw.text((x, 320 + 40 * i), text, fill="black", font=font)
    r = OcrReader().read(image, (250, 215))
    assert r.screen == "Pedidos de cliente"
    assert r.target == {"text": "Cantidad", "kind": "field"}
    assert {"label": "Cantidad", "value": "6"} in r.fields
    assert r.tables == [
        {"headers": ["Pedido", "Cliente", "Estado"], "rows": [["PV-2026-0305", "Academia", "Recibido"]]}
    ]


# ---------------------------------------------------------------- OCR layout rules (ADR-009)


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
    fields = windows_ocr.fields_of(FORM_LINES, image.convert("L"), image.height)
    assert {"label": "Proveedor", "value": "Talleres Ría"} in fields
    assert {"label": "Importe (€)", "value": ""} in fields
    assert not any(f["label"] == "Pedidos de compra" for f in fields)  # the band under it is not a box
    assert not any(f["label"].startswith("Fecha de trabajo") for f in fields)  # inside the title bar


def test_screen_is_the_tallest_line() -> None:
    assert windows_ocr.screen_title(FORM_LINES, 500) == "Nueva factura de proveedor"
