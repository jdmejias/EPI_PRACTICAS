# -*- coding: utf-8 -*-
"""
Presentación final de la defensa del Proyecto ICT (11 diapositivas, 16:9) con notas del presentador,
su versión PDF, el guion de la exposición y el documento de preguntas.

Fuentes (versión vigente, Rev. 2):
  * Figuras: Sesion1..3/Figuras_PNG (láminas a 300 ppp). Solo se recortan; las láminas no se modifican.
  * Cifras:  Calculos/diseno_ict.json (el mismo archivo del que salen la memoria y el Excel) y el presupuesto
             de la memoria. El texto hablado está en contenido.py.
  * CAST60:  si existen capturas reales en Sesion3/CAST60/Capturas (08, 09, 10, 11) se insertan en la
             diapositiva 5; si no, no se muestra ningún resultado de CAST60.

Uso (desde Practica3): python Defensa/Presentacion_Final/fuentes/generar_presentacion.py
Requiere python-pptx, pymupdf, Pillow, Microsoft PowerPoint (exportación a PDF) y Microsoft Edge (guion y preguntas).
"""
import html
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Inches, Pt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import contenido as C  # noqa: E402

FUENTES = Path(__file__).resolve().parent
SALIDA = FUENTES.parent
RAIZ = SALIDA.parents[1]                      # Practica3
VISUAL = SALIDA / "Material_Visual"
PPTX = SALIDA / "Presentacion_Final_ICT.pptx"
PDF = SALIDA / "Presentacion_Final_ICT.pdf"
CAPTURAS = RAIZ / "Sesion3" / "CAST60" / "Capturas"

D = json.loads((RAIZ / "Calculos" / "diseno_ict.json").read_text(encoding="utf-8"))
_PEM = sum(it[4] * it[5] for it in D["mediciones"]["items"])        # mismas mediciones que la memoria (cap. 4)
_eur = lambda v: "{:,.2f}".format(v).replace(",", "X").replace(".", ",").replace("X", ".") + " €"
PRESUPUESTO = {"PEM": _eur(_PEM), "TOTAL": _eur(_PEM * 1.19 * 1.21)}

# ---------------------------------------------------------------- estilo
NAVY = "1F3864"
GRIS = "595959"
GRIS_C = "8C8C8C"
FONDO_P = "F3F5F9"
LINEA_P = "D5DBE6"
COL = {"RTV": "C0392B", "CP": "2E5597", "TBA": "4E8A2E", "FO": "A07A1C", "CAN": "D4A017", "GEN": NAVY, "CONF": "D35400"}
FONT = "Calibri"
W, H = 13.333, 7.5


def rgb(h):
    return RGBColor.from_string(h)


def fmt(v, n=1):
    return f"{v:.{n}f}".replace(".", ",")


# ---------------------------------------------------------------- recortes de las láminas
# Coordenadas en la vista de 2000 px de ancho de cada lámina (factor 2,4815 a 300 ppp).
RECORTES = {
    "01_Conjunto_3D": ("Sesion1", "ICT_01_Conjunto_3D", (75, 215, 1915, 905)),
    "06_Canalizacion_General": ("Sesion2", "ICT_06_Canalizacion_Recintos_General", (88, 100, 1932, 782)),
    "16_Registro_Secundario": ("Sesion2", "ICT_16_Detalle_Registro_Secundario", (95, 215, 1020, 945)),
    "08_Red_Interior_PB": ("Sesion2", "ICT_08_Red_Interior_PB", (135, 235, 1295, 1160)),
    "09_Red_Interior_P1": ("Sesion2", "ICT_09_Red_Interior_P1", (135, 235, 1295, 1160)),
    "10_Esquema_RTV": ("Sesion3", "ICT_10_Esquema_RTV", (88, 140, 1418, 1000)),
    "11_Esquema_CP": ("Sesion3", "ICT_11_Esquema_CP", (88, 160, 1418, 1000)),
    "12_Esquema_CC_TBA": ("Sesion3", "ICT_12_Esquema_CC_TBA", (88, 160, 1418, 1000)),
    "13_Esquema_FO": ("Sesion3", "ICT_13_Esquema_FO", (88, 160, 1418, 1000)),
    "14_Esquema_RITU": ("Sesion3", "ICT_14_Esquema_RITU", (215, 145, 975, 995)),
    "15_Esquema_RTR": ("Sesion3", "ICT_15_Esquema_RTR", (265, 145, 948, 1140)),
}


def recortar():
    VISUAL.mkdir(parents=True, exist_ok=True)
    out = {}
    for nombre, (ses, lam, (x0, y0, x1, y1)) in RECORTES.items():
        im = Image.open(RAIZ / ses / "Figuras_PNG" / (lam + ".png"))
        k = im.width / 2000
        c = im.crop((round(x0 * k), round(y0 * k), round(x1 * k), round(y1 * k)))
        p = VISUAL / (nombre + ".png")
        c.save(p, optimize=True)
        out[nombre] = p
    return out


def capturas_cast():
    req = ["08_Mejor_Toma.png", "09_Peor_Toma.png", "10_Niveles_Senal.png", "11_Comprobacion_Normativa_ICT.png"]
    return [CAPTURAS / r for r in req] if all((CAPTURAS / r).exists() for r in req) else []


# ---------------------------------------------------------------- utilidades de dibujo
class Lienzo:
    def __init__(self, slide):
        self.s = slide

    def texto(self, x, y, w, h, parrafos, size=14, color=GRIS, bold=False, align=PP_ALIGN.LEFT,
              anchor=MSO_ANCHOR.TOP, espacio=0, margen=0.04):
        """parrafos: str o lista de str / (str, dict) con claves size, color, bold, italic, align, bullet."""
        tb = self.s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = anchor
        for m in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
            setattr(tf, m, Inches(margen))
        if isinstance(parrafos, str):
            parrafos = [parrafos]
        for i, p in enumerate(parrafos):
            txt, o = (p, {}) if isinstance(p, str) else p
            par = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            par.alignment = o.get("align", align)
            par.space_after = Pt(o.get("espacio", espacio))
            if o.get("bullet"):
                txt = "•  " + txt
            self._runs(par, txt, o.get("size", size), o.get("color", color), o.get("bold", bold), o.get("italic", False))
        return tb

    @staticmethod
    def _runs(par, txt, size, color, bold, italic):
        # **negrita** dentro del texto
        trozos = txt.split("**")
        for j, t in enumerate(trozos):
            if not t:
                continue
            r = par.add_run()
            r.text = t
            f = r.font
            f.name = FONT
            f.size = Pt(size)
            f.bold = bold or (j % 2 == 1)
            f.italic = italic
            f.color.rgb = rgb(color)

    def caja(self, x, y, w, h, fill=FONDO_P, line=LINEA_P, lw=0.75, forma=MSO_SHAPE.RECTANGLE, radio=None):
        sh = self.s.shapes.add_shape(forma, Inches(x), Inches(y), Inches(w), Inches(h))
        sh.shadow.inherit = False
        if fill is None:
            sh.fill.background()
        else:
            sh.fill.solid()
            sh.fill.fore_color.rgb = rgb(fill)
        if line is None:
            sh.line.fill.background()
        else:
            sh.line.color.rgb = rgb(line)
            sh.line.width = Pt(lw)
        if radio is not None and forma == MSO_SHAPE.ROUNDED_RECTANGLE:
            sh.adjustments[0] = radio
        sh.text_frame.text = ""
        return sh

    def linea(self, x0, y0, x1, y1, color, ancho=2.0, dash=None):
        c = self.s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x0), Inches(y0), Inches(x1), Inches(y1))
        c.line.color.rgb = rgb(color)
        c.line.width = Pt(ancho)
        if dash:
            c.line.dash_style = dash
        return c

    def imagen(self, path, x, y, w=None, h=None, borde=True):
        """Inserta la imagen dentro del cuadro (x, y, w, h) sin deformarla, centrada."""
        im = Image.open(path)
        r = im.width / im.height
        if w and h:
            if w / h > r:
                ww, hh = h * r, h
            else:
                ww, hh = w, w / r
            x, y = x + (w - ww) / 2, y + (h - hh) / 2
        elif w:
            ww, hh = w, w / r
        else:
            ww, hh = h * r, h
        pic = self.s.shapes.add_picture(str(path), Inches(x), Inches(y), Inches(ww), Inches(hh))
        if borde:
            pic.line.color.rgb = rgb(LINEA_P)
            pic.line.width = Pt(0.75)
        return x, y, ww, hh

    def etiqueta(self, x, y, w, h, txt, color, size=12, fill="FFFFFF"):
        sh = self.caja(x, y, w, h, fill=fill, line=color, lw=1.5, forma=MSO_SHAPE.ROUNDED_RECTANGLE, radio=0.25)
        tf = sh.text_frame
        tf.word_wrap = True
        for m in ("margin_left", "margin_right"):
            setattr(tf, m, Inches(0.06))
        tf.margin_top = tf.margin_bottom = Inches(0.02)
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        par = tf.paragraphs[0]
        par.alignment = PP_ALIGN.CENTER
        self._runs(par, txt, size, color, True, False)
        return sh

    def tabla(self, x, y, w, filas, anchos, alto_fila=0.3, size=11, cab_color=NAVY, alinear=None, negrita_ult=False,
              colores_fila=None):
        n, m = len(filas), len(filas[0])
        gf = self.s.shapes.add_table(n, m, Inches(x), Inches(y), Inches(w), Inches(alto_fila * n))
        t = gf.table
        t.first_row = True
        t.horz_banding = False
        tot = sum(anchos)
        for j, a in enumerate(anchos):
            t.columns[j].width = Emu(int(Inches(w) * a / tot))
        for i in range(n):
            t.rows[i].height = Inches(alto_fila)
            for j in range(m):
                cell = t.cell(i, j)
                cell.margin_left = cell.margin_right = Inches(0.06)
                cell.margin_top = cell.margin_bottom = Inches(0.02)
                cell.vertical_anchor = MSO_ANCHOR.MIDDLE
                cell.fill.solid()
                if i == 0:
                    cell.fill.fore_color.rgb = rgb(cab_color)
                elif colores_fila and colores_fila.get(i):
                    cell.fill.fore_color.rgb = rgb(colores_fila[i])
                else:
                    cell.fill.fore_color.rgb = rgb("FFFFFF" if i % 2 else "F5F7FA")
                tf = cell.text_frame
                tf.word_wrap = True
                par = tf.paragraphs[0]
                par.alignment = (alinear[j] if alinear else (PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER))
                for r in list(par.runs):
                    r._r.getparent().remove(r._r)
                bold = i == 0 or (negrita_ult and i == n - 1)
                self._runs(par, str(filas[i][j]), size, "FFFFFF" if i == 0 else "262626", bold, False)
        return gf

    def panel(self, x, y, w, h, titulo, color, lineas, size=12.5, titulo_size=13):
        self.caja(x, y, w, h, fill=FONDO_P, line=None)
        self.caja(x, y, 0.06, h, fill=color, line=None)
        par = [(titulo, {"size": titulo_size, "bold": True, "color": color, "espacio": 4})]
        par += [(t, {"bullet": True, "espacio": 3}) for t in lineas]
        self.texto(x + 0.16, y + 0.08, w - 0.24, h - 0.12, par, size=size, color="333333")

    def kpi(self, x, y, w, h, valor, etiqueta, color):
        self.caja(x, y, w, h, fill="FFFFFF", line=LINEA_P)
        self.caja(x, y, w, 0.05, fill=color, line=None)
        self.texto(x + 0.05, y + 0.1, w - 0.1, h * 0.5, valor, size=17, color=color, bold=True, align=PP_ALIGN.CENTER)
        self.texto(x + 0.05, y + 0.1 + h * 0.45, w - 0.1, h * 0.5, etiqueta, size=11, color=GRIS, align=PP_ALIGN.CENTER)


def nueva(prs, n, titulo, subtitulo, color):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    L = Lienzo(s)
    if n > 1:
        L.caja(0.35, 0.36, 0.09, 0.72, fill=color, line=None)
        L.texto(0.55, 0.26, 12.3, 0.6, titulo, size=27, color=NAVY, bold=True)
        L.texto(0.57, 0.80, 12.3, 0.34, subtitulo, size=13.5, color=GRIS)
        L.texto(0.45, 7.07, 9.0, 0.3, "Proyecto ICT · Conjunto residencial de 13 viviendas unifamiliares · Universidad de Huelva",
                size=9.5, color=GRIS_C)
        L.texto(11.4, 7.07, 1.5, 0.3, f"{n} / 11", size=9.5, color=GRIS_C, align=PP_ALIGN.RIGHT)
    s.notes_slide.notes_text_frame.text = C.DIAPOSITIVAS[n - 1]["notas"]
    return s, L


# ---------------------------------------------------------------- cifras
def niveles_rtv():
    r = D["rtv"]
    bandas = [("TDT 470 MHz", 5, "TDT"), ("TDT 694 MHz", 6, "TDT"), ("SAT 950 MHz", 7, "SAT"),
              ("SAT 2150 MHz", 8, "SAT"), ("FM 100 MHz", 9, "FM"), ("DAB 200 MHz", 10, "DAB")]
    filas = []
    for nom, c, lim in bandas:
        mj = max((x for x in r["filas"] if x[2] == "mejor"), key=lambda x: x[c])
        # peor toma real: se excluye la toma supuesta de LC1 (local sin distribuir, toma futura de hipótesis)
        pr = min((x for x in r["filas"] if x[2] == "peor" and x[0] != "LC1"), key=lambda x: x[c])
        lo, hi = r["limites"][lim]
        filas.append([nom, f"{fmt(mj[c])} ({mj[0]})", f"{fmt(pr[c])} ({pr[0]})", f"{fmt(lo, 0)}–{fmt(hi, 0)}"])
    lc1 = [x for x in r["filas"] if x[0] == "LC1" and x[2] == "peor"][0]
    return filas, lc1


# ---------------------------------------------------------------- diapositivas
def construir(img):
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(W), Inches(H)
    d = D["datos"]
    cab, rams = D["cables"], D["ramales"]
    viv = D["comprobaciones"]["vivienda"]
    fo, tba = D["fo"], D["tba"]
    far = D["pau_mas_alejado"]

    # 1 · Portada -------------------------------------------------------------------------------
    s, L = nueva(prs, 1, "", "", NAVY)
    L.caja(0, 0, W, 0.14, fill=NAVY, line=None)
    L.texto(0.6, 0.55, 5.4, 0.7, [("UNIVERSIDAD DE HUELVA", {"bold": True, "color": NAVY, "size": 15}),
                                  ("Escuela Técnica Superior de Ingeniería", {"size": 13})], size=13)
    L.texto(0.6, 1.65, 5.6, 2.2, [("Proyecto de Infraestructura Común de Telecomunicaciones (ICT)",
                                   {"size": 31, "bold": True, "color": NAVY, "espacio": 10}),
                                  ("Conjunto residencial de 13 viviendas unifamiliares", {"size": 18, "color": "404040"})])
    L.caja(0.62, 4.15, 1.2, 0.05, fill=COL["RTV"], line=None)
    L.texto(0.6, 4.35, 5.6, 2.4, [(C.ASIGNATURA, {"bold": True, "size": 14, "color": "333333"}),
                                  (f"{C.GRADO} · {C.CURSO}", {"size": 13, "espacio": 10}),
                                  ("Integrantes", {"bold": True, "size": 13, "color": NAVY})]
           + [(n, {"size": 13}) for n in C.GRUPO], size=13)
    L.imagen(img["01_Conjunto_3D"], 6.25, 1.0, w=6.75, h=5.4, borde=False)
    L.texto(6.25, 6.55, 6.75, 0.3, "Modelo 3D del conjunto (lámina ICT-01)", size=10, color=GRIS_C, align=PP_ALIGN.CENTER)
    for i, (k, c) in enumerate([("RTV", COL["RTV"]), ("CP", COL["CP"]), ("CC-TBA", COL["TBA"]), ("FO", COL["FO"])]):
        L.etiqueta(0.6 + i * 1.05, 6.55, 0.95, 0.34, k, c, size=11)

    # 2 · Esquema 3D --------------------------------------------------------------------------------
    s, L = nueva(prs, 2, "Esquema 3D del conjunto residencial",
                 "13 viviendas en dos hileras a ambos lados del vial interior · RITU en el salón social ZC1", NAVY)
    x0, y0, ww, hh = L.imagen(img["01_Conjunto_3D"], 0.5, 1.25, w=12.33, h=4.62)
    k = ww / 1840                                    # pulgadas por unidad de la vista de 2000 px

    def P(px, py):
        return x0 + (px - 75) * k, y0 + (py - 215) * k

    ax, ay = P(330, 590)                             # RITU dentro de ZC1
    L.etiqueta(ax - 1.5, ay - 1.25, 1.75, 0.36, "RITU (en ZC1)", NAVY, size=12)
    L.linea(ax - 0.62, ay - 0.89, ax, ay - 0.02, NAVY, 1.75)
    nx, ny = P(905, 255)
    L.etiqueta(nx - 1.9, ny - 0.18, 3.8, 0.38, "Ramal Norte · V01–V06 y ZC2 (RS1–RS4)", COL["CP"], size=12)
    sx, sy = P(1330, 800)
    L.etiqueta(sx - 2.0, sy - 0.1, 4.0, 0.38, "Ramal Sur · LC1 y V07–V13 (RS5–RS8)", COL["RTV"], size=12)
    kp = [("13", "viviendas unifamiliares"), ("2 plantas", "176 m² por vivienda"), ("1 local", "LC1 · 160 m²"),
          ("2 zonas comunes", "ZC1 96 m² · ZC2 48 m² + jardín"), ("6.900 m²", "conjunto de 138 × 50 m")]
    for i, (v, e) in enumerate(kp):
        L.kpi(0.5 + i * 2.49, 6.0, 2.37, 0.95, v, e, NAVY)

    # 3 · Plano general y canalizaciones -----------------------------------------------------------
    s, L = nueva(prs, 3, "Plano general y canalizaciones ICT",
                 "8 puntos de distribución de máx. 2 usuarios, cada uno con arqueta RSn-I y registro superior RSn-S (lámina ICT-06)",
                 COL["CAN"])
    L.imagen(img["06_Canalizacion_General"], 0.45, 1.25, w=9.25, h=3.45)
    L.imagen(img["16_Registro_Secundario"], 9.9, 1.25, w=3.0, h=2.36)
    L.texto(9.9, 3.62, 3.0, 1.2, [("Dos registros por punto (ICT-16)", {"bold": True, "color": "1E6B32", "size": 12}),
                                  ("**RSn-I:** arqueta enterrada 400 × 400 × 600 (paso de la principal)", {"size": 11}),
                                  ("**RSn-S:** registro superior 450 × 450 × 150, IP55 IK10, con llave", {"size": 11})])
    ley = [("Canal. externa y de enlace", "4 × ø63 mm · enlace sup. 2 × ø40", "404040", MSO_LINE_DASH_STYLE.DASH, 3),
           ("Canal. principal (distribución)", "6 × ø50 mm · %s m de zanja" % fmt(D["L_principal_total"]), "D62728", None, 4),
           ("Canal. secundaria (dispersión)", "4 × ø25 mm por usuario", COL["CAN"], None, 4),
           ("Red interior de usuario", "tubos ø20 mm en estrella", "7F7F7F", None, 1.5)]
    L.texto(0.45, 4.85, 5.0, 0.3, "Canalizaciones", size=13, bold=True, color=NAVY)
    for i, (a, b, c, dash, wd) in enumerate(ley):
        y = 5.3 + i * 0.42
        L.linea(0.5, y + 0.12, 1.2, y + 0.12, c, wd, dash)
        L.texto(1.32, y - 0.04, 4.4, 0.34, f"**{a}** · {b}", size=12, color="333333")
    reg = [("AE · RE · RCD1 · RCD2", "arquetas 400 × 400 × 600"), ("RITU (ZC1)", "armario 2000 × 1500 × 500"),
           ("RS1–RS8", "8 RSn-I + 8 RSn-S · máx. 2 usuarios"), ("AI1–AI6", "arquetas cada ≤ 30 m"),
           ("RP", "registro de paso en fachada · arqueta RP-LC1"), ("RTR × 16", "caja 500 × 600 × 80, interior")]
    L.texto(5.85, 4.85, 4.0, 0.3, "Registros y recintos", size=13, bold=True, color=NAVY)
    for i, (a, b) in enumerate(reg):
        L.texto(5.85, 5.26 + i * 0.29, 4.2, 0.3, f"**{a}** · {b}", size=11.5, color="333333")
    L.panel(9.9, 4.95, 3.0, 1.95, "Recorrido", NAVY,
            ["AE → RE → RITU", "RITU → RCD1/RCD2 → RSn-I", "RSn-I → RSn-S (4 × ø50)", "RSn-S → RTR → tomas"],
            size=11.5, titulo_size=12.5)

    # 4 · Red interior ------------------------------------------------------------------------------
    s, L = nueva(prs, 4, "Red interior de usuario: vivienda tipo",
                 "Topología en estrella desde el RTR · un tubo ø20 por registro de toma (láminas ICT-08 e ICT-09)", COL["CP"])
    for i, (k_, t) in enumerate([("08_Red_Interior_PB", "Planta baja (ICT-08) · RTR en el vestíbulo"),
                                 ("09_Red_Interior_P1", "Planta primera (ICT-09) · llegada de 8 tubos por el forjado")]):
        x = 0.45 + i * 4.82
        L.texto(x, 1.22, 4.7, 0.3, t, size=12, bold=True, color=NAVY)
        L.imagen(img[k_], x, 1.55, w=4.7, h=3.72)
    # leyenda de símbolos
    sim = [("RTV", "Toma CC RTV", COL["RTV"]), ("RJ45", "BAT RJ45", COL["CP"]),
           ("TBA", "Toma CC TBA", COL["TBA"]), ("FO", "Toma FO", COL["FO"]),
           ("CFG", "Configurable", COL["CONF"]), ("RTR", "RTR (PAU)", "E06666")]
    L.texto(0.45, 5.42, 4.4, 0.3, "Símbolos", size=12.5, bold=True, color=NAVY)
    for i, (a, b, c) in enumerate(sim):
        col, row = i % 3, i // 3
        x, y = 0.45 + col * 1.6, 5.85 + row * 0.5
        L.etiqueta(x, y, 0.6, 0.3, a, c, size=9.5)
        L.texto(x + 0.65, y - 0.01, 0.95, 0.34, b, size=10.5, color="333333")
    # estrella
    cx, cy = 7.6, 6.12
    L.texto(5.45, 5.42, 4.4, 0.3, "Estrella desde el RTR", size=12.5, bold=True, color=NAVY)
    hojas = [("6 RTV", COL["RTV"], 6.1, 5.85), ("8 CPT · 10 RJ45", COL["CP"], 6.3, 6.55), ("2 TBA", COL["TBA"], 9.3, 5.85),
             ("1 FO", COL["FO"], 9.3, 6.55), ("1 conf.", COL["CONF"], 7.6, 6.8)]
    for t, c, hx, hy in hojas:
        L.linea(cx, cy, hx, hy, c, 2)
    L.etiqueta(cx - 0.45, cy - 0.2, 0.9, 0.4, "RTR", "C0392B", size=12, fill="FCE4E4")
    for t, c, hx, hy in hojas:
        wv = 1.55 if "RJ45" in t else 0.95
        L.etiqueta(hx - wv / 2, hy - 0.15, wv, 0.3, t, c, size=10.5)
    # columna derecha
    L.panel(10.2, 1.22, 2.7, 1.75, "Vivienda tipo", NAVY,
            ["2 plantas (PB + P1)", "4 dormitorios · 2 baños", "Cocina y salón-comedor", "**6 estancias computables**"],
            size=12)
    filas = [["Servicio", "Registros"], ["RTV", "6"], ["CPT (pares tr.)", "8 → **10 RJ45**"], ["TBA", "2"], ["FO", "1"],
             ["Configurable", "1"], ["Total", "18"]]
    L.tabla(10.2, 3.12, 2.7, filas, [1.45, 1.25], alto_fila=0.34, size=11.5, negrita_ult=True)
    L.texto(10.2, 5.65, 2.7, 1.1, [("2 BAT dobles: salón (a 0,40 m de la toma FO) y dormitorio 1.", {"size": 10.5}),
                                   (f"{viv['total_registros']} tubos ø20 · {fmt(D['tubo20_vivienda'])} m por vivienda.",
                                    {"size": 10.5})], color="333333")

    # 5 · RTV -----------------------------------------------------------------------------------------
    s, L = nueva(prs, 5, "Red de radiodifusión y televisión (RTV)",
                 "Topología árbol-rama · red duplicada: 2 cables hasta cada PAU (anexo I 3.3 y 4.1.3) · lámina ICT-10",
                 COL["RTV"])
    L.imagen(img["10_Esquema_RTV"], 0.45, 1.25, w=8.15, h=5.7)
    filas, lc1 = niveles_rtv()
    L.texto(8.85, 1.22, 4.1, 0.3, "Niveles en toma (dBµV) · cálculo del proyecto", size=12.5, bold=True, color=NAVY)
    L.tabla(8.85, 1.55, 4.05, [["Banda", "Mejor toma", "Peor toma", "Límites"]] + filas, [1.25, 1.05, 1.05, 0.7],
            alto_fila=0.31, size=10.5, cab_color=COL["RTV"])
    L.texto(8.85, 3.78, 4.05, 0.55,
            [(f"Margen mínimo **{fmt(D['rtv']['margen'])} dB** (TDT/SAT) y **{fmt(D['rtv']['margen_lo'])} dB** (FM/DAB). "
              f"Cumplen todas las tomas, también LC1, el local (toma supuesta).", {"size": 11})], color="333333")
    cast = capturas_cast()
    if cast:
        L.texto(8.85, 4.45, 4.05, 0.3, "Simulación CAST60 (capturas reales)", size=12, bold=True, color=NAVY)
        for i, p in enumerate(cast):
            L.imagen(p, 8.85 + (i % 2) * 2.05, 4.8 + (i // 2) * 1.08, w=1.98, h=1.02)
    else:
        L.panel(8.85, 4.4, 4.05, 2.55, "Distribución corregida (Rev. 3)", COL["RTV"],
                ["8 puntos de máx. 2 usuarios: ZC2 en RS4 · LC1 + V07 en RS5",
                 "Cada punto: arqueta RSn-I + registro RSn-S con 2 derivadores",
                 "RITU: mezclador 3E/2S → derivador ZC1 → repartidor N/S por cable (4 troncales)",
                 "Repartidor final en RS4 y RS8 · 32 acometidas RG-6 · cargas 75 Ω"], size=10.5, titulo_size=12)

    # 6 · CP / CPT -------------------------------------------------------------------------------------
    s, L = nueva(prs, 6, "Red de cables de pares (CP) y pares trenzados (CPT)",
                 "Más de 30 pares → multipares de 25 pares en árbol-rama · regletas en RSn-S · red interior Cat. 6 · lámina ICT-11",
                 COL["CP"])
    L.imagen(img["11_Esquema_CP"], 0.45, 1.25, w=8.3, h=5.7)
    L.caja(8.95, 1.25, 3.95, 1.0, fill=COL["CP"], line=None)
    L.texto(9.05, 1.28, 3.75, 0.95, [("¿Por qué CP?", {"bold": True, "size": 13, "color": "FFFFFF"}),
                                   (f"PAU más alejado: {far[0]} a **{fmt(far[1])} m** > 100 m "
                                    "→ distribución mediante **cables de pares**", {"size": 12.5, "color": "FFFFFF"})])
    filas = [["Pares", "Valor"], ["Demandados", f"{cab['CP_pares'][0]}"], ["Factor de reserva", "1,2 (20 %)"],
             ["Necesarios", f"{fmt(cab['CP_pares'][1])} → {cab['CP_pares'][2]}"],
             ["Límite Tema 3", f"{cab['CP_pares'][2]} ≥ 30 → multipares"], ["Instalados", "52 (2 × 25 + 2)"]]
    L.tabla(8.95, 2.45, 3.95, filas, [1.75, 2.2], alto_fila=0.32, size=11.5, cab_color=COL["CP"], negrita_ult=True)
    L.panel(8.95, 4.5, 3.95, 2.4, "Árbol-rama con pares dedicados", COL["CP"],
            [f"1 multipar de 25 pares por ramal (N {rams['Norte']['total'][0]} y S {rams['Sur']['total'][0]} en uso)",
             "Regleta en cada RSn-S (RSn-I: solo paso del cable)",
             "Cada usuario, sus pares: ninguna línea compartida",
             "RTR: PTR + multiplexor → 10 RJ45 (Cat. 6 en estrella)"], size=10.5, titulo_size=12)

    # 7 · CC-TBA -----------------------------------------------------------------------------------------
    s, L = nueva(prs, 7, "Red de cables coaxiales de banda ancha (CC-TBA)",
                 "Red del operador de cable, 5–1000 MHz con camino de retorno · topología árbol-rama · lámina ICT-12",
                 COL["TBA"])
    L.imagen(img["12_Esquema_CC_TBA"], 0.45, 1.25, w=8.3, h=5.7)
    filas = [["Resultado", "Valor"], ["Acometidas", f"{cab['TBA_coax'][0]} (sin reserva)"], ["Tomas por vivienda", "2"],
             ["Topología", "Árbol-rama (> 10 PAU)"],
             ["Atenuación máx. 86–860 MHz", f"{fmt(tba['max_directo'])} dB ≤ 36"],
             ["Retorno 5–65 MHz", f"{fmt(tba['max_retorno'])} dB ≤ 29"]]
    L.tabla(8.95, 1.25, 3.95, filas, [2.05, 1.9], alto_fila=0.36, size=11.5, cab_color=COL["TBA"])
    L.texto(8.95, 3.55, 3.95, 0.3, "Cumple el anexo II 6.4.2", size=12.5, bold=True, color=COL["TBA"])
    L.panel(8.95, 4.0, 3.95, 2.45, "TBA frente a RTV", COL["TBA"],
            ["RTV: señales captadas por la comunidad, cabecera propia, red duplicada",
             "TBA: la alimenta un operador, bidireccional (retorno 5–65 MHz), 1 acometida por PAU",
             "RITU: repartidor N/S + derivador ZC1 · RSn-S: derivador · RS4 y RS8: repartidor"], size=11, titulo_size=12)

    # 8 · FO -------------------------------------------------------------------------------------------
    s, L = nueva(prs, 8, "Red de fibra óptica (FO)",
                 "Estrella por ramales · fibra monomodo G.657.A2 en toda la red · lámina ICT-13", COL["FO"])
    L.imagen(img["13_Esquema_FO"], 0.45, 1.25, w=8.3, h=5.7)
    filas = [["Fibras", "Valor"], ["Demandadas", f"{cab['FO_fibras'][0]}"], ["Reserva", "20 %"],
             ["Necesarias", f"{fmt(cab['FO_fibras'][1])} → {cab['FO_fibras'][2]}"], ["Instaladas", "52 (2 × 24 + 4)"]]
    L.tabla(8.95, 1.25, 3.95, filas, [2.0, 1.95], alto_fila=0.33, size=12, cab_color=COL["FO"], negrita_ult=True)
    L.texto(8.95, 3.0, 3.95, 0.3, f"Balance óptico · PAU más alejado ({far[0]})", size=12.5, bold=True, color=NAVY)
    Lf = fo["longitud_m"]
    terminos = [(fmt(Lf * 0.4 / 1000, 2), "cable", f"{fmt(Lf / 1000, 3)} km × 0,40"), ("0,30", "empalmes", "3 × 0,10 dB"),
                ("1,00", "conectores", "2 × 0,50 dB")]
    for i, (v, t, e) in enumerate(terminos):
        x = 8.95 + i * 1.32
        L.kpi(x, 3.38, 1.2, 0.95, v + " dB", t, COL["FO"])
        L.texto(x, 4.33, 1.2, 0.3, e, size=9.5, color=GRIS, align=PP_ALIGN.CENTER)
        if i < 2:
            L.texto(x + 1.17, 3.6, 0.2, 0.4, "+", size=18, bold=True, color=GRIS, align=PP_ALIGN.CENTER)
    L.caja(8.95, 4.7, 3.95, 0.55, fill=COL["FO"], line=None)
    L.texto(8.95, 4.72, 3.95, 0.5, f"Total {fmt(fo['atenuacion_total'], 2)} dB ≤ {fmt(fo['limite'], 2)} dB", size=16,
            bold=True, color="FFFFFF", align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    L.panel(8.95, 5.4, 3.95, 1.5, "Elementos", COL["FO"],
            ["Registro principal óptico: salida 48 + 8, entrada 104 SC/APC",
             f"{fo['registro']['n_cajas']} cajas de segregación de 4 fibras (una por RSn-S)",
             "Acometidas de 2 fibras → roseta 2 SC/APC → toma FO del salón"], size=10.5, titulo_size=11.5)

    # 9 · RTR -------------------------------------------------------------------------------------------
    s, L = nueva(prs, 9, "Registro de terminación de red (RTR)",
                 "Frontera entre la infraestructura común y la red interior del usuario · lámina ICT-15", "E06666")
    L.imagen(img["15_Esquema_RTR"], 0.45, 1.25, w=4.3, h=5.7)
    L.texto(5.05, 1.22, 7.85, 0.6,
            [("Caja empotrada **500 × 600 × 80 mm**, siempre en el interior (anexo III 5.11) · centro a 1,80 m · "
              f"**{d['N_VIV'] + 3} RTR** en total", {"size": 12.5})], color="333333")
    filas = [["", "Vivienda (× 13)", "LC1 · local", "ZC1 · salón", "ZC2 · gimnasio"],
             ["Ubicación", "Vestíbulo PB", "Muro norte", "Muro oeste", "Muro sur"],
             ["PAU RTV", "Distrib. 2E/6S", "Distrib. 2E/2S", "Distrib. 2E/2S", "Distrib. 2E/2S"],
             ["Pares", "PTR + multiplexor", "PTR 3 pares", "PTR 2 pares", "PTR 2 pares"],
             ["PAU TBA", "1 + distrib. 2 s.", "1", "2", "2"],
             ["Roseta FO", "1 (2 SC/APC)", "1", "2", "2"],
             ["Tomas", "6 RTV · 10 RJ45 · 2 TBA · 1 FO · 1 conf.", "Sin red interior", "2 RTV · 2 RJ45 · 1 TBA",
              "2 RTV · 2 RJ45 · 1 TBA"]]
    L.tabla(5.05, 1.9, 7.85, filas, [1.05, 2.0, 1.55, 1.6, 1.65], alto_fila=0.42, size=11, cab_color=NAVY)
    L.panel(5.05, 5.05, 3.8, 1.5, "Entradas y salidas", NAVY,
            ["Entrada: 4 tubos ø25 de la secundaria (RTV, CP, TBA, FO)", "Salida: 18 tubos ø20 a las tomas (vivienda)"],
            size=11.5, titulo_size=12)
    L.panel(9.05, 5.05, 3.85, 1.5, "Además", NAVY,
            ["Espacio para ONT y router", "2 bases de enchufe 2P+T 16 A", "Servicios separados dentro de la caja"],
            size=11.5, titulo_size=12)

    # 10 · RITU ----------------------------------------------------------------------------------------
    s, L = nueva(prs, 10, "Recintos de instalaciones de telecomunicaciones",
                 "Un único recinto, el RITU, en el salón social ZC1 · lámina ICT-14", NAVY)
    L.imagen(img["14_Esquema_RITU"], 0.45, 1.25, w=5.15, h=5.7)
    trio = [("RITI", "Recinto inferior: entrada de los operadores (pares, coaxial, fibra).", "No se instala", GRIS_C),
            ("RITS", "Recinto superior: cabecera de RTV junto a las antenas.", "No se instala", GRIS_C),
            ("RITU", "Recinto único: reúne las funciones de RITI y RITS.", "Instalado en ZC1", NAVY)]
    for i, (a, b, c, col) in enumerate(trio):
        x = 5.85 + i * 2.37
        L.caja(x, 1.25, 2.25, 1.55, fill="FFFFFF" if col == GRIS_C else "E8EEF8", line=col, lw=1.5 if col == NAVY else 0.75)
        L.texto(x + 0.1, 1.3, 2.05, 1.5, [(a, {"bold": True, "size": 16, "color": col}), (b, {"size": 11, "color": "333333"}),
                                          (c, {"bold": True, "size": 11, "color": col})])
    L.panel(5.85, 2.95, 7.05, 1.35, "¿Por qué un RITU?", NAVY,
            ["Conjunto de viviendas unifamiliares de dos plantas: el reglamento admite un recinto único",
             "RITI + RITS se usan en edificios en altura: cabecera arriba, operadores abajo",
             "Junto al acceso de los operadores y bajo el mástil: enlace inferior 6,4 m y superior 4,5 m"],
            size=11.5, titulo_size=12)
    filas = [["Elemento", "Dimensiones y equipamiento"], ["Armario", "2000 × 1500 × 500 mm (mín. 2000 × 1000 × 500)"],
             ["Zona superior · RTV", "Cabecera + 2 derivadores (ZC1) + 2 repartidores N/S (necesarios)"],
             ["Zona inferior · operadores", "Regletas 6 × 10 p. · coaxial · registro óptico 104/56"],
             ["Tubos", "2 × ø40 mástil · 4 × ø63 enlace · 6 × ø50 principal"]]
    L.tabla(5.85, 4.45, 7.05, filas, [2.2, 4.85], alto_fila=0.32, size=11)
    L.panel(5.85, 6.15, 7.05, 0.78, "Seguridad", COL["RTV"],
            ["IGA 25 A + diferencial 30 mA · tierra Cu 25 mm² (R ≤ 10 Ω) · ventilación · emergencia"],
            size=11, titulo_size=11.5)

    # 11 · Conclusiones ----------------------------------------------------------------------------------
    s, L = nueva(prs, 11, "Conclusiones", "Proyecto ICT completo, dimensionado y comprobado", NAVY)
    concl = ["**Diseño integral** de la ICT del conjunto: desde la arqueta de entrada hasta cada toma.",
             "**Cuatro servicios** distribuidos: RTV duplicada, pares, coaxial TBA y fibra óptica.",
             "**Dimensionado y comprobación técnica** de cada red: niveles, atenuaciones, balance óptico y reservas.",
             "**Criterios normativos y docentes** aplicados: máx. 2 usuarios por punto, RSn-I + RSn-S, ZC2 gimnasio y RTV en el local."]
    for i, t in enumerate(concl):
        y = 1.35 + i * 0.86
        L.caja(0.5, y, 0.5, 0.5, fill=NAVY, line=None, forma=MSO_SHAPE.OVAL)
        L.texto(0.5, y + 0.05, 0.5, 0.4, str(i + 1), size=16, bold=True, color="FFFFFF", align=PP_ALIGN.CENTER)
        L.texto(1.15, y - 0.02, 5.6, 0.8, t, size=14, color="333333")
    L.imagen(img["01_Conjunto_3D"], 6.95, 1.25, w=5.95, h=2.95, borde=False)
    kp = [(f"{fmt(D['rtv']['margen'])} dB", "margen RTV mínimo", COL["RTV"]), ("52 pares", "40 necesarios", COL["CP"]),
          (f"{fmt(tba['max_directo'])} dB", "TBA ≤ 36 dB", COL["TBA"]), (f"{fmt(fo['atenuacion_total'], 2)} dB", "FO ≤ 1,55 dB", COL["FO"]),
          (PRESUPUESTO["TOTAL"], "presupuesto con IVA", NAVY)]
    for i, (v, e, c) in enumerate(kp):
        L.kpi(0.5 + i * 2.49, 4.85, 2.37, 0.95, v, e, c)
    L.caja(0, 6.05, W, 0.95, fill=NAVY, line=None)
    L.texto(0.5, 6.1, 12.3, 0.85, [("Gracias por su atención  ·  ¿Preguntas?", {"size": 24, "bold": True, "color": "FFFFFF"})],
            align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    assert len(prs.slides) == 11
    prs.save(PPTX)
    return prs


# ---------------------------------------------------------------- PDF de la presentación (PowerPoint)
def exportar_pdf():
    ps = (f"$pp = New-Object -ComObject PowerPoint.Application; "
          f"$p = $pp.Presentations.Open('{PPTX}', $true, $false, $false); "
          f"$p.SaveAs('{PDF}', 32); $p.Close(); $pp.Quit()")
    subprocess.run(["powershell", "-NoProfile", "-Command", ps], check=True)


# ---------------------------------------------------------------- guion y preguntas (HTML → PDF con Edge)
CSS = """
@page { size: A4; margin: 16mm 16mm 18mm 16mm; }
body { font-family: Calibri, 'Segoe UI', Arial, sans-serif; font-size: 10.8pt; color: #222; line-height: 1.38; }
h1 { color: #1F3864; font-size: 21pt; margin: 0 0 4px; }
.sub { color: #555; margin: 0 0 14px; }
h2 { color: #1F3864; font-size: 14pt; border-bottom: 2px solid #1F3864; padding-bottom: 3px; margin: 18px 0 8px;
     page-break-after: avoid; }
h3 { color: #1F3864; font-size: 11.5pt; margin: 10px 0 3px; page-break-after: avoid; }
.meta { color: #666; font-size: 9.5pt; margin-bottom: 6px; }
.dice { background: #F3F5F9; border-left: 4px solid #1F3864; padding: 8px 12px; margin: 6px 0 8px; font-style: italic; }
ul { margin: 2px 0 6px 18px; padding: 0; } li { margin: 1px 0; }
.q { margin: 6px 0 2px; font-weight: bold; color: #1F3864; } .a { margin: 0 0 6px 14px; }
table { border-collapse: collapse; width: 100%; margin: 6px 0 10px; font-size: 10pt; }
th { background: #1F3864; color: #fff; text-align: left; padding: 4px 6px; } td { border: 1px solid #ccc; padding: 3px 6px; }
.slide { page-break-inside: auto; } .bloque { page-break-inside: avoid; }
"""


def esc(t):
    return html.escape(t).replace("**", "")


def guion_html():
    h = [f"<h1>Guion de la exposición · Proyecto ICT</h1>",
         f"<p class='sub'>Conjunto residencial de 13 viviendas unifamiliares · {C.ASIGNATURA} · {C.CURSO}</p>",
         "<h2>Cómo usar este guion</h2><ul>"
         "<li>Sigue las 11 diapositivas en el mismo orden. Para cada una: lo que se ve, lo que hay que contar, por qué se "
         "decidió así, qué señalar, los datos que conviene recordar y las preguntas probables.</li>"
         "<li>El texto en cursiva es una forma natural de decirlo. No hace falta memorizarlo: basta con entender la idea "
         "y apoyarse en la figura. Las mismas frases están en las notas del PowerPoint.</li>"
         "<li>La rúbrica de defensa no fija la duración. Se propone <b>unos 12 minutos</b> más preguntas; si el profesor "
         "indica otro tiempo, recortad primero los datos de las diapositivas 3 y 5.</li>"
         "<li>La rúbrica pesa: claridad y expresión oral 30 %, diseño conforme a la norma 25 %, dominio técnico 25 %, "
         "seguridad 10 %, recursos visuales 5 % e interacción 5 %. Nombrad cada elemento por su nombre (AE, RITU, RS, RTR, "
         "PAU…) y mencionad las medidas de seguridad en la diapositiva 10.</li></ul>",
         "<table><tr><th>Diap.</th><th>Contenido</th><th>Tiempo</th><th>Quién (propuesta)</th></tr>"]
    for i, dd in enumerate(C.DIAPOSITIVAS):
        h.append(f"<tr><td>{i + 1}</td><td>{esc(dd['titulo'])}</td><td>{C.TIEMPOS[i]}</td><td>{C.REPARTO[i]}</td></tr>")
    h.append("</table>")
    for i, dd in enumerate(C.DIAPOSITIVAS):
        h.append(f"<div class='slide'><h2>Diapositiva {i + 1} · {esc(dd['titulo'])}</h2>"
                 f"<p class='meta'>Tiempo orientativo {C.TIEMPOS[i]} · {C.REPARTO[i]}</p>")
        h.append(f"<h3>Qué estamos mostrando</h3><p>{esc(dd['muestra'])}</p>")
        h.append(f"<h3>Cómo decirlo</h3><div class='dice'>{esc(dd['notas'])}</div>")
        h.append("<h3>Qué debemos explicar</h3><ul>" + "".join(f"<li>{esc(t)}</li>" for t in dd["explicar"]) + "</ul>")
        h.append(f"<h3>Por qué se tomó esta decisión</h3><p>{esc(dd['porque'])}</p>")
        h.append("<h3>Qué señalar en la figura</h3><ul>" + "".join(f"<li>{esc(t)}</li>" for t in dd["senalar"]) + "</ul>")
        h.append("<h3>Datos para recordar</h3><ul>" + "".join(f"<li>{esc(t)}</li>" for t in dd["datos"]) + "</ul>")
        if dd["preguntas"]:
            h.append("<h3>Posibles preguntas</h3>")
            for q, a in dd["preguntas"]:
                h.append(f"<div class='bloque'><p class='q'>{esc(q)}</p><p class='a'>{esc(a)}</p></div>")
        h.append("</div>")
    return "".join(h)


def preguntas_html():
    h = ["<h1>Preguntas probables en la defensa</h1>",
         "<p class='sub'>Proyecto ICT · 13 viviendas unifamiliares · respuestas breves y técnicamente correctas. "
         "Las cifras son las de la memoria Rev. 2.</p>"]
    for i, dd in enumerate(C.DIAPOSITIVAS):
        if dd["preguntas"]:
            h.append(f"<h2>Diapositiva {i + 1} · {esc(dd['titulo'])}</h2>")
            for q, a in dd["preguntas"]:
                h.append(f"<div class='bloque'><p class='q'>{esc(q)}</p><p class='a'>{esc(a)}</p></div>")
    for crit, qs in C.PREGUNTAS_GENERALES.items():
        h.append(f"<h2>{esc(crit)}</h2>")
        for q, a in qs:
            h.append(f"<div class='bloque'><p class='q'>{esc(q)}</p><p class='a'>{esc(a)}</p></div>")
    h.append("<h2>Consejos para responder</h2><ul><li>Repetid la pregunta en voz alta y responded primero con la idea "
             "principal y después con el dato.</li><li>Si no sabéis una cifra, decid dónde está (memoria, Excel o lámina) en "
             "lugar de inventarla.</li><li>Si la pregunta es sobre CAST60, explicad que las cifras presentadas son del cálculo "
             "propio y que el modelo de CAST60 está en Sesion3/CAST60.</li></ul>")
    return "".join(h)


def edge_pdf(cuerpo, titulo, destino):
    tmp = FUENTES / (destino.stem + ".html")
    tmp.write_text(f"<!doctype html><html lang='es'><head><meta charset='utf-8'><title>{titulo}</title>"
                   f"<style>{CSS}</style></head><body>{cuerpo}</body></html>", encoding="utf-8")
    edge = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
    subprocess.run([edge, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={destino}", tmp.as_uri()], check=True, capture_output=True)


def main():
    img = recortar()
    construir(img)
    exportar_pdf()
    edge_pdf(guion_html(), "Guion de la exposición ICT", SALIDA / "Guion_Exposicion_ICT.pdf")
    edge_pdf(preguntas_html(), "Preguntas de la defensa ICT", SALIDA / "Preguntas_Defensa_ICT.pdf")
    print("Presentación:", PPTX.name, "· PDF:", PDF.name, "· CAST60:", "capturas" if capturas_cast() else "sin capturas")


if __name__ == "__main__":
    main()
