"""Replay a trace of desktop actions with human-like timing (smoke test for issue #3).

The trace is a JSON list of actions. Each action is executed with real OS-level
input (pyautogui -> SendInput): clicks and key-by-key typing, never clipboard
pastes, so SnapProcess sees the same kind of events a person would produce.

Timing follows the Keystroke-Level Model (Card, Moran & Newell, 1980):
  K = 0.28 s per keystroke (average non-expert typist)
  P = 1.10 s pointing with the mouse
  H = 0.40 s moving the hand between keyboard and mouse
  M = 1.35 s mental preparation before a new unit of work
Each operator time is multiplied by a seeded log-normal jitter, so a run can be
reproduced exactly with the same seed.

Every executed action is logged to ``acciones.jsonl`` (ground truth) with its
start and end timestamps, so it can be compared with what SnapProcess recorded.

Usage:
    python replay.py trace_sandbox.json --out <run_dir> [--pace klm|fast] [--seed 1]
        [--window "Windows Sandbox"]

Safety: moving the mouse to a screen corner aborts the run (pyautogui failsafe).
"""

from __future__ import annotations

import argparse
import ctypes
import json
import random
import time
from datetime import datetime
from pathlib import Path

# Work in physical pixels: the screen is scaled (125 %) and SnapProcess logs
# physical coordinates. Must run before pyautogui is imported.
ctypes.windll.shcore.SetProcessDpiAwareness(2)

import pyautogui  # noqa: E402
import pygetwindow  # noqa: E402
from common import GuardError, check_text, ensure_foreground  # noqa: E402
from voice import DEFAULT_VOICE, Speaker, synthesize  # noqa: E402

pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0  # all waits are explicit

KLM = {"K": 0.28, "P": 1.10, "H": 0.40, "M": 1.35}
FAST = {"K": 0.01, "P": 0.05, "H": 0.0, "M": 0.05}

MOUSE_OPS = {"click", "double_click", "right_click", "scroll"}
KEYBOARD_OPS = {"type", "hotkey", "key"}


def now() -> str:
    return datetime.now().astimezone().isoformat(timespec="milliseconds")


class Pacer:
    """Draws operator times from the KLM with seeded log-normal jitter."""

    def __init__(self, pace: str, seed: int, sigma: float = 0.25):
        self.ops = KLM if pace == "klm" else FAST
        self.rng = random.Random(seed)
        self.sigma = sigma
        self.hand = "mouse"

    def t(self, op: str) -> float:
        return self.ops[op] * self.rng.lognormvariate(0, self.sigma)

    def before(self, action: dict) -> float:
        """Time to wait before an action: mental prep + hand homing."""
        delay = self.t("M") if action.get("think", True) else 0.0
        hand = "mouse" if action["op"] in MOUSE_OPS else "keyboard"
        if action["op"] in MOUSE_OPS | KEYBOARD_OPS and hand != self.hand:
            delay += self.t("H")
            self.hand = hand
        return delay


def find_window(title_parts: list[str], timeout: float = 15.0):
    end = time.time() + timeout
    while time.time() < end:
        for w in pygetwindow.getAllWindows():
            if w.title and any(p.lower() in w.title.lower() for p in title_parts):
                return w
        time.sleep(0.3)
    raise RuntimeError(f"Window not found: {title_parts}")


def target_point(action: dict, window) -> tuple[int, int]:
    """Absolute point from a position relative to the active window."""
    rx, ry = action.get("rel", [0.5, 0.5])
    return int(window.left + rx * window.width), int(window.top + ry * window.height)


def run(trace: list[dict], out: Path, pace: str, seed: int, guard: str | None, audio_device: str | None = None) -> None:
    pacer = Pacer(pace, seed)
    log = (out / "acciones.jsonl").open("w", encoding="utf-8")
    window = None
    speaker = Speaker(audio_device)
    for i, action in enumerate(trace, 1):
        op = action["op"]
        time.sleep(pacer.before(action))
        if guard and op in MOUSE_OPS | KEYBOARD_OPS:
            ensure_foreground(guard)  # raises GuardError: never type into another window
        entry = {"i": i, "op": op, "t_start": now()}

        if op == "focus":
            # SetForegroundWindow: not a mouse/keyboard event, SnapProcess should not log it
            window = find_window(action["window"])
            try:
                window.activate()
            except pygetwindow.PyGetWindowException:
                pass  # Windows sometimes reports an error even when it worked
            time.sleep(0.5)
            entry["window"] = window.title
        elif op in {"click", "double_click", "right_click"}:
            x, y = target_point(action, window)
            pyautogui.moveTo(x, y, duration=pacer.t("P"), tween=pyautogui.easeOutQuad)
            entry["t_start"] = now()  # the click itself, not the pointing
            {"click": pyautogui.click, "double_click": pyautogui.doubleClick, "right_click": pyautogui.rightClick}[op](
                x, y
            )
            entry.update(x=x, y=y)
        elif op == "scroll":
            x, y = target_point(action, window)
            pyautogui.moveTo(x, y, duration=pacer.t("P"))
            entry["t_start"] = now()
            pyautogui.scroll(action["amount"], x, y)
            entry.update(x=x, y=y, amount=action["amount"])
        elif op == "type":
            for ch in action["text"]:
                pyautogui.write(ch)
                time.sleep(pacer.t("K"))
            entry["chars"] = len(action["text"])
        elif op == "hotkey":
            pyautogui.hotkey(*action["keys"], interval=0.05)
            entry["keys"] = "+".join(action["keys"])
        elif op == "key":
            pyautogui.press(action["key"])
            entry["keys"] = action["key"]
        elif op == "wait":
            time.sleep(action["seconds"])
        elif op == "say":
            # Non-blocking: the next actions run while the phrase is playing
            entry["waited"] = round(speaker.wait(), 3)
            entry["t_start"] = now()
            speaker.play(action["wav"], action["seconds"])
            entry.update(text=action["text"], wav=Path(action["wav"]).name, seconds=round(action["seconds"], 3))
        else:
            raise ValueError(f"Unknown op: {op}")

        entry["t_end"] = now()
        log.write(json.dumps(entry, ensure_ascii=False) + "\n")
        log.flush()
        print(f"{i:02d} {op:13s} {entry.get('keys', '')}{entry.get('x', '')}{entry.get('text', '')}")
    speaker.finish()
    log.close()


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("trace", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--pace", choices=["klm", "fast"], default="klm")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--countdown", type=int, default=5)
    ap.add_argument(
        "--window", default=None, help="exact title of the window that must be in front for every input action"
    )
    ap.add_argument(
        "--audio-device",
        default=None,
        help='output for the narration, e.g. "CABLE Input" (default: speakers; needs sounddevice)',
    )
    args = ap.parse_args()

    trace = json.loads(args.trace.read_text(encoding="utf-8"))
    for a in trace:
        if a["op"] == "type":
            try:
                check_text(a["text"])
            except GuardError as e:
                raise SystemExit(f"ERROR en la traza: {e}") from None
    args.out.mkdir(parents=True, exist_ok=True)

    # Synthesize the narration before starting, so playback starts instantly
    phrases = [a for a in trace if a["op"] == "say"]
    for n, a in enumerate(phrases, 1):
        wav = args.out / "voz" / f"voz-{n:02d}.wav"
        a["wav"], a["seconds"] = str(wav), synthesize(a["text"], wav, a.get("voice", DEFAULT_VOICE))
        print(f"Voz {n}/{len(phrases)}: {a['seconds']:.1f} s  {a['text']}")

    meta = {
        "trace": args.trace.name,
        "pace": args.pace,
        "seed": args.seed,
        "screen": list(pyautogui.size()),
        "started": now(),
    }
    (args.out / "replay-meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")

    for s in range(args.countdown, 0, -1):
        print(f"Empieza en {s} s (ratón a una esquina para abortar)...")
        time.sleep(1)
    try:
        run(trace, args.out, args.pace, args.seed, args.window, args.audio_device)
    except GuardError as e:
        raise SystemExit(f"ERROR: {e}") from None
    print("Hecho. Detén la grabación en SnapProcess.")


if __name__ == "__main__":
    main()
