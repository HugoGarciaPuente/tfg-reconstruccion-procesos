"""Hide secrets in the texts of a session before anything reaches a model (concept, phase 2; ADR-007).

Only text is handled here: window titles, control names and any OCR text the client sends.
Screenshots are not changed. A screenshot that may show a secret (for instance, a password
field) is marked as sensitive, and masking images is left to phase 3, where there is OCR.

Business data (names, e-mail addresses, amounts) is not a secret: the process needs it.
"""

from __future__ import annotations

import re
from collections.abc import Callable

# A control whose name says it holds a password; what is typed after clicking it is sensitive
PASSWORD_FIELD = re.compile(r"contraseña|password|passwd|\bclave\b|\bpin\b", re.IGNORECASE)


def _luhn(digits: str) -> bool:
    total = 0
    for i, d in enumerate(reversed(digits)):
        n = int(d) * (2 if i % 2 else 1)
        total += n - 9 if n > 9 else n
    return total % 10 == 0


def _iban_ok(text: str) -> bool:
    s = text.replace(" ", "").upper()
    rearranged = s[4:] + s[:4]
    return int("".join(str(int(c, 36)) for c in rearranged)) % 97 == 1


def _card_ok(text: str) -> bool:
    digits = re.sub(r"\D", "", text)
    return 13 <= len(digits) <= 19 and _luhn(digits)


def _random_looking(text: str) -> bool:
    # Upper case, lower case and digits together, as in a random key; file names and
    # identifiers in window titles are usually lower case or hexadecimal
    return any(c.isdigit() for c in text) and any(c.isupper() for c in text) and any(c.islower() for c in text)


# (kind, pattern, check): a match is a secret only if the check accepts it
PATTERNS: list[tuple[str, re.Pattern[str], Callable[[str], bool] | None]] = [
    ("jwt", re.compile(r"\beyJ[\w-]{8,}\.[\w-]{8,}\.[\w-]{8,}"), None),
    ("bearer", re.compile(r"\bBearer\s+[\w\-.~+/]{16,}=*", re.IGNORECASE), None),
    ("api_key", re.compile(r"\b(?:sk|pk|rk)-[A-Za-z0-9_-]{16,}\b"), None),
    ("api_key", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}\b"), None),
    ("api_key", re.compile(r"\bAKIA[0-9A-Z]{16}\b"), None),
    ("url_password", re.compile(r"(?<=://)[^/\s:@]+:[^/\s@]+(?=@)"), None),
    (
        "url_secret",
        re.compile(r"(?<=[?&])(?:token|key|apikey|api_key|password|pwd|secret)=[^&\s#]+", re.IGNORECASE),
        None,
    ),
    ("iban", re.compile(r"\b[A-Z]{2}\d{2}(?: ?[A-Z0-9]{4}){3,7}(?: ?[A-Z0-9]{1,3})?\b"), _iban_ok),
    ("card", re.compile(r"\b\d(?:[ -]?\d){12,18}\b"), _card_ok),
    ("token", re.compile(r"\b[A-Za-z0-9_-]{32,}"), _random_looking),
]


def redact(text: str) -> tuple[str, list[str]]:
    """The text with each secret replaced by ``[secret:<kind>]``, and the kinds found (in order)."""
    found: list[str] = []
    for kind, pattern, check in PATTERNS:

        def replace(m: re.Match[str], kind: str = kind, check: Callable[[str], bool] | None = check) -> str:
            if check is not None and not check(m.group(0)):
                return m.group(0)
            found.append(kind)
            return f"[secret:{kind}]"

        text = pattern.sub(replace, text)
    return text, found


def is_password_field(name: str | None) -> bool:
    return bool(name) and bool(PASSWORD_FIELD.search(name))
