"""Synthesized narration for the replayer (issue #13).

Phrases are synthesized beforehand to WAV files with a Windows voice (SAPI,
installed with Windows, no download) and played asynchronously on the default
output device, so the replayer keeps acting while the "user" talks, as people
do. How the sound reaches SnapProcess depends on the setup (speakers picked up by
the microphone, or a virtual audio cable).
"""

from __future__ import annotations

import subprocess
import tempfile
import time
import wave
import winsound
from pathlib import Path

DEFAULT_VOICE = "Microsoft Helena Desktop"  # es-ES

_PS = r"""
Add-Type -AssemblyName System.Speech
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer
$s.SelectVoice($args[0])
$s.Rate = [int]$args[1]
$s.SetOutputToWaveFile($args[2])
$s.Speak([IO.File]::ReadAllText($args[3], [Text.Encoding]::UTF8))
$s.Dispose()
"""


def synthesize(text: str, wav: Path, voice: str = DEFAULT_VOICE, rate: int = 0) -> float:
    """Write the phrase to a WAV file and return its duration in seconds."""
    wav.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        script, txt = Path(tmp) / "tts.ps1", Path(tmp) / "text.txt"
        script.write_text(_PS, encoding="utf-8-sig")
        txt.write_text(text, encoding="utf-8")
        subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(script),
                        voice, str(rate), str(wav.resolve()), str(txt)], check=True, capture_output=True)
    return duration(wav)


def duration(wav: Path) -> float:
    with wave.open(str(wav)) as w:
        return w.getnframes() / w.getframerate()


class Speaker:
    """Plays one phrase at a time without blocking; waits if the previous one is still playing."""

    def __init__(self) -> None:
        self.busy_until = 0.0

    def wait(self) -> float:
        """Wait for the previous phrase (PlaySound would cut it); return the seconds waited."""
        waited = max(0.0, self.busy_until - time.time())
        time.sleep(waited)
        return waited

    def play(self, wav: Path, seconds: float) -> None:
        winsound.PlaySound(str(wav), winsound.SND_FILENAME | winsound.SND_ASYNC)
        self.busy_until = time.time() + seconds

    def finish(self) -> None:
        time.sleep(max(0.0, self.busy_until - time.time()))
