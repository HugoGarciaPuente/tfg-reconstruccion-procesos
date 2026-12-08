"""Command line of phase 3: ``python -m snap2bpmn.interpretation <session> --interpreter ocr|vlm``."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from snap2bpmn.ingest import load_session
from snap2bpmn.interpretation.core import Interpreter, interpret, write_interpretation
from snap2bpmn.preparation import build_timeline


def make_interpreter(name: str, model: str | None = None, width: int | None = None) -> Interpreter:
    if name == "ocr":
        from snap2bpmn.interpretation.ocr import OcrInterpreter

        return OcrInterpreter()
    if name == "vlm":
        from snap2bpmn.interpretation.vlm import DEFAULT_MODEL, DEFAULT_WIDTH, VlmInterpreter

        return VlmInterpreter(model or DEFAULT_MODEL, width or DEFAULT_WIDTH)
    raise ValueError(f"unknown interpreter {name!r} (ocr, vlm)")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Interpret the screenshots of a SnapProcess session (phase 3).")
    parser.add_argument("session", type=Path, help="session folder, session.json or zip")
    parser.add_argument("--interpreter", choices=["ocr", "vlm"], default="ocr")
    parser.add_argument("--model", help="model of the vlm interpreter (default qwen3-vl:4b-instruct)")
    parser.add_argument("--width", type=int, help="image width sent to the vlm interpreter (default 1280)")
    parser.add_argument("-o", "--out", type=Path, help="output file (default: standard output)")
    args = parser.parse_args(argv)
    session = load_session(args.session)
    result = interpret(session, build_timeline(session), make_interpreter(args.interpreter, args.model, args.width))
    if args.out:
        write_interpretation(result, args.out)
        stats = result["stats"]
        print(f"{args.out} ({stats['screenshots']} screenshots, {stats['seconds']} s)")
    else:
        sys.stdout.reconfigure(encoding="utf-8")
        json.dump(result, sys.stdout, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
