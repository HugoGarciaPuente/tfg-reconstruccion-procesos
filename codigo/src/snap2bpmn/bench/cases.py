"""Benchmark cases: from a case file to what the Sandbox needs to record it (ADR-006).

A case is one run of a process variant (``banco/procesos/<process>/datos/<variant>.json``).
It adds to the shared master data (``banco/procesos/erp-base.json``) the records it needs
and the emails that start it. Building a case writes:

- ``datos.js``: the mini-ERP data, loaded by ``codigo/minierp/index.html`` with a script tag
  (``file://`` pages cannot fetch JSON);
- ``Inbox``: the emails as a Thunderbird "Local Folders" mailbox (mbox);
- the process spreadsheet as a flat ODS file, which LibreOffice Calc opens directly;
- ``caso.json``: the case as built, to label the session in the manifest.
"""

from __future__ import annotations

import argparse
import json
import mailbox
from copy import deepcopy
from datetime import datetime
from email.message import EmailMessage
from email.utils import format_datetime, formataddr
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

PROCESSES_DIR = Path(__file__).resolve().parents[4] / "banco" / "procesos"
BASE_FILE = "erp-base.json"
PROCESS_FILE = "proceso.json"

# Collections of the mini-ERP data and the field that identifies each record
KEYS = {
    "suppliers": "id",
    "customers": "id",
    "articles": "code",
    "purchase_orders": "id",
    "sales_orders": "id",
    "supplier_invoices": "id",
    "claims": "id",
    "templates": "id",
}


class CaseError(Exception):
    """The case or the master data is inconsistent."""


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def merge(base: dict[str, Any], changes: dict[str, Any]) -> dict[str, Any]:
    """Master data with the case's changes: a record with the same key replaces the base one."""
    data = deepcopy(base)
    for collection, records in changes.items():
        if collection == "settings":
            data["settings"] = {**data.get("settings", {}), **records}
            continue
        if collection not in KEYS:
            raise CaseError(f"unknown collection {collection!r}")
        key = KEYS[collection]
        current = {r[key]: r for r in data.get(collection, [])}
        for record in records:
            current[record[key]] = record
        data[collection] = list(current.values())
    return data


def check_references(data: dict[str, Any]) -> None:
    """Every record points to records that exist (the data must make sense on screen)."""
    ids = {c: {r[k] for r in data.get(c, [])} for c, k in KEYS.items()}
    refs = [
        ("purchase_orders", "supplier_id", "suppliers"),
        ("sales_orders", "customer_id", "customers"),
        ("supplier_invoices", "supplier_id", "suppliers"),
        ("supplier_invoices", "purchase_order_id", "purchase_orders"),
        ("claims", "sales_order_id", "sales_orders"),
    ]
    errors = [
        f"{c} {r[KEYS[c]]}: {field} {r[field]} does not exist"
        for c, field, target in refs
        for r in data.get(c, [])
        if r[field] not in ids[target]
    ]
    errors += [
        f"sales_orders {o['id']}: article {line['code']} does not exist"
        for o in data.get("sales_orders", [])
        for line in o["lines"]
        if line["code"] not in ids["articles"]
    ]
    if errors:
        raise CaseError("; ".join(errors))


def build_seed(case: dict[str, Any], base: dict[str, Any]) -> dict[str, Any]:
    """The mini-ERP data for one case."""
    data = merge(base, case.get("erp", {}))
    check_references(data)
    return {
        "case_id": f"{case['process']}/{case['variant']}",
        "work_date": case["work_date"],
        **data,
    }


def datos_js(seed: dict[str, Any]) -> str:
    return "window.MINIERP_SEED = " + json.dumps(seed, ensure_ascii=False, indent=1) + ";\n"


def write_mbox(emails: list[dict[str, str]], company: dict[str, str], path: Path) -> None:
    """Thunderbird reads a Local Folders mailbox as plain mbox."""
    path.unlink(missing_ok=True)
    box = mailbox.mbox(path, create=True)
    try:
        for i, e in enumerate(emails, start=1):
            date = datetime.fromisoformat(e["date"])
            msg = EmailMessage()
            msg["From"] = formataddr((e["from_name"], e["from"]))
            msg["To"] = formataddr(("Administración", company["email"]))
            msg["Subject"] = e["subject"]
            msg["Date"] = format_datetime(date)
            msg["Message-ID"] = f"<caso-{i}-{date:%Y%m%d%H%M}@{e['from'].split('@')[1]}>"
            msg.set_content(e["body"], cte="8bit")
            entry = mailbox.mboxMessage(msg)
            entry.set_from("-", date.timetuple())
            box.add(entry)
        box.flush()
    finally:
        box.close()


def _cell(value: Any) -> str:
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        shown = f"{value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        return (
            f'<table:table-cell office:value-type="float" office:value="{value}">'
            f"<text:p>{shown}</text:p></table:table-cell>"
        )
    return f'<table:table-cell office:value-type="string"><text:p>{escape(str(value))}</text:p></table:table-cell>'


def sheet_fods(sheet: dict[str, Any]) -> str:
    """A one-sheet flat ODS document (plain XML) with the header and the rows."""
    rows = [sheet["columns"], *sheet["rows"]]
    body = "\n".join("<table:table-row>" + "".join(_cell(v) for v in row) + "</table:table-row>" for row in rows)
    columns = f'<table:table-column table:number-columns-repeated="{len(sheet["columns"])}"/>'
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<office:document xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0"
 xmlns:table="urn:oasis:names:tc:opendocument:xmlns:table:1.0"
 xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0"
 office:version="1.3" office:mimetype="application/vnd.oasis.opendocument.spreadsheet">
<office:body><office:spreadsheet>
<table:table table:name="{escape(sheet["name"])}">
{columns}
{body}
</table:table>
</office:spreadsheet></office:body>
</office:document>
"""


def build_case(case_path: Path, out_dir: Path, processes_dir: Path = PROCESSES_DIR) -> dict[str, Any]:
    """Write everything the Sandbox needs to record the case into ``out_dir``."""
    case = read_json(case_path)
    base = read_json(processes_dir / BASE_FILE)
    process = read_json(processes_dir / case["process"] / PROCESS_FILE)
    seed = build_seed(case, base)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "datos.js").write_text(datos_js(seed), encoding="utf-8", newline="\n")
    write_mbox(case["emails"], base["company"], out_dir / "Inbox")
    (out_dir / process["sheet"]["file"]).write_text(sheet_fods(process["sheet"]), encoding="utf-8", newline="\n")
    built = {**case, "case_id": seed["case_id"], "sheet": process["sheet"]["file"]}
    (out_dir / "caso.json").write_text(json.dumps(built, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return built


def all_cases(processes_dir: Path = PROCESSES_DIR) -> list[Path]:
    return sorted(processes_dir.glob("*/datos/*.json"))


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Build a benchmark case for the Sandbox.")
    parser.add_argument("case", type=Path, help="banco/procesos/<process>/datos/<variant>.json")
    parser.add_argument("out", type=Path, help="output folder (mapped into the Sandbox)")
    args = parser.parse_args(argv)
    built = build_case(args.case, args.out)
    print(f"{built['case_id']} -> {args.out} ({built['sheet']})")


if __name__ == "__main__":
    main()
