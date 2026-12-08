"""Accuracy, time and cost of phase 3 (ADR-011) on the recorded benchmark sessions.

Phase 3 reads each click's screenshot with ``vlm-4b`` and deduces what was typed by comparing
the screenshots around each typing. Its clicks are scored like the readers of ADR-010
(``snap2bpmn.bench.reading``: element clicked, values on screen, tables and cost); what it adds
is the typed value of each typing event, scored against the text of the trace as ``exact``,
``equivalent`` (same number or date) or ``partial`` (cut), per application.

Usage: ``python -m snap2bpmn.bench.interpretation -o banco/resultados/<folder>``; ``--rescore``
scores the saved interpretations again, without reading the screenshots again.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from snap2bpmn.bench.reading import bench_sessions, reference, score, summarize, value_match, video_memory
from snap2bpmn.ingest import load_session
from snap2bpmn.interpretation.core import interpret, read_interpretation, write_interpretation
from snap2bpmn.preparation import build_timeline


def as_reading(interpretation: dict[str, Any]) -> dict[str, Any]:
    """The click annotations of an interpretation in the shape the reader scoring takes."""
    clicks = [a for a in interpretation["events"] if a["kind"] == "click"]
    return {"readings": clicks, "stats": interpretation["stats"]}


def score_typed(timeline: dict[str, Any], interpretation: dict[str, Any], ref: dict[str, Any]) -> list[dict]:
    """Deduced value of each typing event against the text typed by the replayer."""
    by_seq = {a["seq"]: a for a in interpretation["events"]}
    typing = [e for e in timeline["events"] if not e["noise"] and e["kind"] == "typing"]
    if len(typing) != len(ref["typed"]):
        raise ValueError(f"timeline has {len(typing)} typing events, reference {len(ref['typed'])}")
    typed = []
    for e, expected in zip(typing, ref["typed"], strict=True):
        got = ((by_seq.get(e["seq"]) or {}).get("typed") or {}).get("value")
        typed.append(
            {"seq": e["seq"], "app": e["app"], "expected": expected, "got": got, "found": value_match(got, expected)}
        )
    return typed


def summarize_typed(typed: list[dict[str, Any]]) -> dict[str, Any]:
    def count(items: list[dict[str, Any]]) -> dict[str, int]:
        return {
            "total": len(items),
            "exact_or_equivalent": sum(t["found"] in ("exact", "equivalent") for t in items),
            "partial": sum(t["found"] == "partial" for t in items),
            "none": sum(t["got"] is None for t in items),
        }

    apps = sorted({t["app"] for t in typed})
    return {**count(typed), "by_app": {app: count([t for t in typed if t["app"] == app]) for app in apps}}


def run(out: Path, rescore: bool = False) -> dict[str, Any]:
    out.mkdir(parents=True, exist_ok=True)
    sessions, typed_all, reader = {}, [], None
    for folder in bench_sessions():
        session = load_session(folder / "grabacion.zip")
        timeline = build_timeline(session)
        path = out / f"{folder.name}.json"
        if rescore:
            interpretation = read_interpretation(path)
        else:
            interpretation = interpret(session, timeline)
            write_interpretation(interpretation, path)
        reader = interpretation["reader"]
        ref = reference(folder)
        result = score(timeline, as_reading(interpretation), ref)
        result["seconds_each"] = [a["seconds"] for a in interpretation["events"] if a["kind"] == "click"]
        result["typed"] = score_typed(timeline, interpretation, ref)
        typed_all += result["typed"]
        sessions[folder.name] = result
        t = summarize_typed(result["typed"])
        print(f"{folder.name}: typed {t['exact_or_equivalent']}/{t['total']}; {interpretation['stats']}", flush=True)
    summary = {**summarize(sessions), "typed": summarize_typed(typed_all)}
    previous = out / "resultados.json"
    if rescore and previous.is_file():
        summary["cost"]["video_memory"] = json.loads(previous.read_text(encoding="utf-8"))["summary"]["cost"].get(
            "video_memory"
        )
    elif reader:
        summary["cost"]["video_memory"] = video_memory(reader["model"])
    result = {"reader": reader, "summary": summary, "sessions": sessions}
    previous.write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    return result


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Score phase 3 on the benchmark sessions.")
    parser.add_argument("--rescore", action="store_true", help="score the saved interpretations again")
    parser.add_argument("-o", "--out", type=Path, required=True, help="results folder")
    args = parser.parse_args(argv)
    result = run(args.out, args.rescore)
    print(json.dumps(result["summary"], ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
