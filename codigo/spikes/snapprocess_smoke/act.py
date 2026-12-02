"""Executor for an LLM agent: the agent looks and decides, this script acts.

The agent (e.g. Claude Haiku in a Claude Code session) never touches the mouse or
keyboard itself. It calls this script once per action:

    python act.py --out <run_dir> shot
    python act.py --out <run_dir> --step 2 click 640 360
    python act.py --out <run_dir> --step 3 type "Factura 12345 importe 250,00"
    python act.py --out <run_dir> --step 4 hotkey ctrl a

Why:
- Input goes through pyautogui (SendInput), key by key, never the clipboard.
  The desktop-control tool of the agent app sent shortcuts unreliably (a stray
  Ctrl+O opened an "Open" dialog twice).
- Each action is timed inside this process and appended to ``acciones.jsonl``
  (same format as ``replay.py``), so ``compare.py`` works unchanged and the agent
  does not have to measure anything.
- ``shot`` saves a screenshot downscaled to a fixed width; the agent reads it
  and gives coordinates in that image. This script scales them back to physical
  pixels, so the agent never converts coordinates.

- Before every action (and every ``shot``) the target window, "Windows Sandbox"
  by default, is brought to the front; if it does not stay in front the script
  refuses to act (``--window ""`` disables the guard).

Typing speed follows the Keystroke-Level Model (0.28 s per key with seeded
jitter) so typing bursts look human; the agent's thinking time between actions
is NOT removed and shows up in the recording as pauses.
"""

from __future__ import annotations

import argparse
import ctypes
import json
import random
import subprocess
import time
from datetime import datetime
from pathlib import Path

ctypes.windll.shcore.SetProcessDpiAwareness(2)  # physical pixels, like SnapProcess

import pyautogui  # noqa: E402

from common import GuardError, check_text, ensure_foreground  # noqa: E402

pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0

SHOT_WIDTH = 1280  # width of the screenshots the agent sees
KEY_S = 0.28  # KLM keystroke time


def now() -> str:
    return datetime.now().astimezone().isoformat(timespec="milliseconds")


def scale() -> float:
    return pyautogui.size()[0] / SHOT_WIDTH


def to_screen(x: float, y: float) -> tuple[int, int]:
    s = scale()
    return round(x * s), round(y * s)


def shot(out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    img = pyautogui.screenshot()
    w, h = img.size
    img = img.resize((SHOT_WIDTH, round(h * SHOT_WIDTH / w)))
    n = len(list(out.glob("shot-*.png"))) + 1
    path = out / f"shot-{n:03d}.png"
    img.save(path)
    print(f"{path} ({img.size[0]}x{img.size[1]}; las coordenadas de click van en esta imagen)")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, required=True, help="run folder (acciones.jsonl, shots)")
    ap.add_argument("--step", type=int, default=0, help="step number of the script")
    ap.add_argument("--window", default="Windows Sandbox",
                    help='exact title of the window that must be in front ("" = no guard)')
    sub = ap.add_subparsers(dest="op", required=True)
    sub.add_parser("shot")
    for name in ("click", "double_click", "right_click"):
        p = sub.add_parser(name)
        p.add_argument("x", type=float)
        p.add_argument("y", type=float)
    p = sub.add_parser("scroll")
    p.add_argument("x", type=float)
    p.add_argument("y", type=float)
    p.add_argument("amount", type=int, help="negative = down")
    p = sub.add_parser("type")
    p.add_argument("text")
    p = sub.add_parser("hotkey")
    p.add_argument("keys", nargs="+")
    p = sub.add_parser("key")
    p.add_argument("key")
    p = sub.add_parser("launch")
    p.add_argument("cmd", nargs="+")
    args = ap.parse_args()

    try:
        if args.op == "type":
            check_text(args.text)
        if args.window:
            ensure_foreground(args.window)
    except GuardError as e:
        raise SystemExit(f"ERROR: {e}") from None

    if args.op == "shot":
        shot(args.out)
        return

    args.out.mkdir(parents=True, exist_ok=True)
    entry = {"i": args.step, "op": args.op, "t_start": now()}
    if args.op in {"click", "double_click", "right_click", "scroll"}:
        x, y = to_screen(args.x, args.y)
        pyautogui.moveTo(x, y, duration=0.3)
        entry["t_start"] = now()
        if args.op == "scroll":
            pyautogui.scroll(args.amount, x, y)
            entry["amount"] = args.amount
        else:
            {"click": pyautogui.click, "double_click": pyautogui.doubleClick,
             "right_click": pyautogui.rightClick}[args.op](x, y)
        entry.update(x=x, y=y)
    elif args.op == "type":
        rng = random.Random(len(args.text))
        for ch in args.text:
            pyautogui.write(ch)
            time.sleep(KEY_S * rng.lognormvariate(0, 0.25))
        entry["chars"] = len(args.text)
    elif args.op == "hotkey":
        pyautogui.hotkey(*args.keys, interval=0.05)
        entry["keys"] = "+".join(args.keys)
    elif args.op == "key":
        pyautogui.press(args.key)
        entry["keys"] = args.key
    elif args.op == "launch":
        subprocess.Popen(args.cmd)
        entry["cmd"] = " ".join(args.cmd)
    entry["t_end"] = now()
    with (args.out / "acciones.jsonl").open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    print(json.dumps(entry, ensure_ascii=False))


if __name__ == "__main__":
    main()
