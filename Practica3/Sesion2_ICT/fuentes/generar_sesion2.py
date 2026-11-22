# -*- coding: utf-8 -*-
"""
Proyecto ICT - Universidad de Huelva - Sesión 2
Láminas de canalización, redes y recintos dibujadas SOBRE la base de la Sesión 1.

  ICT_06  Canalización y recintos sobre el plano general (2.4)
  ICT_07  Canalización y recintos: detalle LC1 / ZC1 (RITU) / ZC2 (2.4)
  ICT_08  Red interior de usuario - planta baja (2.5)
  ICT_09  Red interior de usuario - planta primera (2.5)
  ICT_10  Esquema red RTV (2.6)
  ICT_11  Esquema red de cables de pares CP (2.7)
  ICT_12  Esquema red de cables coaxiales CC-TBA (2.8)
  ICT_13  Esquema red de fibra óptica FO (2.9)
  ICT_14  Esquema del RITU (2.10)
  ICT_15  Esquema del RTR (2.11)

Las capas arquitectónicas (A-*) se copian literalmente de los SVG de la Sesión 1,
de modo que la geometría es idéntica; encima se dibujan las capas ICT-*.

Uso: python generar_sesion2.py <carpeta_svg_sesion1> <carpeta_salida>
"""
import json
import math
import os
import re
import subprocess
import sys
from collections import OrderedDict
from xml.sax.saxutils import escape

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import diseno_ict as D  # noqa: E402

S1 = sys.argv[1] if len(sys.argv) > 1 else "../Sesion1_Esquemas"
OUT = sys.argv[2] if len(sys.argv) > 2 else "."
FECHA = "22/11/2026"
FONT = "Arial, Helvetica, sans-serif"
TOTAL_HOJAS = 15

# ---------------------------------------------------------------- gama de colores (pizarra)
C_EXT = "#3c3c3c"        # canalización externa / enlace
C_PRINC = "#d62828"      # canalización principal - red de distribución (rojo)
C_SEC = "#d9a400"        # canalización secundaria - red de dispersión (amarillo)
C_RTR = "#f4978e"        # registro de terminación de red (rosa / salmón)
C_RITU = "#9cc3e6"       # recinto
C_RS = "#ffffff"         # registros (arquetas)
SRV = OrderedDict([("RTV", ("#1f5fbf", "TV", "Radiodifusión y televisión (coaxial)")),
                   ("CPT", ("#2a9d3a", "RJ", "Pares trenzados cat. 6 (BAT RJ45)")),
                   ("TBA", ("#e07b00", "TB", "Coaxial TBA (cable)")),
                   ("FO", ("#8e44ad", "FO", "Fibra óptica")),
                   ("CFG", ("#6b6b6b", "C", "Registro de toma configurable"))])


def fmt(v, d=2):
    return ("%.*f" % (d, v)).replace(".", ",")


def style(fill="none", stroke="#000", sw=0.25, dash=None, op=None):
    s = ' fill="%s"' % fill
    if stroke:
        s += ' stroke="%s" stroke-width="%.3f" stroke-linejoin="round" stroke-linecap="round"' % (stroke, sw)
        if dash:
            s += ' stroke-dasharray="%s"' % dash
    else:
        s += ' stroke="none"'
    if op is not None:
        s += ' opacity="%.2f"' % op
    return s


# ================================================================ SVG
class Sheet:
    def __init__(self, code, title):
        self.code, self.title = code, title
        self.layers = OrderedDict()

    def layer(self, name, label, raw=None):
        self.layers[name] = [label, [] if raw is None else [raw]]

    def add(self, layer, s):
        self.layers[layer][1].append(s)

    def prect(self, L, x, y, w, h, fill="none", stroke="#000", sw=0.25, dash=None, rx=0):
        r = ' rx="%.2f"' % rx if rx else ""
        self.add(L, '<rect x="%.3f" y="%.3f" width="%.3f" height="%.3f"%s%s/>' % (x, y, w, h, r,
                                                                                  style(fill, stroke, sw, dash)))

    def ppath(self, L, pts, close=False, fill="none", stroke="#000", sw=0.25, dash=None):
        d = "M " + " L ".join("%.3f,%.3f" % p for p in pts) + (" Z" if close else "")
        self.add(L, '<path d="%s"%s/>' % (d, style(fill, stroke, sw, dash)))

    def pcircle(self, L, x, y, r, fill="none", stroke="#000", sw=0.25):
        self.add(L, '<circle cx="%.3f" cy="%.3f" r="%.3f"%s/>' % (x, y, r, style(fill, stroke, sw)))

    def ptext(self, L, x, y, txt, size=2.5, anchor="middle", weight="normal", fill="#000", rot=0.0,
              halo=False, italic=False):
        tr = ' transform="rotate(%.2f %.3f %.3f)"' % (-rot, x, y) if rot else ""
        h = (' stroke="#ffffff" stroke-width="%.2f" stroke-linejoin="round" paint-order="stroke"'
             % (size * 0.35)) if halo else ""
        it = ' font-style="italic"' if italic else ""
        self.add(L, '<text x="%.3f" y="%.3f" font-family="%s" font-size="%.2f" font-weight="%s" '
                    'text-anchor="%s" dominant-baseline="central" fill="%s"%s%s%s>%s</text>'
                 % (x, y, FONT, size, weight, anchor, fill, it, h, tr, escape(txt)))

    def ptexts(self, L, x, y, lines, size=2.4, lead=1.5, **kw):
        for i, ln in enumerate(lines):
            if isinstance(ln, tuple):
                self.ptext(L, x, y + i * size * lead, ln[0], size=size, weight=ln[1], **kw)
            else:
                dx = size * 1.3 if ln.startswith("  ") else 0.0
                self.ptext(L, x + dx, y + i * size * lead, ln.strip(), size=size, **kw)

    def write(self, path):
        out = ['<?xml version="1.0" encoding="UTF-8" standalone="no"?>',
               '<svg xmlns="http://www.w3.org/2000/svg" '
               'xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" '
               'width="420mm" height="297mm" viewBox="0 0 420 297" version="1.1">',
               '<title>%s</title>' % escape(self.code + " - " + self.title),
               '<rect id="fondo" x="0" y="0" width="420" height="297" fill="#ffffff"/>']
        for n, (lab, items) in self.layers.items():
            out.append('<g id="%s" inkscape:groupmode="layer" inkscape:label="%s">'
                       % (n, escape(n + " | " + lab)))
            out.extend(items)
            out.append("</g>")
        out.append("</svg>")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(out))


def clip_seg(p, q, box):
    """Liang-Barsky: recorta el segmento p-q al rectángulo box=(x0,y0,x1,y1)."""
    x0, y0, x1, y1 = box
    dx, dy = q[0] - p[0], q[1] - p[1]
    t0, t1 = 0.0, 1.0
    for pp, qq in ((-dx, p[0] - x0), (dx, x1 - p[0]), (-dy, p[1] - y0), (dy, y1 - p[1])):
        if abs(pp) < 1e-12:
            if qq < 0:
                return None
            continue
        t = qq / pp
        if pp < 0:
            t0 = max(t0, t)
        else:
            t1 = min(t1, t)
        if t0 > t1:
            return None
    return (p[0] + t0 * dx, p[1] + t0 * dy), (p[0] + t1 * dx, p[1] + t1 * dy)


class View:
    """Coordenadas del mundo (m) -> papel (mm), con recorte opcional."""

    def __init__(self, sh, scale, wx0, wy1, px0, py0, clip=None):
        self.sh, self.k = sh, 1000.0 / scale
        self.wx0, self.wy1, self.px0, self.py0 = wx0, wy1, px0, py0
        self.clip = clip

    def P(self, x, y):
        return (self.px0 + (x - self.wx0) * self.k, self.py0 + (self.wy1 - y) * self.k)

    def inside(self, x, y):
        if not self.clip:
            return True
        x0, y0, x1, y1 = self.clip
        return x0 <= x <= x1 and y0 <= y <= y1

    def line(self, L, pts, stroke="#000", sw=0.3, dash=None):
        segs = list(zip(pts, pts[1:]))
        run = []
        for a, b in segs:
            c = clip_seg(a, b, self.clip) if self.clip else (a, b)
            if c is None:
                if len(run) > 1:
                    self.sh.ppath(L, [self.P(*q) for q in run], stroke=stroke, sw=sw, dash=dash)
                run = []
                continue
            if run and math.dist(run[-1], c[0]) < 1e-9:
                run.append(c[1])
            else:
                if len(run) > 1:
                    self.sh.ppath(L, [self.P(*q) for q in run], stroke=stroke, sw=sw, dash=dash)
                run = [c[0], c[1]]
        if len(run) > 1:
            self.sh.ppath(L, [self.P(*q) for q in run], stroke=stroke, sw=sw, dash=dash)

    def box(self, L, x, y, w, h, fill="#fff", stroke="#000", sw=0.3, dash=None):
        """Rectángulo centrado en (x, y) de w x h metros."""
        if not self.inside(x, y):
            return
        a = self.P(x - w / 2, y + h / 2)
        self.sh.prect(L, a[0], a[1], w * self.k, h * self.k, fill=fill, stroke=stroke, sw=sw, dash=dash)

    def pbox(self, L, x, y, wmm, hmm, fill="#fff", stroke="#000", sw=0.3):
        """Símbolo de tamaño fijo en papel (mm) centrado en (x, y)."""
        if not self.inside(x, y):
            return
        px, py = self.P(x, y)
        self.sh.prect(L, px - wmm / 2, py - hmm / 2, wmm, hmm, fill=fill, stroke=stroke, sw=sw)

    def text(self, L, x, y, txt, size=2.0, dx=0.0, dy=0.0, **kw):
        if not self.inside(x, y):
            return
        px, py = self.P(x, y)
        self.sh.ptext(L, px + dx, py + dy, txt, size, **kw)


# ================================================================ base Sesión 1
LAYER_RE = re.compile(r'<g id="(A-[^"]+)"[^>]*inkscape:label="([^"]*)"[^>]*>(.*?)</g>', re.S)


def base_from(sh, svg_name, skip=()):
    with open(os.path.join(S1, svg_name), encoding="utf-8") as fh:
        txt = fh.read()
    for lid, lab, body in LAYER_RE.findall(txt):
        if lid in skip:
            continue
        sh.layer(lid, lab.split("|", 1)[-1].strip() + " (Sesión 1)", body)


# ================================================================ cajetín y utilidades de papel
def frame(sh, code, plano, escala, hoja, fase="Sesión 2 · Canalización, redes y recintos ICT"):
    L = "P-MARCO"
    sh.prect(L, 10, 10, 400, 277, stroke="#000", sw=0.7)
    x0, y0, w = 285.0, 235.0, 125.0
    rows = [9, 7, 8, 11, 8.5, 8.5]
    sh.prect(L, x0, y0, w, sum(rows), fill="#ffffff", stroke="#000", sw=0.5)
    y = y0
    for h in rows[:-1]:
        y += h
        sh.ppath(L, [(x0, y), (x0 + w, y)], sw=0.25)
    sh.ptext(L, x0 + w / 2, y0 + 4.5, "UNIVERSIDAD DE HUELVA · E.T.S. de Ingeniería", 3.0, weight="bold")
    sh.ptext(L, x0 + w / 2, y0 + 12.5, "Diseño de Infraestructura Común de Telecomunicaciones", 2.4)
    sh.ptext(L, x0 + w / 2, y0 + 20, "Proyecto ICT · Conjunto residencial de 13 viviendas unifamiliares",
             2.3, weight="bold")
    sh.ptext(L, x0 + w / 2, y0 + 29.5, plano, 3.4 if len(plano) < 48 else 2.9, weight="bold")
    yr = y0 + 35 + 4.25
    for xs, txt in ((x0 + 3, "Plano: " + code), (x0 + 50, "Escala: " + escala), (x0 + 95, "Hoja: " + hoja)):
        sh.ptext(L, xs, yr, txt, 2.6, anchor="start")
    for xs in (x0 + 47, x0 + 92):
        sh.ppath(L, [(xs, y0 + 35), (xs, y0 + 43.5)], sw=0.25)
    sh.ptext(L, x0 + 3, y0 + 47.75, fase, 2.3, anchor="start")
    sh.ptext(L, x0 + w - 3, y0 + 47.75, FECHA, 2.3, anchor="end")


def hoja(n):
    return "%d/%d" % (n, TOTAL_HOJAS)


def north_arrow(sh, x, y, r=7.0):
    L = "P-LEYENDA"
    sh.ppath(L, [(x, y - r), (x + r * 0.45, y + r * 0.6), (x, y)], close=True, fill="#000", sw=0.2)
    sh.ppath(L, [(x, y - r), (x - r * 0.45, y + r * 0.6), (x, y)], close=True, fill="#fff", sw=0.2)
    sh.ptext(L, x, y - r - 3.2, "N", 3.5, weight="bold")


def scale_bar(sh, x, y, k, meters, step):
    L = "P-LEYENDA"
    n = int(meters / step)
    for i in range(n):
        sh.prect(L, x + i * step * k, y, step * k, 1.6, fill="#000" if i % 2 == 0 else "#fff", sw=0.2)
    for i in range(n + 1):
        sh.ptext(L, x + i * step * k, y + 4.2, "%d" % (i * step), 2.0)
    sh.ptext(L, x + n * step * k + 3, y + 0.8, "m", 2.2, anchor="start")


def table(sh, L, x, y, cols, rows, size=2.1, rh=5.0, head_fill="#eeeeee", bold_last=False):
    """cols = [(título, ancho, anclaje)], rows = listas de textos."""
    xs = [x]
    for _, w, _ in cols:
        xs.append(xs[-1] + w)
    allrows = [[c[0] for c in cols]] + rows
    for i, r in enumerate(allrows):
        yy = y + i * rh
        fill = head_fill if i == 0 or (bold_last and i == len(allrows) - 1) else "none"
        sh.prect(L, x, yy, xs[-1] - x, rh, fill=fill, sw=0.2)
        for j, (cell, (_, w, anc)) in enumerate(zip(r, cols)):
            tx = {"start": xs[j] + 1.2, "end": xs[j + 1] - 1.2, "middle": (xs[j] + xs[j + 1]) / 2}[anc]
            sh.ptext(L, tx, yy + rh / 2, str(cell), size, anchor=anc,
                     weight="bold" if i == 0 or (bold_last and i == len(allrows) - 1) else "normal")
        for xv in xs[1:-1]:
            sh.ppath(L, [(xv, yy), (xv, yy + rh)], sw=0.15)
    return y + len(allrows) * rh


# ---------------------------------------------------------------- símbolos de leyenda
def leg_line(sh, x, y, color, label, sw=0.8, dash=None, size=2.3):
    sh.ppath("P-LEYENDA", [(x, y), (x + 10, y)], stroke=color, sw=sw, dash=dash)
    sh.ptext("P-LEYENDA", x + 13, y, label, size, anchor="start")


def leg_box(sh, x, y, fill, label, txt="", stroke="#000", size=2.3, w=6.0, h=4.0):
    sh.prect("P-LEYENDA", x + 5 - w / 2, y - h / 2, w, h, fill=fill, stroke=stroke, sw=0.3)
    if txt:
        sh.ptext("P-LEYENDA", x + 5, y, txt, 1.8, weight="bold", fill=stroke if fill == "#ffffff" else "#000")
    sh.ptext("P-LEYENDA", x + 13, y, label, size, anchor="start")


def toma_symbol(sh, L, px, py, srv, s=2.4):
    col, lab, _ = SRV[srv]
    sh.prect(L, px - s / 2, py - s / 2, s, s, fill="#ffffff", stroke=col, sw=0.35)
    sh.ptext(L, px, py, lab, s * 0.55, weight="bold", fill=col)


# ================================================================ ICT-06: plano general
def ict_site_layers(sh):
    for n, lab in (("ICT-CANAL-EXTERNA", "Canalización externa y de enlace (4 tubos ø63)"),
                   ("ICT-CANAL-PRINCIPAL", "Canalización principal - red de distribución (6 tubos ø50)"),
                   ("ICT-CANAL-SECUNDARIA", "Canalización secundaria - red de dispersión (4 tubos ø25)"),
                   ("ICT-RECINTOS", "RITU y captación"),
                   ("ICT-REGISTROS", "Arqueta de entrada, registro de enlace, RCD y registros secundarios"),
                   ("ICT-RTR", "Registros de terminación de red"),
                   ("ICT-TEXTOS", "Rótulos ICT")):
        sh.layer(n, lab)


def draw_ict_site(v, detail=False, labels=True):
    sw_p = 0.9 if not detail else 1.2
    sw_s = 0.55 if not detail else 0.8
    reg = 2.6 if not detail else 2.6           # tamaño de símbolo de arqueta (mm de papel)
    # canalización externa y de enlace
    v.line("ICT-CANAL-EXTERNA", D.EXTERNA + D.ENLACE[1:], stroke=C_EXT, sw=sw_p * 0.8, dash="2,0.8")
    # principal
    for k, pts in D.PRINCIPAL.items():
        v.line("ICT-CANAL-PRINCIPAL", pts, stroke=C_PRINC, sw=sw_p)
    # secundaria
    for rs, ps in D.RS_PAU.items():
        for p in ps:
            v.line("ICT-CANAL-SECUNDARIA", D.secundaria_path(rs, p), stroke=C_SEC, sw=sw_s)
    v.line("ICT-CANAL-SECUNDARIA", D.ZC1_PATH, stroke=C_SEC, sw=sw_s)
    # recintos y registros
    if detail:
        x0, y0, x1, y1 = D.RITU
        v.box("ICT-RECINTOS", (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0, fill=C_RITU, sw=0.4)
    else:
        v.pbox("ICT-RECINTOS", 5.05, 42.2, 5.0, 2.6, fill=C_RITU, sw=0.35)
    mx, my = D.MASTIL
    if v.inside(mx, my):
        px, py = v.P(mx, my)
        v.sh.pcircle("ICT-RECINTOS", px, py, 1.3, fill="#fff", stroke="#000", sw=0.3)
        v.sh.ppath("ICT-RECINTOS", [(px - 1.0, py - 1.0), (px + 1.0, py + 1.0)], sw=0.3)
        v.sh.ppath("ICT-RECINTOS", [(px - 1.0, py + 1.0), (px + 1.0, py - 1.0)], sw=0.3)
        v.sh.ppath("ICT-RECINTOS", [(px, py - 1.3), (px, py - 3.6), (px - 1.4, py - 4.6)], sw=0.3)
        v.sh.ppath("ICT-RECINTOS", [(px, py - 3.6), (px + 1.4, py - 4.6)], sw=0.3)
    for name, (x, y) in [("AE", D.AE), ("RE", D.RE), ("RCD1", D.RCD1)] + list(D.RS.items()):
        fill = "#ffffff" if name.startswith("RS") else "#e6e6e6"
        v.pbox("ICT-REGISTROS", x, y, reg, reg, fill=fill, stroke="#000", sw=0.35)
        if name in ("RE", "RCD1") or name.startswith("RS"):
            pass
    # RTR
    for p in list(D.HOUSES) + ["LC1", "ZC1", "ZC2"]:
        x, y = D.rtr_world(p)
        if detail:
            v.pbox("ICT-RTR", x, y, 2.4, 1.6, fill=C_RTR, stroke="#7a1f14", sw=0.3)
        else:
            v.pbox("ICT-RTR", x, y, 1.9, 1.3, fill=C_RTR, stroke="#7a1f14", sw=0.3)
    if not labels:
        return
    T = "ICT-TEXTOS"
    s = 1.8 if not detail else 2.2
    for name, (x, y) in D.RS.items():
        dy = (-3.0 if y > 25 else 3.0) if not detail else (-3.4 if y > 25 else 3.4)
        if name == "RS8":
            v.text(T, x, y, "RS8", s, dx=4.0 if not detail else 2.6, dy=0, anchor="start",
                   weight="bold", halo=True)
            continue
        v.text(T, x, y, name, s, dy=dy, weight="bold", halo=True)
    v.text(T, D.RCD1[0], D.RCD1[1], "RCD1", s, dx=3.0 if not detail else 2.4, dy=-2.4 if not detail else 0,
           anchor="start", weight="bold", halo=True)
    v.text(T, D.AE[0], D.AE[1], "AE", s, dy=-2.8, weight="bold", halo=True)
    v.text(T, D.RE[0], D.RE[1], "RE", s, dy=-2.8 if not detail else -2.6, weight="bold", halo=True)


def sheet_06():
    sh = Sheet("ICT-06", "Canalización y recintos - plano general")
    base_from(sh, "ICT_02_Plano_General_2D.svg", skip=("A-AGRUPACION",))
    ict_site_layers(sh)
    sh.layer("P-MARCO", "Marco y cajetín")
    sh.layer("P-LEYENDA", "Leyenda, cuadros y notas")
    v = View(sh, 400, -13.0, 54.0, 17.0, 20.0)
    draw_ict_site(v)
    T = "ICT-TEXTOS"
    # rótulos de recintos
    v.text(T, 5.05, 42.2, "RITU", 1.9, dx=0, dy=0, weight="bold")
    v.text(T, 7.6, 45.6, "Mástil RTV (cubierta ZC1)", 1.6, anchor="start", halo=True)
    # tubos y longitudes de la canalización principal
    lab = {"RCD1-RS1": (21.0, 29.25), "RS1-RS2": (56.0, 29.25), "RS2-RS3": (88.0, 29.25),
           "RS8-RS4": (21.0, 20.75), "RS4-RS5": (56.0, 20.75), "RS5-RS6": (88.0, 20.75),
           "RS6-RS7": (115.0, 20.75)}
    for k, (x, y) in lab.items():
        L = D.plen(D.PRINCIPAL[k])
        v.text(T, x, y, "6×ø50 · %s m" % fmt(L, 1), 1.6, dy=(-1.9 if y > 25 else 1.9), fill=C_PRINC,
               weight="bold", halo=True)
    v.text(T, 2.8, 35.0, "6×ø50", 1.6, dx=-1.6, anchor="end", fill=C_PRINC, weight="bold", halo=True, rot=90)
    v.text(T, -1.0, 46.6, "4×ø63", 1.6, fill=C_EXT, weight="bold", halo=True)
    for x, y in ((33.0, 31.0), (65.0, 31.0), (97.0, 31.0), (34.0, 19.0), (66.0, 19.0), (98.0, 19.0),
                 (128.0, 19.0)):
        v.text(T, x, y, "4×ø25", 1.5, dy=(1.6 if y > 25 else -1.6), fill="#8a6a00", weight="bold", halo=True)
    v.text(T, 116.0, 29.75, "4×ø25 → ZC2", 1.5, dy=-1.6, fill="#8a6a00", weight="bold", halo=True)
    for p in D.HOUSES:
        x, y = D.rtr_world(p)
        v.text(T, x, y, "RTR", 1.4, dx=2.0, anchor="start", fill="#7a1f14", halo=True)
    for p in ("LC1", "ZC2"):
        x, y = D.rtr_world(p)
        v.text(T, x, y, "RTR " + p, 1.5, dx=1.8, anchor="start", fill="#7a1f14", weight="bold", halo=True)
    x, y = D.rtr_world("ZC1")
    v.text(T, x, y, "RTR ZC1", 1.5, dx=1.8, anchor="start", fill="#7a1f14", weight="bold", halo=True)

    L = "P-LEYENDA"
    sh.ptext(L, 17, 180, "CANALIZACIÓN Y RECINTOS DE LA ICT · PLANO GENERAL", 4.4, anchor="start", weight="bold")
    sh.ptext(L, 17, 186.5, "Trazado sobre el plano 2.2 (ICT-02): 14 PAU (13 viviendas + LC1) y 2 estancias comunes "
             "(ZC1, ZC2) · RITU en ZC1 · canalización subterránea por aceras", 2.5, anchor="start")
    x, y = 17, 196
    sh.ptext(L, x, y, "LEYENDA", 2.8, anchor="start", weight="bold")
    items = [("line", C_EXT, "Canal. externa y de enlace · 4 tubos ø63 mm", 0.8, "2,0.8"),
             ("line", C_PRINC, "Canal. principal (red de distribución) · 6 tubos ø50", 1.0, None),
             ("line", C_SEC, "Canal. secundaria (red de dispersión) · 4 tubos ø25", 0.7, None),
             ("box", C_RITU, "RITU · recinto único 2000×1500×500 mm", "", "#000"),
             ("box", "#e6e6e6", "AE / RE / RCD · arqueta de entrada, enlace, cambio dir.", "", "#000"),
             ("box", "#ffffff", "RS · registro secundario (arqueta 400×400×600)", "", "#000"),
             ("box", C_RTR, "RTR · registro de terminación de red 500×600×80", "", "#7a1f14")]
    for i, it in enumerate(items):
        col, rowi = divmod(i, 3)
        xx, yy = x + col * 88, y + 7 + rowi * 6.0
        if it[0] == "line":
            leg_line(sh, xx, yy, it[1], it[2], sw=it[3], dash=it[4], size=2.2)
        else:
            leg_box(sh, xx, yy, it[1], it[2], stroke=it[4], size=2.2, w=4.5, h=3.2)
    north_arrow(sh, 262, 238, r=7)
    scale_bar(sh, 205, 250, 2.5, 20, 5)
    sh.ptext(L, 227, 259, "Escala 1:400 (A3)", 2.2)
    # cuadro de registros secundarios
    X, Y = 17, 232
    sh.ptext(L, X, Y - 4.5, "REGISTROS SECUNDARIOS Y PAU / ESTANCIAS COMUNES SERVIDOS", 2.6, anchor="start",
             weight="bold")
    rows = []
    for rs, ps in D.RS_PAU.items():
        ram = next(k for k, vv in D.RAMALES.items() if rs in vv)
        far = max(D.route_to(p)[0] for p in ps)
        rows.append([rs, ram, ", ".join(ps), fmt(far, 1)])
    rows.append(["RITU", "—", "ZC1 (directo, interior)", fmt(D.route_to("ZC1")[0], 1)])
    table(sh, L, X, Y, [("Registro", 20, "middle"), ("Ramal", 16, "middle"), ("Sirve a", 52, "start"),
                        ("Dist. máx. RITU→RTR (m)", 38, "middle")], rows, size=2.0, rh=4.6)
    X = 287
    sh.ptext(L, X, 180, "NOTAS", 2.8, anchor="start", weight="bold")
    far, dfar = json_data["pau_mas_alejado"]
    notas = ["1. Cotas y longitudes en metros, medidas sobre el trazado.",
             "2. Canalización principal en zanja bajo acera, tubos de",
             "    PVC/PE ø50 en prisma de hormigón, con hilo guía.",
             "3. Registros secundarios: arquetas 400×400×600 mm en",
             "    acera (zona común), a menos de 50 m entre registros.",
             "4. Cruce del vial interior en RCD1–RS8 (tubos hormigonados).",
             "5. PAU más alejado: %s a %s m del RITU (> 100 m):" % (far, fmt(dfar, 1)),
             "    red de telefonía con cables de pares (CP).",
             "6. Símbolos de registros fuera de escala para su lectura."]
    sh.ptexts(L, X, 186.5, notas, size=2.1, lead=1.6, anchor="start")
    frame(sh, "ICT-06", "Canalización y recintos · Plano general", "1:400", hoja(6))
    return sh


# ================================================================ ICT-07: detalle LC1 / ZC1 / ZC2
def sheet_07():
    sh = Sheet("ICT-07", "Canalización y recintos - detalle")
    base_from(sh, "ICT_05_Local_y_Zonas_Comunes.svg")
    ict_site_layers(sh)
    sh.layer("P-MARCO", "Marco y cajetín")
    sh.layer("P-LEYENDA", "Títulos, cuadros y notas")
    views = [(-3.0, 23.0, -1.0, 22.0, 20.0, "A · LOCAL COMERCIAL LC1 · RS8 y RTR"),
             (-1.0, 23.0, 28.0, 51.5, 162.0, "B · ZONA COMÚN ZC1 · AE, RE, RITU y RCD1"),
             (121.0, 139.5, 28.0, 51.5, 294.0, "C · ZONA COMÚN ZC2 · RTR exterior")]
    py0 = 42.0
    T = "ICT-TEXTOS"
    for x0, x1, y0, y1, px0, title in views:
        v = View(sh, 200, x0, y1, px0, py0, clip=(x0, y0, x1, y1))
        draw_ict_site(v, detail=True)
        pw, ph = (x1 - x0) * v.k, (y1 - y0) * v.k
        sh.prect("P-LEYENDA", px0, py0, pw, ph, stroke="#555", sw=0.3)
        sh.ptext("P-LEYENDA", px0, py0 - 5, title, 3.0, anchor="start", weight="bold")
        sh.ptext("P-LEYENDA", px0 + pw, py0 - 5, "E 1:200", 2.6, anchor="end")
        if x0 < 0 and y0 < 0:
            v.text(T, 3.6, 14.66, "RTR LC1", 2.0, dx=2.0, dy=3.0, anchor="start", fill="#7a1f14", weight="bold",
                   halo=True)
            v.text(T, 2.8, 17.0, "4×ø25", 2.0, dx=-1.5, anchor="end", fill="#8a6a00", weight="bold", halo=True)
            v.text(T, 14.0, 20.75, "6×ø50 → RS4", 2.0, dy=-2.8, fill=C_PRINC, weight="bold", halo=True)
            v.text(T, 2.8, 21.6, "↑ RCD1", 2.0, dx=2.0, anchor="start", fill=C_PRINC, weight="bold", halo=True)
        elif x0 < 0:
            v.text(T, 5.05, 42.45, "RITU", 2.2, dy=-5.0, weight="bold", halo=True)
            v.text(T, 5.05, 42.45, "2000×1500×500", 1.7, dy=-2.9, halo=True)
            v.text(T, 6.6, 41.6, "Mástil RTV en cubierta", 1.8, dx=3.0, anchor="start", halo=True)
            v.text(T, 6.6, 41.6, "2×ø40 (enlace superior)", 1.8, dx=3.0, dy=2.6, anchor="start", halo=True)
            v.text(T, 1.4, 44.5, "4×ø63", 2.0, dy=-2.6, fill=C_EXT, weight="bold", halo=True)
            v.text(T, 2.8, 36.0, "6×ø50", 2.0, dx=-1.8, anchor="end", fill=C_PRINC, weight="bold", halo=True)
            v.text(T, 14.0, 29.25, "6×ø50 → RS1", 2.0, dy=-2.8, fill=C_PRINC, weight="bold", halo=True)
            v.text(T, 2.8, 28.5, "↓ RS8", 2.0, dx=2.0, anchor="start", fill=C_PRINC, weight="bold", halo=True)
            v.text(T, 4.34, 36.05, "RTR ZC1", 2.0, dx=2.2, anchor="start", fill="#7a1f14", weight="bold", halo=True)
            v.text(T, 4.45, 39.4, "4×ø25", 1.8, dx=2.0, anchor="start", fill="#8a6a00", weight="bold", halo=True)
        else:
            v.text(T, 123.0, 31.0, "RTR ZC2 (armario IP55)", 2.0, dx=2.2, anchor="start", fill="#7a1f14",
                   weight="bold", halo=True)
            v.text(T, 124.0, 29.75, "4×ø25 desde RS3", 1.8, dy=2.6, anchor="start", fill="#8a6a00",
                   weight="bold", halo=True)
    L = "P-LEYENDA"
    sh.ptext(L, 20, 19, "CANALIZACIÓN Y RECINTOS · DETALLE DE LC1, ZC1 Y ZC2", 5.0, anchor="start", weight="bold")
    sh.ptext(L, 20, 26, "Detalle a E 1:200 sobre el plano ICT-05 (Sesión 1). Misma geometría y trazado que ICT-06.",
             2.6, anchor="start")
    X, Y = 20, 172
    sh.ptext(L, X, Y, "CUADRO DE RECINTOS Y REGISTROS", 2.8, anchor="start", weight="bold")
    rows = [["AE", "Arqueta de entrada", "400×400×600", "1", "Acera vial público"],
            ["RE", "Registro de enlace (arqueta)", "450×450×150", "1", "Parcela ZC1"],
            ["RITU", "Recinto único (armario)", "2000×1500×500", "1", "Interior ZC1, muro norte"],
            ["RCD1", "Registro de cambio de dirección", "400×400×600", "1", "Acera norte"],
            ["RS1–RS8", "Registro secundario (arqueta)", "400×400×600", "8", "Aceras (zona común)"],
            ["RTR", "Registro de terminación de red", "500×600×80", "16", "Viviendas, LC1, ZC1, ZC2*"],
            ["RT", "Registro de toma", "64×64×42", "17/viv.", "Estancias (ver ICT-08/09)"]]
    yb = table(sh, L, X, Y + 4, [("Elemento", 18, "middle"), ("Descripción", 52, "start"),
                                  ("Dim. (mm)", 26, "middle"), ("Ud.", 14, "middle"),
                                  ("Ubicación", 45, "start")], rows, size=2.0, rh=4.6)
    sh.ptext(L, X, yb + 3.5, "* RTR de ZC2 en armario exterior estanco IP55 (zona verde sin edificación).", 2.0,
             anchor="start")
    X2 = 185
    sh.ptext(L, X2, Y, "CUADRO DE CANALIZACIONES", 2.8, anchor="start", weight="bold")
    rows = [["Externa", "AE → límite", "4 × ø63", fmt(json_data["L_externa"], 1)],
            ["Enlace inferior", "Límite → RE → RITU", "4 × ø63", fmt(json_data["L_enlace"], 1)],
            ["Enlace superior", "Mástil → RITU", "2 × ø40", fmt(json_data["L_enlace_sup"], 1)],
            ["Principal", "RITU → RCD1 → RS", "6 × ø50", fmt(json_data["L_principal_total"], 1)],
            ["Secundaria", "RS → RTR", "4 × ø25", fmt(json_data["L_secundaria_total"], 1)],
            ["Interior usuario", "RTR → RT (estrella)", "1 × ø20 por RT", "%s / viv." %
             fmt(json_data["tubo20_vivienda"], 1)]]
    table(sh, L, X2, Y + 4, [("Tramo", 25, "start"), ("Recorrido", 34, "start"), ("Tubos", 24, "middle"),
                             ("Zanja (m)", 18, "middle")], rows, size=2.0, rh=4.6)
    X3, Y3 = 20, 230
    sh.ptext(L, X3, Y3, "LEYENDA ICT", 2.8, anchor="start", weight="bold")
    leg_line(sh, X3, Y3 + 7, C_EXT, "Externa / enlace (4×ø63)", sw=0.9, dash="2,0.8", size=2.2)
    leg_line(sh, X3 + 62, Y3 + 7, C_PRINC, "Principal (6×ø50)", sw=1.2, size=2.2)
    leg_line(sh, X3 + 124, Y3 + 7, C_SEC, "Secundaria (4×ø25)", sw=0.8, size=2.2)
    leg_box(sh, X3, Y3 + 14, C_RITU, "RITU", w=5, h=3.2, size=2.2)
    leg_box(sh, X3 + 62, Y3 + 14, "#e6e6e6", "AE / RE / RCD", w=3.2, h=3.2, size=2.2)
    leg_box(sh, X3 + 124, Y3 + 14, "#ffffff", "Registro secundario RS", w=3.2, h=3.2, size=2.2)
    leg_box(sh, X3, Y3 + 21, C_RTR, "RTR", stroke="#7a1f14", w=4, h=2.8, size=2.2)
    sh.ptexts(L, X3 + 62, Y3 + 21, ["Pasamuros: punto de entrada general en el muro oeste de ZC1 (RE→RITU).",
                                    "RITU con puerta metálica, ventilación, alumbrado y toma de tierra."],
              size=2.1, lead=1.5, anchor="start")
    north_arrow(sh, 262, 255, r=7)
    frame(sh, "ICT-07", "Canalización y recintos · Detalle LC1, ZC1, ZC2", "1:200", hoja(7))
    return sh


# ================================================================ ICT-08 / ICT-09: red interior
def sheet_riu(planta, code, n):
    sh = Sheet(code, "Red interior de usuario - " + ("planta baja" if planta == "PB" else "planta primera"))
    base_from(sh, "ICT_03_Vivienda_Planta_Baja.svg" if planta == "PB" else "ICT_04_Vivienda_Planta_Primera.svg")
    for n_, lab in (("ICT-RIU-CANAL-SECUNDARIA", "Llegada de la canalización secundaria (4×ø25)"),
                    ("ICT-RIU-CANALIZACION", "Canalización interior de usuario (tubos ø20, en estrella)"),
                    ("ICT-RIU-RTR", "Registro de terminación de red"),
                    ("ICT-RIU-TOMAS", "Registros de toma"), ("ICT-TEXTOS", "Rótulos ICT"),
                    ("P-MARCO", "Marco y cajetín"), ("P-LEYENDA", "Leyenda, cuadros y notas")):
        sh.layer(n_, lab)
    v = View(sh, 50, -1.5, 9.0, 17.0, 34.0)
    lst = D.TOMAS[planta]
    for _, srv, _, ruta in lst:
        v.line("ICT-RIU-CANALIZACION", ruta, stroke=SRV[srv][0], sw=0.45)
    rx, ry = D.RTR_LOCAL
    if planta == "PB":
        ex = D.ENTRY_LOCAL[0]
        v.line("ICT-RIU-CANAL-SECUNDARIA", [(ex, -1.3), (ex, 2.55), (rx + 0.06, 2.55)], stroke=C_SEC, sw=1.3)
        v.text("ICT-TEXTOS", ex, -1.0, "Canalización secundaria 4×ø25 desde RS", 2.2, dx=2.0, anchor="start",
               fill="#8a6a00", weight="bold", halo=True)
        a = v.P(rx - 0.04, ry + 0.25)
        sh.prect("ICT-RIU-RTR", a[0], a[1], 0.2 * v.k, 0.5 * v.k, fill=C_RTR, stroke="#7a1f14", sw=0.35)
        v.text("ICT-TEXTOS", rx, ry, "RTR", 2.6, dx=6.5, dy=-1.6, anchor="start", weight="bold", fill="#7a1f14",
               halo=True)
        v.text("ICT-TEXTOS", rx, ry, "500×600×80", 2.0, dx=6.5, dy=1.2, anchor="start", fill="#7a1f14",
               halo=True)
        v.text("ICT-TEXTOS", rx, ry, "h = 1,80 m (centro)", 2.0, dx=6.5, dy=3.7, anchor="start",
               fill="#7a1f14", halo=True)
    else:
        px, py = v.P(rx, ry)
        sh.pcircle("ICT-RIU-RTR", px, py, 2.6, fill="#ffffff", stroke="#7a1f14", sw=0.4)
        sh.ppath("ICT-RIU-RTR", [(px - 1.6, py + 1.6), (px + 1.6, py - 1.6)], stroke="#7a1f14", sw=0.4)
        sh.ppath("ICT-RIU-RTR", [(px + 0.2, py - 1.6), (px + 1.6, py - 1.6), (px + 1.6, py - 0.2)],
                 stroke="#7a1f14", sw=0.4)
        v.text("ICT-TEXTOS", rx, ry, "Llegada de 8 tubos ø20", 2.1, dx=4.0, dy=-1.4, anchor="start",
               weight="bold", fill="#7a1f14", halo=True)
        v.text("ICT-TEXTOS", rx, ry, "desde el RTR de PB (por forjado)", 2.0, dx=4.0, dy=1.2, anchor="start",
               fill="#7a1f14", halo=True)
    for est, srv, (tx, ty), _ in lst:
        px, py = v.P(tx, ty)
        toma_symbol(sh, "ICT-RIU-TOMAS", px, py, srv, s=3.6 if srv != "CFG" else 3.2)
    # panel derecho
    L = "P-LEYENDA"
    X = 300.0
    titulo = "PLANTA BAJA" if planta == "PB" else "PLANTA PRIMERA"
    sh.ptext(L, 20, 19, "RED INTERIOR DE USUARIO · VIVIENDA TIPO · %s" % titulo, 5.0, anchor="start", weight="bold")
    sh.ptext(L, 20, 26, "Dibujada sobre el plano 2.3 (%s). Común a las 13 viviendas (V07–V13 en simetría girada 180°)."
             % ("ICT-03" if planta == "PB" else "ICT-04"), 2.6, anchor="start")
    sh.ptext(L, X, 40, "CUADRO DE REGISTROS DE TOMA · " + titulo, 2.8, anchor="start", weight="bold")
    estancias = OrderedDict()
    for est, srv, _, ruta in lst:
        e = estancias.setdefault(est, OrderedDict((k, 0) for k in ("RTV", "CPT", "TBA", "CFG")))
        e[srv] += 1
    rows = []
    tot = OrderedDict((k, 0) for k in ("RTV", "CPT", "TBA", "CFG"))
    for est, e in estancias.items():
        rows.append([est] + [str(c) if c else "–" for c in e.values()])
        for k in tot:
            tot[k] += e[k]
    rows.append(["Total planta"] + [str(c) for c in tot.values()])
    yb = table(sh, L, X, 44, [("Estancia", 43, "start"), ("RTV", 15, "middle"), ("RJ45", 15, "middle"),
                              ("TBA", 15, "middle"), ("Conf.", 15, "middle")], rows, size=2.2, rh=6.0,
               bold_last=True)
    lens = [D.toma_len(planta, r) for _, _, _, r in lst]
    sh.ptext(L, X, yb + 4, "Tubo ø20 en esta planta: %d tubos · %s m" % (len(lst), fmt(sum(lens), 1)), 2.2,
             anchor="start")
    y = yb + 14
    sh.ptext(L, X, y, "SIMBOLOGÍA ICT", 2.8, anchor="start", weight="bold")
    for k in ("RTV", "CPT", "TBA", "CFG"):
        y += 6.5
        col, lab, desc = SRV[k]
        toma_symbol(sh, L, X + 5, y, k, s=3.6)
        sh.ptext(L, X + 12, y, desc, 2.2, anchor="start")
    y += 6.5
    sh.ppath(L, [(X, y), (X + 10, y)], stroke="#555", sw=0.45)
    sh.ptext(L, X + 12, y, "Tubo ø20 (color del servicio), empotrado", 2.2, anchor="start")
    y += 6.5
    if planta == "PB":
        leg_box(sh, X, y, C_RTR, "RTR (PAU de todos los servicios)", stroke="#7a1f14", w=3, h=4.5, size=2.2)
        y += 6.5
        leg_line(sh, X, y, C_SEC, "Canalización secundaria 4×ø25", sw=1.3, size=2.2)
    else:
        sh.pcircle(L, X + 5, y, 2.0, fill="#fff", stroke="#7a1f14", sw=0.4)
        sh.ptext(L, X + 12, y, "Paso de tubos entre plantas (junto al RTR)", 2.2, anchor="start")
    y += 10
    sh.ptext(L, X, y, "NOTAS", 2.8, anchor="start", weight="bold")
    notas = ["1. Topología en estrella desde el RTR: un tubo",
             "    ø20 por registro de toma, independiente por servicio.",
             "2. Registros de toma empotrados a h = 0,30 m del",
             "    suelo terminado. Caja universal 64×64×42 mm.",
             "3. Estancias computables: 6 (salón, cocina, 4 dorm.);",
             "    principales: salón-comedor y dormitorio 1.",
             "4. Junto al RTR: registro de toma configurable con" if planta == "PB" else
             "4. Baños, distribuidor y escalera sin registros",
             "    base de enchufe (equipos de operador)." if planta == "PB" else
             "    de toma (no computables).",
             "5. Trazados esquemáticos; ejecución por solera y",
             "    tabiques, sin cruzar huecos de puerta en pared."]
    sh.ptexts(L, X, y + 6, notas, size=2.1, lead=1.55, anchor="start")
    frame(sh, code, "Red interior de usuario · " + ("Planta baja" if planta == "PB" else "Planta primera"),
          "1:50", hoja(n))
    return sh


# ================================================================ esquemas de red (2.6 - 2.9)
X_RS = OrderedDict([("RS1", 160), ("RS2", 205), ("RS3", 258), ("RS8", 125), ("RS4", 160), ("RS5", 205),
                    ("RS6", 250), ("RS7", 285)])
Y_N, Y_S, Y_RCD = 88.0, 170.0, 130.0
RITU_BOX = (20.0, 98.0, 62.0, 64.0)     # x, y, w, h
X_RCD = 100.0


def pau_positions():
    pos = OrderedDict()
    for rs, ps in D.RS_PAU.items():
        n = len(ps)
        xs = [X_RS[rs] + (i - (n - 1) / 2) * 21.0 for i in range(n)]
        north = rs in D.RAMALES["Norte"]
        for p, x in zip(ps, xs):
            pos[p] = (x, 44.0 if north else 192.0, north)
    pos["ZC1"] = (41.0, 188.0, False)
    return pos


def schematic(sh, srv, title, sub, ritu_lines, rs_label, pau_lines, trunk_label, drop_label, color,
              rs_fill="#ffffff", show=lambda p: True, zc1_label=""):
    L = "ICT-ESQUEMA"
    T = "ICT-TEXTOS"
    sh.ptext("P-LEYENDA", 20, 19, title, 5.0, anchor="start", weight="bold")
    sh.ptext("P-LEYENDA", 20, 26, sub, 2.5, anchor="start")
    x, y, w, h = RITU_BOX
    sh.prect(L, x, y, w, h, fill="#eaf3fb", stroke="#1d4e89", sw=0.6)
    sh.ptext(T, x + w / 2, y + 4, "RITU (ZC1)", 3.0, weight="bold", fill="#1d4e89")
    sh.ptexts(T, x + 2.5, y + 10, ritu_lines, size=2.05, lead=1.5, anchor="start")
    # troncales
    sh.ppath(L, [(x + w, Y_RCD), (X_RCD, Y_RCD)], stroke=color, sw=0.9)
    sh.ppath(L, [(X_RCD, Y_N), (X_RCD, Y_S)], stroke=color, sw=0.9)
    sh.pcircle(L, X_RCD, Y_RCD, 2.2, fill="#e6e6e6", stroke="#000", sw=0.35)
    sh.ptext(T, X_RCD + 3.4, Y_RCD + 0.1, "RCD1", 2.2, anchor="start", weight="bold")
    for ram, yy in (("Norte", Y_N), ("Sur", Y_S)):
        rss = D.RAMALES[ram]
        sh.ppath(L, [(X_RCD, yy), (X_RS[rss[-1]], yy)], stroke=color, sw=0.9)
        prev_x, prev = X_RCD, "RCD1"
        for rs in rss:
            seg = "%s-%s" % (prev, rs)
            Lm = D.plen(D.PRINCIPAL[seg]) + (D.plen(D.PRINCIPAL["RITU-RCD1"]) if prev == "RCD1" else 0)
            tl = trunk_label(ram, rs, Lm)
            if tl and rs == "RS8":
                sh.ptext(T, X_RS[rs] - 8, yy - 2.4, tl, 1.75, anchor="end", fill=color, halo=True)
            elif tl:
                sh.ptext(T, (prev_x + X_RS[rs]) / 2, yy + (-2.4 if ram == "Norte" else 2.6), tl, 1.75,
                         fill=color, halo=True)
            prev_x, prev = X_RS[rs], rs
        sh.ptext(T, X_RCD - 2.5, yy, "Ramal %s" % ram, 2.3, anchor="end", weight="bold", fill=color)
    sh.ptext(T, (x + w + X_RCD) / 2, Y_RCD - 2.4, trunk_label("RITU", "RCD1",
                                                             D.plen(D.PRINCIPAL["RITU-RCD1"])) or "", 1.75,
             fill=color, halo=True)
    pos = pau_positions()
    # RS y acometidas
    for rs in D.RS:
        xr = X_RS[rs]
        yr = Y_N if rs in D.RAMALES["Norte"] else Y_S
        sh.prect(L, xr - 7, yr - 5, 14, 10, fill=rs_fill, stroke="#000", sw=0.45)
        sh.ptext(T, xr, yr - 2.2, rs, 2.2, weight="bold")
        sh.ptext(T, xr, yr + 1.9, rs_label(rs), 1.6)
        for p in D.RS_PAU[rs]:
            if not show(p):
                continue
            px, py, north = pos[p]
            yb = py + 14 if north else py
            ys = yr - 5 if north else yr + 5
            sh.ppath(L, [(xr, ys), (xr, (ys + yb) / 2), (px, (ys + yb) / 2), (px, yb)], stroke=color, sw=0.45,
                     dash="1.6,0.6")
            dl = drop_label(rs, p)
            if dl:
                sh.ptext(T, px, (ys + yb) / 2 + (-2.0 if north else 2.0), dl, 1.5, fill=color, halo=True)
    # PAU
    for p, (px, py, north) in pos.items():
        if not show(p):
            continue
        sh.prect(L, px - 9.5, py, 19, 14, fill="#fde3df", stroke="#7a1f14", sw=0.45)
        sh.ptext(T, px, py + 2.6, ("RTR " + p) if p in D.HOUSES else ("RTR " + p), 1.95, weight="bold",
                 fill="#7a1f14")
        sh.ptexts(T, px, py + 6.0, pau_lines(p), size=1.55, lead=1.5)
    if show("ZC1"):
        px, py, _ = pos["ZC1"]
        sh.ppath(L, [(px, y + h), (px, py)], stroke=color, sw=0.45, dash="1.6,0.6")
        if zc1_label:
            sh.ptext(T, px + 1.5, (y + h + py) / 2, zc1_label, 1.55, anchor="start", fill=color, halo=True)


def schem_sheet(code, name, n):
    sh = Sheet(code, name)
    sh.layer("ICT-ESQUEMA", "Esquema de principio: equipos, registros y cables")
    sh.layer("ICT-TEXTOS", "Rótulos")
    sh.layer("P-MARCO", "Marco y cajetín")
    sh.layer("P-LEYENDA", "Títulos, leyenda, cuadros y notas")
    return sh


def sheet_rtv():
    sh = schem_sheet("ICT-10", "Esquema red RTV", 10)
    r = json_data["rtv"]
    S = r["S"]
    taps = r["derivadores"]
    col = SRV["RTV"][0]
    # captación sobre el RITU
    L, T = "ICT-ESQUEMA", "ICT-TEXTOS"
    mx = 51.0
    sh.ppath(L, [(mx, 98), (mx, 36)], sw=0.7)
    for yy, wdt, lab in ((40, 14, "UHF (C21–48)"), (52, 10, "FM"), (62, 8, "DAB+")):
        sh.ppath(L, [(mx - wdt / 2, yy), (mx + wdt / 2, yy)], sw=0.5)
        for i in range(5):
            xx = mx - wdt / 2 + i * wdt / 4
            sh.ppath(L, [(xx, yy - 1.4), (xx, yy + 1.4)], sw=0.3)
        sh.ptext(T, mx + wdt / 2 + 1.5, yy, lab, 1.9, anchor="start")
    for i, (yy, lab) in enumerate(((74, "SAT 1 (Hispasat 30°O)"), (85, "SAT 2 (Astra 19,2°E)"))):
        sh.add(L, '<path d="M %.2f,%.2f A 6 6 0 0 0 %.2f,%.2f Z"%s/>' % (mx - 2, yy - 5, mx - 2, yy + 5,
                                                                        style("#ffffff", "#000", 0.4)))
        sh.ptext(T, mx - 10, yy, lab, 1.75, anchor="end")
    sh.ptext(T, mx + 2, 70.5, "previsión", 1.6, anchor="start", italic=True)
    sh.ptext(T, mx + 2, 92.5, "2×ø40 (enlace superior)", 1.6, anchor="start")
    sh.ptext(T, 22, 33, "Mástil en cubierta de ZC1", 2.0, anchor="start", weight="bold")
    ritu = ["Cabecera:",
            "• Amplificador programable",
            "  UHF (filtros por canal)",
            "• Amplificador FI-SAT con",
            "  pendiente ajustable",
            "• Mezclador UHF/FM/DAB + FI",
            "• Fuente de alimentación",
            "• Derivador 2 s. (%d dB) → ZC1" % taps["RITU"]["tap"],
            "• Repartidor 2 s. → N / S",
            "Salida: %d/%d dBµV (470/694)," % (S[0], S[1]),
            "  %d/%d dBµV (950/2150 MHz)" % (S[2], S[3])]
    schematic(sh, "RTV", "ESQUEMA DE LA RED DE RADIODIFUSIÓN Y TELEVISIÓN (RTV)",
              "Red en árbol-rama: troncales coaxiales RG-11 por la canalización principal, derivadores estancos en RS, "
              "acometidas RG-6 y distribuidor (PAU) en cada RTR. Banda 47–2150 MHz.",
              ritu, lambda rs: ("Der. %s · %d dB" % (taps[rs]["tipo"].split()[0] + "s", taps[rs]["tap"])),
              lambda p: ["Distribuidor 6 s.", "6 tomas RTV"] if p in D.HOUSES else
              (["Distribuidor 2 s.", "tomas según uso"] if p != "ZC2" else ["sin servicio RTV"]),
              lambda ram, rs, Lm: "RG-11 · %s m" % fmt(Lm, 1), lambda rs, p: "RG-6" if p != "ZC2" else "",
              col, rs_fill="#eef4ff", show=lambda p: p != "ZC2", zc1_label="RG-6")
    sh.ptext(T, X_RS["RS3"] + 8, Y_N + 2.4, "carga 75 Ω", 1.6, anchor="start", fill=col)
    sh.ptext(T, X_RS["RS7"] + 9, Y_S, "carga 75 Ω", 1.6, anchor="start", fill=col)
    # tabla de niveles
    Lg = "P-LEYENDA"
    X, Y = 302, 36
    sh.ptext(Lg, X, Y, "NIVELES EN TOMA (dBµV) · peor toma", 2.6, anchor="start", weight="bold")
    rows = []
    for row in r["filas"]:
        if row[2] != "peor":
            continue
        rows.append([row[0], row[1]] + [fmt(v, 1) for v in row[5:9]])
    yb = table(sh, Lg, X, Y + 3, [("PAU", 13, "middle"), ("Reg.", 12, "middle"), ("470", 15, "middle"),
                                   ("694", 15, "middle"), ("950", 15, "middle"), ("2150", 15, "middle")],
               rows, size=1.85, rh=4.1)
    sh.ptexts(Lg, X, yb + 4, ["Límites: TDT 47–70 dBµV · SAT 47–77 dBµV.",
                              "Margen mínimo frente a límites: %s dB." % fmt(r["margen"], 1),
                              "Cálculo con valores típicos de catálogo",
                              "(ver memoria, apartado 1.2.1)."], size=1.95, lead=1.5, anchor="start")
    X3, Y3 = 20, 222
    sh.ptext(Lg, X3, Y3, "LEYENDA", 2.8, anchor="start", weight="bold")
    leg_line(sh, X3, Y3 + 7, col, "Troncal coaxial RG-11 (canalización principal)", sw=0.9, size=2.1)
    leg_line(sh, X3, Y3 + 13, col, "Acometida coaxial RG-6 (canalización secundaria)", sw=0.45, dash="1.6,0.6",
             size=2.1)
    leg_box(sh, X3 + 95, Y3 + 7, "#eef4ff", "RS con derivador en caja estanca IP55", w=5, h=3.6, size=2.1)
    leg_box(sh, X3 + 95, Y3 + 13, "#fde3df", "RTR con distribuidor (PAU RTV)", stroke="#7a1f14", w=5, h=3.6,
            size=2.1)
    sh.ptexts(Lg, X3, Y3 + 21, ["Red interior: 6 tomas por vivienda (1 por estancia), cable RG-6 en estrella.",
                                "Salidas no usadas de derivadores y final de troncales cargadas con 75 Ω.",
                                "Parábolas: solo previsión (soportes y canalización); la red se dimensiona hasta 2150 MHz."],
              size=2.0, lead=1.55, anchor="start")
    frame(sh, "ICT-10", "Esquema de la red RTV", "Sin escala", hoja(10))
    return sh


def sheet_cp():
    sh = schem_sheet("ICT-11", "Esquema red de pares", 11)
    col = SRV["CPT"][0]
    rn = json_data["ramales"]
    ritu = ["Punto de interconexión:",
            "• Espacio regletas entrada (oper.)",
            "• Regletas de salida:",
            "  60 pares (6 × 10 pares)",
            "• Cable N: 25 pares (%d usados)" % rn["Norte"]["total"][0],
            "• Cable S: 25 pares (%d usados)" % rn["Sur"]["total"][0],
            "• ZC1: acometida 2 pares",
            "Total en uso: 33 pares",
            "Con reserva 20 %: 40 pares",
            "Instalados: 52 pares"]
    schematic(sh, "CP", "ESQUEMA DE LA RED DE CABLES DE PARES (CP) · TELEFONÍA",
              "Distancia RITU–PAU más alejado %s m > 100 m → red de cables de pares (no pares trenzados). "
              "Distribución con cables multipares de 25 pares; acometidas de 2 pares." % fmt(
                  json_data["pau_mas_alejado"][1], 1),
              ritu, lambda rs: "Caja segreg. %d p." % rn[[k for k in D.RAMALES if rs in D.RAMALES[k]][0]]
              ["per_rs"][rs][0],
              lambda p: ["PTR + multiplex.", "pasivo → 8 RJ45"] if p in D.HOUSES else
              (["PTR 3 pares"] if p == "LC1" else ["PTR 2 pares"]),
              lambda ram, rs, Lm: "25 pares · %s m" % fmt(Lm, 1) if ram != "RITU" else "2 × 25 pares",
              lambda rs, p: "acom. %d p." % D.needs(p)[0], col, rs_fill="#eafaee", zc1_label="2 pares")
    Lg = "P-LEYENDA"
    X, Y = 302, 36
    sh.ptext(Lg, X, Y, "ASIGNACIÓN DE PARES POR REGISTRO", 2.6, anchor="start", weight="bold")
    rows, start = [], OrderedDict([("Norte", 1), ("Sur", 1)])
    for ram, d in rn.items():
        for rs, t in d["per_rs"].items():
            a = start[ram]
            rows.append([ram[0], rs, ", ".join(D.RS_PAU[rs]), "%d–%d" % (a, a + t[0] - 1)])
            start[ram] += t[0]
    rows.append(["—", "RITU", "ZC1", "2 pares"])
    yb = table(sh, Lg, X, Y + 3, [("R.", 8, "middle"), ("Reg.", 13, "middle"), ("PAU", 34, "start"),
                                   ("Pares", 18, "middle")], rows, size=1.9, rh=4.4)
    sh.ptexts(Lg, X, yb + 4, ["Pares de reserva por cable 25 p.:",
                              "Norte %d · Sur %d (≥ 20 %% exigido)." % (25 - rn["Norte"]["total"][0],
                                                                       25 - rn["Sur"]["total"][0]),
                              "Viviendas 2 pares · LC1 3 · ZC1 y ZC2 2.",
                              "Red interior: cable UTP cat. 6 desde el",
                              "multiplexor pasivo del RTR a 8 BAT RJ45."], size=1.95, lead=1.5, anchor="start")
    X3, Y3 = 20, 222
    sh.ptext(Lg, X3, Y3, "LEYENDA", 2.8, anchor="start", weight="bold")
    leg_line(sh, X3, Y3 + 7, col, "Cable multipar 25 pares, uso exterior (red de distribución)", sw=0.9, size=2.1)
    leg_line(sh, X3, Y3 + 13, col, "Acometida de 2/3 pares, uso exterior (red de dispersión)", sw=0.45,
             dash="1.6,0.6", size=2.1)
    leg_box(sh, X3 + 120, Y3 + 7, "#eafaee", "RS con caja de segregación estanca IP55", w=5, h=3.6, size=2.1)
    leg_box(sh, X3 + 120, Y3 + 13, "#fde3df", "RTR con PTR (PAU de pares)", stroke="#7a1f14", w=5, h=3.6,
            size=2.1)
    sh.ptexts(Lg, X3, Y3 + 21, ["Puntos de distribución en los RS: regletas de 5/10 pares en caja de segregación "
                                "estanca, con conexión por desplazamiento de aislante.",
                                "Topología: estrella por ramales desde el punto de interconexión del RITU."],
              size=2.0, lead=1.55, anchor="start")
    frame(sh, "ICT-11", "Esquema de la red de cables de pares (CP)", "Sin escala", hoja(11))
    return sh


def sheet_cc():
    sh = schem_sheet("ICT-12", "Esquema red coaxial TBA", 12)
    col = SRV["TBA"][0]
    ritu = ["Punto de interconexión TBA:",
            "• Espacio y conectores F para",
            "  el operador de cable",
            "• 2 troncales RG-11 (N y S)",
            "• ZC1: 2 acometidas RG-6",
            "Acometidas totales: 18",
            "(13 viv. + LC1 + 2×ZC1",
            " + 2×ZC2) · sin reserva",
            "(criterio de la plantilla)"]
    schematic(sh, "CC", "ESQUEMA DE LA RED DE CABLES COAXIALES (CC) · SERVICIOS TBA",
              "Red en árbol-rama de 5–1000 MHz con retorno: troncales RG-11 por la canalización principal, derivadores "
              "estancos en los RS y una acometida RG-6 por PAU (dos en estancias comunes).",
              ritu, lambda rs: "Der. %d s." % (2 if len(D.RS_PAU[rs]) <= 2 else 4),
              lambda p: ["PAU coaxial", "Dist. 2 s. → 2 tomas"] if p in D.HOUSES else
              (["PAU coaxial", "1 acometida"] if p == "LC1" else ["2 acometidas"]),
              lambda ram, rs, Lm: "RG-11 · %s m" % fmt(Lm, 1) if ram != "RITU" else "2 × RG-11",
              lambda rs, p: "RG-6" if D.needs(p)[1] == 1 else "2 × RG-6", col, rs_fill="#fff3e3",
              zc1_label="2 × RG-6")
    Lg = "P-LEYENDA"
    X, Y = 302, 36
    sh.ptext(Lg, X, Y, "ACOMETIDAS COAXIALES (TBA)", 2.6, anchor="start", weight="bold")
    rows = []
    for ram, d in json_data["ramales"].items():
        for rs, t in d["per_rs"].items():
            rows.append([rs, ", ".join(D.RS_PAU[rs]), str(t[1])])
    rows.append(["RITU", "ZC1", "2"])
    rows.append(["Total", "", "18"])
    yb = table(sh, Lg, X, Y + 3, [("Reg.", 14, "middle"), ("PAU / estancia", 44, "start"),
                                   ("Acom.", 16, "middle")], rows, size=1.9, rh=4.4, bold_last=True)
    sh.ptexts(Lg, X, yb + 4, ["Red interior: 2 tomas TBA por vivienda",
                              "(salón-comedor y dormitorio 1), cable",
                              "RG-6 desde el distribuidor del RTR."], size=1.95, lead=1.5, anchor="start")
    X3, Y3 = 20, 222
    sh.ptext(Lg, X3, Y3, "LEYENDA", 2.8, anchor="start", weight="bold")
    leg_line(sh, X3, Y3 + 7, col, "Troncal coaxial RG-11 (red de distribución)", sw=0.9, size=2.1)
    leg_line(sh, X3, Y3 + 13, col, "Acometida coaxial RG-6 (red de dispersión)", sw=0.45, dash="1.6,0.6",
             size=2.1)
    leg_box(sh, X3 + 110, Y3 + 7, "#fff3e3", "RS con derivador TBA estanco", w=5, h=3.6, size=2.1)
    leg_box(sh, X3 + 110, Y3 + 13, "#fde3df", "RTR con PAU coaxial y distribuidor 2 s.", stroke="#7a1f14", w=5,
            h=3.6, size=2.1)
    sh.ptexts(Lg, X3, Y3 + 21, ["Elementos pasivos aptos para 5–1000 MHz con camino de retorno (5–65 MHz).",
                                "Salidas libres de derivadores y finales de troncal cargadas con 75 Ω."],
              size=2.0, lead=1.55, anchor="start")
    frame(sh, "ICT-12", "Esquema de la red coaxial TBA (CC)", "Sin escala", hoja(12))
    return sh


def sheet_fo():
    sh = schem_sheet("ICT-13", "Esquema red fibra óptica", 13)
    col = SRV["FO"][0]
    rn = json_data["ramales"]
    fo = json_data["fo"]
    ritu = ["Repartidor óptico:",
            "• Panel de entrada (operad.)",
            "• Panel de salida SC/APC",
            "  64 conect. (52 equipados)",
            "• Cable N: 24 fibras (%d usadas)" % rn["Norte"]["total"][2],
            "• Cable S: 24 fibras (%d usadas)" % rn["Sur"]["total"][2],
            "• ZC1: acometida 4 fibras",
            "Total en uso: 36 fibras",
            "Con reserva 20 %: 44 fibras",
            "Instaladas: 52 fibras"]
    schematic(sh, "FO", "ESQUEMA DE LA RED DE FIBRA ÓPTICA (FO)",
              "Red en estrella por ramales: cables de 24 fibras G.652.D por la canalización principal, cajas de "
              "segregación estancas en los RS y acometidas de 2 fibras G.657.A2 hasta la roseta óptica del RTR.",
              ritu, lambda rs: "Caja segreg. %d f." % rn[[k for k in D.RAMALES if rs in D.RAMALES[k]][0]]
              ["per_rs"][rs][2],
              lambda p: ["Roseta óptica", "2 SC/APC"] if p in D.HOUSES or p == "LC1" else ["2 rosetas", "4 SC/APC"],
              lambda ram, rs, Lm: "24 f · %s m" % fmt(Lm, 1) if ram != "RITU" else "2 × 24 fibras",
              lambda rs, p: "acom. %d f." % D.needs(p)[2], col, rs_fill="#f4ecfa", zc1_label="4 fibras")
    Lg = "P-LEYENDA"
    X, Y = 302, 36
    sh.ptext(Lg, X, Y, "ASIGNACIÓN DE FIBRAS", 2.6, anchor="start", weight="bold")
    rows, start = [], OrderedDict([("Norte", 1), ("Sur", 1)])
    for ram, d in rn.items():
        for rs, t in d["per_rs"].items():
            a = start[ram]
            rows.append([ram[0], rs, ", ".join(D.RS_PAU[rs]), "%d–%d" % (a, a + t[2] - 1)])
            start[ram] += t[2]
    rows.append(["—", "RITU", "ZC1", "4 fibras"])
    yb = table(sh, Lg, X, Y + 3, [("R.", 8, "middle"), ("Reg.", 13, "middle"), ("PAU", 34, "start"),
                                   ("Fibras", 18, "middle")], rows, size=1.9, rh=4.4)
    sh.ptexts(Lg, X, yb + 4, ["Balance óptico PAU más alejado (%s):" % json_data["pau_mas_alejado"][0],
                              "L = %s m · fibra 0,40 dB/km" % fmt(fo["longitud_m"], 0),
                              "3 empalmes × 0,10 + 2 conectores × 0,50",
                              "Atenuación total ≈ %s dB ≤ %s dB" % (fmt(fo["atenuacion_total"]),
                                                                    fmt(fo["limite"]))],
               size=1.95, lead=1.5, anchor="start")
    X3, Y3 = 20, 222
    sh.ptext(Lg, X3, Y3, "LEYENDA", 2.8, anchor="start", weight="bold")
    leg_line(sh, X3, Y3 + 7, col, "Cable 24 fibras monomodo G.652.D, exterior (distribución)", sw=0.9, size=2.1)
    leg_line(sh, X3, Y3 + 13, col, "Acometida 2 fibras G.657.A2 (dispersión)", sw=0.45, dash="1.6,0.6", size=2.1)
    leg_box(sh, X3 + 115, Y3 + 7, "#f4ecfa", "RS con caja de segregación óptica IP55", w=5, h=3.6, size=2.1)
    leg_box(sh, X3 + 115, Y3 + 13, "#fde3df", "RTR con roseta óptica (PAU FO)", stroke="#7a1f14", w=5, h=3.6,
            size=2.1)
    sh.ptexts(Lg, X3, Y3 + 21, ["Empalmes por fusión en cajas de segregación; conectores SC/APC en repartidor y roseta.",
                                "La fibra termina en el RTR: la red interior usa pares trenzados y coaxial."],
              size=2.0, lead=1.55, anchor="start")
    frame(sh, "ICT-13", "Esquema de la red de fibra óptica (FO)", "Sin escala", hoja(13))
    return sh


# ================================================================ ICT-14: RITU
def sheet_ritu():
    sh = Sheet("ICT-14", "Esquema RITU")
    sh.layer("ICT-RITU", "Alzado frontal del RITU y equipamiento")
    sh.layer("ICT-TEXTOS", "Rótulos")
    sh.layer("P-MARCO", "Marco y cajetín")
    sh.layer("P-LEYENDA", "Títulos, cuadros y notas")
    L, T = "ICT-RITU", "ICT-TEXTOS"
    k = 1000.0 / 15.0 / 1000.0 * 1000 / 1000  # mm de papel por mm reales (E 1:15)
    k = 1.0 / 15.0
    X0, Y0 = 60.0, 48.0
    W, H = 1500 * k, 2000 * k
    sh.ptext("P-LEYENDA", 20, 19, "RECINTO DE INSTALACIONES DE TELECOMUNICACIÓN ÚNICO (RITU)", 5.0, anchor="start",
             weight="bold")
    sh.ptext("P-LEYENDA", 20, 26, "Armario 2000 (alto) × 1500 (ancho) × 500 (fondo) mm en ZC1 · alzado frontal "
             "con puertas abiertas · E 1:15", 2.6, anchor="start")
    sh.prect(L, X0 - 2, Y0 - 2, W + 4, H + 4, fill="#cfd8e3", stroke="#000", sw=0.6)
    sh.prect(L, X0, Y0, W, H, fill="#f7f9fb", stroke="#000", sw=0.4)
    ym = Y0 + H / 2
    sh.ppath(L, [(X0, ym), (X0 + W, ym)], sw=0.4, dash="2,1")
    sh.ptext(T, X0 + W + 4, Y0 + H / 4, "ZONA SUPERIOR · RTV", 2.4, anchor="start", weight="bold", fill="#1f5fbf")
    sh.ptext(T, X0 + W + 4, Y0 + 3 * H / 4, "ZONA INFERIOR · OPERADORES", 2.4, anchor="start", weight="bold",
             fill="#2a7a3a")
    sh.ptext(T, X0 + W + 4, Y0 + 3 * H / 4 + 4, "(pares, coaxial TBA y fibra óptica)", 2.0, anchor="start")

    def blk(x, y, w, h, fill, title, lines=(), tcol="#000"):
        sh.prect(L, X0 + x * k, Y0 + y * k, w * k, h * k, fill=fill, stroke="#333", sw=0.35, rx=0.6)
        sh.ptext(T, X0 + (x + w / 2) * k, Y0 + y * k + 3.2, title, 2.0, weight="bold", fill=tcol)
        for i, ln in enumerate(lines):
            sh.ptext(T, X0 + (x + w / 2) * k, Y0 + y * k + 6.6 + i * 2.6, ln, 1.6)
    # entradas superiores
    for i in range(2):
        xx = X0 + (250 + i * 120) * k
        sh.ppath(L, [(xx, Y0 - 12), (xx, Y0 + 2)], stroke="#1f5fbf", sw=1.6)
    sh.ptext(T, X0 + 310 * k, Y0 - 14.5, "2 × ø40 desde mástil (enlace superior)", 2.0, fill="#1f5fbf")
    blk(100, 120, 1300, 300, "#e3edfb", "EQUIPO DE CABECERA RTV",
        ["Amplificador programable UHF + FM + DAB · amplificador FI-SAT (pendiente aj.)",
         "Mezclador UHF/FI · fuente de alimentación"], tcol="#1f5fbf")
    blk(100, 470, 600, 220, "#e3edfb", "DISTRIBUCIÓN RTV",
        ["Derivador 2 s. (ZC1)", "Repartidor 2 s. (N / S)"], tcol="#1f5fbf")
    blk(760, 470, 640, 220, "#fff7d6", "CUADRO DE PROTECCIÓN",
        ["IGA 25 A · ID 25 A/30 mA", "PIA 16 A: alumbrado / bases / cabecera"])
    blk(100, 740, 1300, 160, "#f2f2f2", "BANDEJA / GUÍAS DE CABLES", ["(paso de cables entre zonas)"])
    # zona inferior
    blk(100, 1060, 420, 420, "#eafaee", "PARES (CP)", ["Esp. regletas entrada", "Regletas salida", "6 × 10 pares"],
        tcol="#2a7a3a")
    blk(560, 1060, 400, 420, "#fff3e3", "COAXIAL TBA", ["Punto de", "interconexión", "conectores F"],
        tcol="#b05f00")
    blk(1000, 1060, 400, 420, "#f4ecfa", "FIBRA ÓPTICA", ["Repartidor", "64 SC/APC", "(52 equipados)"],
        tcol="#6b2f8a")
    blk(100, 1540, 600, 200, "#ffffff", "2 BASES DE ENCHUFE", ["2P+T 16 A"])
    blk(760, 1540, 640, 200, "#ffffff", "REGLETA DE TIERRA", ["anillo Cu 25 mm²"])
    blk(100, 1780, 1300, 150, "#f2f2f2", "ENTRADA / SALIDA DE TUBOS (parte inferior)", [])
    # tubos inferiores
    for i in range(4):
        xx = X0 + (200 + i * 110) * k
        sh.ppath(L, [(xx, Y0 + H - 2), (xx, Y0 + H + 12)], stroke=C_EXT, sw=1.8)
    for i in range(6):
        xx = X0 + (820 + i * 95) * k
        sh.ppath(L, [(xx, Y0 + H - 2), (xx, Y0 + H + 12)], stroke=C_PRINC, sw=1.5)
    sh.ptext(T, X0 + 365 * k, Y0 + H + 15, "4 × ø63 enlace inferior (desde RE)", 2.0, fill=C_EXT)
    sh.ptext(T, X0 + 1060 * k, Y0 + H + 15, "6 × ø50 canalización principal", 2.0, fill=C_PRINC)
    # cotas
    sh.ppath(L, [(X0, Y0 + H + 21), (X0 + W, Y0 + H + 21)], sw=0.2)
    sh.ptext(T, X0 + W / 2, Y0 + H + 23.5, "1500", 2.2)
    sh.ppath(L, [(X0 - 8, Y0), (X0 - 8, Y0 + H)], sw=0.2)
    sh.ptext(T, X0 - 10.5, Y0 + H / 2, "2000", 2.2, rot=90)
    sh.ptext(T, X0 + W / 2, Y0 - 5, "", 2.0)
    # alumbrado
    sh.pcircle(L, X0 + W - 6, Y0 + 5, 2.2, fill="#fffbe0", stroke="#000", sw=0.3)
    sh.ptext(T, X0 + W - 10, Y0 + 5, "alumbrado + emergencia", 1.7, anchor="end")
    # planta de situación (esquemática)
    Lg = "P-LEYENDA"
    X, Y = 215, 40
    sh.ptext(Lg, X, Y, "REQUISITOS DEL RECINTO", 2.8, anchor="start", weight="bold")
    req = ["• Ubicación: interior de ZC1 (zona común), junto al muro norte,",
           "  sobre rasante y alejado de centros de transformación,",
           "  ascensores y cuartos de máquinas.",
           "• Puerta metálica con cerradura y llave común, apertura",
           "  hacia el exterior; grado de protección mínimo IP55 / IK10",
           "  si el armario queda expuesto.",
           "• Ventilación natural (rejillas) para la cabecera de RTV.",
           "• Alumbrado ≥ 300 lux y alumbrado de emergencia.",
           "• Suministro eléctrico desde la centralización de contadores",
           "  con cable 2 × 6 mm² + T, en tubo independiente.",
           "• Toma de tierra: anillo de Cu desnudo 25 mm² y regleta",
           "  de conexión (R ≤ 10 Ω).",
           "• Placa identificativa con nombre del recinto y empresa",
           "  instaladora; reparto 50 % RTV / 50 % operadores."]
    sh.ptexts(Lg, X, Y + 7, req, size=2.15, lead=1.55, anchor="start")
    Y2 = Y + 7 + len(req) * 2.15 * 1.55 + 8
    sh.ptext(Lg, X, Y2, "EQUIPAMIENTO", 2.8, anchor="start", weight="bold")
    rows = [["Cabecera RTV", "Amplificador programable + FI-SAT + fuente", "1"],
            ["Distribución RTV", "Derivador 2 s. + repartidor 2 s.", "1 + 1"],
            ["Pares", "Regletas de 10 pares (salida)", "6"],
            ["Coaxial TBA", "Salidas RG-11 (N, S) + 2 RG-6 (ZC1)", "4"],
            ["Fibra óptica", "Repartidor 64 SC/APC (52 equipados)", "1"],
            ["Protección", "IGA 25 A, ID 25 A/30 mA, 3 PIA 16 A", "1"],
            ["Tierra", "Anillo Cu 25 mm² + regleta", "1"]]
    table(sh, Lg, X, Y2 + 4, [("Bloque", 30, "start"), ("Elemento", 78, "start"), ("Ud.", 15, "middle")], rows,
          size=2.0, rh=4.8)
    frame(sh, "ICT-14", "Esquema del RITU (recinto único)", "1:15", hoja(14))
    return sh


# ================================================================ ICT-15: RTR
def sheet_rtr():
    sh = Sheet("ICT-15", "Esquema RTR")
    sh.layer("ICT-RTR", "Alzado del RTR y conexiones")
    sh.layer("ICT-TEXTOS", "Rótulos")
    sh.layer("P-MARCO", "Marco y cajetín")
    sh.layer("P-LEYENDA", "Títulos, cuadros y notas")
    L, T = "ICT-RTR", "ICT-TEXTOS"
    k = 1.0 / 4.0          # E 1:4
    X0, Y0 = 70.0, 55.0
    W, H = 500 * k, 600 * k
    sh.ptext("P-LEYENDA", 20, 19, "REGISTRO DE TERMINACIÓN DE RED (RTR) · VIVIENDA TIPO", 5.0, anchor="start",
             weight="bold")
    sh.ptext("P-LEYENDA", 20, 26, "Caja empotrada 500 (ancho) × 600 (alto) × 80 (fondo) mm en el vestíbulo de PB, "
             "centro a 1,80 m · alzado con tapa retirada · E 1:4", 2.6, anchor="start")
    sh.prect(L, X0 - 2, Y0 - 2, W + 4, H + 4, fill=C_RTR, stroke="#7a1f14", sw=0.6)
    sh.prect(L, X0, Y0, W, H, fill="#fff7f6", stroke="#7a1f14", sw=0.4)

    def blk(x, y, w, h, fill, title, lines=(), col="#000"):
        sh.prect(L, X0 + x * k, Y0 + y * k, w * k, h * k, fill=fill, stroke=col, sw=0.4, rx=0.8)
        sh.ptext(T, X0 + (x + w / 2) * k, Y0 + y * k + 4, title, 2.3, weight="bold", fill=col)
        for i, ln in enumerate(lines):
            sh.ptext(T, X0 + (x + w / 2) * k, Y0 + y * k + 8 + i * 3.0, ln, 1.9)
    blk(30, 40, 210, 150, "#eaf1fd", "PAU RTV", ["Distribuidor", "6 salidas", "5–2150 MHz"], SRV["RTV"][0])
    blk(260, 40, 210, 150, "#fff3e3", "PAU TBA", ["Conector F", "+ distribuidor", "2 salidas"], SRV["TBA"][0])
    blk(30, 220, 210, 150, "#eafaee", "PTR (pares)", ["Punto de terminación", "+ multiplexor", "pasivo 8 RJ45"],
        SRV["CPT"][0])
    blk(260, 220, 210, 150, "#f4ecfa", "PAU FO", ["Roseta óptica", "2 conectores", "SC/APC"], SRV["FO"][0])
    blk(30, 400, 440, 90, "#ffffff", "ESPACIO PARA EQUIPOS DEL OPERADOR", ["(ONT / router)"], "#555")
    blk(30, 510, 440, 70, "#fffbe0", "2 BASES DE ENCHUFE 2P+T 16 A", [], "#555")
    # tubos de entrada (secundaria) y salida (interior)
    for i, s in enumerate(("RTV", "CPT", "TBA", "FO")):
        xx = X0 + (110 + i * 95) * k
        sh.ppath(L, [(xx, Y0 + H + 2), (xx, Y0 + H + 16)], stroke=C_SEC, sw=2.0)
        sh.ptext(T, xx, Y0 + H + 19, s if s != "CPT" else "CP", 1.9, fill="#8a6a00", weight="bold")
    sh.ptext(T, X0 + W / 2, Y0 + H + 24, "Entrada: 4 tubos ø25 de la canalización secundaria (desde RS)", 2.1,
             fill="#8a6a00", weight="bold")
    outs = [("RTV", 6), ("CPT", 8), ("TBA", 2), ("CFG", 1)]
    xx = X0 + 4
    for s, n in outs:
        for i in range(n):
            sh.ppath(L, [(xx, Y0 - 2), (xx, Y0 - 13)], stroke=SRV[s][0], sw=0.9)
            xx += 6.6
        xx += 1.6
    sh.ptext(T, X0 + W / 2, Y0 - 17, "Salida: 17 tubos ø20 a los registros de toma (red interior, estrella)", 2.1,
             weight="bold")
    sh.ptext(T, X0 + W / 2, Y0 - 21.5, "6 RTV · 8 RJ45 · 2 TBA · 1 configurable", 2.0)
    sh.ppath(L, [(X0, Y0 + H + 29), (X0 + W, Y0 + H + 29)], sw=0.2)
    sh.ptext(T, X0 + W / 2, Y0 + H + 31.5, "500", 2.2)
    sh.ppath(L, [(X0 - 8, Y0), (X0 - 8, Y0 + H)], sw=0.2)
    sh.ptext(T, X0 - 10.5, Y0 + H / 2, "600", 2.2, rot=90)
    # conexiones (cuadro)
    Lg = "P-LEYENDA"
    X, Y = 225, 40
    sh.ptext(Lg, X, Y, "CONTENIDO Y CONEXIONES DEL RTR", 2.8, anchor="start", weight="bold")
    rows = [["RTV", "Acometida RG-6 → distribuidor 6 s.", "6 tomas RTV (1 por estancia)"],
            ["Pares (CP)", "Acometida 2 pares → PTR", "Multiplexor → 8 BAT RJ45 cat. 6"],
            ["TBA", "Acometida RG-6 → PAU coaxial", "Distribuidor 2 s. → 2 tomas TBA"],
            ["FO", "Acometida 2 fibras → roseta", "Latiguillo a ONT del operador"],
            ["Energía", "Circuito del cuadro de vivienda", "2 bases 16 A en el RTR"],
            ["Configurable", "Tubo ø20 vacío con guía", "RT con base de enchufe próxima"]]
    yb = table(sh, Lg, X, Y + 4, [("Servicio", 22, "start"), ("Entrada", 54, "start"), ("Salida", 57, "start")],
               rows, size=2.0, rh=5.2)
    sh.ptext(Lg, X, yb + 10, "REQUISITOS", 2.8, anchor="start", weight="bold")
    req = ["• Caja con tapa para instalación interior empotrada.",
           "• Instalación en el tabique del vestíbulo de PB, lo más",
           "  próxima posible al acceso de la vivienda.",
           "• Separación respecto a otras instalaciones (electricidad,",
           "  agua, gas) según el reglamento ICT; nunca compartida.",
           "• Separación física entre servicios en el interior de la caja.",
           "• LC1 y ZC1: RTR equivalente con PAU según sus acometidas;",
           "  ZC2: armario exterior estanco IP55 sobre peana."]
    sh.ptexts(Lg, X, yb + 17, req, size=2.15, lead=1.55, anchor="start")
    frame(sh, "ICT-15", "Esquema del RTR (registro de terminación de red)", "1:4", hoja(15))
    return sh


# ================================================================ principal
def main():
    global json_data
    os.makedirs(OUT, exist_ok=True)
    json_data = D.main_data()
    with open(os.path.join(OUT, "diseno_ict.json"), "w", encoding="utf-8") as fh:
        json.dump(json_data, fh, ensure_ascii=False, indent=1)
    sheets = [("ICT_06_Canalizacion_Recintos_General", sheet_06()),
              ("ICT_07_Canalizacion_Recintos_Detalle", sheet_07()),
              ("ICT_08_Red_Interior_PB", sheet_riu("PB", "ICT-08", 8)),
              ("ICT_09_Red_Interior_P1", sheet_riu("P1", "ICT-09", 9)),
              ("ICT_10_Esquema_RTV", sheet_rtv()),
              ("ICT_11_Esquema_CP", sheet_cp()),
              ("ICT_12_Esquema_CC_TBA", sheet_cc()),
              ("ICT_13_Esquema_FO", sheet_fo()),
              ("ICT_14_Esquema_RITU", sheet_ritu()),
              ("ICT_15_Esquema_RTR", sheet_rtr())]
    prev = os.path.join(OUT, "previsualizacion_png")
    os.makedirs(prev, exist_ok=True)
    svgs = []
    for fname, sh in sheets:
        p = os.path.join(OUT, fname + ".svg")
        sh.write(p)
        svgs.append(p)
        subprocess.run(["rsvg-convert", "-d", "150", "-p", "150", "-o", os.path.join(prev, fname + ".png"), p],
                       check=True)
    subprocess.run(["rsvg-convert", "-f", "pdf", "-o", os.path.join(OUT, "ICT_Sesion2_Planos_y_Esquemas.pdf")]
                   + svgs, check=True)
    print("OK:", ", ".join(f for f, _ in sheets))


json_data = None

if __name__ == "__main__":
    main()
