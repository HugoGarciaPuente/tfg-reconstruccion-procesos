"""Check the narration recorded by SnapProcess against what the replayer played (issue #13).

For every ``say`` action in ``acciones.jsonl``, the phrase is searched for in
``audio.m4a`` by correlating energy envelopes (10 ms RMS frames) of the original
WAV and of the recording, around the moment it should be if the audio track
started at ``Audio.Started``. Reports the measured offset (positive = later in the
recording than expected), the correlation score and a rough signal-to-noise
ratio, plus the track duration vs. ``Audio.Ended - Audio.Started``.

Usage:
    python audio_check.py <run_dir>/acciones.jsonl <snapprocess_session_dir> [--report informe.md]
"""

from __future__ import annotations

import argparse
import json
import math
import sys
import wave
from array import array
from pathlib import Path

import av
from compare import ts

FRAME_S = 0.010  # envelope resolution
SEARCH_S = 6.0  # search window around the expected position


def envelope(samples: array, rate: int) -> list[float]:
    n = int(rate * FRAME_S)
    return [math.sqrt(sum(x * x for x in samples[i : i + n]) / n) for i in range(0, len(samples) - n + 1, n)]


def read_m4a(path: Path) -> tuple[array, int]:
    out = array("f")
    with av.open(str(path)) as c:
        stream = c.streams.audio[0]
        resampler = av.AudioResampler(format="flt", layout="mono", rate=stream.rate)
        for frame in c.decode(stream):
            for f in resampler.resample(frame):
                out.frombytes(bytes(f.planes[0])[: f.samples * 4])
        return out, stream.rate


def read_wav(path: Path, rate: int) -> list[float]:
    """Envelope of a 16-bit PCM WAV, on the same frame grid as the recording."""
    with wave.open(str(path)) as w:
        assert w.getsampwidth() == 2, "16-bit PCM expected"
        pcm = array("h", w.readframes(w.getnframes()))
        if w.getnchannels() == 2:
            pcm = pcm[::2]
        return envelope(array("f", (x / 32768 for x in pcm)), w.getframerate())


def ncc(a: list[float], b: list[float]) -> float:
    """Normalized cross-correlation of two equal-length sequences."""
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b, strict=True))
    den = math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))
    return num / den if den else 0.0


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("actions", type=Path)
    ap.add_argument("session", type=Path)
    ap.add_argument("--report", type=Path)
    args = ap.parse_args()

    meta = json.loads((args.session / "session.json").read_text(encoding="utf-8-sig"))
    audio = meta["Audio"]
    a_start, a_end = ts(audio["Started"]), ts(audio["Ended"])
    samples, rate = read_m4a(args.session / audio["File"])
    rec = envelope(samples, rate)
    track_s = len(samples) / rate

    says = [
        json.loads(line)
        for line in args.actions.read_text(encoding="utf-8").splitlines()
        if line.strip() and json.loads(line)["op"] == "say"
    ]
    rows, speech = [], []
    for s in says:
        ref = read_wav(args.actions.parent / "voz" / s["wav"], rate)
        expected = ts(s["t_start"]) - a_start
        e0 = round(expected / FRAME_S)
        lags = range(-round(SEARCH_S / FRAME_S), round(SEARCH_S / FRAME_S) + 1)
        best = max(
            (
                (ncc(ref, rec[e0 + k : e0 + k + len(ref)]), k)
                for k in lags
                if 0 <= e0 + k and e0 + k + len(ref) <= len(rec)
            ),
            default=(0.0, 0),
        )
        score, lag = best
        found = e0 + lag
        speech.append((found, found + len(ref)))
        rows.append((s["i"], s["text"], expected, lag * FRAME_S, score))

    in_speech = [rec[i] for a, b in speech for i in range(a, b)]
    mask = set(i for a, b in speech for i in range(a, b))
    silence = [v for i, v in enumerate(rec) if i not in mask]
    power = lambda xs: sum(x * x for x in xs) / max(len(xs), 1)  # noqa: E731
    snr = 10 * math.log10(power(in_speech) / power(silence)) if silence and power(silence) else float("nan")

    out = [
        "# Voz: reproductor vs. SnapProcess",
        "",
        f"- Pista `{audio['File']}`: {track_s:.2f} s; `Audio.Ended - Audio.Started`: {a_end - a_start:.2f} s "
        f"(diferencia {a_end - a_start - track_s:+.2f} s)",
        f"- Relación señal/ruido aproximada (frases frente a silencios): {snr:.1f} dB",
        "",
        "| # | Frase | Esperada (s desde `Audio.Started`) | Desfase medido (s) | Correlación |",
        "| --- | --- | --- | --- | --- |",
    ]
    out += [f"| {i} | {text} | {exp:.2f} | {lag:+.2f} | {score:.2f} |" for i, text, exp, lag, score in rows]
    text = "\n".join(out) + "\n"
    print(text)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
