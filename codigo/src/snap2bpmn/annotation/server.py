"""Local annotation page (ADR-014): serves one session to the browser and saves its annotation.

It listens only on 127.0.0.1. The page gets the timeline, the screenshots, the voice track and
the catalogue of the reference processes, and posts the annotation back; it is checked with
``check_annotation`` before it is written next to the session.
"""

from __future__ import annotations

import json
import mimetypes
from datetime import datetime
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from importlib import resources
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

from snap2bpmn.annotation.core import (
    DEVIATIONS,
    FORMAT,
    NOISE_KINDS,
    RESULTS,
    annotation_file,
    check_annotation,
    read_annotation,
    write_annotation,
)
from snap2bpmn.bench.reference import FRICTION_TYPES
from snap2bpmn.ingest.snapprocess import Session

PAGE = "annotate.html"


class AnnotationApp:
    """What the page needs for one session and one annotation round."""

    def __init__(
        self,
        name: str,
        session_dir: Path,
        session: Session,
        timeline: dict[str, Any],
        catalog: dict[str, dict[str, Any]],
        default_case: dict[str, Any] | None,
        round_: int = 1,
        annotator: str = "A1",
    ) -> None:
        self.name = name
        self.annotator = annotator
        self.session = session
        self.timeline = timeline
        self.catalog = catalog
        self.default_case = default_case
        self.round = round_
        self.out = annotation_file(session_dir, round_)
        self.screenshots = {e["evidence"]["screenshot"] for e in timeline["events"] if e["evidence"]["screenshot"]}

    def data(self) -> dict[str, Any]:
        existing = read_annotation(self.out) if self.out.exists() else None
        return {
            "name": self.name,
            "round": self.round,
            "format": FORMAT,
            "timeline": self.timeline,
            "catalog": self.catalog,
            "default_case": self.default_case,
            "annotation": existing,
            "file": self.out.name,
            "friction_types": sorted(FRICTION_TYPES),
            "noise_kinds": sorted(NOISE_KINDS),
            "results": sorted(RESULTS),
            "deviations": sorted(DEVIATIONS),
        }

    def save(self, posted: dict[str, Any]) -> list[str]:
        header = {
            "format": FORMAT,
            "session": self.name,
            "round": self.round,
            "annotator": self.annotator,
            "timeline": {"id": self.timeline["session"]["id"], "events": len(self.timeline["events"])},
            "saved": datetime.now().astimezone().isoformat(timespec="seconds"),
        }
        body = {k: posted.get(k, []) for k in ("cases", "segments", "frictions", "notes")}
        annotation = header | body | {"seconds": int(posted.get("seconds") or 0)}
        problems = check_annotation(annotation, self.timeline, self.catalog)
        # Work in progress is never lost: it is written anyway, marked as not complete
        annotation["complete"] = not problems
        write_annotation(annotation, self.out)
        return problems

    def file(self, path: str) -> tuple[bytes, str] | None:
        """A screenshot of the timeline or the voice track; nothing else of the session is served."""
        audio = self.timeline["session"]["audio"]
        if path in self.screenshots or (audio and path == audio["file"]):
            kind = mimetypes.guess_type(path)[0] or "application/octet-stream"
            return self.session.read_file(path), kind
        return None


def make_handler(app: AnnotationApp) -> type[BaseHTTPRequestHandler]:
    page = resources.files("snap2bpmn.annotation").joinpath(PAGE).read_bytes()

    class Handler(BaseHTTPRequestHandler):
        def _send(self, status: int, body: bytes, kind: str) -> None:
            self.send_response(status)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def _json(self, status: int, value: Any) -> None:
            self._send(status, json.dumps(value, ensure_ascii=False).encode("utf-8"), "application/json")

        def do_GET(self) -> None:
            url = urlparse(self.path)
            if url.path == "/":
                self._send(HTTPStatus.OK, page, "text/html; charset=utf-8")
            elif url.path == "/api/data":
                self._json(HTTPStatus.OK, app.data())
            elif url.path == "/file":
                found = app.file(parse_qs(url.query).get("path", [""])[0])
                if found:
                    self._send(HTTPStatus.OK, *found)
                else:
                    self._send(HTTPStatus.NOT_FOUND, b"not found", "text/plain")
            else:
                self._send(HTTPStatus.NOT_FOUND, b"not found", "text/plain")

        def do_POST(self) -> None:
            if urlparse(self.path).path != "/api/save":
                self._send(HTTPStatus.NOT_FOUND, b"not found", "text/plain")
                return
            try:
                annotation = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
            except json.JSONDecodeError as e:
                self._json(HTTPStatus.BAD_REQUEST, {"saved": False, "problems": [f"not JSON: {e}"]})
                return
            problems = app.save(annotation)
            self._json(HTTPStatus.OK, {"complete": not problems, "file": app.out.name, "problems": problems})

        def log_message(self, format: str, *args: Any) -> None:  # noqa: A002 (name fixed by the base class)
            pass

    return Handler


def serve(app: AnnotationApp, port: int = 0) -> ThreadingHTTPServer:
    """A server on 127.0.0.1 (``port`` 0 picks a free one); call ``serve_forever`` on it."""
    return ThreadingHTTPServer(("127.0.0.1", port), make_handler(app))
