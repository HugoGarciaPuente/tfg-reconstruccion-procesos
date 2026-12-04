"""Phase 1 of the pipeline: read a SnapProcess session as the client wrote it (ADR-004).

The session stays in SnapProcess's own format (``session.json``, version 4): no field
is renamed or translated here. Phase 2 (preparation) turns it into the pipeline's
event timeline. A session comes either as the recovery folder SnapProcess writes
while recording or as the zip it saves at the end; both hold the same files.
"""

from __future__ import annotations

import json
import zipfile
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

SESSION_FILE = "session.json"
SUPPORTED_VERSIONS = frozenset({4})


class SessionError(Exception):
    """The path does not hold a usable SnapProcess session."""


class SessionNotClosed(SessionError):
    """SnapProcess is still writing the session (``session.json`` has no end time yet)."""


class UnsupportedVersion(SessionError):
    """The session was written by a SnapProcess version this pipeline has not been checked against."""


@dataclass(frozen=True)
class Session:
    """A SnapProcess session: ``session.json`` as written, plus access to its evidence files."""

    source: Path  # session folder or zip
    data: dict[str, Any]  # session.json, unchanged

    @property
    def id(self) -> str:
        return self.data["SessionId"]

    @property
    def version(self) -> int:
        return self.data["Version"]

    @property
    def started(self) -> datetime:
        return datetime.fromisoformat(self.data["Started"])

    @property
    def ended(self) -> datetime:
        return datetime.fromisoformat(self.data["Ended"])

    @property
    def steps(self) -> list[dict[str, Any]]:
        return self.data["Steps"]

    @property
    def dropped(self) -> int:
        """Events SnapProcess lost because its queue was full (0 in a complete session)."""
        return self.data.get("Dropped") or 0

    @property
    def audio(self) -> dict[str, Any] | None:
        """The ``Audio`` block (file, start and end of the track), or None if there is no voice.

        The track does not start exactly at ``Audio.Started`` (ADR-002); phase 2 aligns it.
        """
        return self.data.get("Audio") or None

    def is_zip(self) -> bool:
        return self.source.is_file()

    def read_file(self, name: str) -> bytes:
        """Bytes of a file of the session, by its path inside the session (e.g. ``screenshots/step-0001.webp``)."""
        name = name.replace("\\", "/")
        if self.is_zip():
            with zipfile.ZipFile(self.source) as z:
                try:
                    return z.read(name)
                except KeyError:
                    raise FileNotFoundError(f"{name} is not in {self.source}") from None
        return (self.source / name).read_bytes()

    def screenshot(self, step: dict[str, Any]) -> bytes | None:
        """The screenshot taken for a step, or None if SnapProcess did not take one."""
        return self.read_file(step["Screenshot"]) if step.get("Screenshot") else None

    def audio_bytes(self) -> bytes | None:
        """The voice track (``audio.m4a``), or None if the session has no voice."""
        return self.read_file(self.audio["File"]) if self.audio else None


def load_session(path: str | Path) -> Session:
    """Read a session from its folder, its ``session.json`` or its zip.

    Raises ``SessionNotClosed`` if SnapProcess is still recording it and
    ``UnsupportedVersion`` if its format version has not been checked.
    """
    path = Path(path)
    if path.is_dir():
        source, raw = path, _read_bytes(path / SESSION_FILE)
    elif path.name == SESSION_FILE:
        source, raw = path.parent, _read_bytes(path)
    elif zipfile.is_zipfile(path):
        source = path
        with zipfile.ZipFile(path) as z:
            try:
                raw = z.read(SESSION_FILE)
            except KeyError:
                raise SessionError(f"{path} has no {SESSION_FILE}") from None
    else:
        raise SessionError(f"{path} is not a SnapProcess session (folder, {SESSION_FILE} or zip)")

    try:
        data = json.loads(raw.decode("utf-8-sig"))
    except (UnicodeDecodeError, json.JSONDecodeError) as e:
        # SnapProcess rewrites session.json when the session ends; a half-written file is not closed yet
        raise SessionNotClosed(f"{source}: {SESSION_FILE} is not complete JSON ({e})") from e

    version = data.get("Version")
    if version not in SUPPORTED_VERSIONS:
        raise UnsupportedVersion(
            f"{source}: SnapProcess format version {version!r}, supported {sorted(SUPPORTED_VERSIONS)}"
        )
    if not data.get("Ended"):
        raise SessionNotClosed(f"{source}: the session has no end time yet")
    return Session(source=source, data=data)


def is_closed(path: str | Path) -> bool:
    """Whether the session at ``path`` is finished and can be passed on to the pipeline."""
    try:
        load_session(path)
    except SessionNotClosed:
        return False
    return True


def _read_bytes(path: Path) -> bytes:
    if not path.is_file():
        raise SessionError(f"{path} does not exist")
    return path.read_bytes()
