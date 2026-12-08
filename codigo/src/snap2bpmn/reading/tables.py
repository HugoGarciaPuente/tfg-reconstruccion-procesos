"""Tables rebuilt from OCR words by their position, without a model (ADR-010).

Table extraction has three subtasks [smock2022pubtables, p. 1]: finding the table, recognising
its rows, columns and cells, and telling headers from values. Here, with OCR words only:

- **rows:** words whose vertical centres are close form a row;
- **header:** a row of at least ``MIN_COLUMNS`` cells followed by rows aligned with it. A row of
  single letters or numbers is not a header: it is the spreadsheet's own column letters;
- **columns:** each header cell starts a column. A word goes to the header cell it overlaps
  most (right-aligned numbers under right-aligned headers), else to the column it starts in;
- **end:** the table ends at a row with fewer than two aligned cells or after a gap of ``ROW_GAP`` heights.

In the header, words closer than ``WORD_GAP`` times their height are one cell (``Correo electrónico``);
in the rows each word goes to its column on its own.
"""

from __future__ import annotations

from statistics import median
from typing import Any

from snap2bpmn.reading.windows_ocr import Line

MIN_COLUMNS = 3
MIN_ROWS = 1  # data rows below the header
WORD_GAP = 0.9  # words closer than this many heights are the same cell
ROW_GAP = 5  # a vertical gap larger than this many word heights ends the table


def _words(lines: list[Line]) -> list[Line]:
    return [w for ln in lines for w in (ln.words or [ln])]


def _rows(words: list[Line]) -> list[list[Line]]:
    """Words grouped into rows by their vertical centre, top to bottom, each row left to right."""
    if not words:
        return []
    height = median(w.height for w in words) or 1
    rows: list[list[Line]] = []
    for w in sorted(words, key=lambda w: (w.y0 + w.y1) / 2):
        centre = (w.y0 + w.y1) / 2
        if rows and abs(centre - _centre(rows[-1])) <= height * 0.5:
            rows[-1].append(w)
        else:
            rows.append([w])
    return [sorted(r, key=lambda w: w.x0) for r in rows]


def _centre(row: list[Line]) -> float:
    return sum((w.y0 + w.y1) / 2 for w in row) / len(row)


def _cells(row: list[Line]) -> list[Line]:
    """Words of a row merged into cells: neighbours closer than ``WORD_GAP`` heights."""
    cells: list[Line] = []
    for w in row:
        last = cells[-1] if cells else None
        if last is not None and w.x0 - last.x1 <= WORD_GAP * max(w.height, last.height):
            cells[-1] = Line(f"{last.text} {w.text}", last.x0, min(last.y0, w.y0), w.x1, max(last.y1, w.y1))
        else:
            cells.append(Line(w.text, w.x0, w.y0, w.x1, w.y1))
    return cells


def _is_header(cells: list[Line]) -> bool:
    texts = [c.text.strip() for c in cells]
    return len(cells) >= MIN_COLUMNS and not all(len(t) <= 1 or t.isdigit() for t in texts)


def _column_of(word: Line, header: list[Line]) -> int | None:
    overlaps = [max(0.0, min(word.x1, h.x1) - max(word.x0, h.x0)) for h in header]
    best = max(range(len(header)), key=lambda i: overlaps[i])
    if overlaps[best] > 0:
        return best
    if word.x1 < header[0].x0 - 2:
        return None  # left of the table: row numbers of a spreadsheet
    starts = [i for i, h in enumerate(header) if h.x0 <= (word.x0 + word.x1) / 2]
    return starts[-1] if starts else None


def _assign(row: list[Line], header: list[Line]) -> list[str] | None:
    """The row's cells by column, or None if fewer than two columns get a word."""
    columns: list[list[Line]] = [[] for _ in header]
    for word in row:  # words, not cells: in a spreadsheet neighbouring cells can touch
        col = _column_of(word, header)
        if col is not None:
            columns[col].append(word)
    if sum(1 for c in columns if c) < 2:
        return None
    return [" ".join(c.text for c in sorted(col, key=lambda c: c.x0)) for col in columns]


def tables_of(lines: list[Line]) -> list[dict[str, Any]]:
    """Tables found in the OCR lines of a screenshot: headers and rows of cell texts."""
    rows = _rows(_words(lines))
    tables, i = [], 0
    while i < len(rows):
        header = _cells(rows[i])
        if not _is_header(header):
            i += 1
            continue
        height = median(w.height for w in rows[i]) or 1
        body, last, j = [], _centre(rows[i]), i + 1
        while j < len(rows) and _centre(rows[j]) - last <= ROW_GAP * height:
            cells = _assign(rows[j], header)
            if cells is None:
                break
            body.append(cells)
            last, j = _centre(rows[j]), j + 1
        if len(body) >= MIN_ROWS:
            tables.append({"headers": [h.text for h in header], "rows": body})
            i = j
        else:
            i += 1
    return tables
