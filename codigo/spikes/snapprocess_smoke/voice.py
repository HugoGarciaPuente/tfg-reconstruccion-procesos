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
import threading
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
        subprocess.run(
            [
                "powershell",
                "-NoProfile",
                "-ExecutionPolicy",
                "Bypass",
                "-File",
                str(script),
                voice,
                str(rate),
                str(wav.resolve()),
                str(txt),
            ],
            check=True,
            capture_output=True,
        )
    return duration(wav)


def duration(wav: Path) -> float:
    with wave.open(str(wav)) as w:
        return w.getnframes() / w.getframerate()


class Speaker:
    """Plays one phrase at a time without blocking; waits if the previous one is still playing.

    Without ``device`` the phrase goes to the default output (winsound). With a
    device name (e.g. "CABLE Input" of VB-CABLE) it goes only to that device,
    through sounddevice, so it reaches the microphone of the Sandbox cleanly.
    """

    def __init__(self, device: str | None = None) -> None:
        self.busy_until = 0.0
        self.device = None
        self._thread: threading.Thread | None = None
        if device:
            import sounddevice as sd  # optional dependency, only for a chosen device

            self._sd = sd
            outputs = [
                (i, d["name"])
                for i, d in enumerate(sd.query_devices())
                if d["max_output_channels"] > 0 and sd.query_hostapis(d["hostapi"])["name"] == "Windows WASAPI"
            ]
            matches = [i for i, name in outputs if device.lower() in name.lower()]
            if not matches:
                raise RuntimeError(f"No hay ninguna salida de audio «{device}»: {[n for _, n in outputs]}")
            self.device = matches[0]

    def wait(self) -> float:
        """Wait for the previous phrase (it would be cut); return the seconds waited."""
        waited = max(0.0, self.busy_until - time.time())
        time.sleep(waited)
        if self._thread:
            self._thread.join()
        return waited

    def play(self, wav: Path, seconds: float) -> None:
        if self.device is None:
            winsound.PlaySound(str(wav), winsound.SND_FILENAME | winsound.SND_ASYNC)
        else:
            self._thread = threading.Thread(target=self._play_device, args=(wav,), daemon=True)
            self._thread.start()
        self.busy_until = time.time() + seconds

    def _play_device(self, wav: Path) -> None:
        with wave.open(str(wav)) as w:
            data = w.readframes(w.getnframes())
            rate, channels = w.getframerate(), w.getnchannels()
        # auto_convert: WASAPI resamples the voice (22 kHz) to the device rate (48 kHz)
        with self._sd.RawOutputStream(
            samplerate=rate,
            channels=channels,
            dtype="int16",
            device=self.device,
            extra_settings=self._sd.WasapiSettings(auto_convert=True),
        ) as s:
            s.write(data)

    def finish(self) -> None:
        self.wait()
