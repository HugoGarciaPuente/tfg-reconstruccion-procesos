"""Benchmark cases: they build, their data is consistent and each outcome follows the process rules."""

from __future__ import annotations

import json
import mailbox
import xml.etree.ElementTree as ET
from datetime import date
from email.header import decode_header, make_header
from pathlib import Path

import pytest

from snap2bpmn.bench.cases import (
    BASE_FILE,
    PROCESSES_DIR,
    CaseError,
    all_cases,
    build_case,
    build_seed,
    merge,
    read_json,
)

CASES = all_cases()
BASE = read_json(PROCESSES_DIR / BASE_FILE)

# Decision rules of the chosen processes (banco/procesos/candidatos.md, ADR-005)
APPROVAL_THRESHOLD = 1000.00
CLAIM_DEADLINE_DAYS = 30
REFUND_ESCALATION = 200.00


def by(collection: str, key: str, data: dict) -> dict:
    return {r[key]: r for r in data[collection]}


def expected_p1(request: dict, data: dict) -> str:
    order = by("purchase_orders", "id", data).get(request["purchase_order_id"])
    if order is None:
        return "Rechazada"
    if order["amount"] != request["amount"]:
        return "Incidencia"
    return "Pendiente de aprobación" if request["amount"] > APPROVAL_THRESHOLD else "Registrada"


def expected_p2(request: dict, data: dict) -> str:
    articles = by("articles", "code", data)
    total = sum(articles[line["code"]]["price"] * line["quantity"] for line in request["lines"])
    customer = by("customers", "id", data).get(request.get("customer_id"))
    if customer is None:
        # new customer, created on the spot with the credit limit of the case
        customer = {"credit_limit": request["new_customer"]["credit_limit"], "outstanding": 0.0}
    if customer["outstanding"] + total > customer["credit_limit"]:
        return "Bloqueado"
    if any(articles[line["code"]]["stock"] < line["quantity"] for line in request["lines"]):
        return "Entrega parcial"
    return "Confirmado"


def expected_p4(request: dict, data: dict, work_date: str) -> str:
    order = by("sales_orders", "id", data)[request["sales_order_id"]]
    if (date.fromisoformat(work_date) - date.fromisoformat(order["date"])).days > CLAIM_DEADLINE_DAYS:
        return "Rechazada"
    article = by("articles", "code", data)[request["code"]]
    if article["stock"] >= request["quantity"]:
        return "Sustitución"
    line = next(x for x in order["lines"] if x["code"] == request["code"])
    return "Escalada" if line["price"] * request["quantity"] > REFUND_ESCALATION else "Reembolso"


def test_every_process_has_four_variants() -> None:
    by_process = {}
    for path in CASES:
        by_process.setdefault(path.parents[1].name, []).append(path)
    assert sorted(by_process) == ["p1-facturas", "p2-pedidos", "p4-reclamaciones"]
    assert all(len(v) == 4 for v in by_process.values())


@pytest.mark.parametrize("path", CASES, ids=lambda p: f"{p.parents[1].name}/{p.stem}")
def test_outcome_follows_the_rules(path: Path) -> None:
    case = read_json(path)
    data = build_seed(case, BASE)
    rule = {
        "p1-facturas": lambda: expected_p1(case["request"], data),
        "p2-pedidos": lambda: expected_p2(case["request"], data),
        "p4-reclamaciones": lambda: expected_p4(case["request"], data, case["work_date"]),
    }[case["process"]]
    assert rule() == case["expected_outcome"]


@pytest.mark.parametrize("path", CASES, ids=lambda p: f"{p.parents[1].name}/{p.stem}")
def test_case_builds(path: Path, tmp_path: Path) -> None:
    built = build_case(path, tmp_path)
    case = read_json(path)

    js = (tmp_path / "datos.js").read_text(encoding="utf-8")
    assert js.startswith("window.MINIERP_SEED = ")
    seed = json.loads(js.removeprefix("window.MINIERP_SEED = ").rstrip().rstrip(";"))
    assert seed["case_id"] == f"{case['process']}/{case['variant']}"
    assert seed["work_date"] == case["work_date"]

    messages = list(mailbox.mbox(tmp_path / "Inbox"))
    assert [str(make_header(decode_header(m["Subject"]))) for m in messages] == [e["subject"] for e in case["emails"]]
    assert messages[0].get_payload(decode=True).decode("utf-8").strip() == case["emails"][0]["body"].strip()
    assert case["emails"][0]["from"] in messages[0]["From"]

    root = ET.parse(tmp_path / built["sheet"]).getroot()
    rows = root.findall(".//{urn:oasis:names:tc:opendocument:xmlns:table:1.0}table-row")
    assert len(rows) >= 2  # header and at least one previous row


def test_emails_come_from_known_partners() -> None:
    partners = {r["email"] for r in BASE["suppliers"] + BASE["customers"]}
    for path in CASES:
        case = read_json(path)
        new = case["request"].get("new_customer")
        for e in case["emails"]:
            assert e["from"] in partners or (new and e["from"] == new["email"]), path


def test_merge_replaces_by_key() -> None:
    changes = {"articles": [{"code": "A-106", "name": "Destructora de papel", "price": 119.00, "stock": 5}]}
    data = merge(BASE, changes)
    assert by("articles", "code", data)["A-106"]["stock"] == 5
    assert len(data["articles"]) == len(BASE["articles"])
    assert by("articles", "code", BASE)["A-106"]["stock"] == 0  # base unchanged


def test_broken_reference_is_rejected() -> None:
    case = {
        "process": "p",
        "variant": "v",
        "work_date": "2026-12-09",
        "erp": {
            "claims": [
                {
                    "id": "RC-9",
                    "sales_order_id": "PV-0000",
                    "date": "2026-12-09",
                    "reason": "x",
                    "resolution": "x",
                    "amount": 0,
                }
            ]
        },
    }
    with pytest.raises(CaseError):
        build_seed(case, BASE)
