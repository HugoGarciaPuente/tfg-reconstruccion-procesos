"""Accuracy, time and cost of the screen readers of ADR-010 on the recorded benchmark sessions.

The readers get only the screenshot and the click point. The reference comes from the replayer
(``acciones.jsonl`` says which trace operation produced each input) and the trace:

- **Element clicked:** the ``expect`` text of each click in the trace, of kind ``text``, ``icon``
  (taskbar) or ``cell`` (a spreadsheet cell, by its reference). Scored exact (``norm``, without
  the one-letter icon tokens the OCR adds) and by character similarity, 1 − normalised edit
  distance [cui2025paddleocr3]. For anchored readers, also whether the expected text was among
  the OCR candidates: if it was not, choosing could not find it.
- **Values on screen:** each typed value should show in the next screenshot, in a field or a
  table cell. Numbers and dates count as equal by value (``655`` = ``655,00``); a value cut by
  its column (``PC-2026-014``) counts as partial.
- **Tables:** after the taskbar click on Calc, the screenshots show the process spreadsheet
  (``proceso.json``), plus the typed row once it has been typed. Scored as table found,
  headers found and cells found in their row and column [smock2022pubtables].
- **Cost:** seconds per screenshot, tokens, errors and, for models, the video memory in use.

Usage: ``python -m snap2bpmn.bench.reading --reader ocr vlm-4b -o banco/resultados/<folder>``;
``--rescore`` scores the saved readings again, without reading the screenshots again;
``--summary`` merges the ``resultados-<reader>.json`` files of the folder into ``resultados.json``.
"""

from __future__ import annotations

import argparse
import json
import re
import urllib.request
from datetime import date
from pathlib import Path
from typing import Any

from snap2bpmn.ingest import load_session
from snap2bpmn.preparation import build_timeline
from snap2bpmn.reading import READERS, make_reader, read_session
from snap2bpmn.reading.core import norm, similarity

ROOT = Path(__file__).resolve().parents[4]
SESSIONS = ROOT / "banco" / "sesiones"
PROCESSES = ROOT / "banco" / "procesos"
CLICK_OPS = {"click", "double_click", "right_click"}
CALC = "LibreOffice Calc"  # expected text of the taskbar click that brings the spreadsheet up
HEADER_MATCH = 0.6  # a read header at least this similar to an expected one is its column
CANDIDATE_HIT = 0.9  # an OCR candidate at least this similar to the expected text contains it
PARTIAL = 0.6  # a cut value must keep at least this share of the expected text


# ---------------------------------------------------------------- reference


def _clean(text: str) -> str:
    """OCR text without the one-character tokens that icons become at its start (``e Bandeja``)."""
    words = norm(text).split()
    while len(words) > 1 and len(words[0]) == 1:
        words.pop(0)
    return " ".join(words)


def _trace_of(session_dir: Path) -> Path | None:
    meta = session_dir / "replay-meta.json"
    if not meta.is_file():
        return None
    name = json.loads(meta.read_text(encoding="utf-8"))["trace"]
    found = sorted(PROCESSES.glob(f"*/trazas/{name}"))
    return found[0] if found else None


def bench_sessions() -> list[Path]:
    """Recorded sessions replayed from a trace of a benchmark process."""
    return sorted(d for d in SESSIONS.iterdir() if d.is_dir() and (d / "grabacion.zip").is_file() and _trace_of(d))


def _display(value: Any) -> str:
    """A spreadsheet value as Calc shows it by default (``310.0`` -> ``310``)."""
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


def reference(session_dir: Path) -> dict[str, Any]:
    """Expected element of each click, typed values and spreadsheet of a recorded session."""
    trace = _trace_of(session_dir)
    if trace is None:
        raise ValueError(f"{session_dir} was not replayed from a benchmark trace")
    ops = json.loads(trace.read_text(encoding="utf-8"))
    actions = [json.loads(line) for line in (session_dir / "acciones.jsonl").read_text(encoding="utf-8").splitlines()]
    done = [ops[a["i"] - 1] for a in actions]
    clicks = [
        op.get("expect") or {"text": "", "kind": "text"}
        for op, a in zip(done, actions, strict=True)
        if a["op"] in CLICK_OPS
    ]
    cell = next((i for i, op in enumerate(done) if (op.get("expect") or {}).get("kind") == "cell"), None)
    row = [op["text"] for op in done[cell:] if op["op"] == "type"] if cell is not None else []
    sheet = json.loads((trace.parent.parent / "proceso.json").read_text(encoding="utf-8"))["sheet"]
    return {
        "clicks": clicks,
        "typed": [op["text"] for op in done if op["op"] == "type"],
        "sheet": {"headers": sheet["columns"], "rows": [[_display(v) for v in r] for r in sheet["rows"]]},
        "typed_row": row,
    }


# ---------------------------------------------------------------- matching values


def _number(text: str) -> float | None:
    t = re.sub(r"[€\s]", "", text)
    if not re.fullmatch(r"-?\d{1,3}(\.\d{3})*(,\d+)?|-?\d+(,\d+)?|-?\d+\.\d+", t):
        return None
    if "," in t:
        t = t.replace(".", "").replace(",", ".")
    try:
        return float(t)
    except ValueError:
        return None


def _date(text: str) -> date | None:
    t = text.strip()
    for pattern, order in ((r"(\d{4})-(\d{2})-(\d{2})", "ymd"), (r"(\d{2})/(\d{2})/(\d{4})", "dmy")):
        if m := re.fullmatch(pattern, t):
            parts = dict(zip(order, map(int, m.groups()), strict=True))
            try:
                return date(parts["y"], parts["m"], parts["d"])
            except ValueError:
                return None
    return None


def value_match(got: str | None, expected: str) -> str | None:
    """``exact``, ``equivalent`` (same number or date), ``partial`` (cut) or None."""
    if not got:
        return None
    if norm(got) == norm(expected):
        return "exact"
    n, e = _number(got), _number(expected)
    if n is not None and e is not None and abs(n - e) < 0.005:
        return "equivalent"
    d, f = _date(got), _date(expected)
    if d is not None and d == f:
        return "equivalent"
    cut = norm(got).rstrip("▸…>.")
    if len(cut) >= 4 and norm(expected).startswith(cut) and len(cut) >= PARTIAL * len(norm(expected)):
        return "partial"
    return None


def _found(reading: dict[str, Any], expected: str) -> str | None:
    texts = [f["value"] for f in reading.get("fields", [])]
    texts += [c for t in reading.get("tables", []) for r in t["rows"] for c in r]
    levels = [value_match(t, expected) for t in texts]
    for level in ("exact", "equivalent", "partial"):
        if level in levels:
            return level
    return None


# ---------------------------------------------------------------- scoring


def score_table(tables: list[dict[str, Any]], expected: dict[str, Any]) -> dict[str, Any]:
    """Best match of the read tables with the expected one: headers and cells in their place."""
    best: dict[str, Any] | None = None
    for t in tables:
        columns = []
        for h in expected["headers"]:
            sims = [similarity(r, h) for r in t["headers"]]
            k = max(range(len(sims)), key=lambda i: sims[i], default=None)
            columns.append(k if k is not None and sims[k] >= HEADER_MATCH else None)
        used: set[int] = set()
        cells = []
        for row in expected["rows"]:

            def found(r: list[str], row: list[str] = row, columns: list[int | None] = columns) -> list[str | None]:
                return [
                    value_match(r[k], v) if k is not None and k < len(r) else None
                    for k, v in zip(columns, row, strict=True)
                ]

            options = [(i, found(r)) for i, r in enumerate(t["rows"]) if i not in used]
            i, levels = max(
                options, key=lambda o: sum(lv in ("exact", "equivalent") for lv in o[1]), default=(None, None)
            )
            if i is not None:
                used.add(i)
            for j, v in enumerate(row):
                got = (
                    t["rows"][i][columns[j]]
                    if i is not None and columns[j] is not None and columns[j] < len(t["rows"][i])
                    else ""
                )
                cells.append(
                    {
                        "expected": v,
                        "got": got,
                        "level": levels[j] if levels else None,
                        "similarity": round(similarity(got, v), 3),
                    }
                )
        result = {
            "headers": sum(c is not None for c in columns),
            "cells": len(cells),
            "exact": sum(c["level"] in ("exact", "equivalent") for c in cells),
            "partial": sum(c["level"] == "partial" for c in cells),
            "similarity": round(sum(c["similarity"] for c in cells) / len(cells), 3) if cells else 0.0,
            "detail": cells,
        }
        if best is None or (result["exact"], result["headers"]) > (best["exact"], best["headers"]):
            best = result
    n = sum(len(r) for r in expected["rows"])
    return best or {"headers": 0, "cells": n, "exact": 0, "partial": 0, "similarity": 0.0, "detail": []}


def score(timeline: dict[str, Any], reading: dict[str, Any], ref: dict[str, Any]) -> dict[str, Any]:
    """Accuracy of one reader on one session."""
    by_seq = {r["seq"]: r for r in reading["readings"]}
    events = [e for e in timeline["events"] if not e["noise"]]
    clicks = [e for e in events if e["kind"] == "click"]
    typing = [e for e in events if e["kind"] == "typing"]
    if len(clicks) != len(ref["clicks"]) or len(typing) != len(ref["typed"]):
        raise ValueError(
            f"timeline has {len(clicks)} clicks and {len(typing)} typing events, "
            f"reference {len(ref['clicks'])} and {len(ref['typed'])}"
        )

    targets = []
    for e, expect in zip(clicks, ref["clicks"], strict=True):
        r = by_seq.get(e["seq"]) or {}
        got = (r.get("target") or {}).get("text") or ""
        item = {
            "seq": e["seq"],
            "kind": expect["kind"],
            "expected": expect["text"],
            "got": got,
            "exact": bool(got) and norm(_clean(got)) == norm(expect["text"]),
            "similarity": round(similarity(_clean(got), expect["text"]), 3),
        }
        if "choice" in (r.get("target") or {}):
            item["choice"] = r["target"]["choice"]
            item["in_candidates"] = any(
                similarity(_clean(c), expect["text"]) >= CANDIDATE_HIT for c in r.get("candidates", [])
            )
        targets.append(item)

    shots = sorted(by_seq)
    values = []
    for e, expected in zip(typing, ref["typed"], strict=True):
        after = next((s for s in shots if s > e["seq"]), None)
        values.append(
            {
                "seq": e["seq"],
                "screenshot": after,
                "expected": expected,
                "found": _found(by_seq[after], expected) if after else None,
            }
        )

    tables = []
    calc = next((e["seq"] for e, x in zip(clicks, ref["clicks"], strict=True) if x["text"] == CALC), None)
    calc_typing = [e["seq"] for e in typing if e["app"] == "soffice.bin"]
    for s in shots:
        if calc is None or s <= calc:  # the taskbar click's own screenshot still shows the app before
            continue
        expected = ref["sheet"]
        if calc_typing and s > calc_typing[-1] and ref["typed_row"]:
            expected = {**expected, "rows": [*expected["rows"], ref["typed_row"]]}
        tables.append({"seq": s, "rows": len(expected["rows"]), **score_table(by_seq[s].get("tables", []), expected)})

    stats = reading["stats"]
    return {
        "targets": targets,
        "values": values,
        "tables": tables,
        "screenshots": stats["screenshots"],
        "errors": stats["errors"],
        "seconds": stats["seconds"],
        "prompt_tokens": stats["prompt_tokens"],
        "output_tokens": stats["output_tokens"],
    }


def summarize(sessions: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """Totals of one reader over its sessions."""
    targets = [t for s in sessions.values() for t in s["targets"]]
    values = [v for s in sessions.values() for v in s["values"]]
    tables = [t for s in sessions.values() for t in s["tables"]]
    by_kind = {}
    for kind in ("text", "icon", "cell"):
        ts = [t for t in targets if t["kind"] == kind]
        if ts:
            by_kind[kind] = {
                "total": len(ts),
                "exact": sum(t["exact"] for t in ts),
                "similarity": round(sum(t["similarity"] for t in ts) / len(ts), 3),
            }
    summary: dict[str, Any] = {
        "targets": {
            "total": len(targets),
            "exact": sum(t["exact"] for t in targets),
            "similarity": round(sum(t["similarity"] for t in targets) / len(targets), 3) if targets else None,
            "by_kind": by_kind,
        },
        "values": {
            "total": len(values),
            "exact_or_equivalent": sum(v["found"] in ("exact", "equivalent") for v in values),
            "partial": sum(v["found"] == "partial" for v in values),
        },
        "tables": {
            "screenshots": len(tables),
            "found": sum(t["headers"] > 0 for t in tables),
            "cells": sum(t["cells"] for t in tables),
            "exact_or_equivalent": sum(t["exact"] for t in tables),
            "partial": sum(t["partial"] for t in tables),
            "similarity": round(sum(t["similarity"] for t in tables) / len(tables), 3) if tables else None,
        },
    }
    anchored = [t for t in targets if "choice" in t]
    if anchored:
        summary["targets"]["in_candidates"] = sum(t["in_candidates"] for t in anchored)
        summary["targets"]["free_text"] = sum(t["choice"] == 0 for t in anchored)
    shots = sum(s["screenshots"] for s in sessions.values())
    seconds = round(sum(s["seconds"] for s in sessions.values()), 3)
    summary["cost"] = {
        "screenshots": shots,
        "errors": sum(s["errors"] for s in sessions.values()),
        "seconds": seconds,
        "seconds_per_screenshot": round(seconds / shots, 3) if shots else None,
        "slowest_screenshot": max((r for s in sessions.values() for r in s.get("seconds_each", [])), default=None),
        "prompt_tokens": sum(s["prompt_tokens"] for s in sessions.values()),
        "output_tokens": sum(s["output_tokens"] for s in sessions.values()),
    }
    return summary


def video_memory(model: str, url: str = "http://localhost:11434") -> dict[str, int] | None:
    """Size of ``model`` loaded in Ollama and how much of it is in video memory."""
    try:
        with urllib.request.urlopen(f"{url}/api/ps", timeout=10) as r:
            loaded = json.load(r)["models"]
    except OSError:
        return None
    names = {model, f"{model}:latest"} if ":" not in model else {model}
    m = next((m for m in loaded if m["name"] in names), None)
    return {"size": m["size"], "size_vram": m["size_vram"]} if m else None


def unload_model(model: str, url: str = "http://localhost:11434") -> None:
    """Release ``model`` from Ollama memory so the next reader gets a clean GPU."""
    req = urllib.request.Request(
        f"{url}/api/generate",
        json.dumps({"model": model, "keep_alive": 0}).encode(),
        {"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=15):
            pass
    except OSError:
        pass


def run(name: str, out: Path, rescore: bool = False) -> dict[str, Any]:
    """Read every benchmark session with reader ``name`` (or load its saved readings) and score it."""
    reader = make_reader(name)
    memory = None
    if rescore:
        memory = json.loads((out / f"resultados-{name}.json").read_text(encoding="utf-8"))["summary"]["cost"]
        memory = memory.get("video_memory")
    sessions = {}
    for folder in bench_sessions():
        session = load_session(folder / "grabacion.zip")
        timeline = build_timeline(session)
        saved = out / f"{folder.name}.{name}.json"
        if rescore:
            reading = json.loads(saved.read_text(encoding="utf-8"))
        else:
            reading = read_session(session, timeline, reader)
            saved.write_text(json.dumps(reading, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
        result = score(timeline, reading, reference(folder))
        result["seconds_each"] = [r["seconds"] for r in reading["readings"]]
        sessions[folder.name] = result
        print(f"{folder.name} {name}: {reading['stats']}", flush=True)
    described = reader.describe()
    result = {"reader": described, "summary": summarize(sessions), "sessions": sessions}
    if "model" in described:
        result["summary"]["cost"]["video_memory"] = memory if rescore else video_memory(described["model"])
        if not rescore:
            unload_model(described["model"])
    (out / f"resultados-{name}.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n"
    )
    return result


def merge(out: Path) -> Path:
    results = {}
    for name in READERS:
        path = out / f"resultados-{name}.json"
        if path.is_file():
            data = json.loads(path.read_text(encoding="utf-8"))
            results[name] = {"reader": data["reader"], "summary": data["summary"]}
    path = out / "resultados.json"
    path.write_text(json.dumps(results, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    return path


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Score the screen readers of ADR-010 on the benchmark sessions.")
    parser.add_argument("--reader", nargs="+", choices=READERS, default=[])
    parser.add_argument("--rescore", action="store_true", help="score the saved readings again instead of reading")
    parser.add_argument("--summary", action="store_true", help="merge the results of every reader in the folder")
    parser.add_argument("-o", "--out", type=Path, required=True, help="results folder")
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    for name in args.reader:
        s = run(name, args.out, args.rescore)["summary"]
        print(f"{name}: {json.dumps(s, ensure_ascii=False)}", flush=True)
    if args.summary:
        print(merge(args.out))


if __name__ == "__main__":
    main()
