"""Reference BPMN of the benchmark: well formed, consistent with its JSON and with the case data."""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path

import pytest

from snap2bpmn.bench.cases import BASE_FILE, PROCESSES_DIR, all_cases, build_seed, read_json
from snap2bpmn.bench.reference import (
    ReferenceError,
    branches_taken,
    case_facts,
    check_model,
    check_reference,
    evaluate,
    fact_names,
    friction_variants,
    processes,
    read_reference,
    walk,
)

PROCESSES = processes()
CASES = all_cases()
BASE = read_json(PROCESSES_DIR / BASE_FILE)

# Task that records each expected outcome of the case files
OUTCOME_TASK = {
    "p1-facturas": {
        "Registrada": "Task_Registrar",
        "Pendiente de aprobación": "Task_Aprobacion",
        "Incidencia": "Task_Incidencia",
        "Rechazada": "Task_Rechazar",
    },
    "p2-pedidos": {
        "Confirmado": "Task_Confirmar",
        "Entrega parcial": "Task_EntregaParcial",
        "Bloqueado": "Task_Bloquear",
    },
    "p4-reclamaciones": {
        "Sustitución": "Task_Sustituir",
        "Reembolso": "Task_Reembolsar",
        "Rechazada": "Task_Rechazar",
        "Escalada": "Task_Escalar",
    },
}


def test_every_process_has_a_reference() -> None:
    assert [p.name for p in PROCESSES] == ["p1-facturas", "p2-pedidos", "p4-reclamaciones"]


@pytest.mark.parametrize("process_dir", PROCESSES, ids=lambda p: p.name)
def test_reference_is_consistent(process_dir: Path) -> None:
    model, reference = read_reference(process_dir)
    assert reference["process"] == process_dir.name
    assert check_model(model) == []
    assert check_reference(model, reference) == []
    variants = sorted(p.stem for p in (process_dir / "datos").glob("*.json"))
    assert sorted(reference["variants"]) == variants


@pytest.mark.parametrize("process_dir", PROCESSES, ids=lambda p: p.name)
def test_every_branch_is_taken_by_a_variant(process_dir: Path) -> None:
    model, _ = read_reference(process_dir)
    taken = set()
    for path in (process_dir / "datos").glob("*.json"):
        case = read_json(path)
        taken.update(branches_taken(model, case_facts(case, build_seed(case, BASE))))
    decisions = {f.id for f in model.flows.values() if len(model.outgoing(f.source)) > 1}
    assert decisions - taken == set()


@pytest.mark.parametrize("path", CASES, ids=lambda p: f"{p.parents[1].name}/{p.stem}")
def test_case_data_takes_the_variant_path(path: Path) -> None:
    case = read_json(path)
    model, reference = read_reference(PROCESSES_DIR / case["process"])
    facts = case_facts(case, build_seed(case, BASE))
    assert set(facts) == set(reference["facts"])
    task_path = walk(model, facts)
    assert task_path == reference["variants"][case["variant"]]
    assert OUTCOME_TASK[case["process"]][case["expected_outcome"]] in task_path


def test_friction_variants_follow_the_paths() -> None:
    _, reference = read_reference(PROCESSES_DIR / "p4-reclamaciones")
    wait = next(f for f in reference["frictions"] if f["type"] == "wait")
    assert friction_variants(wait, reference) == ["v1-sustitucion", "v2-reembolso", "v4-escalado"]


@pytest.mark.parametrize(
    ("expression", "facts", "value"),
    [
        ("invoice.amount > 1000", {"invoice.amount": 2150.0}, True),
        ("not(purchase_order.found)", {"purchase_order.found": True}, False),
        ("a.x + b.y > c.z", {"a.x": 3900.0, "b.y": 324.5, "c.z": 4000.0}, True),
        ("a != b and b <= 3", {"a": 1, "b": 3}, True),
        ("1 < a < 3 or a >= 10", {"a": 2}, True),
    ],
)
def test_evaluate(expression: str, facts: dict, value: bool) -> None:
    assert evaluate(expression, facts) is value


@pytest.mark.parametrize("expression", ["a == 1", "f(a)", "a['x'] > 1", "a * 2 > 1", "'x' > a", "a.x > True"])
def test_conditions_outside_the_subset_are_rejected(expression: str) -> None:
    with pytest.raises(ReferenceError):
        fact_names(expression)


def test_missing_fact_is_an_error() -> None:
    with pytest.raises(ReferenceError):
        evaluate("invoice.amount > 1000", {})


def test_check_model_finds_problems() -> None:
    model, _ = read_reference(PROCESSES_DIR / "p1-facturas")
    gateway = model.nodes["Gw_Umbral"]
    model.nodes["Gw_Umbral"] = replace(gateway, default=None)
    task = model.nodes["Task_Registrar"]
    model.nodes["Task_Registrar"] = replace(task, app="excel")
    model.drawn.discard("Task_Anotar")
    problems = check_model(model)
    assert any("Gw_Umbral: decision without a default flow" in p for p in problems)
    assert any("Task_Registrar: application 'excel'" in p for p in problems)
    assert any("Task_Anotar: not drawn" in p for p in problems)
