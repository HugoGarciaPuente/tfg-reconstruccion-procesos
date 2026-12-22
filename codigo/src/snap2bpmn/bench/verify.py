"""Automatic data-quality verification of SnapProcess session batches (#43, ADR-013).

Checks every recording against a structural and integrity contract without exposing
confidential window titles, control texts or screenshots:

- valid ingestion (``load_session``) and phase-2 timeline (``build_timeline``);
- zero dropped events reported by SnapProcess (``Dropped == 0``);
- every referenced screenshot exists and decodes cleanly;
- click coordinates map inside their screenshot after multi-monitor / scale projection;
- uniqueness across a batch (no duplicate ``SessionId`` or archive SHA-256);
- descriptive quality metrics (UIA control quality, OCR hints, pauses, audio, stop click).

Usage: ``python -m snap2bpmn.bench.verify <session_or_dir> [-o report.json]``
"""

from __future__ import annotations

import argparse
import collections
import hashlib
import io
import json
import sys
from pathlib import Path
from typing import Any

from PIL import Image

from snap2bpmn.ingest import load_session
from snap2bpmn.preparation import build_timeline
from snap2bpmn.reading import screenshot_point

FORMAT = "snap2bpmn-verify/1"


def discover_sessions(path: Path) -> list[Path]:
    """Locate recordings under ``path``: one zip, one session folder, or a tree of zips/folders.

    When a directory contains zip archives, those archives are returned (skipping unpacked
    sibling copies of the same folder). Otherwise any folder containing ``session.json`` is
    returned.
    """
    path = Path(path)
    if path.is_file():
        return [path]
    if not path.is_dir():
        raise FileNotFoundError(f"session path not found: {path}")
    zips = sorted(p for p in path.rglob("*.zip") if p.is_file())
    if zips:
        return zips
    if (path / "session.json").is_file():
        return [path]
    return sorted(p.parent for p in path.rglob("session.json") if p.is_file())


def _sha256(path: Path) -> str | None:
    if not path.is_file():
        return None
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def verify_session(path: Path, base: Path | None = None) -> dict[str, Any]:
    """Verify one recording and return its non-confidential quality report."""
    path = Path(path)
    rel = path.relative_to(base).as_posix() if base and path.is_relative_to(base) else path.name
    sha = _sha256(path)
    errors: list[str] = []
    warnings: list[str] = []

    try:
        sess = load_session(path)
        timeline = build_timeline(sess)
    except Exception as exc:
        return {
            "path": rel,
            "status": "error",
            "session_id": None,
            "sha256": sha,
            "errors": [f"load_failed:{type(exc).__name__}"],
            "warnings": [],
            "metrics": {},
        }

    meta = timeline["session"]
    events = timeline["events"]
    screens = meta.get("screens") or []
    clicks = [e for e in events if e["kind"] == "click"]
    typing = [e for e in events if e["kind"] == "typing"]
    control_quality = dict(collections.Counter(e.get("control_quality") or "missing" for e in clicks))
    client_errors = dict(collections.Counter(code for e in events for code in e.get("client_errors") or []))
    ocr_hints = sum(1 for e in events if (e.get("evidence") or {}).get("ocr_hint"))
    has_recorder_stop = any(e.get("noise") == "recorder_stop" for e in events)

    screenshots_referenced = 0
    screenshots_missing = 0
    screenshots_oob = 0
    for e in events:
        shot = (e.get("evidence") or {}).get("screenshot")
        if not shot:
            continue
        screenshots_referenced += 1
        try:
            with Image.open(io.BytesIO(sess.read_file(shot))) as im:
                im.load()
                w, h = im.size
        except Exception:
            screenshots_missing += 1
            continue
        if e["kind"] == "click" and e.get("position"):
            px, py = screenshot_point(tuple(e["position"]), (w, h), screens)
            if not (0 <= px < w and 0 <= py < h):
                screenshots_oob += 1

    if not events:
        errors.append("no_events")
    if meta["dropped"]:
        errors.append("dropped_events")
    if screenshots_missing:
        errors.append("missing_or_corrupt_screenshots")
    if screenshots_oob:
        errors.append("oob_click_coordinates")

    if screenshots_referenced == 0:
        warnings.append("no_screenshots")
    if clicks and control_quality.get("missing", 0) == len(clicks):
        warnings.append("all_controls_missing")
    if events and not has_recorder_stop:
        warnings.append("no_recorder_stop")

    status = "error" if errors else ("warn" if warnings else "ok")
    return {
        "path": rel,
        "status": status,
        "session_id": meta["id"],
        "sha256": sha,
        "errors": errors,
        "warnings": warnings,
        "metrics": {
            "duration_seconds": meta["duration"],
            "events": len(events),
            "clicks": len(clicks),
            "typing": len(typing),
            "screenshots": screenshots_referenced,
            "screenshots_missing": screenshots_missing,
            "screenshots_oob": screenshots_oob,
            "dropped": meta["dropped"],
            "screens_count": len(screens),
            "pauses": len(meta.get("pauses") or []),
            "ocr_hints": ocr_hints,
            "has_audio": meta.get("audio") is not None,
            "has_recorder_stop": has_recorder_stop,
            "control_quality": control_quality,
            "client_errors": client_errors,
        },
    }


def verify_batch(path: Path) -> dict[str, Any]:
    """Verify every session under ``path`` and check batch-level uniqueness."""
    path = Path(path)
    base = path if path.is_dir() else path.parent
    paths = discover_sessions(path)
    reports = [verify_session(p, base=base) for p in paths]

    seen_ids: dict[str, int] = collections.Counter(r["session_id"] for r in reports if r["session_id"])
    seen_hashes: dict[str, int] = collections.Counter(r["sha256"] for r in reports if r["sha256"])
    for r in reports:
        if r["session_id"] and seen_ids[r["session_id"]] > 1:
            r["errors"].append("duplicate_session_id")
            r["status"] = "error"
        if r["sha256"] and seen_hashes[r["sha256"]] > 1:
            r["errors"].append("duplicate_sha256")
            r["status"] = "error"

    statuses = collections.Counter(r["status"] for r in reports)
    return {
        "format": FORMAT,
        "summary": {
            "total": len(reports),
            "ok": statuses["ok"],
            "warn": statuses["warn"],
            "error": statuses["error"],
            "events": sum(r["metrics"].get("events", 0) for r in reports),
            "clicks": sum(r["metrics"].get("clicks", 0) for r in reports),
            "screenshots": sum(r["metrics"].get("screenshots", 0) for r in reports),
            "with_audio": sum(1 for r in reports if r["metrics"].get("has_audio")),
            "dropped_total": sum(r["metrics"].get("dropped", 0) for r in reports),
            "pauses_total": sum(r["metrics"].get("pauses", 0) for r in reports),
        },
        "sessions": reports,
    }


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Verify SnapProcess recordings against data-quality checks (#43).")
    parser.add_argument("path", type=Path, help="session zip, session folder or root directory")
    parser.add_argument("-o", "--out", type=Path, help="optional JSON output file")
    args = parser.parse_args(argv)

    report = verify_batch(args.path)
    if args.out:
        args.out.write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")

    s = report["summary"]
    print(
        f"Verified {s['total']} sessions: {s['ok']} ok, {s['warn']} warn, {s['error']} error "
        f"({s['events']} events, {s['screenshots']} screenshots, {s['with_audio']} with audio, "
        f"{s['dropped_total']} dropped, {s['pauses_total']} pauses)"
    )
    for r in report["sessions"]:
        if r["errors"] or r["warnings"]:
            issues = ", ".join([*(f"ERR:{e}" for e in r["errors"]), *(f"WARN:{w}" for w in r["warnings"])])
            print(f"  [{r['status'].upper():5s}] {r['path']} -> {issues}")
    if s["error"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
