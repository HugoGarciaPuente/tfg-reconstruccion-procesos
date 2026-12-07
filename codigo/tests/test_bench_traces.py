"""Benchmark traces: the committed files are exactly what ``snap2bpmn.bench.traces`` generates."""

from __future__ import annotations

import json

import pytest

from snap2bpmn.bench.cases import PROCESSES_DIR
from snap2bpmn.bench.traces import TRACES, dumps, full_trace, rel, trace_path


@pytest.mark.parametrize("case", sorted(TRACES))
def test_trace_file_is_generated(case: str) -> None:
    assert trace_path(case).read_text(encoding="utf-8") == dumps(full_trace(TRACES[case]))


@pytest.mark.parametrize("case", sorted(TRACES))
def test_trace_has_a_case_and_stays_in_the_window(case: str) -> None:
    process, variant = case.split("/")
    assert (PROCESSES_DIR / process / "datos" / f"{variant}.json").is_file()
    trace = json.loads(trace_path(case).read_text(encoding="utf-8"))
    for action in trace:
        if "rel" in action:
            assert all(0 < v < 1 for v in action["rel"]), action
        if action["op"] == "type":
            # the replayer only types unaccented letters, digits, space, comma, period and hyphen (ADR-001)
            assert all(c.isascii() and (c.isalnum() or c in " ,.-") for c in action["text"]), action


def test_rel_matches_the_traces_recorded_before() -> None:
    # Thunderbird points of trace_apps.json (2026-12-04), recorded with the same window
    assert rel(49, 118) == [0.0426, 0.1792]
    assert rel(136, 142) == [0.1099, 0.2139]
    assert rel(480, 125) == [0.3762, 0.1893]
