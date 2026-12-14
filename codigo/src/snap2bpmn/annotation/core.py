"""Manual annotation of a session: the ground truth the benchmark scores against (ADR-013, ADR-014).

An annotation labels every event of the session's timeline (``snap2bpmn-timeline/1``):

- each event belongs to one activity of one case (a task of the process's reference BPMN, or an
  activity the reference does not have, when the person left the script) or is noise;
- frictions are ranges of events of one case, with their type and, if it is one the reference
  expects, its id;
- each case says its process, the variant it followed, its result and whether it left the script.

The file stores runs of consecutive events with the same label (``segments``), so that it stays
readable; ``event_labels`` expands them back to one label per event. The decisions are not
annotated: they follow from the path of each case through the reference BPMN.

Annotations of human sessions stay next to the session, outside git (ADR-014).
"""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

from snap2bpmn.bench.cases import PROCESSES_DIR
from snap2bpmn.bench.reference import FRICTION_TYPES, read_reference

FORMAT = "snap2bpmn-annotation/1"
SESSIONS_DIR = PROCESSES_DIR.parent / "sesiones"
MANIFEST = SESSIONS_DIR / "manifiesto.csv"
RECORDING = "grabacion.zip"

NOISE_KINDS = {"recorder", "unrelated"}  # SnapProcess itself; something outside the process
RESULTS = {"ok", "error", "incomplete"}
DEVIATIONS = {"none", "friction", "variant"}  # ADR-013: a deviation is a friction or a real variant
OTHER_VARIANT = "other"


class AnnotationError(ValueError):
    """The annotation does not fit its timeline or its reference."""


def annotation_file(session_dir: Path, round_: int = 1) -> Path:
    """Where the annotation of a round is saved: round 1 in ``anotacion.json``, round n in ``anotacion-n.json``."""
    return session_dir / ("anotacion.json" if round_ == 1 else f"anotacion-{round_}.json")


def manifest_row(session: str, manifest: Path = MANIFEST) -> dict[str, str] | None:
    """The manifest row of a session, or None if it is not in the manifest."""
    if not manifest.exists():
        return None
    with manifest.open(encoding="utf-8", newline="") as f:
        return next((row for row in csv.DictReader(f) if row["sesion"] == session), None)


def process_catalog(processes_dir: Path = PROCESSES_DIR) -> dict[str, dict[str, Any]]:
    """What the annotator chooses from, per process with a reference: tasks, variant paths and frictions."""
    catalog = {}
    for process_dir in sorted(p for p in processes_dir.iterdir() if (p / "referencia.json").exists()):
        model, reference = read_reference(process_dir)
        catalog[process_dir.name] = {
            "tasks": [{"id": t.id, "name": t.name, "app": t.app} for t in model.tasks()],
            "variants": reference["variants"],
            "frictions": reference["frictions"],
        }
    return catalog


def _label(segment: dict[str, Any]) -> dict[str, Any]:
    if "noise" in segment:
        return {"noise": segment["noise"]}
    key = "task" if "task" in segment else "extra"
    return {"case": segment["case"], key: segment[key]}


def event_labels(annotation: dict[str, Any], timeline: dict[str, Any]) -> dict[int, dict[str, Any]]:
    """One label per event, by ``seq``: ``{"case", "task"}``, ``{"case", "extra"}`` or ``{"noise"}``."""
    order = [e["seq"] for e in timeline["events"]]
    position = {seq: i for i, seq in enumerate(order)}
    labels = {}
    for segment in annotation["segments"]:
        for seq in order[position[segment["from"]] : position[segment["to"]] + 1]:
            labels[seq] = _label(segment)
    return labels


def case_path(annotation: dict[str, Any], case: str) -> list[str]:
    """Activities of a case in the order they were done; a task done again after another counts again."""
    path = []
    for segment in annotation["segments"]:
        if segment.get("case") == case:
            activity = segment.get("task") or f"+{segment['extra']}"
            if not path or path[-1] != activity:
                path.append(activity)
    return path


def variant_differences(annotation: dict[str, Any], case: dict[str, Any], catalog: dict[str, Any]) -> list[str]:
    """How the path of a case differs from the path of its variant in the reference (empty if it follows it)."""
    expected = catalog[case["process"]]["variants"].get(case["variant"])
    if expected is None:
        return [f"{case['id']}: variant {case['variant']!r} is not in the reference"]
    actual = case_path(annotation, case["id"])
    return [] if actual == expected else [f"{case['id']}: path {actual} instead of {expected}"]


def check_annotation(
    annotation: dict[str, Any], timeline: dict[str, Any], catalog: dict[str, dict[str, Any]]
) -> list[str]:
    """Problems that make the annotation unusable; empty if it is valid."""
    if annotation.get("format") != FORMAT:
        return [f"format {annotation.get('format')!r}, expected {FORMAT!r}"]
    problems = []
    events = timeline["events"]
    mark = annotation.get("timeline") or {}
    if mark.get("id") != timeline["session"]["id"] or mark.get("events") != len(events):
        problems.append("the annotation was made on another timeline (session id or number of events differ)")
        return problems

    cases = {}
    for case in annotation.get("cases", []):
        if case.get("id") in cases:
            problems.append(f"case {case.get('id')!r} is repeated")
        cases[case.get("id")] = case
        if case.get("process") not in catalog:
            problems.append(f"case {case.get('id')}: process {case.get('process')!r} has no reference")
        elif case.get("variant") != OTHER_VARIANT and case.get("variant") not in catalog[case["process"]]["variants"]:
            problems.append(f"case {case['id']}: variant {case.get('variant')!r} is not in the reference")
        if case.get("result") not in RESULTS:
            problems.append(f"case {case.get('id')}: result {case.get('result')!r} not in {sorted(RESULTS)}")
        if case.get("deviation") not in DEVIATIONS:
            problems.append(f"case {case.get('id')}: deviation {case.get('deviation')!r} not in {sorted(DEVIATIONS)}")

    problems += _check_segments(annotation.get("segments", []), events, cases, catalog)
    problems += _check_frictions(annotation.get("frictions", []), events, cases, catalog)
    used = {s.get("case") for s in annotation.get("segments", [])}
    problems += [f"case {c} has no events" for c in cases if c not in used]
    if not problems:
        # A case that leaves the path of its variant must say how (ADR-013: friction or real variant)
        for case in cases.values():
            if case["deviation"] == "none" and case["variant"] != OTHER_VARIANT:
                problems += [f"{p}; mark the deviation" for p in variant_differences(annotation, case, catalog)]
    return problems


def _check_segments(
    segments: list[dict[str, Any]], events: list[dict[str, Any]], cases: dict[str, Any], catalog: dict[str, Any]
) -> list[str]:
    problems = []
    position = {e["seq"]: i for i, e in enumerate(events)}
    expected_start = 0
    for s in segments:
        start, end = position.get(s.get("from")), position.get(s.get("to"))
        where = f"segment {s.get('from')}–{s.get('to')}"
        if start is None or end is None or end < start:
            problems.append(f"{where}: not a range of events of the timeline")
            continue
        if start != expected_start:
            problems.append(f"{where}: starts at event {start + 1}, expected {expected_start + 1} (gap or overlap)")
        expected_start = end + 1
        kinds = [k for k in ("task", "extra", "noise") if k in s]
        if len(kinds) != 1:
            problems.append(f"{where}: needs exactly one of task, extra or noise")
        elif kinds == ["noise"]:
            if s["noise"] not in NOISE_KINDS:
                problems.append(f"{where}: noise {s['noise']!r} not in {sorted(NOISE_KINDS)}")
            if "case" in s:
                problems.append(f"{where}: noise belongs to no case")
        elif s.get("case") not in cases:
            problems.append(f"{where}: case {s.get('case')!r} is not declared")
        elif kinds == ["task"]:
            process = cases[s["case"]].get("process")
            tasks = {t["id"] for t in catalog.get(process, {}).get("tasks", [])}
            if s["task"] not in tasks:
                problems.append(f"{where}: task {s['task']!r} is not in the reference of {process}")
        elif not str(s["extra"]).strip():
            problems.append(f"{where}: an activity outside the reference needs a name")
    if expected_start != len(events):
        problems.append(f"events {expected_start + 1}–{len(events)} have no label")
    return problems


def _check_frictions(
    frictions: list[dict[str, Any]], events: list[dict[str, Any]], cases: dict[str, Any], catalog: dict[str, Any]
) -> list[str]:
    problems = []
    position = {e["seq"]: i for i, e in enumerate(events)}
    for f in frictions:
        where = f"friction {f.get('from')}–{f.get('to')}"
        start, end = position.get(f.get("from")), position.get(f.get("to"))
        if start is None or end is None or end < start:
            problems.append(f"{where}: not a range of events of the timeline")
        if f.get("type") not in FRICTION_TYPES:
            problems.append(f"{where}: type {f.get('type')!r} not in {sorted(FRICTION_TYPES)}")
        case = cases.get(f.get("case"))
        if case is None:
            problems.append(f"{where}: case {f.get('case')!r} is not declared")
        elif f.get("ref") is not None:
            refs = {r["id"] for r in catalog.get(case.get("process"), {}).get("frictions", [])}
            if f["ref"] not in refs:
                problems.append(f"{where}: {f['ref']!r} is not a friction of the reference of {case.get('process')}")
    return problems


def read_annotation(path: Path) -> dict[str, Any]:
    annotation = json.loads(path.read_text(encoding="utf-8"))
    if annotation.get("format") != FORMAT:
        raise AnnotationError(f"{path}: annotation format {annotation.get('format')!r}, expected {FORMAT!r}")
    return annotation


def write_annotation(annotation: dict[str, Any], path: Path) -> None:
    path.write_text(json.dumps(annotation, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
