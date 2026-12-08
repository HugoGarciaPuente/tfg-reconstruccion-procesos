"""Command line of phase 3: ``python -m snap2bpmn.interpretation <session> [-o interpretation.json]``."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from snap2bpmn.ingest import load_session
from snap2bpmn.interpretation.core import READER, interpret, write_interpretation
from snap2bpmn.preparation import build_timeline


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        description=f"Interpret the screenshots of a SnapProcess session with {READER} (phase 3)."
    )
    parser.add_argument("session", type=Path, help="session folder, session.json or zip")
    parser.add_argument("-o", "--out", type=Path, help="output file (default: standard output)")
    args = parser.parse_args(argv)
    session = load_session(args.session)
    result = interpret(session, build_timeline(session))
    if args.out:
        write_interpretation(result, args.out)
        stats = result["stats"]
        print(f"{args.out} ({stats['screenshots']} screenshots, {stats['seconds']} s, {stats['errors']} errors)")
    else:
        sys.stdout.reconfigure(encoding="utf-8")
        json.dump(result, sys.stdout, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
