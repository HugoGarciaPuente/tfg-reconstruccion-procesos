"""Download the icons used by the illustrated diagrams into diagramas/iconos/.

- Generic icons: Lucide (ISC license), pinned version, from jsDelivr.
- Technology logos: Simple Icons (CC0), from cdn.simpleicons.org (brand colour).
Run once; the generators embed the SVGs into the .drawio files, so the
diagrams need no network afterwards.
"""
import pathlib, sys, urllib.request

LUCIDE = "https://cdn.jsdelivr.net/npm/lucide-static@0.460.0/icons/{}.svg"
SIMPLE = "https://cdn.simpleicons.org/{}"
lucide = ["user", "mouse-pointer-click", "monitor", "cpu", "mic", "eye", "message-square",
          "file-archive", "list-ordered", "eye-off", "layers", "puzzle", "git-merge",
          "lightbulb", "message-circle-question", "book-open", "database", "hard-drive",
          "bot", "scroll-text", "folder-search", "workflow", "sliders-horizontal", "target", "chart-column"]
simple = ["python", "fastapi", "postgresql", "redis", "minio", "docker"]

out = pathlib.Path(__file__).resolve().parent.parent / "iconos"
out.mkdir(exist_ok=True)
ok = True
for name, url in [(n, LUCIDE.format(n)) for n in lucide] + [("logo-" + n, SIMPLE.format(n)) for n in simple]:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "diagram-builder"})
        data = urllib.request.urlopen(req, timeout=20).read()
        (out / f"{name}.svg").write_bytes(data)
        print("ok  ", name)
    except Exception as exc:  # report and continue
        ok = False
        print("FAIL", name, exc)
sys.exit(0 if ok else 1)
