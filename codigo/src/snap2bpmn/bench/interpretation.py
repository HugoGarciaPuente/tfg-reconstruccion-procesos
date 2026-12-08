"""Accuracy, time and cost of the phase 3 interpreters on the recorded benchmark sessions (ADR-009).

The reference comes from the replayer: ``acciones.jsonl`` says which trace operation produced
each input (``i``, 1-based) and the trace holds what was typed and a note on what was clicked.
The timeline has one event per replayed input (``test_timeline_recorded``), so typing events
and clicks are paired with the reference in order.

- **Typed values:** exact (as typed) and loose (``norm``: case, accents and spaces aside).
- **Element clicked:** its text and the core of the trace's note (after ``menu:``, ``template:``...
  and before a parenthesis) contain one another. The notes are short hand-written descriptions
  ("search box", "the case email"), so this is indicative: the mismatches are listed for review.

Usage: ``python -m snap2bpmn.bench.interpretation --interpreter ocr vlm -o banco/resultados/<folder>``
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from snap2bpmn.ingest import load_session
from snap2bpmn.interpretation.core import interpret, norm, write_interpretation
from snap2bpmn.preparation import build_timeline

ROOT = Path(__file__).resolve().parents[4]
SESSIONS = ROOT / "banco" / "sesiones"
PROCESSES = ROOT / "banco" / "procesos"
CLICK_OPS = {"click", "double_click", "right_click"}


def _core(note: str) -> str:
    return norm(note.split(" (")[0].split(": ")[-1])


def _clean(text: str) -> str:
    """OCR text without the one-character tokens that icons become at its start (``e Bandeja``)."""
    words = norm(text).split()
    while len(words) > 1 and len(words[0]) == 1:
        words.pop(0)
    return " ".join(words)


def target_matches(text: str, note: str) -> bool:
    got, core = _clean(text), _core(note)
    return bool(got) and bool(core) and (got in core or core in got)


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


def reference(session_dir: Path) -> dict[str, list[str]]:
    """What was typed and the note of each click, in the order they were replayed."""
    trace = _trace_of(session_dir)
    if trace is None:
        raise ValueError(f"{session_dir} was not replayed from a benchmark trace")
    ops = json.loads(trace.read_text(encoding="utf-8"))
    actions = [json.loads(line) for line in (session_dir / "acciones.jsonl").read_text(encoding="utf-8").splitlines()]
    return {
        "typed": [ops[a["i"] - 1]["text"] for a in actions if a["op"] == "type"],
        "clicks": [ops[a["i"] - 1].get("note", "") for a in actions if a["op"] in CLICK_OPS],
    }


def score(timeline: dict[str, Any], interpretation: dict[str, Any], ref: dict[str, list[str]]) -> dict[str, Any]:
    """Accuracy of one interpretation against the reference of its session."""
    by_seq = {a["seq"]: a for a in interpretation["events"]}
    events = [e for e in timeline["events"] if not e["noise"]]
    typing = [e for e in events if e["kind"] == "typing"]
    clicks = [e for e in events if e["kind"] == "click"]
    if len(typing) != len(ref["typed"]) or len(clicks) != len(ref["clicks"]):
        raise ValueError(
            f"timeline has {len(typing)} typing events and {len(clicks)} clicks, "
            f"reference {len(ref['typed'])} and {len(ref['clicks'])}"
        )
    typed = []
    for e, expected in zip(typing, ref["typed"], strict=True):
        got = (by_seq.get(e["seq"]) or {}).get("typed", {}).get("value")
        typed.append(
            {
                "seq": e["seq"],
                "app": e["app"],
                "expected": expected,
                "got": got,
                "exact": got is not None and got.strip() == expected,
                "loose": got is not None and norm(got) == norm(expected),
            }
        )
    targets = []
    for e, note in zip(clicks, ref["clicks"], strict=True):
        target = (by_seq.get(e["seq"]) or {}).get("target") or {}
        text = target.get("text") or ""
        targets.append(
            {"seq": e["seq"], "app": e["app"], "note": note, "got": text, "match": target_matches(text, note)}
        )
    stats = interpretation["stats"]
    return {
        "typed": {
            "total": len(typed),
            "exact": sum(t["exact"] for t in typed),
            "loose": sum(t["loose"] for t in typed),
        },
        "targets": {
            "total": len(targets),
            "match": sum(t["match"] for t in targets),
            "empty": sum(not t["got"] for t in targets),
        },
        "screenshots": stats["screenshots"],
        "errors": stats.get("errors", 0),
        "seconds": stats["seconds"],
        "seconds_per_screenshot": round(stats["seconds"] / stats["screenshots"], 3) if stats["screenshots"] else None,
        "prompt_tokens": stats["prompt_tokens"],
        "output_tokens": stats["output_tokens"],
        "detail": {"typed": typed, "targets": targets},
    }


def main(argv: list[str] | None = None) -> None:
    from snap2bpmn.interpretation.__main__ import make_interpreter

    parser = argparse.ArgumentParser(description="Score the phase 3 interpreters on the benchmark sessions.")
    parser.add_argument("--interpreter", nargs="+", choices=["ocr", "vlm"], default=["ocr"])
    parser.add_argument("--model", help="model of the vlm interpreter")
    parser.add_argument("--width", type=int, help="image width sent to the vlm interpreter")
    parser.add_argument("-o", "--out", type=Path, required=True, help="results folder")
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    results = {"sessions": {}, "interpreters": {}}
    for name in args.interpreter:
        interpreter = make_interpreter(name, args.model, args.width)
        results["interpreters"][name] = interpreter.describe()
        for folder in bench_sessions():
            session = load_session(folder / "grabacion.zip")
            timeline = build_timeline(session)
            interpretation = interpret(session, timeline, interpreter)
            write_interpretation(interpretation, args.out / f"{folder.name}.{name}.json")
            result = score(timeline, interpretation, reference(folder))
            results["sessions"].setdefault(folder.name, {})[name] = result
            t, c = result["typed"], result["targets"]
            print(
                f"{folder.name} {name}: typed {t['exact']}/{t['total']} exact, {t['loose']} loose; "
                f"targets {c['match']}/{c['total']}; errors {result['errors']}; {result['seconds']} s"
            )
    path = args.out / "resultados.json"
    path.write_text(json.dumps(results, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(path)


if __name__ == "__main__":
    main()
