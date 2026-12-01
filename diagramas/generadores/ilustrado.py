"""Generate the illustrated diagrams:
  arquitectura-ilustrada.drawio  and  flujo-datos-ilustrado.drawio
Icons come from diagramas/iconos/ (run iconos.py first) and are embedded as
data URIs, so the files are self-contained.
"""
import base64, pathlib
from xml.sax.saxutils import escape

ROOT = pathlib.Path(__file__).resolve().parent.parent
ICONS = ROOT / "iconos"

def icon_uri(name, color="#334155"):
    svg = (ICONS / f"{name}.svg").read_text(encoding="utf-8")
    svg = svg.replace("currentColor", color)
    return "data:image/svg+xml," + base64.b64encode(svg.encode("utf-8")).decode("ascii")

def q(s):  # escape for an XML attribute
    return escape(s, {'"': "&quot;"})

def label(title, sub="", title_size=14):
    s = f"<b style='font-size:{title_size}px'>{title}</b>"
    if sub:
        s += f"<br><span style='font-size:11px;color:#64748B'>{sub}</span>"
    return s

CARD = ("rounded=1;arcSize=10;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#D5DCE6;"
        "shadow=1;verticalAlign=top;spacingTop={top};spacingLeft=8;spacingRight=8;fontSize=12;"
        "fontColor=#1F2937;fontFamily=Helvetica;")
EDGE = ("edgeStyle=orthogonalEdgeStyle;rounded=1;orthogonalLoop=1;jettySize=auto;html=1;"
        "endArrow=block;endFill=1;endSize=7;strokeColor=#64748B;strokeWidth=2;fontSize=11;"
        "fontColor=#334155;labelBackgroundColor=#FFFFFF;fontFamily=Helvetica;")

class Page:
    def __init__(self):
        self.cells = ['<mxCell id="0" />', '<mxCell id="1" parent="0" />']

    def add(self, cid, style, x, y, w, h, value="", parent="1"):
        self.cells.append(f'<mxCell id="{cid}" value="{q(value)}" style="{style}" vertex="1" parent="{parent}">'
                          f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry" /></mxCell>')

    def image(self, cid, uri, x, y, size, parent):
        self.add(cid, f"shape=image;html=1;aspect=fixed;imageAspect=1;image={uri};", x, y, size, size, parent=parent)

    def zone(self, cid, x, y, w, h, title, fill, font, gradient):
        self.add(cid, f"rounded=1;arcSize=3;html=1;whiteSpace=wrap;fillColor={fill};gradientColor={gradient};"
                      f"gradientDirection=south;strokeColor=none;verticalAlign=top;align=left;spacingLeft=16;"
                      f"spacingTop=8;fontSize=13;fontStyle=1;fontColor={font};fontFamily=Helvetica;",
                 x, y, w, h, title)

    def card(self, cid, x, y, w, h, title, sub, uri, accent=None, icon_size=40, badge_fill=None, top=None):
        style = CARD.format(top=top or 66)  # same title line on every card
        if accent:
            style += f"strokeColor={accent};strokeWidth=2;"
        self.add(cid, style, x, y, w, h, label(title, sub))
        if badge_fill:  # icon inside a tinted circle
            d = icon_size + 18
            self.add(cid + "_c", f"ellipse;html=1;fillColor={badge_fill};strokeColor=none;", (w - d) / 2, 10, d, d, parent=cid)
            self.image(cid + "_i", uri, (w - icon_size) / 2, 19, icon_size, cid)
        else:
            self.image(cid + "_i", uri, (w - icon_size) / 2, 12, icon_size, cid)

    def number(self, cid, n, fill, parent):
        self.add(cid, f"ellipse;html=1;fillColor={fill};strokeColor=#FFFFFF;strokeWidth=2;fontColor=#FFFFFF;"
                      f"fontStyle=1;fontSize=13;fontFamily=Helvetica;", -12, -12, 30, 30, str(n), parent=parent)

    def edge(self, eid, s, t, text, extra="", points=(), offset=None):
        geo = '<mxGeometry relative="1" as="geometry">'
        if points:
            geo += '<Array as="points">' + "".join(f'<mxPoint x="{a}" y="{b}" />' for a, b in points) + '</Array>'
        if offset:
            geo += f'<mxPoint x="{offset[0]}" y="{offset[1]}" as="offset" />'
        geo += '</mxGeometry>'
        self.cells.append(f'<mxCell id="{eid}" value="{q(text)}" style="{EDGE}{extra}" edge="1" parent="1" '
                          f'source="{s}" target="{t}">{geo}</mxCell>')

    def text(self, cid, x, y, w, h, value, size=11, color="#475569", bold=False):
        self.add(cid, f"text;html=1;whiteSpace=wrap;align=left;verticalAlign=middle;fontSize={size};"
                      f"fontColor={color};fontStyle={1 if bold else 0};fontFamily=Helvetica;", x, y, w, h, value)

    def xml(self, pid, name):
        return (f'<diagram id="{pid}" name="{name}"><mxGraphModel grid="1" gridSize="10" background="#FFFFFF">'
                f'<root>{"".join(self.cells)}</root></mxGraphModel></diagram>')

def write(path, *pages):
    path.write_text('<?xml version="1.0" encoding="UTF-8"?><mxfile host="drawio">' + "".join(pages) + '</mxfile>',
                    encoding="utf-8")

ORANGE = "#EA580C"
H = lambda a, b: f"exitX={a[0]};exitY={a[1]};entryX={b[0]};entryY={b[1]};"
R, L, T, B = (1, 0.5), (0, 0.5), (0.5, 0), (0.5, 1)

# ---------------------------------------------------------------- architecture
BLUE, PURPLE, CYAN, GREEN, TEAL = "#4F46E5", "#A21CAF", "#0891B2", "#15803D", "#0F766E"
a = Page()
a.text("title", 20, 15, 1400, 36, "Arquitectura: pipeline de reconstrucción y banco de pruebas", size=20, color="#0F172A", bold=True)
a.zone("zA", 20, 70, 620, 250, "Grabación · equipo con Windows", "#EEF2FF", "#3730A3", "#F8F9FF")
a.zone("zP", 680, 70, 620, 250, "Pipeline de reconstrucción", "#ECFEFF", "#155E75", "#F7FEFF")
a.zone("zS", 1340, 70, 200, 250, "Salida", "#F0FDF4", "#15803D", "#F9FEFA")
a.zone("zB", 20, 360, 900, 260, "Banco de pruebas", "#FFF7ED", "#C2410C", "#FFFCF8")
a.cells[-1] = a.cells[-1].replace("spacingLeft=16;", "spacingLeft=200;")  # keep the title clear of the guiones edge
a.zone("zC", 960, 360, 580, 260, "Modelos de IA · intercambiables, local o API", "#FDF4FF", "#86198F", "#FFFAFF")

def acard(cid, x, y, w, title, sub, icon, color, tint, accent=None, h=130):
    a.card(cid, x, y, w, h, title, sub, icon_uri(icon, color), accent=accent, badge_fill=tint, icon_size=28)

acard("agente", 40, 115, 160, "Agente", "Ejecuta los guiones en el escritorio", "bot", BLUE, "#E0E7FF")
acard("snap", 240, 115, 160, "SnapProcess", "Graba clics, capturas y voz si la hay", "mouse-pointer-click", BLUE, "#E0E7FF")
acard("envio", 440, 115, 180, "Servicio de envío", "Vigila la carpeta y envía cada sesión cerrada", "folder-search", BLUE, "#E0E7FF")
acard("prep", 700, 115, 170, "Preparación", "Línea temporal de eventos; secretos ocultos", "list-ordered", CYAN, "#CFFAFE")
acard("enr", 900, 115, 170, "Enriquecimiento", "Eventos · imagen · voz, cada uno activable", "layers", CYAN, "#CFFAFE")
acard("rec", 1100, 115, 180, "Reconstrucción y BPMN", "Variantes, decisiones y fricciones", "puzzle", CYAN, "#CFFAFE", accent=ORANGE)
acard("visor", 1360, 115, 160, "Visor navegable", "BPMN 2.0 con sus evidencias", "workflow", GREEN, "#DCFCE7")

acard("guiones", 40, 410, 180, "Guiones", "Procesos de oficina con su BPMN de referencia", "scroll-text", ORANGE, "#FFEDD5")
acard("informe", 260, 410, 180, "Comparativa", "Qué estrategia conviene según acierto y coste", "chart-column", ORANGE, "#FFEDD5")
acard("eval", 480, 410, 180, "Evaluación", "BPMN generado frente al de referencia", "target", ORANGE, "#FFEDD5", accent=ORANGE)
acard("ejec", 700, 410, 200, "Ejecutor de estrategias", "Tipo de entrada × tipo de modelo", "sliders-horizontal", ORANGE, "#FFEDD5")
acard("voz", 990, 410, 160, "Voz", "Transcripción", "mic", PURPLE, "#FAE8FF")
acard("vision", 1170, 410, 160, "Visión", "Capturas y su texto", "eye", PURPLE, "#FAE8FF")
acard("llm", 1350, 410, 160, "Lenguaje", "Reconstrucción y BPMN", "message-square", PURPLE, "#FAE8FF")

a.edge("a1", "guiones", "agente", "guiones", H((0.444, 0), B))
a.edge("a2", "agente", "snap", "", H(R, L))
a.edge("a3", "snap", "envio", "", H(R, L))
a.edge("a4", "envio", "prep", "sesión", H(R, L))
a.edge("a5", "prep", "enr", "", H(R, L))
a.edge("a6", "enr", "rec", "", H(R, L))
a.edge("a7", "rec", "visor", "BPMN", H(R, L))
both = "startArrow=block;startFill=1;startSize=7;"
a.edge("a8", "ejec", "zP", "ejecuta cada estrategia<br>y recoge BPMN, tiempo y coste", H(T, (0.177, 1)) + both)
a.edge("a9", "zP", "zC", "usa los modelos<br>de la estrategia", H((0.8, 1), (0.372, 0)))
a.edge("a10", "ejec", "eval", "", H(L, R))
a.edge("a11", "eval", "informe", "", H(L, R))
a.edge("a12", "guiones", "eval", "BPMN de referencia", H(B, B), points=[(130, 595), (570, 595)])
a.add("legA", f"rounded=1;html=1;fillColor=#FFFFFF;strokeColor={ORANGE};strokeWidth=2;", 20, 642, 26, 16)
a.text("legAt", 54, 638, 1200, 24, "Destacado: núcleo del trabajo (reconstrucción y evaluación). Las tecnologías concretas se eligen durante el trabajo.")
write(ROOT / "arquitectura-ilustrada.drawio", a.xml("arq", "Arquitectura"))

# ---------------------------------------------------------------- data flow
f = Page()
C = [60, 390, 720, 1050]
W = 220
f.text("title", 30, 15, 1300, 36, "Flujo de datos: del guion al BPMN y a la comparativa de estrategias", size=20, color="#0F172A", bold=True)
f.zone("b1", 30, 70, 1270, 200, "GENERACIÓN DE DATOS", "#EEF2FF", "#3730A3", "#F8F9FF")
f.zone("b2", 30, 300, 1270, 250, "PIPELINE · una ejecución por estrategia", "#ECFEFF", "#155E75", "#F7FEFF")
f.zone("b3", 30, 580, 1270, 200, "RESULTADOS Y EVALUACIÓN", "#FFF7ED", "#C2410C", "#FFFCF8")

def node(cid, x, y, h, title, sub, icon, color, tint, n=None, accent=None):
    f.card(cid, x, y, W, h, title, sub, icon_uri(icon, color), accent=accent, badge_fill=tint, icon_size=26)
    if n:
        f.number(cid + "_n", n, accent or color, cid)

node("g", C[0], 110, 130, "Guion", "Pasos, datos, variantes y fricciones de un proceso", "scroll-text", BLUE, "#E0E7FF")
node("ag", C[1], 110, 130, "Agente", "Ejecuta el guion en el escritorio", "bot", BLUE, "#E0E7FF")
node("sn", C[2], 110, 130, "SnapProcess", "Graba clics, capturas y voz si la hay", "mouse-pointer-click", BLUE, "#E0E7FF")
node("f1", C[3], 110, 130, "Captura y envío", "El servicio detecta la sesión cerrada y la envía", "folder-search", BLUE, "#E0E7FF", n=1)
node("est", C[0], 345, 170, "Estrategia", "Qué entradas se usan y qué modelos (local o API, tamaño…)", "sliders-horizontal", ORANGE, "#FFEDD5")
node("f4", C[1], 345, 170, "Reconstrucción y BPMN", "Actividades y casos · variantes<br>decisiones con su condición<br>fricciones y tiempo perdido<br>evidencias", "puzzle", CYAN, "#CFFAFE", n=4, accent=ORANGE)
node("f3", C[2], 345, 170, "Enriquecimiento", "Eventos · imagen · voz<br>cada entrada activable", "layers", CYAN, "#CFFAFE", n=3)
node("f2", C[3], 345, 170, "Preparación", "Línea temporal de eventos<br>ruido marcado, secretos ocultos", "list-ordered", CYAN, "#CFFAFE", n=2)
node("f5", C[1], 620, 130, "Visor navegable", "BPMN 2.0 con decisiones, fricciones y evidencias", "workflow", GREEN, "#DCFCE7", n=5)
node("ev", C[2], 620, 130, "Evaluación", "BPMN generado frente al de referencia", "target", ORANGE, "#FFEDD5", accent=ORANGE)
node("cmp", C[3], 620, 130, "Comparativa", "Acierto, tiempo y coste de cada estrategia", "chart-column", ORANGE, "#FFEDD5")

f.edge("e1", "g", "ag", "pasos y datos", H(R, L))
f.edge("e2", "ag", "sn", "acciones en pantalla", H(R, L))
f.edge("e3", "sn", "f1", "carpeta de la sesión", H(R, L))
f.edge("e4", "f1", "f2", "session.json, capturas, voz", H(B, T))
f.edge("e5", "f2", "f3", "eventos", H(L, R))
f.edge("e6", "f3", "f4", "anotaciones", H(L, R))
f.edge("e7", "est", "f4", "entradas y modelos", H(R, L))
f.edge("e8", "f4", "f5", "BPMN", H(B, T))
f.edge("e9", "f4", "ev", "BPMN, tiempo y coste", H((0.8, 1), (0.2, 0)), points=[(566, 565), (764, 565)])
f.edge("e10", "ev", "cmp", "acierto", H(R, L))
f.edge("e11", "g", "ev", "BPMN de referencia", H(L, B) + "dashed=1;", points=[(15, 175), (15, 805), (830, 805)])
f.text("nota", 30, 815, 1000, 30, "Cada sesión se procesa una vez por estrategia. Las sesiones de evaluación se mantienen separadas "
       "de las usadas para ajustar el sistema.")
f.add("legF1", f"rounded=1;html=1;fillColor=#FFFFFF;strokeColor={ORANGE};strokeWidth=2;", 1060, 822, 26, 16)
f.text("legF1t", 1092, 816, 220, 28, "Núcleo del trabajo")
write(ROOT / "flujo-datos-ilustrado.drawio", f.xml("flujo", "Flujo de datos"))
print("ok")
