"""Extrae el texto de los PDF de bibliografia/pendientes/ a bibliografia/texto/.

Cada página va precedida de una marca "=== Página N ===", para poder buscar un
término y citar su página. Uso:  python bibliografia/extraer.py
"""
import pathlib
import pymupdf  # PyMuPDF

BASE = pathlib.Path(__file__).resolve().parent
for pdf in sorted((BASE / "pendientes").glob("*.pdf")):
    out = BASE / "texto" / (pdf.stem + ".txt")
    with pymupdf.open(pdf) as doc:
        parts = [f"=== Página {i} ===\n{page.get_text()}" for i, page in enumerate(doc, 1)]
    out.write_text("\n".join(parts), encoding="utf-8")
    print(f"{pdf.name}: {len(parts)} páginas -> texto/{out.name}")
