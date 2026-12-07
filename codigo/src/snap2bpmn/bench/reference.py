"""Reference BPMN of the benchmark processes (ADR-008).

Each process of the benchmark has, in ``banco/procesos/<process>/``:

- ``referencia.bpmn``: the BPMN 2.0 diagram made by hand. One pool without lanes; each task
  says its application in ``s2b:app``; each decision is an exclusive gateway whose outgoing
  flows carry a readable name and, all but the default one, a condition over named facts;
  frictions are text annotations linked to their task.
- ``referencia.json`` (``snap2bpmn-reference/1``): what the benchmark scores against. The
  facts the conditions use, the path of tasks of each variant and the frictions.

The conditions are written in a small subset shared by FEEL and Python (comparisons, ``+``,
``-``, ``and``, ``or``, ``not(...)``), so that they read as FEEL in a modeller and can be
evaluated here against the facts of each case.
"""

from __future__ import annotations

import ast
import json
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Any

from snap2bpmn.bench.cases import PROCESSES_DIR

FORMAT = "snap2bpmn-reference/1"
BPMN_FILE = "referencia.bpmn"
REFERENCE_FILE = "referencia.json"

NS = {
    "bpmn": "http://www.omg.org/spec/BPMN/20100524/MODEL",
    "bpmndi": "http://www.omg.org/spec/BPMN/20100524/DI",
    "s2b": "urn:snap2bpmn:bpmn",
}
APP_ATTRIBUTE = f"{{{NS['s2b']}}}app"
APPS = {"thunderbird", "mini-erp", "calc"}
# Friction types of the concept: waits, searches, data copied between applications or typed
# again, back and forth between screens, and corrected errors
FRICTION_TYPES = {"wait", "search", "copy", "back_and_forth", "rework"}
NODE_KINDS = {"startEvent", "endEvent", "task", "exclusiveGateway"}


class ReferenceError(ValueError):
    """The reference of a process is inconsistent."""


@dataclass
class Node:
    id: str
    kind: str
    name: str
    app: str | None = None
    default: str | None = None


@dataclass
class Flow:
    id: str
    source: str
    target: str
    name: str
    condition: str | None


@dataclass
class Model:
    nodes: dict[str, Node]
    flows: dict[str, Flow]
    annotations: dict[str, str]  # annotation id -> text
    associations: list[tuple[str, str]]  # (task id, annotation id)
    drawn: set[str] = field(default_factory=set)  # ids with a shape or an edge in the diagram

    def outgoing(self, node_id: str) -> list[Flow]:
        return [f for f in self.flows.values() if f.source == node_id]

    def incoming(self, node_id: str) -> list[Flow]:
        return [f for f in self.flows.values() if f.target == node_id]

    def tasks(self) -> list[Node]:
        return [n for n in self.nodes.values() if n.kind == "task"]


def _local(tag: str) -> str:
    return tag.split("}", 1)[1]


def read_bpmn(path: str | Path) -> Model:
    root = ET.parse(path).getroot()
    processes = root.findall("bpmn:process", NS)
    if len(processes) != 1:
        raise ReferenceError(f"{path}: {len(processes)} processes, expected one")
    nodes, flows, annotations, associations = {}, {}, {}, []
    for el in processes[0]:
        kind, id_ = _local(el.tag), el.get("id")
        if kind in NODE_KINDS:
            nodes[id_] = Node(id_, kind, (el.get("name") or "").strip(), el.get(APP_ATTRIBUTE), el.get("default"))
        elif kind == "sequenceFlow":
            cond = el.find("bpmn:conditionExpression", NS)
            text = cond.text.strip() if cond is not None and cond.text else None
            flows[id_] = Flow(id_, el.get("sourceRef"), el.get("targetRef"), (el.get("name") or "").strip(), text)
        elif kind == "textAnnotation":
            annotations[id_] = (el.findtext("bpmn:text", "", NS)).strip()
        elif kind == "association":
            associations.append((el.get("sourceRef"), el.get("targetRef")))
        elif kind not in {"incoming", "outgoing"}:
            raise ReferenceError(f"{path}: element {kind!r} ({id_}) is not used in the reference diagrams")
    drawn = {
        el.get("bpmnElement")
        for el in root.iter()
        if _local(el.tag) in {"BPMNShape", "BPMNEdge"} and el.get("bpmnElement")
    }
    return Model(nodes, flows, annotations, associations, drawn)


# ---------- conditions ----------

_BINARY = {ast.Add: lambda a, b: a + b, ast.Sub: lambda a, b: a - b}
_COMPARE = {
    ast.Gt: lambda a, b: a > b,
    ast.GtE: lambda a, b: a >= b,
    ast.Lt: lambda a, b: a < b,
    ast.LtE: lambda a, b: a <= b,
    ast.NotEq: lambda a, b: a != b,
}


def fact_names(expression: str) -> set[str]:
    """The facts an expression uses (``invoice.amount``), checking it is in the allowed subset."""
    names: set[str] = set()

    def visit(node: ast.AST) -> None:
        if isinstance(node, ast.BoolOp):
            for v in node.values:
                visit(v)
        elif isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.Not, ast.USub)):
            visit(node.operand)
        elif isinstance(node, ast.BinOp) and type(node.op) in _BINARY:
            visit(node.left)
            visit(node.right)
        elif isinstance(node, ast.Compare) and all(type(op) in _COMPARE for op in node.ops):
            for v in (node.left, *node.comparators):
                visit(v)
        elif isinstance(node, (ast.Name, ast.Attribute)):
            names.add(ast.unparse(node))
        elif (
            isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool)
        ):
            pass
        else:
            raise ReferenceError(f"condition {expression!r}: {ast.unparse(node)!r} is not allowed")

    visit(ast.parse(expression, mode="eval").body)
    return names


def evaluate(expression: str, facts: dict[str, Any]) -> bool:
    """Value of a condition for the given facts (keys such as ``invoice.amount``)."""
    fact_names(expression)

    def value(node: ast.AST) -> Any:
        if isinstance(node, ast.BoolOp):
            values = [value(v) for v in node.values]
            return all(values) if isinstance(node.op, ast.And) else any(values)
        if isinstance(node, ast.UnaryOp):
            return not value(node.operand) if isinstance(node.op, ast.Not) else -value(node.operand)
        if isinstance(node, ast.BinOp):
            return _BINARY[type(node.op)](value(node.left), value(node.right))
        if isinstance(node, ast.Compare):
            left, result = value(node.left), True
            for op, right_node in zip(node.ops, node.comparators, strict=True):
                right = value(right_node)
                result = result and _COMPARE[type(op)](left, right)
                left = right
            return result
        if isinstance(node, ast.Constant):
            return node.value
        name = ast.unparse(node)
        if name not in facts:
            raise ReferenceError(f"condition {expression!r}: fact {name!r} is missing")
        return facts[name]

    return bool(value(ast.parse(expression, mode="eval").body))


# ---------- checks and walk ----------


def check_model(model: Model) -> list[str]:
    """Problems of the diagram as a reference: shape of the flow, gateways, names and drawing."""
    problems = []
    starts = [n for n in model.nodes.values() if n.kind == "startEvent"]
    ends = [n for n in model.nodes.values() if n.kind == "endEvent"]
    if len(starts) != 1:
        problems.append(f"{len(starts)} start events, expected one")
    if not ends:
        problems.append("no end event")
    for f in model.flows.values():
        if f.source not in model.nodes or f.target not in model.nodes:
            problems.append(f"{f.id}: connects elements that do not exist")
    for n in model.nodes.values():
        n_in, n_out = len(model.incoming(n.id)), len(model.outgoing(n.id))
        if n.kind == "startEvent" and (n_in, n_out) != (0, 1):
            problems.append(f"{n.id}: a start event needs no incoming and one outgoing flow")
        elif n.kind == "endEvent" and (n_in < 1 or n_out):
            problems.append(f"{n.id}: an end event needs incoming flows and no outgoing one")
        elif n.kind == "task":
            if (n_in, n_out) != (1, 1):
                problems.append(f"{n.id}: a task needs one incoming and one outgoing flow (use gateways)")
            if not n.name:
                problems.append(f"{n.id}: task without a name")
            if n.app not in APPS:
                problems.append(f"{n.id}: application {n.app!r}, expected one of {sorted(APPS)}")
        elif n.kind == "exclusiveGateway":
            problems += _check_gateway(model, n, n_in, n_out)
    for element in [*model.nodes, *model.flows, *model.annotations]:
        if element not in model.drawn:
            problems.append(f"{element}: not drawn in the diagram")
    problems += _check_reachability(model, starts, ends)
    return problems


def _check_gateway(model: Model, n: Node, n_in: int, n_out: int) -> list[str]:
    out = model.outgoing(n.id)
    if n_out == 1 and n_in >= 2:  # merge
        return [f"{n.id}: a merging gateway does not decide" for f in out if f.condition] + (
            [f"{n.id}: a merging gateway has no default flow"] if n.default else []
        )
    if n_in != 1 or n_out < 2:
        return [f"{n.id}: a gateway either splits (1 in, 2+ out) or merges (2+ in, 1 out)"]
    problems = []
    if not n.name:
        problems.append(f"{n.id}: decision without a question")
    if n.default not in {f.id for f in out}:
        problems.append(f"{n.id}: decision without a default flow")
    for f in out:
        if not f.name:
            problems.append(f"{f.id}: branch without a readable name")
        if f.id != n.default and not f.condition:
            problems.append(f"{f.id}: branch without a condition")
        if f.id == n.default and f.condition:
            problems.append(f"{f.id}: the default branch has no condition")
        if f.condition:
            try:
                fact_names(f.condition)
            except (ReferenceError, SyntaxError) as e:
                problems.append(f"{f.id}: {e}")
    return problems


def _check_reachability(model: Model, starts: list[Node], ends: list[Node]) -> list[str]:
    def closure(seeds: list[str], step: Any) -> set[str]:
        seen, todo = set(seeds), list(seeds)
        while todo:
            for nxt in step(todo.pop()):
                if nxt not in seen:
                    seen.add(nxt)
                    todo.append(nxt)
        return seen

    forward = closure([s.id for s in starts], lambda n: [f.target for f in model.outgoing(n)])
    backward = closure([e.id for e in ends], lambda n: [f.source for f in model.incoming(n)])
    return [
        f"{n}: cannot be reached from the start or cannot reach an end"
        for n in model.nodes
        if n not in forward or n not in backward
    ]


def _walk(model: Model, facts: dict[str, Any]) -> tuple[list[str], list[str]]:
    node = next(n for n in model.nodes.values() if n.kind == "startEvent")
    tasks: list[str] = []
    branches: list[str] = []
    for _ in range(len(model.nodes) + 1):
        if node.kind == "endEvent":
            return tasks, branches
        if node.kind == "task":
            tasks.append(node.id)
        out = model.outgoing(node.id)
        if len(out) > 1:
            taken = [f for f in out if f.condition and evaluate(f.condition, facts)]
            if len(taken) > 1:
                raise ReferenceError(f"{node.id}: more than one branch holds ({', '.join(f.id for f in taken)})")
            flow = taken[0] if taken else model.flows[node.default]
            branches.append(flow.id)
        else:
            flow = out[0]
        node = model.nodes[flow.target]
    raise ReferenceError("the walk does not reach an end event (loop?)")


def walk(model: Model, facts: dict[str, Any]) -> list[str]:
    """Tasks of the path that the facts of a case take, from the start to an end event."""
    return _walk(model, facts)[0]


def branches_taken(model: Model, facts: dict[str, Any]) -> list[str]:
    """Flows chosen at the decisions along that path."""
    return _walk(model, facts)[1]


# ---------- reference file ----------


def read_reference(process_dir: Path) -> tuple[Model, dict[str, Any]]:
    model = read_bpmn(process_dir / BPMN_FILE)
    reference = json.loads((process_dir / REFERENCE_FILE).read_text(encoding="utf-8"))
    if reference.get("format") != FORMAT:
        raise ReferenceError(f"{process_dir}: reference format {reference.get('format')!r}, expected {FORMAT!r}")
    return model, reference


def check_reference(model: Model, reference: dict[str, Any]) -> list[str]:
    """Problems of ``referencia.json`` against its diagram."""
    problems = []
    tasks = {t.id for t in model.tasks()}
    used = set().union(*(fact_names(f.condition) for f in model.flows.values() if f.condition))
    if used != set(reference["facts"]):
        problems.append(f"facts used {sorted(used)} != facts described {sorted(reference['facts'])}")
    for variant, path in reference["variants"].items():
        problems += [f"{variant}: task {t} does not exist" for t in path if t not in tasks]
    covered = {t for path in reference["variants"].values() for t in path}
    problems += [f"{t}: no variant goes through this task" for t in sorted(tasks - covered)]
    annotated = {(task, model.annotations[a]) for task, a in model.associations if a in model.annotations}
    for f in reference["frictions"]:
        if f["type"] not in FRICTION_TYPES:
            problems.append(f"{f['id']}: friction type {f['type']!r}")
        if f["task"] not in tasks:
            problems.append(f"{f['id']}: task {f['task']} does not exist")
        if not any(task == f["task"] and text.startswith("Fricción") for task, text in annotated):
            problems.append(f"{f['id']}: task {f['task']} has no friction annotation in the diagram")
        for v in f.get("variants", []):
            if f["task"] not in reference["variants"].get(v, []):
                problems.append(f"{f['id']}: variant {v} does not go through {f['task']}")
    return problems


def friction_variants(friction: dict[str, Any], reference: dict[str, Any]) -> list[str]:
    """Variants where a friction happens: those listed, or all whose path goes through its task."""
    return friction.get("variants") or [v for v, path in reference["variants"].items() if friction["task"] in path]


# ---------- facts of a case ----------


def _find(seed: dict[str, Any], collection: str, key: str, value: Any) -> dict[str, Any] | None:
    return next((r for r in seed[collection] if r[key] == value), None)


def _p1_facts(case: dict[str, Any], seed: dict[str, Any]) -> dict[str, Any]:
    request = case["request"]
    order = _find(seed, "purchase_orders", "id", request["purchase_order_id"])
    return {
        "purchase_order.found": order is not None,
        "purchase_order.amount": order["amount"] if order else None,
        "invoice.amount": request["amount"],
    }


def _p2_facts(case: dict[str, Any], seed: dict[str, Any]) -> dict[str, Any]:
    request = case["request"]
    customer = _find(seed, "customers", "id", request.get("customer_id"))
    new = request.get("new_customer") or {}
    articles = [(_find(seed, "articles", "code", line["code"]), line["quantity"]) for line in request["lines"]]
    return {
        "customer.found": customer is not None,
        "customer.outstanding": customer["outstanding"] if customer else 0,
        "customer.credit_limit": customer["credit_limit"] if customer else new["credit_limit"],
        "order.total": round(sum(a["price"] * qty for a, qty in articles), 2),
        "order.short_lines": sum(qty > a["stock"] for a, qty in articles),
    }


def _p4_facts(case: dict[str, Any], seed: dict[str, Any]) -> dict[str, Any]:
    request = case["request"]
    order = _find(seed, "sales_orders", "id", request["sales_order_id"])
    line = next(line for line in order["lines"] if line["code"] == request["code"])
    article = _find(seed, "articles", "code", request["code"])
    return {
        "claim.days_since_order": (date.fromisoformat(case["work_date"]) - date.fromisoformat(order["date"])).days,
        "claim.quantity": request["quantity"],
        "claim.refund": round(line["price"] * request["quantity"], 2),
        "article.stock": article["stock"],
    }


CASE_FACTS = {"p1-facturas": _p1_facts, "p2-pedidos": _p2_facts, "p4-reclamaciones": _p4_facts}


def case_facts(case: dict[str, Any], seed: dict[str, Any]) -> dict[str, Any]:
    """The facts the reference conditions use, as the data of the case gives them on screen."""
    return CASE_FACTS[case["process"]](case, seed)


def processes(processes_dir: Path = PROCESSES_DIR) -> list[Path]:
    return sorted(p.parent for p in processes_dir.glob(f"*/{BPMN_FILE}"))
