"""Replay traces of the benchmark cases (ADR-001, ADR-006).

A trace is the list of actions that ``codigo/spikes/snapprocess_smoke/replay.py`` performs in the
Sandbox. Positions are given as points of a 1280x720 screenshot of the maximized Sandbox window
(what ``act.py shot`` saves) and stored relative to that window, as the replayer expects.

How the points were measured (2026-12-07):

- Mini-ERP: Edge shows it maximized at 125 % in a 1536x713 CSS viewport whose top edge is at
  y = 46 in the screenshot. A CSS point (x, y) of the page is therefore the screenshot point
  (x * 5/6, 46 + y * 5/6). The points come from the elements' positions in that viewport.
- Thunderbird, Calc and the taskbar: read from screenshots. The taskbar order is fixed by
  ``arranque.ps1`` (Calc, Thunderbird, Edge, SnapProcess).

Usage (from the repository root): ``python -m snap2bpmn.bench.traces``
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from snap2bpmn.bench.cases import PROCESSES_DIR

WINDOW = (-9, -9, 1938, 1038)  # maximized Sandbox window in physical pixels (left, top, width, height)
SHOT_SCALE = 1.5  # 1280x720 screenshot -> 1920x1080 physical pixels

TASKBAR = {"calc": (733, 660), "thunderbird": (770, 660), "edge": (807, 660), "snapprocess": (843, 660)}

Action = dict[str, Any]


def rel(x: float, y: float) -> list[float]:
    left, top, width, height = WINDOW
    return [round((x * SHOT_SCALE - left) / width, 4), round((y * SHOT_SCALE - top) / height, 4)]


def click(x: float, y: float, note: str, expect: str | None = None, kind: str = "text") -> Action:
    """A click; ``expect`` is the text of the clicked element as it shows on screen (ADR-010).

    ``kind`` follows ScreenSpot-Pro: ``text`` when the element shows text, ``icon`` when it does not.
    ``cell`` is a spreadsheet cell, whose expected text is its reference (the name box shows it).
    """
    action: Action = {"op": "click", "rel": rel(x, y), "note": note}
    if expect is not None:
        action["expect"] = {"text": expect, "kind": kind}
    return action


def type_text(text: str) -> Action:
    return {"op": "type", "text": text, "think": False}


def key(name: str) -> Action:
    return {"op": "key", "key": name, "think": False}


def wait(seconds: float, note: str) -> Action:
    return {"op": "wait", "seconds": seconds, "note": note}


def open_email(subject: str) -> list[Action]:
    """Thunderbird with a fresh profile: the folder tree is collapsed and the case email is the only one."""
    return [
        click(*TASKBAR["thunderbird"], "taskbar: Thunderbird", "Thunderbird", "icon"),
        click(49, 118, "expand Carpetas locales (collapsed on a fresh profile)", "Carpetas locales"),
        click(136, 142, "Bandeja de entrada", "Bandeja de entrada"),
        click(480, 125, "the case email", subject),
        wait(4, "read the email"),
    ]


def calc_row(values: list[str], cell: tuple[float, float], row: int) -> list[Action]:
    """Type a row in the process spreadsheet, starting at the first empty cell of column A."""
    actions = [
        click(*TASKBAR["calc"], "taskbar: LibreOffice Calc", "LibreOffice Calc", "icon"),
        click(*cell, "first empty row, column A", f"A{row}", "cell"),
    ]
    for i, value in enumerate(values):
        actions += [type_text(value), key("tab" if i < len(values) - 1 else "enter")]
    return actions


ROW_3, ROW_4 = (62, 189), (62, 203)  # cell A3 and A4 in Calc

TRACES: dict[str, list[Action]] = {
    "p1-facturas/v3-incidencia": [
        *open_email("Factura TR-0982"),
        click(*TASKBAR["edge"], "taskbar: Edge (mini-ERP)", "Microsoft Edge", "icon"),
        click(100, 180, "menu: Pedidos de compra", "Pedidos de compra"),
        click(377, 228, "search box", "Buscar por número o proveedor"),
        type_text("PC-2026-0143"),
        key("enter"),
        click(279, 307, "PC-2026-0143 in the results", "PC-2026-0143"),
        click(335, 378, "Registrar factura de este pedido", "Registrar factura de este pedido"),
        click(397, 396, "Numero de factura", "Número de factura"),
        type_text("TR-0982"),
        click(306, 538, "Importe", "Importe (€)"),
        type_text("655,00"),
        click(569, 606, "Registrar incidencia (amount differs from the order)", "Registrar incidencia"),
        click(312, 378, "Responder al proveedor", "Responder al proveedor"),
        click(265, 315, "template: Discrepancia de importe", "Discrepancia de importe"),
        click(281, 585, "Enviar", "Enviar"),
        *calc_row(["2026-12-09", "TR-0982", "PC-2026-0143", "655,00", "Incidencia"], ROW_4, 4),
    ],
    "p2-pedidos/v3-entrega-parcial": [
        *open_email("Pedido de sillas"),
        click(*TASKBAR["edge"], "taskbar: Edge (mini-ERP)", "Microsoft Edge", "icon"),
        click(100, 273, "menu: Clientes", "Clientes"),
        click(377, 228, "search box", "Buscar por nombre o NIF"),
        type_text("Atlantico"),
        key("enter"),
        click(419, 307, "Construcciones Atlantico in the results", "Construcciones Atlántico"),
        click(284, 378, "Nuevo pedido", "Nuevo pedido"),
        click(306, 245, "Articulo (codigo)", "Artículo (código)"),
        type_text("A-103"),
        click(436, 245, "Cantidad", "Cantidad"),
        type_text("6"),
        click(558, 244, "Anadir linea", "Añadir línea"),
        click(980, 370, "Consultar stock", "Consultar stock"),
        wait(4, "stock query"),
        click(461, 460, "Confirmar entrega parcial (stock 4 < 6)", "Confirmar entrega parcial"),
        click(301, 436, "Responder al cliente", "Responder al cliente"),
        click(459, 315, "template: Entrega parcial", "Entrega parcial"),
        click(281, 585, "Enviar", "Enviar"),
        *calc_row(["2026-12-09", "PV-2026-0316", "C01", "894,00", "Entrega parcial"], ROW_4, 4),
    ],
    "p4-reclamaciones/v2-reembolso": [
        *open_email("Destructora averiada"),
        click(*TASKBAR["edge"], "taskbar: Edge (mini-ERP)", "Microsoft Edge", "icon"),
        click(100, 305, "menu: Pedidos de cliente", "Pedidos de cliente"),
        click(377, 228, "search box", "Buscar por número o cliente"),
        type_text("Tambre"),
        key("enter"),
        click(279, 307, "PV-2026-0305 in the results", "PV-2026-0305"),
        click(305, 436, "Registrar reclamacion", "Registrar reclamación"),
        click(308, 576, "Consultar stock", "Consultar stock"),
        wait(4, "stock query"),
        click(401, 626, "Reembolso (no stock, 119 EUR)", "Reembolso"),
        click(301, 429, "Responder al cliente", "Responder al cliente"),
        click(461, 315, "template: Reembolso", "Reembolso"),
        click(281, 585, "Enviar", "Enviar"),
        *calc_row(["2026-12-09", "RC-0022", "PV-2026-0305", "Reembolso", "119,00"], ROW_3, 3),
    ],
}


def trace_path(case: str, processes_dir: Path = PROCESSES_DIR) -> Path:
    process, variant = case.split("/")
    return processes_dir / process / "trazas" / f"{variant}.json"


def full_trace(actions: list[Action]) -> list[Action]:
    return [{"op": "focus", "window": ["Windows Sandbox"], "think": False}, *actions, wait(1, "end")]


def dumps(trace: list[Action]) -> str:
    return "[\n" + ",\n".join("  " + json.dumps(a, ensure_ascii=False) for a in trace) + "\n]\n"


def main() -> None:
    for case, actions in TRACES.items():
        path = trace_path(case)
        path.parent.mkdir(parents=True, exist_ok=True)
        trace = full_trace(actions)
        path.write_text(dumps(trace), encoding="utf-8", newline="\n")
        print(f"{path} ({len(trace)} actions)")


if __name__ == "__main__":
    main()
