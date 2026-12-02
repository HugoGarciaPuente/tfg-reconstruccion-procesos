"""Safety helpers shared by replay.py and act.py.

- ``ensure_foreground``: input must only reach the target window (Windows
  Sandbox). The agent app comes to the front whenever it prints something, so
  every action re-activates the target and refuses to act if it is not in front.
  Activating a window is not a mouse or keyboard event, so SnapProcess does not
  record it.
- ``check_text``: pyautogui only types ASCII and maps shifted characters with the
  US layout, so on a Spanish layout some characters are silently skipped
  ("ó") or typed wrong ("=" -> "0"). Refuse them instead of typing garbage.
"""

from __future__ import annotations

import ctypes
import string
import time

import pygetwindow

SAFE_CHARS = set(string.ascii_letters + string.digits + " ,.-")


class GuardError(RuntimeError):
    pass


def ensure_foreground(title: str, tries: int = 3) -> None:
    """Bring the window with this exact title to the front or raise GuardError."""
    windows = [w for w in pygetwindow.getAllWindows() if w.title == title]
    if not windows:
        raise GuardError(f"No hay ninguna ventana «{title}»")
    window = windows[0]
    for _ in range(tries):
        if ctypes.windll.user32.GetForegroundWindow() == window._hWnd:
            return
        try:
            window.activate()
        except pygetwindow.PyGetWindowException:
            pass  # Windows sometimes reports an error even when it worked
        time.sleep(0.5)
    if ctypes.windll.user32.GetForegroundWindow() != window._hWnd:
        raise GuardError(f"La ventana «{title}» no queda en primer plano; no se actúa")


def check_text(text: str) -> None:
    bad = sorted({c for c in text if c not in SAFE_CHARS})
    if bad:
        raise GuardError(
            f"Caracteres que pyautogui no escribe bien con el teclado español: {bad}. "
            "Usa solo letras sin tilde, números, espacio, coma, punto y guion."
        )
