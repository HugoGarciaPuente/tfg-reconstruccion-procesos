"""Patch the hand-edited illustrated diagrams in place (does not regenerate them):
coherence fixes + an 'Evaluación (por definir)' panel on each diagram."""
import base64, pathlib, urllib.request
from xml.sax.saxutils import escape

ROOT = pathlib.Path(__file__).resolve().parent.parent
ICON = ROOT / "iconos" / "flask-conical.svg"
if not ICON.exists():
    url = "https://cdn.jsdelivr.net/npm/lucide-static@0.460.0/icons/flask-conical.svg"
    req = urllib.request.Request(url, headers={"User-Agent": "diagram-builder"})
    ICON.write_bytes(urllib.request.urlopen(req, timeout=20).read())
svg = ICON.read_text(encoding="utf-8").replace("currentColor", "#64748B")
URI = "data:image/svg+xml," + base64.b64encode(svg.encode()).decode()

q = lambda s: escape(s, {'"': "&quot;"})
DASHED = ("rounded=1;arcSize=4;whiteSpace=wrap;html=1;dashed=1;dashPattern=6 4;fillColor=#F8FAFC;"
          "strokeColor=#94A3B8;strokeWidth=1.5;verticalAlign=top;align=left;spacingLeft=14;spacingRight=12;"
          "spacingTop=78;fontSize=11;fontColor=#475569;fontFamily=Helvetica;")
PILL = ("rounded=1;arcSize=50;html=1;fillColor=#FEF3C7;strokeColor=#F59E0B;fontColor=#92400E;"
        "fontSize=10;fontStyle=1;fontFamily=Helvetica;")
TXT = "text;html=1;whiteSpace=wrap;align=left;verticalAlign=middle;fontSize=11;fontColor=#475569;fontFamily=Helvetica;"

def cell(cid, style, x, y, w, h, value="", parent="1"):
    return (f'<mxCell id="{cid}" value="{q(value)}" style="{style}" vertex="1" parent="{parent}">'
            f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry" /></mxCell>')

def panel(x, y, w, h, body):
    title = "<b style='font-size:15px;color:#334155'>Evaluación</b>"
    return "".join([
        cell("eval", DASHED, x, y, w, h, body),
        cell("eval_t", "text;html=1;align=left;verticalAlign=middle;fontFamily=Helvetica;", 62, 14, 140, 26, title, "eval"),
        cell("eval_c", "ellipse;html=1;fillColor=#E2E8F0;strokeColor=none;", 14, 12, 40, 40, "", "eval"),
        cell("eval_i", f"shape=image;html=1;aspect=fixed;imageAspect=1;image={URI};", 22, 20, 24, 24, "", "eval"),
        cell("eval_p", PILL, 62, 42, 92, 20, "POR DEFINIR", "eval"),
    ])

def edge(eid, s, t, extra=""):
    st = ("edgeStyle=orthogonalEdgeStyle;rounded=1;html=1;dashed=1;dashPattern=6 4;strokeColor=#94A3B8;"
          "strokeWidth=1.5;endArrow=open;endSize=8;" + extra)
    return (f'<mxCell id="{eid}" value="" style="{st}" edge="1" parent="1" source="{s}" target="{t}">'
            f'<mxGeometry relative="1" as="geometry" /></mxCell>')

def legend(x, y):
    return (cell("legEval", "rounded=1;html=1;dashed=1;dashPattern=6 4;fillColor=#F8FAFC;strokeColor=#94A3B8;", x, y + 6, 26, 16)
            + cell("legEvalt", TXT, x + 32, y, 260, 28, "Por definir"))

def patch(name, replacements, additions):
    p = ROOT / name
    s = p.read_text(encoding="utf-8")
    if 'id="eval"' in s:
        print(name, "already patched"); return
    for a, b in replacements:
        assert s.count(a) == 1, (name, a)
        s = s.replace(a, b)
    assert s.count("</root>") == 1
    s = s.replace("</root>", additions + "</root>")
    p.write_text(s, encoding="utf-8")
    print(name, "ok")

# ---- data flow
flow_body = ("Aún no se sabe cómo abordarla: depende de si habrá sesiones de referencia "
             "(pregrabadas, o grabadas y etiquetadas a mano).<br><br><b>Posibles medidas</b><br>"
             "• Actividades, tareas y casos frente a la referencia (fases 5 y 6)<br>"
             "• Evidencias que respaldan cada elemento (fase 5)<br>"
             "• Aporte de cada modalidad (fase 4)<br>"
             "• Efecto del grado de anonimización (fase 3)<br>"
             "• Comparación con un enfoque más simple y entre modelos<br>"
             "• Completar el proceso siguiendo el manual (fase 9)")
patch("flujo-datos-ilustrado.drawio",
      [("(formato estandar)", "(formato estándar)"),
       ('value="modelo revisado"', 'value="modelo y propuestas revisados"'),
       ("(ZIP, capturas y audio en MinIO)", "(capturas y audio, ya anonimizados, en MinIO)")],
      panel(1450, 70, 240, 690, flow_body)
      + edge("ev1", "eval", "b1", "exitX=0;exitY=0.145;entryX=1;entryY=0.5;")
      + edge("ev2", "eval", "b2", "exitX=0;exitY=0.5;entryX=1;entryY=0.5;")
      + edge("ev3", "eval", "b3", "exitX=0;exitY=0.855;entryX=1;entryY=0.5;")
      + legend(1150, 832))

# ---- architecture
arq_body = ("Compararía los resultados guardados en la base de datos con sesiones de referencia.<br><br>"
            "Aún no se sabe cómo abordarla: con qué sesiones, qué métricas ni con qué herramienta.")
patch("arquitectura-ilustrada.drawio",
      [("ZIP, capturas y audio", "ZIP (temporal), capturas y audio")],
      panel(1540, 70, 220, 560, arq_body) + legend(20, 672))
