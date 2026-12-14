"""Open the annotation page for one session: ``uv run python -m snap2bpmn.annotation <session>``."""

from __future__ import annotations

import argparse
import webbrowser
from pathlib import Path

from snap2bpmn.annotation.core import RECORDING, SESSIONS_DIR, manifest_row, process_catalog
from snap2bpmn.annotation.server import AnnotationApp, serve
from snap2bpmn.ingest.snapprocess import load_session
from snap2bpmn.preparation.timeline import build_timeline


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Annotate a session of the benchmark in the browser (ADR-014).")
    parser.add_argument("session", help=f"session name in the manifest, or its folder (with {RECORDING})")
    parser.add_argument("--round", type=int, default=1, help="annotation round; 2 or more re-annotate blind")
    parser.add_argument("--annotator", default="A1", help="pseudonym of the annotator, never a name (default: A1)")
    parser.add_argument("--process", help="process of the first case (default: the manifest's)")
    parser.add_argument("--variant", help="planned variant of the first case (default: the manifest's)")
    parser.add_argument("--port", type=int, default=0, help="port on 127.0.0.1 (default: a free one)")
    parser.add_argument("--no-browser", action="store_true", help="do not open the browser")
    args = parser.parse_args(argv)

    session_dir = Path(args.session) if Path(args.session).is_dir() else SESSIONS_DIR / args.session
    name = session_dir.name
    session = load_session(session_dir / RECORDING if (session_dir / RECORDING).exists() else session_dir)
    row = manifest_row(name) or {}
    process = args.process or row.get("proceso") or None
    variant = args.variant or row.get("variante") or None
    default_case = {"process": process, "variant": variant} if process else None

    timeline = build_timeline(session)
    app = AnnotationApp(
        name, session_dir, session, timeline, process_catalog(), default_case, args.round, args.annotator
    )
    server = serve(app, args.port)
    url = f"http://127.0.0.1:{server.server_address[1]}/"
    print(f"{name}, round {args.round} -> {app.out}\n{url}  (Ctrl+C to stop)")
    if not args.no_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
