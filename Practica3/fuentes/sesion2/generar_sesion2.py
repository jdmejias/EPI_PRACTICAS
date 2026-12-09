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
  ICT_16  Detalle constructivo del registro secundario: arqueta enterrada + registro de superficie (Rev. 1)

Las capas arquitectónicas (A-*) se copian literalmente de los SVG de la Sesión 1,
de modo que la geometría es idéntica; encima se dibujan las capas ICT-*.

Uso: python generar_sesion2.py <carpeta_planos_sesion1> <carpeta_planos> <pdf_sesion2> <pdf_sesion3> <json>

Rev. 1 (26/11/2026): ZC2 gimnasio con RTR interior y RTV, registros secundarios dobles (arqueta +
registro de superficie), arquetas intermedias, registros de paso, tomas en estancias comunes y
lámina nueva ICT-16. El PDF se genera en vectorial con Microsoft Edge (sin rsvg-convert).
"""
import json
import math
import os
import re
import subprocess
import sys
import tempfile
from collections import OrderedDict
from pathlib import Path
from xml.sax.saxutils import escape

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import diseno_ict as D  # noqa: E402

S1 = sys.argv[1] if len(sys.argv) > 1 else "../Sesion1_Esquemas"
OUT = sys.argv[2] if len(sys.argv) > 2 else "."
FECHA = "09/12/2026"
FONT = "Arial, Helvetica, sans-serif"
TOTAL_HOJAS = 16
REV = "Rev. 3"

# ---------------------------------------------------------------- gama de colores (pizarra)
C_EXT = "#3c3c3c"        # canalización externa / enlace
C_PRINC = "#d62828"      # canalización principal - red de distribución (rojo)
C_SEC = "#d9a400"        # canalización secundaria - red de dispersión (amarillo)
C_RTR = "#f4978e"        # registro de terminación de red (rosa / salmón)
C_RITU = "#9cc3e6"       # recinto
C_RS = "#ffffff"         # registros (arquetas)
C_RSUP = "#c8e6c9"       # registro secundario de superficie (Rev. 1)
C_RSUP_LN = "#1b5e20"
C_AI = "#eeeeee"         # arquetas intermedias y de paso
# Rev. 2: colores y símbolos de la presentación «Símbolos para tomas» del profesor
SRV = OrderedDict([("RTV", ("#c0392b", "RTV", "Toma CC RTV (coaxial RTV)")),
                   ("CPT", ("#2f5597", "CPT", "BAT RJ45 simple (pares trenzados)")),
                   ("CPD", ("#2f5597", "CPT", "BAT RJ45 doble (2 conectores)")),
                   ("TBA", ("#548235", "TBA", "Toma CC TBA (coaxial TBA)")),
                   ("FO", ("#9c7a1c", "FO", "Toma de fibra óptica (FO)")),
                   ("CFG", ("#c55a11", "C", "Registro de toma configurable"))])
SYM_FILL = {"RTV": "#f4b6b6", "CPT": "#9dc3e6", "CPD": "#9dc3e6", "TBA": "#c5e0b4", "FO": "#d6b656",
            "CFG": "#f8cbad"}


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
def frame(sh, code, plano, escala, hoja, fase=None):
    if fase is None:   # láminas de la Sesión 2 (canalización, red interior) y de las Sesiones 3-4 (redes y recintos)
        fase = ("Sesiones 3-4 · Esquemas de red, RITU y RTR · " if 10 <= int(code[-2:]) <= 15 else
                "Sesión 2 · Canalización y red interior · ") + REV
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
    """Símbolo de toma según la presentación «Símbolos para tomas» (cuadrado de color del servicio)."""
    col = SRV[srv][0]
    if srv == "CPD":                                  # BAT doble: dos símbolos CPT adosados
        for dx in (-0.52 * s, 0.52 * s):
            toma_symbol(sh, L, px + dx, py, "CPT", s=0.95 * s)
        return
    h = s / 2
    sh.prect(L, px - h, py - h, s, s, fill=SYM_FILL[srv], stroke=col, sw=0.3, rx=0.15 * s)
    w = 0.09 * s
    if srv == "RTV":
        for dx in (-0.22 * s, 0.22 * s):
            sh.pcircle(L, px + dx, py, 0.16 * s, fill="#ffffff", stroke=col, sw=w)
    elif srv == "CPT":
        sh.ppath(L, [(px - 0.2 * s, py - 0.22 * s), (px + 0.2 * s, py - 0.22 * s), (px + 0.2 * s, py + 0.08 * s),
                     (px + 0.08 * s, py + 0.08 * s), (px + 0.08 * s, py + 0.24 * s), (px - 0.08 * s, py + 0.24 * s),
                     (px - 0.08 * s, py + 0.08 * s), (px - 0.2 * s, py + 0.08 * s)], close=True, fill="#ffffff",
                 stroke=col, sw=w)
    elif srv == "TBA":
        sh.pcircle(L, px, py, 0.27 * s, fill="#ffffff", stroke=col, sw=w)
        sh.pcircle(L, px, py, 0.08 * s, fill=col, stroke=col, sw=w)
    elif srv == "FO":
        for dx in (-0.22 * s, 0.22 * s):
            sh.ppath(L, [(px + dx - 0.12 * s, py), (px + dx + 0.12 * s, py)], stroke="#ffffff", sw=0.16 * s)
    elif srv == "CFG":
        sh.ppath(L, [(px - h, py - h), (px + h, py + h)], stroke=col, sw=w)
        sh.ppath(L, [(px - h, py + h), (px + h, py - h)], stroke=col, sw=w)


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
    for name, (x, y) in [("AE", D.AE), ("RE", D.RE), ("RCD1", D.RCD1), ("RCD2", D.RCD2)]:
        v.pbox("ICT-REGISTROS", x, y, reg, reg, fill="#e6e6e6", stroke="#000", sw=0.35)
    # Rev. 1: registro secundario = arqueta enterrada + registro de superficie, unidos por 4 tubos ø50
    for name, (x, y) in D.RS.items():
        xs, ys = D.RS_SUP[name]
        v.line("ICT-REGISTROS", [(x, y), (xs, ys)], stroke="#000", sw=0.35)
        v.pbox("ICT-REGISTROS", x, y, reg * 0.85, reg * 0.85, fill="#ffffff", stroke="#000", sw=0.35)
        v.pbox("ICT-REGISTROS", xs, ys, reg * 1.15, reg * 0.62, fill=C_RSUP, stroke=C_RSUP_LN, sw=0.35)
    for name, ai in D.arquetas_intermedias().items():
        x, y = ai["pos"]
        v.pbox("ICT-REGISTROS", x, y, reg * 0.7, reg * 0.7, fill=C_AI, stroke="#000", sw=0.3)
    for name, rp in D.registros_paso().items():
        x, y = rp["pos"]
        sz = 1.1 if not detail else 1.5
        v.pbox("ICT-REGISTROS", x, y, sz, sz, fill="#ffffff", stroke="#8a6a00", sw=0.3)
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
    # Rev. 3: los dos registros físicos de cada punto de distribución, con su nombre: RSn-S (superior, en el
    # murete) por el lado de la parcela y RSn-I (arqueta enterrada) por el lado del vial.
    for name, (x, y) in D.RS_SUP.items():
        north = y > 25
        dy = (-2.4 if north else 2.4) if not detail else (-2.6 if north else 2.6)
        v.text(T, x, y, D.rs_sup(name), s, dy=dy, weight="bold", halo=True, fill=C_RSUP_LN)
        xi, yi = D.RS[name]
        v.text(T, xi, yi, D.rs_inf(name), s * 0.85, dy=(2.3 if north else -2.3) if not detail else
               (2.5 if north else -2.5), weight="bold", halo=True)
    v.text(T, D.RCD1[0], D.RCD1[1], "RCD1", s, dx=3.0 if not detail else 2.4, dy=-2.4 if not detail else 0,
           anchor="start", weight="bold", halo=True)
    v.text(T, D.RCD2[0], D.RCD2[1], "RCD2", s, dx=-2.2, dy=0, anchor="end", weight="bold", halo=True)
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
    lab = {"RCD1-RS1": (12.0, 29.25), "RS1-RS2": (47.0, 29.25), "RS2-RS3": (79.0, 29.25),
           "RS3-RS4": (115.0, 29.25), "RCD2-RS5": (14.0, 20.75), "RS5-RS6": (31.0, 20.75),
           "RS6-RS7": (63.0, 20.75), "RS7-RS8": (95.0, 20.75)}
    for k, (x, y) in lab.items():
        L = D.plen(D.PRINCIPAL[k])
        v.text(T, x, y, "6×ø50 · %s m" % fmt(L, 1), 1.6, dy=(1.9 if y > 25 else -1.9), fill=C_PRINC,
               weight="bold", halo=True)
    v.text(T, 2.8, 35.0, "6×ø50", 1.6, dx=-1.6, anchor="end", fill=C_PRINC, weight="bold", halo=True, rot=90)
    v.text(T, -1.0, 46.6, "4×ø63", 1.6, fill=C_EXT, weight="bold", halo=True)
    for x, y in ((35.0, 31.4), (67.0, 31.4), (99.0, 31.4), (29.0, 18.6), (61.0, 18.6), (93.0, 18.6),
                 (125.0, 18.6)):
        v.text(T, x, y, "4×ø25", 1.5, fill="#8a6a00", weight="bold", halo=True)
    v.text(T, 125.85, 35.5, "4×ø25 → ZC2", 1.5, dx=1.2, anchor="start", fill="#8a6a00", weight="bold", halo=True)
    v.text(T, 8.0, 18.6, "4×ø25 → LC1", 1.5, fill="#8a6a00", weight="bold", halo=True)
    x, y = D.RP_LC1
    v.text(T, x, y, "RP-LC1", 1.4, dy=-1.6, fill="#8a6a00", halo=True)
    for name, ai in D.arquetas_intermedias().items():
        x, y = ai["pos"]
        v.text(T, x, y, name, 1.4, dy=(-2.2 if y > 25 else 2.2), fill="#444", halo=True)
    for p in D.HOUSES:
        x, y = D.rtr_world(p)
        v.text(T, x, y, "RTR", 1.4, dx=2.0, anchor="start", fill="#7a1f14", halo=True)
    x, y = D.rtr_world("LC1")
    v.text(T, x, y, "RTR LC1", 1.5, dx=1.8, anchor="start", fill="#7a1f14", weight="bold", halo=True)
    x, y = D.rtr_world("ZC2")
    v.text(T, x, y, "RTR ZC2", 1.5, dx=-1.6, dy=-1.6, anchor="end", fill="#7a1f14", weight="bold", halo=True)
    x, y = D.rtr_world("ZC1")
    v.text(T, x, y, "RTR ZC1", 1.5, dx=1.8, anchor="start", fill="#7a1f14", weight="bold", halo=True)

    L = "P-LEYENDA"
    sh.ptext(L, 17, 180, "CANALIZACIÓN Y RECINTOS DE LA ICT · PLANO GENERAL", 4.4, anchor="start", weight="bold")
    sh.ptext(L, 17, 186.5, "Trazado sobre el plano 2.2 (ICT-02): 14 PAU (13 viviendas + LC1) y 2 estancias comunes "
             "(ZC1 salón social, ZC2 gimnasio) · RITU en ZC1 · canalización subterránea por aceras", 2.5,
             anchor="start")
    x, y = 17, 196
    sh.ptext(L, x, y, "LEYENDA", 2.8, anchor="start", weight="bold")
    items = [("line", C_EXT, "Canal. externa y de enlace · 4 tubos ø63 mm", 0.8, "2,0.8"),
             ("line", C_PRINC, "Canal. principal (red de distribución) · 6 tubos ø50", 1.0, None),
             ("line", C_SEC, "Canal. secundaria (red de dispersión) · 4 tubos ø25", 0.7, None),
             ("box", C_RITU, "RITU · recinto único 2000×1500×500 mm", "", "#000", 4.5, 3.2),
             ("box", "#e6e6e6", "AE / RE / RCD1 / RCD2 · entrada, enlace y cambio dir.", "", "#000", 3.2, 3.2),
             ("box", C_RTR, "RTR · registro de terminación de red 500×600×80", "", "#7a1f14", 3.2, 2.2),
             ("box", "#ffffff", "RSn-I · arqueta enterrada 400×400×600 (bajo acera)", "", "#000", 2.6, 2.6),
             ("box", C_RSUP, "RSn-S · registro superior 450×450×150 IP55 IK10", "", C_RSUP_LN, 3.4, 1.9),
             ("box", C_AI, "AI · arqueta intermedia 400×400×600 (tramos > 30 m)", "", "#000", 2.2, 2.2)]
    for i, it in enumerate(items):
        col, rowi = divmod(i, 3)
        xx, yy = x + col * 88, y + 7 + rowi * 6.0
        if it[0] == "line":
            leg_line(sh, xx, yy, it[1], it[2], sw=it[3], dash=it[4], size=2.2)
        else:
            leg_box(sh, xx, yy, it[1], it[2], stroke=it[4], size=2.2, w=it[5], h=it[6])
    leg_box(sh, x, y + 7 + 3 * 6.0, "#ffffff",
            "RP · registro de paso de la secundaria (fachada / arqueta RP-LC1)", stroke="#8a6a00", size=2.2, w=1.6,
            h=1.6)
    north_arrow(sh, 262, 236, r=7)
    scale_bar(sh, 228, 254, 2.5, 20, 5)
    sh.ptext(L, 250, 263, "Escala 1:400 (A3)", 2.2)
    # cuadro de registros secundarios
    X, Y = 17, 232
    sh.ptext(L, X, Y - 4.5, "PUNTOS DE DISTRIBUCIÓN (MÁX. 2 USUARIOS): ARQUETA RSn-I + REGISTRO SUPERIOR RSn-S", 2.6,
             anchor="start", weight="bold")
    rows = []
    for rs, ps in D.RS_PAU.items():
        far = max(D.route_to(p)[0] for p in ps)
        rows.append(["%s · %s" % (D.rs_inf(rs), D.rs_sup(rs)), D.ramal_de(rs), ", ".join(ps), fmt(far, 1)])
    rows.append(["RITU", "—", "ZC1 (directo, interior)", fmt(D.route_to("ZC1")[0], 1)])
    table(sh, L, X, Y, [("Registros", 30, "middle"), ("Ramal", 14, "middle"), ("Sirve a", 44, "start"),
                        ("Dist. máx. RITU→RTR (m)", 38, "middle")], rows, size=2.0, rh=4.2)
    X2 = 152
    sh.ptext(L, X2, Y - 4.5, "ARQUETAS INTERMEDIAS (≤ 30 m)", 2.6, anchor="start", weight="bold")
    rows = [[k, v["tramo"], fmt(v["L_tramo"], 1), fmt(v["L_sub"], 1)] for k, v in D.arquetas_intermedias().items()]
    table(sh, L, X2, Y, [("Arqueta", 15, "middle"), ("Tramo", 22, "middle"), ("L (m)", 14, "middle"),
                         ("Separación", 18, "middle")], rows, size=2.0, rh=4.6)
    X = 287
    sh.ptext(L, X, 180, "NOTAS", 2.8, anchor="start", weight="bold")
    far, dfar = json_data["pau_mas_alejado"]
    notas = ["1. Cotas y longitudes en metros, medidas sobre el trazado.",
             "2. Principal: 6 tubos ø50 en zanja bajo acera (16 PAU a efectos",
             "    de canalización, anexo III nota 1: 13 viv. + LC1 + ZC1 + ZC2).",
             "3. Cada punto de distribución atiende como máximo a 2",
             "    usuarios y tiene 2 registros: RSn-I, arqueta 400×400×600",
             "    bajo la acera, y RSn-S, registro 450×450×150 IP55 IK10",
             "    en murete; 4 tubos ø50 entre ambos (ICT-16).",
             "4. Registro cada 30 m de principal (anexo III 5.8 c): AI1–AI6.",
             "5. Secundaria: ≤ 2 curvas y ≤ 15 m entre registros (5.10).",
             "6. PAU más alejado: %s a %s m del RITU (> 100 m): CP." % (far, fmt(dfar, 1)),
             "7. RCD2: cambio de dirección del ramal sur. Símbolos fuera de escala."]
    sh.ptexts(L, X, 186.5, notas, size=2.1, lead=1.6, anchor="start")
    frame(sh, "ICT-06", "Canalización y recintos · Plano general", "1:400", hoja(6))
    return sh


# ================================================================ ICT-07: detalle LC1 / ZC1 / ZC2
def sheet_07():
    sh = Sheet("ICT-07", "Canalización y recintos - detalle")
    base_from(sh, "ICT_05_Local_y_Zonas_Comunes.svg")
    ict_site_layers(sh)
    sh.layer("ICT-TOMAS-EC", "Red interior de estancias comunes: tubos ø20 y registros de toma (Rev. 1)")
    sh.layer("P-MARCO", "Marco y cajetín")
    sh.layer("P-LEYENDA", "Títulos, cuadros y notas")
    views = [(-3.0, 23.0, -1.0, 22.0, 20.0, "A · LC1 · RCD2, RP-LC1 y RTR (sin red interior)"),
             (-1.0, 23.0, 28.0, 51.5, 162.0, "B · ZC1 SALÓN · AE, RE, RITU, RCD1 y tomas"),
             (121.0, 139.5, 28.0, 51.5, 294.0, "C · ZC2 GIMNASIO · RTR interior y tomas")]
    py0 = 42.0
    T = "ICT-TEXTOS"
    for x0, x1, y0, y1, px0, title in views:
        v = View(sh, 200, x0, y1, px0, py0, clip=(x0, y0, x1, y1))
        draw_ict_site(v, detail=True)
        pw, ph = (x1 - x0) * v.k, (y1 - y0) * v.k
        sh.prect("P-LEYENDA", px0, py0, pw, ph, stroke="#555", sw=0.3)
        sh.ptext("P-LEYENDA", px0, py0 - 5, title, 2.9, anchor="start", weight="bold")
        sh.ptext("P-LEYENDA", px0 + pw, py0 - 5, "E 1:200", 2.6, anchor="end")
        for k, lst in D.TOMAS_EC.items():
            for _, srv, (tx, ty), ruta in lst:
                v.line("ICT-TOMAS-EC", ruta, stroke=SRV[srv][0], sw=0.3)
            for _, srv, (tx, ty), ruta in lst:
                if v.inside(tx, ty):
                    px, py = v.P(tx, ty)
                    toma_symbol(sh, "ICT-TOMAS-EC", px, py, srv, s=2.5)
        if x0 < 0 and y0 < 0:
            v.text(T, 3.6, 14.66, "RTR LC1 · PAU de todos los servicios", 1.9, dx=2.0, dy=2.8, anchor="start",
                   fill="#7a1f14", weight="bold", halo=True)
            v.text(T, 3.6, 14.66, "local sin distribuir: sin registros de toma", 1.7, dx=2.0, dy=5.4,
                   anchor="start", fill="#7a1f14", halo=True)
            v.text(T, 3.6, 17.5, "4×ø25", 1.9, dx=1.6, anchor="start", fill="#8a6a00", weight="bold", halo=True)
            v.text(T, 14.0, 20.75, "6×ø50 → RS5-I", 1.9, dy=-2.4, fill=C_PRINC, weight="bold", halo=True)
            v.text(T, 17.5, 19.85, "4×ø25 desde RS5-S →", 1.8, dy=2.6, fill="#8a6a00", weight="bold", halo=True)
            v.text(T, 12.0, 19.85, "RP-LC1 (arqueta de paso)", 1.7, dy=2.6, fill="#8a6a00", halo=True)
        elif x0 < 0:
            v.text(T, 5.05, 42.45, "RITU", 2.2, dy=-5.0, weight="bold", halo=True)
            v.text(T, 5.05, 42.45, "2000×1500×500", 1.7, dy=-2.9, halo=True)
            v.text(T, 6.6, 41.6, "Mástil RTV en cubierta", 1.8, dx=3.0, anchor="start", halo=True)
            v.text(T, 6.6, 41.6, "2×ø40 (enlace superior)", 1.8, dx=3.0, dy=2.6, anchor="start", halo=True)
            v.text(T, 1.4, 44.5, "4×ø63", 2.0, dy=-2.6, fill=C_EXT, weight="bold", halo=True)
            v.text(T, 2.8, 36.0, "6×ø50", 2.0, dx=-1.8, anchor="end", fill=C_PRINC, weight="bold", halo=True)
            v.text(T, 12.0, 29.25, "6×ø50 → AI1 → RS1", 1.9, dy=-2.6, fill=C_PRINC, weight="bold", halo=True)
            v.text(T, 21.4, 29.25, "AI1", 1.7, dy=2.6, fill="#444", halo=True)
            v.text(T, 2.8, 28.5, "↓ RCD2 (ramal sur)", 2.0, dx=2.0, anchor="start", fill=C_PRINC, weight="bold",
                   halo=True)
            v.text(T, 4.34, 36.05, "RTR ZC1", 2.0, dx=-2.0, dy=-2.4, anchor="end", fill="#7a1f14", weight="bold",
                   halo=True)
            v.text(T, 4.45, 41.3, "4×ø25", 1.8, dx=1.6, anchor="start", fill="#8a6a00", weight="bold", halo=True)
            v.text(T, 10.6, 37.2, "2 RTV · 2 RJ45 · 1 TBA (ø20 en estrella)", 1.7, fill="#333", halo=True)
        else:
            x, y = D.rtr_world("ZC2")
            v.text(T, 122.3, 40.3, "RTR ZC2", 1.9, anchor="start", fill="#7a1f14", weight="bold", halo=True)
            v.text(T, 122.3, 39.5, "interior 500×600×80", 1.6, anchor="start", fill="#7a1f14", halo=True)
            v.text(T, x, 35.5, "4×ø25 desde RS4-S", 1.8, dx=-1.6, anchor="end", fill="#8a6a00", weight="bold",
                   halo=True, rot=90)
            v.text(T, x, 32.5, "RS4: punto propio de ZC2", 1.7, dx=2.0, anchor="start", fill=C_RSUP_LN,
                   weight="bold", halo=True)
            v.text(T, 129.0, 45.6, "2 RTV · 2 RJ45 · 1 TBA", 1.7, fill="#333", halo=True)
    L = "P-LEYENDA"
    sh.ptext(L, 20, 19, "CANALIZACIÓN Y RECINTOS · DETALLE DE LC1, ZC1 Y ZC2", 5.0, anchor="start", weight="bold")
    sh.ptext(L, 20, 26, "Detalle a E 1:200 sobre ICT-05 (Sesión 1). Misma geometría y trazado que ICT-06. "
             "Incluye la red interior de las estancias comunes.", 2.6, anchor="start")
    X, Y = 20, 172
    sh.ptext(L, X, Y, "CUADRO DE RECINTOS Y REGISTROS", 2.8, anchor="start", weight="bold")
    n_rp_a = sum(1 for v in D.registros_paso().values() if "tipo A" in v["tipo"])
    n_rp_b = sum(1 for v in D.registros_paso().values() if "Arqueta" in v["tipo"])
    rows = [["AE", "Arqueta de entrada", "400×400×600", "1", "Acera vial público"],
            ["RE", "Registro de enlace (arqueta)", "400×400×600", "1", "Parcela ZC1"],
            ["RITU", "Recinto único (armario)", "2000×1500×500", "1", "Interior ZC1, muro norte"],
            ["RCD1, RCD2", "Arquetas de cambio de dirección", "400×400×600", "2", "Acera norte / acera sur"],
            ["RS1-I…RS8-I", "Arqueta enterrada (paso de la principal)", "400×400×600", "8", "Bajo las aceras"],
            ["RS1-S…RS8-S", "Registro superior IP55 IK10 (distribución)", "450×450×150", "8",
             "Murete: medianería o franja"],
            ["AI1–AI6", "Arqueta intermedia (≤ 30 m)", "400×400×600", str(len(D.arquetas_intermedias())),
             "Aceras"],
            ["RP", "Registro de paso de la secundaria", "360×360×120 / arq.", "%d + %d" % (n_rp_a, n_rp_b),
             "Fachadas / tramo LC1"],
            ["RTR", "Registro de terminación de red", "500×600×80", str(D.N_VIV + 3), "Viv., LC1, ZC1, ZC2 (interior)"],
            ["RT", "Registro de toma", "64×64×42", "18/viv. · 5/EC", "Estancias (ICT-08/09)"]]
    table(sh, L, X, Y + 4, [("Elemento", 22, "middle"), ("Descripción", 50, "start"),
                            ("Dim. (mm)", 28, "middle"), ("Ud.", 20, "middle"),
                            ("Ubicación", 45, "start")], rows, size=1.9, rh=4.2)
    X2 = 190
    sh.ptext(L, X2, Y, "CUADRO DE CANALIZACIONES", 2.8, anchor="start", weight="bold")
    rows = [["Externa", "AE → límite", "4 × ø63", fmt(json_data["L_externa"], 1)],
            ["Enlace inferior", "Límite → RE → RITU", "4 × ø63", fmt(json_data["L_enlace"], 1)],
            ["Enlace superior", "Mástil → RITU", "2 × ø40", fmt(json_data["L_enlace_sup"], 1)],
            ["Principal", "RITU → RCD1 → RS", "6 × ø50", fmt(json_data["L_principal_total"], 1)],
            ["Conexión RS", "Arqueta → registro sup.", "4 × ø50", fmt(json_data["mediciones"]["conexion_total"], 1)],
            ["Secundaria", "Registro sup. → RTR", "4 × ø25", fmt(json_data["L_secundaria_total"], 1)],
            ["Interior usuario", "RTR → RT (estrella)", "1 × ø20 por RT", "%s / viv." %
             fmt(json_data["tubo20_vivienda"], 1)]]
    table(sh, L, X2, Y + 4, [("Tramo", 23, "start"), ("Recorrido", 33, "start"), ("Tubos", 22, "middle"),
                             ("Long. (m)", 18, "middle")], rows, size=1.9, rh=4.2)
    X3 = 296
    sh.ptext(L, X3, Y, "REGISTROS DE TOMA POR USUARIO", 2.8, anchor="start", weight="bold")
    tec = json_data["comprobaciones"]["tomas_ec"]
    vv = json_data["comprobaciones"]["vivienda"]
    rows = [["Vivienda (cada una)", str(vv["RTV"]), "%d (%d)" % (vv["registros_CPT"], vv["conectores_RJ45"]),
             str(vv["TBA"]), str(vv["FO"]), "%d*" % vv["total_registros"]],
            ["ZC1 · salón social", str(tec["ZC1"]["RTV"]), str(tec["ZC1"]["CPT"]), str(tec["ZC1"]["TBA"]), "—",
             str(sum(tec["ZC1"].values()))],
            ["ZC2 · gimnasio", str(tec["ZC2"]["RTV"]), str(tec["ZC2"]["CPT"]), str(tec["ZC2"]["TBA"]), "—",
             str(sum(tec["ZC2"].values()))],
            ["LC1 (sin distribuir)", "—", "—", "—", "—", "0"]]
    yb = table(sh, L, X3, Y + 4, [("Usuario", 36, "start"), ("RTV", 12, "middle"), ("CPT (RJ45)", 18, "middle"),
                                  ("TBA", 12, "middle"), ("FO", 11, "middle"), ("Total", 13, "middle")], rows,
               size=1.9, rh=4.2)
    sh.ptexts(L, X3, yb + 3.5, ["* incluye 1 registro configurable junto al RTR.",
                                "EC: ≥ 3 registros (RD 346/2011, anexo III 5.13) y",
                                "1 toma RTV por estancia (anexo I 3.5.3).",
                                "LC1: PAU en el RTR y sin registros de toma; la red",
                                "interior la ejecutará la propiedad (anexo III 5.13)."],
              size=1.9, lead=1.5, anchor="start")
    X4, Y4 = 20, 232
    sh.ptext(L, X4, Y4, "LEYENDA ICT", 2.8, anchor="start", weight="bold")
    leg_line(sh, X4, Y4 + 7, C_EXT, "Externa / enlace (4×ø63)", sw=0.9, dash="2,0.8", size=2.1)
    leg_line(sh, X4 + 85, Y4 + 7, C_PRINC, "Principal (6×ø50)", sw=1.2, size=2.1)
    leg_line(sh, X4 + 170, Y4 + 7, C_SEC, "Secundaria (4×ø25)", sw=0.8, size=2.1)
    leg_box(sh, X4, Y4 + 13, C_RITU, "RITU", w=5, h=3.2, size=2.1)
    leg_box(sh, X4 + 85, Y4 + 13, "#e6e6e6", "AE / RE / RCD1 / RCD2", w=3.2, h=3.2, size=2.1)
    leg_box(sh, X4 + 170, Y4 + 13, C_RTR, "RTR (interior)", stroke="#7a1f14", w=4, h=2.8, size=2.1)
    leg_box(sh, X4, Y4 + 19, "#ffffff", "RSn-I: arqueta enterrada", w=2.6, h=2.6, size=2.1)
    leg_box(sh, X4 + 85, Y4 + 19, C_RSUP, "RSn-S: registro superior", stroke=C_RSUP_LN, w=3.6, h=2.0, size=2.1)
    leg_box(sh, X4 + 170, Y4 + 19, C_AI, "AI: arqueta intermedia", w=2.2, h=2.2, size=2.1)
    for i, k in enumerate(("RTV", "CPT", "TBA")):
        toma_symbol(sh, L, X4 + 5 + i * 85, Y4 + 25, k, s=2.8)
        sh.ptext(L, X4 + 13 + i * 85, Y4 + 25, {"RTV": "Toma RTV", "CPT": "BAT RJ45 cat. 6",
                                               "TBA": "Toma TBA"}[k] + " (tubo ø20 del mismo color)",
                 2.1, anchor="start")
    sh.ptexts(L, X4, Y4 + 32, ["Pasamuros: punto de entrada general en el muro oeste de ZC1 (RE→RITU). "
                               "RITU con puerta metálica, ventilación, alumbrado y toma de tierra.",
                               "Registros de toma con base de enchufe a ≤ 500 mm (anexo III 5.13). "
                               "Detalle constructivo de los RS en la lámina ICT-16."],
              size=2.0, lead=1.5, anchor="start")
    north_arrow(sh, 274, 222, r=6)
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
        px, py = v.P(ex, 0.0)
        sh.prect("ICT-RIU-CANAL-SECUNDARIA", px - 3.6, py - 1.5, 7.2, 3.0, fill="#ffffff", stroke="#8a6a00", sw=0.4)
        v.text("ICT-TEXTOS", ex, -1.0, "Canalización secundaria 4×ø25 desde el RS (registro de superficie)", 2.2,
               dx=2.0, anchor="start", fill="#8a6a00", weight="bold", halo=True)
        v.text("ICT-TEXTOS", ex, 0.0, "RP: registro de paso tipo A 360×360×120 en fachada", 2.0, dx=5.0, dy=2.4,
               anchor="start", fill="#8a6a00", halo=True)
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
        v.text("ICT-TEXTOS", rx, ry, "Llegada de %d tubos ø20" % len(lst), 2.1, dx=4.0, dy=-1.4, anchor="start",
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
    keys = ("RTV", "REG", "RJ", "TBA", "FO", "CFG")
    for est, srv, _, ruta in lst:
        e = estancias.setdefault(est, OrderedDict((k, 0) for k in keys))
        if srv in ("CPT", "CPD"):
            e["REG"] += 1
            e["RJ"] += D.CONECT[srv]
        else:
            e[srv] += 1
    rows = []
    tot = OrderedDict((k, 0) for k in keys)
    for est, e in estancias.items():
        cells = [str(e["RTV"]), "%d (%d)" % (e["REG"], e["RJ"]) if e["REG"] else "–", str(e["TBA"]), str(e["FO"]),
                 str(e["CFG"])]
        rows.append([est] + [c if c != "0" else "–" for c in cells])
        for k in tot:
            tot[k] += e[k]
    rows.append(["Total planta", str(tot["RTV"]), "%d (%d)" % (tot["REG"], tot["RJ"]), str(tot["TBA"]),
                 str(tot["FO"]), str(tot["CFG"])])
    X = 297.0
    yb = table(sh, L, X, 44, [("Estancia", 37, "start"), ("RTV", 12, "middle"), ("CPT reg.", 19, "middle"),
                              ("TBA", 12, "middle"), ("FO", 12, "middle"), ("Conf.", 12, "middle")], rows,
               size=2.1, rh=6.0, bold_last=True)
    sh.ptext(L, X, yb + 9, "CPT reg. = registros con BAT (conectores RJ45 entre paréntesis).", 1.9, anchor="start")
    lens = [D.toma_len(planta, r) for _, _, _, r in lst]
    sh.ptext(L, X, yb + 4, "Tubo ø20 en esta planta: %d tubos · %s m" % (len(lst), fmt(sum(lens), 1)), 2.2,
             anchor="start")
    y = yb + 16
    sh.ptext(L, X, y, "SIMBOLOGÍA ICT (símbolos del profesor)", 2.8, anchor="start", weight="bold")
    for k in ("RTV", "CPT", "CPD", "TBA", "FO", "CFG"):
        y += 6.0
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
        y += 6.5
        sh.prect(L, X + 1.4, y - 1.5, 7.2, 3.0, fill="#ffffff", stroke="#8a6a00", sw=0.4)
        sh.ptext(L, X + 12, y, "Registro de paso tipo A en fachada", 2.2, anchor="start")
    else:
        sh.pcircle(L, X + 5, y, 2.0, fill="#fff", stroke="#7a1f14", sw=0.4)
        sh.ptext(L, X + 12, y, "Paso de tubos entre plantas (junto al RTR)", 2.2, anchor="start")
    y += 10
    sh.ptext(L, X, y, "NOTAS", 2.8, anchor="start", weight="bold")
    notas = ["1. Topología en estrella desde el RTR: un tubo",
             "    ø20 por registro de toma, independiente por servicio.",
             "2. Registros de toma empotrados a h = 0,30 m del",
             "    suelo terminado. Caja universal 64×64×42 mm.",
             "3. Anexo III 5.13 y plantilla de tomas: principales (salón,",
             "    dorm. 1): 2 reg. CPT + 1 TBA + 1 RTV; salón + 1 FO;",
             "    resto: 1 CPT + 1 RTV; 1 configurable. 2 BAT dobles.",
             "4. Junto al RTR: registro de toma configurable con" if planta == "PB" else
             "4. Baños, distribuidor y escalera sin registros",
             "    base de enchufe (equipos de operador)." if planta == "PB" else
             "    de toma (no computables).",
             "5. Toma FO a %s m de la BAT doble del salón (≤ 0,50 m),"
             % fmt(json_data["comprobaciones"]["vivienda"]["dist_FO_BATdoble_m"], 2) if planta == "PB" else
             "5. BAT doble en el dormitorio 1 (anexo II 3.5.1:",
             "    alimentada desde la roseta del RTR (Rev. 2)." if planta == "PB" else
             "    2 BAT dobles por vivienda).",
             "6. Trazados esquemáticos por solera y tabiques."]
    sh.ptexts(L, X, y + 6, notas, size=2.1, lead=1.55, anchor="start")
    frame(sh, code, "Red interior de usuario · " + ("Planta baja" if planta == "PB" else "Planta primera"),
          "1:50", hoja(n))
    return sh


# ================================================================ esquemas de red (2.6 - 2.9)
# Rev. 3: cada punto de distribución se dibuja con sus dos registros físicos: RSn-I (arqueta enterrada, sobre la
# línea de la canalización principal) y RSn-S (registro superior, con los elementos de distribución), unidos por
# los tubos de conexión: el cable sube de RSn-I a RSn-S y vuelve a bajar para seguir por la principal.
X_RS = OrderedDict([("RS1", 136), ("RS2", 182), ("RS3", 228), ("RS4", 274),
                    ("RS5", 136), ("RS6", 182), ("RS7", 228), ("RS8", 274)])
Y_N, Y_S, Y_RCD = 96.0, 162.0, 129.0          # líneas de la canalización principal (arquetas RSn-I)
DY_SUP = 17.0                                  # separación RSn-I -> RSn-S en el esquema
RITU_BOX = (20.0, 98.0, 62.0, 62.0)           # x, y, w, h
X_RCD = 100.0
Y_PAU_N, Y_PAU_S = 40.0, 196.0


def pau_positions():
    pos = OrderedDict()
    for rs, ps in D.RS_PAU.items():
        n = len(ps)
        xs = [X_RS[rs] + (i - (n - 1) / 2) * 21.0 for i in range(n)]
        north = rs in D.RAMALES["Norte"]
        for p, x in zip(ps, xs):
            pos[p] = (x, Y_PAU_N if north else Y_PAU_S, north)
    pos["ZC1"] = (41.0, Y_PAU_S, False)
    return pos


def rs_short(rs):
    t = json_data["rtv"]["derivadores"][rs]
    if t["elemento"] == "repartidor":
        return "Rep. %ds (final)" % t["salidas"]
    return "Der. %ds · %d dB" % (t["salidas"], t["tap"])


def schematic(sh, srv, title, sub, ritu_lines, rs_label, pau_lines, trunk_label, drop_label, color,
              rs_fill="#ffffff", show=lambda p: True, zc1_label="", dual=False):
    L = "ICT-ESQUEMA"

    def dp(pts, **kw):
        """Trazo de cable; en la red RTV duplicada se dibujan dos cables paralelos."""
        sh.ppath(L, pts, **kw)
        if dual:
            sh.ppath(L, [(x_ + 1.1, y_ + 1.1) for x_, y_ in pts], **kw)
    T = "ICT-TEXTOS"
    sh.ptext("P-LEYENDA", 20, 19, title, 5.0, anchor="start", weight="bold")
    sh.ptext("P-LEYENDA", 20, 26, sub, 2.5, anchor="start")
    x, y, w, h = RITU_BOX
    sh.prect(L, x, y, w, h, fill="#eaf3fb", stroke="#1d4e89", sw=0.6)
    sh.ptext(T, x + w / 2, y + 4, "RITU (ZC1)", 3.0, weight="bold", fill="#1d4e89")
    sh.ptexts(T, x + 2.5, y + 10, ritu_lines, size=2.05, lead=1.5, anchor="start")
    # troncales: RITU -> RCD1 (bifurcación) -> ramal Norte / RCD2 -> ramal Sur
    dp([(x + w, Y_RCD), (X_RCD, Y_RCD)], stroke=color, sw=0.9)
    dp([(X_RCD, Y_N), (X_RCD, Y_S)], stroke=color, sw=0.9)
    for nm, yy in (("RCD1", Y_RCD), ("RCD2", Y_S)):
        sh.prect(L, X_RCD - 2.2, yy - 2.2, 4.4, 4.4, fill="#e6e6e6", stroke="#000", sw=0.35)
        sh.ptext(T, X_RCD + 3.4, yy + (0.1 if nm == "RCD1" else -3.0), nm, 2.0, anchor="start", weight="bold")
    for ram, yy in (("Norte", Y_N), ("Sur", Y_S)):
        rss = D.RAMALES[ram]
        north = ram == "Norte"
        prev_x = X_RCD
        for k, rs in enumerate(rss):
            xr = X_RS[rs]
            # tramo de principal hasta la arqueta RSn-I, con su rótulo
            dp([(prev_x + (0 if k == 0 else 5.5), yy), (xr - 5.5, yy)], stroke=color, sw=0.9)
            seg = D.seg_name(ram, k)
            Lm = D.plen(D.PRINCIPAL[seg]) + (D.L_cabeza(ram) if k == 0 else 0)
            tl = trunk_label(ram, rs, Lm)
            if tl:
                sh.ptext(T, (prev_x + xr) / 2, yy + (2.9 if north else -2.3), tl, 1.7, fill=color, halo=True)
            prev_x = xr
        sh.ptext(T, X_RCD - 4.0, yy + (0 if ram == "Norte" else 3.6), "Ramal %s" % ram, 2.3, anchor="end", weight="bold", fill=color)
    sh.ptext(T, (x + w + X_RCD) / 2, Y_RCD - 2.4, trunk_label("RITU", "RCD1",
                                                             D.plen(D.PRINCIPAL["RITU-RCD1"])) or "", 1.75,
             fill=color, halo=True)
    pos = pau_positions()
    # puntos de distribución: RSn-I (arqueta) + RSn-S (registro superior) y acometidas desde RSn-S
    for rs in D.RS:
        xr = X_RS[rs]
        north = rs in D.RAMALES["Norte"]
        yr = Y_N if north else Y_S
        ysup = yr - DY_SUP if north else yr + DY_SUP
        final = rs == D.RAMALES["Norte" if north else "Sur"][-1]
        # subida y bajada del cable entre la arqueta y el registro superior (4 tubos ø50 de conexión)
        y_i_edge = yr - 3 if north else yr + 3
        y_s_edge = ysup + 5.5 if north else ysup - 5.5
        dp([(xr - 2.2, y_i_edge), (xr - 2.2, y_s_edge)], stroke=color, sw=0.7)
        if not final:
            dp([(xr + 2.2, y_s_edge), (xr + 2.2, y_i_edge)], stroke=color, sw=0.7)
        sh.ptext(T, xr + 3.6, (y_i_edge + y_s_edge) / 2 + 0.6, "sube y baja" if not final else "sube",
                 1.35, anchor="start", fill="#555", halo=True)
        # arqueta enterrada RSn-I sobre la línea de la principal
        sh.prect(L, xr - 5.5, yr - 3, 11, 6, fill="#ffffff", stroke="#000", sw=0.45, dash="1.2,0.5")
        sh.ptext(T, xr, yr + 0.8, D.rs_inf(rs), 1.8, weight="bold")
        # registro superior RSn-S con los elementos de distribución
        sh.prect(L, xr - 9, ysup - 5.5, 18, 11, fill=rs_fill, stroke=C_RSUP_LN, sw=0.55)
        sh.ptext(T, xr, ysup - 1.9, D.rs_sup(rs), 2.0, weight="bold", fill=C_RSUP_LN)
        sh.ptext(T, xr, ysup + 2.2, rs_label(rs), 1.55)
        for p in D.RS_PAU[rs]:
            if not show(p):
                continue
            px, py, _ = pos[p]
            yb = py + 14 if north else py
            ys = ysup - 5.5 if north else ysup + 5.5
            dp([(xr, ys), (xr, (ys + yb) / 2), (px, (ys + yb) / 2), (px, yb)], stroke=color, sw=0.45,
               dash="1.6,0.6")
            dl = drop_label(rs, p)
            if dl:
                sh.ptext(T, px, (ys + yb) / 2 + (-1.9 if north else 2.6), dl, 1.5, fill=color, halo=True)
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
        dp([(px, y + h), (px, py)], stroke=color, sw=0.45, dash="1.6,0.6")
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
    Sl = r["S_lo"]
    ritu = ["Cabecera (red duplicada, 2 cables):",
            "• Monocanales UHF, FM y DAB",
            "• Amplificador FI-SAT (pendiente aj.)",
            "• Mezclador 3 entradas / 2 salidas",
            "  (TER+SAT1 | TER+SAT2)",
            "• Fuente de alimentación",
            "• 2 × derivador 2 s. (%d dB) → ZC1" % taps["RITU"]["tap"],
            "• 2 × repartidor 2 s. → N / S",
            "Salida: %d/%d dBµV (470/694)," % (S[0], S[1]),
            "  %d/%d dBµV (950/2150 MHz)," % (S[2], S[3]),
            "  FM %d · DAB %d dBµV" % (Sl[0], Sl[1])]
    schematic(sh, "RTV", "ESQUEMA DE LA RED DE RADIODIFUSIÓN Y TELEVISIÓN (RTV) · RED DUPLICADA",
              "Árbol-rama con 2 cables por ramal y 2 acometidas por PAU: troncales RG-11 por la principal (arquetas RSn-I), "
              "2 derivadores en cada registro superior RSn-S (repartidor al final de ramal), acometidas RG-6. Máx. 2 "
              "usuarios por punto.",
              ritu, lambda rs: "2×" + rs_short(rs).replace("Der. ", "Der.").replace("Rep. ", "Rep.").replace(" · ", " ").replace(" (final)", " fin"),
              lambda p: ["Dist. 2 entr./6 sal.", "6 tomas RTV"] if p in D.HOUSES else
              {"LC1": ["Dist. 2 entr./2 sal.", "sin red interior"], "ZC1": ["Dist. 2 entr./2 sal.", "2 tomas (salón)"],
               "ZC2": ["Dist. 2 entr./2 sal.", "2 tomas (gimnasio)"]}[p],
              lambda ram, rs, Lm: "2 × RG-11 · %s m" % fmt(Lm, 1), lambda rs, p: "2 × RG-6",
              col, rs_fill="#fdecec", zc1_label="2 × RG-6", dual=True)
    for rs, t in taps.items():
        if rs != "RITU" and t["cargas"]:
            north = rs in D.RAMALES["Norte"]
            sh.ptext(T, X_RS[rs] - 10, ((Y_N - DY_SUP) if north else (Y_S + DY_SUP)) + 0.5,
                     "%d salida libre/cable: 75 Ω" % t["cargas"], 1.5, anchor="end", fill=col, halo=True)
    # tabla de niveles
    Lg = "P-LEYENDA"
    X, Y = 302, 36
    X = 300
    sh.ptext(Lg, X, Y, "NIVELES EN LA PEOR TOMA DE CADA PAU (dBµV)", 2.5, anchor="start", weight="bold")
    rows = []
    for row in r["filas"]:
        if row[2] != "peor":
            continue
        rows.append([row[0], row[1]] + [fmt(v, 1) for v in row[5:11]])
    yb = table(sh, Lg, X, Y + 3, [("PAU", 11, "middle"), ("Reg.", 11, "middle"), ("470", 13, "middle"),
                                   ("694", 13, "middle"), ("950", 13, "middle"), ("2150", 13, "middle"),
                                   ("FM", 12, "middle"), ("DAB", 12, "middle")], rows, size=1.75, rh=4.0)
    best = [row for row in r["filas"] if row[2] == "mejor"]
    mx = lambda i: fmt(max(x[i] for x in best), 1)
    sh.ptexts(Lg, X, yb + 4, ["Mejor toma (máximos): TDT %s · SAT %s · FM %s · DAB %s." % (
                                  mx(5), max(mx(7), mx(8)), mx(9), mx(10)),
                              "Límites: TDT 47–70 · SAT 47–77 · FM 40–70 · DAB 30–70.",
                              "Margen mínimo: %s dB (TDT/SAT) y %s dB (FM/DAB)." % (fmt(r["margen"], 1),
                                                                                     fmt(r["margen_lo"], 1)),
                              "Hipótesis de catálogo en la memoria (1.2.1).",
                              "LC1: toma futura supuesta a 3–25 m del PAU."], size=1.9, lead=1.5, anchor="start")
    X3, Y3 = 20, 222
    sh.ptext(Lg, X3, Y3, "LEYENDA", 2.8, anchor="start", weight="bold")
    leg_line(sh, X3, Y3 + 7, col, "2 troncales coaxiales RG-11 (canalización principal)", sw=0.9, size=2.1)
    sh.ppath(Lg, [(X3, Y3 + 8.1), (X3 + 10, Y3 + 8.1)], stroke=col, sw=0.9)
    leg_line(sh, X3, Y3 + 13, col, "2 acometidas coaxiales RG-6 (canalización secundaria)", sw=0.45, dash="1.6,0.6",
             size=2.1)
    sh.ppath(Lg, [(X3, Y3 + 14.1), (X3 + 10, Y3 + 14.1)], stroke=col, sw=0.45, dash="1.6,0.6")
    leg_box(sh, X3 + 95, Y3 + 7, "#fdecec", "RSn-S: 2 derivadores/repartidores (uno por cable)", stroke=C_RSUP_LN,
            w=5, h=3.6, size=2.1)
    leg_box(sh, X3 + 95, Y3 + 13, "#ffffff", "RSn-I: arqueta enterrada (paso; sin elementos)", w=5, h=3.6, size=2.1)
    leg_box(sh, X3 + 190, Y3 + 7, "#fde3df", "RTR con distribuidor (PAU RTV)", stroke="#7a1f14", w=5, h=3.6,
            size=2.1)
    sh.ptexts(Lg, X3, Y3 + 21, ["Red interior: 6 tomas por vivienda (1 por estancia), cable RG-6 en estrella desde el "
                                "distribuidor de 2 entradas (conmutación TER+SAT1 / TER+SAT2).",
                                "Repartidor N/S del RITU: el mezclador tiene 2 salidas (una por cable) y la red doble con 2 "
                                "ramales necesita 4 troncales; sin él solo saldrían 2.",
                                "LC1: PAU con distribuidor 2 s. (1 PAU por 100 m², anexo I 3.5.2). ZC1 y ZC2: 2 tomas cada "
                                "una. Salidas libres con 75 Ω. Parábolas: previsión."],
              size=2.0, lead=1.55, anchor="start")
    frame(sh, "ICT-10", "Esquema de la red RTV", "Sin escala", hoja(10))
    return sh


def sheet_cp():
    sh = schem_sheet("ICT-11", "Esquema red de pares", 11)
    col = SRV["CPT"][0]
    rn = json_data["ramales"]
    cp = json_data["cp"]
    ritu = ["Punto de interconexión:",
            "• Espacio regletas entrada (oper.)",
            "• Regletas de salida:",
            "  60 pares (6 × 10 pares)",
            "• Cable N: 25 pares (%d usados)" % rn["Norte"]["total"][0],
            "• Cable S: 25 pares (%d usados)" % rn["Sur"]["total"][0],
            "• ZC1: acometida 2 pares",
            "Demanda: %d pares" % cp["pares_demandados"],
            "× 1,2 = %d pares ≥ 30 → multipares" % cp["pares_con_reserva"],
            "Instalados: 52 pares"]
    schematic(sh, "CP", "ESQUEMA DE LA RED DE CABLES DE PARES (CP) · TELEFONÍA",
              "PAU más alejado a %s m > 100 m → cables de pares (no pares trenzados). %d pares ≥ 30 → cables multipares "
              "de 25 pares en árbol-rama: el cable pasa por cada RSn-S y en su regleta se segregan los pares de cada "
              "usuario." % (fmt(json_data["pau_mas_alejado"][1], 1), cp["pares_con_reserva"]),
              ritu, lambda rs: "Regleta %d p. (%d usados)" % (cp["regletas_rs"][rs],
                                                            rn[D.ramal_de(rs)]["per_rs"][rs][0]),
              lambda p: ["PTR + multiplex.", "pasivo → %d RJ45" % json_data["mediciones"]["rj45_vivienda"]]
              if p in D.HOUSES else
              (["PTR 3 pares", "sin red interior"] if p == "LC1" else ["PTR 2 pares", "→ 2 BAT RJ45"]),
              lambda ram, rs, Lm: "25 pares · %s m" % fmt(Lm, 1) if ram != "RITU" else "2 × 25 pares",
              lambda rs, p: "acom. %d p." % D.needs(p)[0], col, rs_fill="#eafaee", zc1_label="2 pares")
    sh.ptext("ICT-TEXTOS", 20, 30.5, "Puntos de distribución: regletas en el registro superior RSn-S de cada pareja "
             "(sobre su arqueta enterrada RSn-I), ver ICT-16. Cada par es de un solo usuario: no hay líneas "
             "compartidas.", 2.1, anchor="start")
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
                              "multiplexor pasivo del RTR a 8 registros BAT",
                              "(2 dobles): 10 conectores RJ45."], size=1.95, lead=1.5, anchor="start")
    X3, Y3 = 20, 222
    sh.ptext(Lg, X3, Y3, "LEYENDA", 2.8, anchor="start", weight="bold")
    leg_line(sh, X3, Y3 + 7, col, "Cable multipar 25 pares, uso exterior (red de distribución)", sw=0.9, size=2.1)
    leg_line(sh, X3, Y3 + 13, col, "Acometida de 2/3 pares, uso exterior (red de dispersión)", sw=0.45,
             dash="1.6,0.6", size=2.1)
    leg_box(sh, X3 + 120, Y3 + 7, "#eafaee", "RSn-S: regleta (punto de distribución) IP55", stroke=C_RSUP_LN, w=5,
            h=3.6, size=2.1)
    leg_box(sh, X3 + 120, Y3 + 13, "#ffffff", "RSn-I: arqueta enterrada (paso del multipar)", w=5, h=3.6, size=2.1)
    leg_box(sh, X3 + 215, Y3 + 7, "#fde3df", "RTR con PTR (PAU de pares)", stroke="#7a1f14", w=5, h=3.6,
            size=2.1)
    sh.ptexts(Lg, X3, Y3 + 21, ["Regletas de 5 pares (RS5-S: 10 pares) con conexión por desplazamiento de aislante en el "
                                "registro superior 450×450×150 IP55 IK10; en el RITU, regletas de 10 pares.",
                                "Topología de distribución: árbol-rama (Tema 3: con 30 pares o más, cables normalizados de 25, "
                                "50, 75 o 100 pares). Red interior: estrella de pares trenzados cat. 6."],
              size=2.0, lead=1.55, anchor="start")
    frame(sh, "ICT-11", "Esquema de la red de cables de pares (CP)", "Sin escala", hoja(11))
    return sh


def sheet_cc():
    sh = schem_sheet("ICT-12", "Esquema red coaxial TBA", 12)
    col = SRV["TBA"][0]
    tb = json_data["tba"]
    te = tb["elementos"]
    ritu = ["Registro principal coaxial:",
            "• Conectores F del operador",
            "• Repartidor 2 s. → ramales N / S",
            "• Derivador 2 s. (%d dB) → ZC1" % te["RITU"]["tap"],
            "  (2 acometidas RG-6)",
            "Acometidas totales: 18",
            "(13 viv. + LC1 + 2×ZC1 + 2×ZC2)",
            "sin reserva (plantilla del profesor)",
            "Árbol-rama: > 10 PAU en unifamiliares",
            "(anexo II 4.3.1)"]
    schematic(sh, "CC", "ESQUEMA DE LA RED DE CABLES COAXIALES (CC) · SERVICIOS TBA",
              "Red en árbol-rama de 5–1000 MHz con retorno: troncales RG-11 por la principal (arquetas RSn-I), un derivador "
              "en cada registro superior RSn-S (repartidor al final de ramal) y una acometida RG-6 por PAU (dos en "
              "estancias comunes).",
              ritu, lambda rs: ("Rep. %d s. (final)" % te[rs]["salidas"]) if te[rs]["elemento"] == "repartidor"
              else "Der. %d s. · %d dB" % (te[rs]["salidas"], te[rs]["tap"]),
              lambda p: ["PAU coaxial", "Dist. 2 s. → 2 tomas"] if p in D.HOUSES else
              (["PAU coaxial", "sin red interior"] if p == "LC1" else ["2 PAU coaxiales", "1 toma TBA"]),
              lambda ram, rs, Lm: "RG-11 · %s m" % fmt(Lm, 1) if ram != "RITU" else "2 × RG-11",
              lambda rs, p: "RG-6" if D.needs(p)[1] == 1 else "2 × RG-6", col, rs_fill="#eef5e8",
              zc1_label="2 × RG-6")
    Lg = "P-LEYENDA"
    X, Y = 302, 36
    X = 300
    sh.ptext(Lg, X, Y, "ATENUACIÓN RITU → PAU (dB) · anexo II 6.4.2", 2.5, anchor="start", weight="bold")
    reg = {p: rs for rs, ps in D.RS_PAU.items() for p in ps}
    reg["ZC1"] = "RITU"
    rows = [[r[0], reg[r[0]], str(D.needs(r[0])[1]), fmt(r[1], 1), fmt(r[2], 1), fmt(r[3], 1), fmt(r[4], 1)]
            for r in tb["filas"]]
    yb = table(sh, Lg, X, Y + 3, [("PAU", 12, "middle"), ("Reg.", 12, "middle"), ("Acom.", 12, "middle"),
                                   ("5", 13, "middle"), ("65", 13, "middle"), ("86", 13, "middle"),
                                   ("860", 13, "middle")], rows, size=1.75, rh=4.0)
    sh.ptexts(Lg, X, yb + 4, ["Frecuencias en MHz. Máximo: %s dB (86–860, límite 36)" % fmt(tb["max_directo"], 1),
                              "y %s dB (5–65, límite 29): CUMPLE." % fmt(tb["max_retorno"], 1),
                              "Hasta la entrada del PAU; distribuidor 2 s. del",
                              "PAU (4 dB) en la red interior. Hipótesis de",
                              "catálogo en la memoria (1.2.3)."], size=1.9, lead=1.5, anchor="start")
    X3, Y3 = 20, 222
    sh.ptext(Lg, X3, Y3, "LEYENDA", 2.8, anchor="start", weight="bold")
    leg_line(sh, X3, Y3 + 7, col, "Troncal coaxial RG-11 (red de distribución)", sw=0.9, size=2.1)
    leg_line(sh, X3, Y3 + 13, col, "Acometida coaxial RG-6 (red de dispersión)", sw=0.45, dash="1.6,0.6",
             size=2.1)
    leg_box(sh, X3 + 110, Y3 + 7, "#eef5e8", "RSn-S: derivador o repartidor TBA", stroke=C_RSUP_LN, w=5,
            h=3.6, size=2.1)
    leg_box(sh, X3 + 110, Y3 + 13, "#ffffff", "RSn-I: arqueta enterrada (paso)", w=5, h=3.6, size=2.1)
    leg_box(sh, X3 + 205, Y3 + 7, "#fde3df", "RTR con PAU coaxial y distribuidor 2 s.", stroke="#7a1f14", w=5,
            h=3.6, size=2.1)
    sh.ptexts(Lg, X3, Y3 + 21, ["Elementos pasivos aptos para 5–1000 MHz con camino de retorno (5–65 MHz).",
                                "Salidas libres cargadas con 75 Ω. Al final de cada ramal, repartidor (sin troncal que "
                                "continuar). Red interior: 2 tomas TBA por vivienda."],
              size=2.0, lead=1.55, anchor="start")
    frame(sh, "ICT-12", "Esquema de la red coaxial TBA (CC)", "Sin escala", hoja(12))
    return sh


def sheet_fo():
    sh = schem_sheet("ICT-13", "Esquema red fibra óptica", 13)
    col = SRV["FO"][0]
    rn = json_data["ramales"]
    fo = json_data["fo"]
    rg = fo["registro"]
    ritu = ["Registro principal óptico:",
            "• Salida (propiedad): %s" % " + ".join(map(str, rg["mod_salida"])),
            "  conectores SC/APC (%d usados)" % rg["salida"],
            "• Entrada (operador): %s" % " + ".join(map(str, rg["mod_entrada"])),
            "  = 2 × salida (%d)" % rg["entrada"],
            "• Cable N: 24 fibras (%d usadas)" % rn["Norte"]["total"][2],
            "• Cable S: 24 fibras (%d usadas)" % rn["Sur"]["total"][2],
            "• ZC1: acometida 4 fibras",
            "Total en uso: 36 fibras",
            "Con reserva 20 %: 44 fibras",
            "Instaladas: 52 fibras"]
    schematic(sh, "FO", "ESQUEMA DE LA RED DE FIBRA ÓPTICA (FO)",
              "Cable de 24 fibras G.657.A2 por ramal (arquetas RSn-I), una caja de segregación de 4 fibras en cada registro "
              "superior RSn-S y acometidas de 2 fibras hasta la roseta del RTR: cada usuario tiene sus fibras propias.",
              ritu, lambda rs: ("%d cajas de 4 f." % fo["registro"]["cajas"][rs]) if fo["registro"]["cajas"][rs] > 1
              else "Caja segreg. 4 f.",
              lambda p: ["Roseta óptica", "2 SC/APC"] if p in D.HOUSES or p == "LC1" else ["2 rosetas", "4 SC/APC"],
              lambda ram, rs, Lm: "24 f · %s m" % fmt(Lm, 1) if ram != "RITU" else "2 × 24 fibras",
              lambda rs, p: "acom. %d f." % D.needs(p)[2], col, rs_fill="#f7efd9", zc1_label="4 fibras")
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
                              "L = canalización %s m + 4 m de coca" % fmt(json_data["pau_mas_alejado"][1], 1),
                              "L = %s m · fibra 0,40 dB/km" % fmt(fo["longitud_m"], 0),
                              "3 empalmes × 0,10 + 2 conectores × 0,50",
                              "Atenuación total ≈ %s dB ≤ %s dB" % (fmt(fo["atenuacion_total"]),
                                                                    fmt(fo["limite"]))],
               size=1.95, lead=1.5, anchor="start")
    X3, Y3 = 20, 222
    sh.ptext(Lg, X3, Y3, "LEYENDA", 2.8, anchor="start", weight="bold")
    leg_line(sh, X3, Y3 + 7, col, "Cable 24 fibras monomodo G.657.A2, exterior (distribución)", sw=0.9, size=2.1)
    leg_line(sh, X3, Y3 + 13, col, "Acometida 2 fibras G.657.A2 (dispersión)", sw=0.45, dash="1.6,0.6", size=2.1)
    leg_box(sh, X3 + 115, Y3 + 7, "#f7efd9", "RSn-S: caja de segregación de 4 fibras", stroke=C_RSUP_LN,
            w=5, h=3.6, size=2.1)
    leg_box(sh, X3 + 115, Y3 + 13, "#ffffff", "RSn-I: arqueta enterrada (paso)", w=5, h=3.6, size=2.1)
    leg_box(sh, X3 + 210, Y3 + 7, "#fde3df", "RTR con roseta óptica (PAU FO)", stroke="#7a1f14", w=5, h=3.6,
            size=2.1)
    sh.ptexts(Lg, X3, Y3 + 21, ["Empalmes por fusión en cajas de segregación; conectores SC/APC en repartidor y roseta.",
                                "PAU: roseta de 2 SC/APC en el RTR. Red interior: toma FO en el salón de cada vivienda "
                                "(cable G.657.A2 de interior desde la roseta). Toda la red en G.657.A2.",
                                "Longitudes de los rótulos = zanja. El cable pedido añade la subida y bajada a cada registro "
                                "de superficie (2 × %s m), un 10 %% y la coca de los extremos (memoria, apartado 4)."
                                % fmt(D.conexion_len("RS1"), 2)],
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
        ["Monocanales UHF + FM + DAB · amplificador FI-SAT (pendiente aj.) · fuente",
         "Mezclador 3 entradas / 2 salidas (TER+SAT1 | TER+SAT2): red duplicada"], tcol="#1f5fbf")
    blk(100, 470, 600, 220, "#e3edfb", "DISTRIBUCIÓN RTV (×2)",
        ["2 × derivador 2 s. (ZC1)", "2 × repartidor 2 s. (N / S)"], tcol="#1f5fbf")
    blk(760, 470, 640, 220, "#fff7d6", "CUADRO DE PROTECCIÓN",
        ["IGA 25 A · ID 25 A/30 mA", "PIA 16 A: alumbrado / bases / cabecera"])
    blk(100, 740, 1300, 160, "#f2f2f2", "BANDEJA / GUÍAS DE CABLES", ["(paso de cables entre zonas)"])
    # zona inferior
    blk(100, 1060, 420, 420, "#eafaee", "PARES (CP)", ["Esp. regletas entrada", "Regletas salida", "6 × 10 pares"],
        tcol="#2a7a3a")
    rgo = json_data["fo"]["registro"]
    blk(560, 1060, 400, 420, "#eef5e8", "COAXIAL TBA", ["Conectores F", "Repartidor 2 s.", "Derivador (ZC1)"],
        tcol="#548235")
    blk(1000, 1060, 400, 420, "#f7efd9", "REG. ÓPTICO", ["Sal.: %s" % "+".join(map(str, rgo["mod_salida"])),
                                                       "Ent.: %s" % "+".join(map(str, rgo["mod_entrada"])),
                                                       "SC/APC"], tcol="#9c7a1c")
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
    rows = [["Cabecera RTV", "Monocanales + FI-SAT + mezclador 3E/2S + fuente", "1"],
            ["Distribución RTV", "Derivador 2 s. + repartidor 2 s. (por cable)", "2 + 2"],
            ["Pares", "Regletas de 10 pares (salida)", "6"],
            ["Coaxial TBA", "Repartidor 2 s. + derivador 2 s. (ZC1)", "1 + 1"],
            ["Fibra óptica", "Salida %s · entrada %s SC/APC" % ("+".join(map(str, rgo["mod_salida"])),
                                                              "+".join(map(str, rgo["mod_entrada"]))), "1"],
            ["Protección", "IGA 25 A, ID 25 A/30 mA, 3 PIA 16 A", "1"],
            ["Tierra", "Anillo Cu 25 mm² + regleta", "1"]]
    yb = table(sh, Lg, X, Y2 + 4, [("Bloque", 30, "start"), ("Elemento", 78, "start"), ("Ud.", 15, "middle")], rows,
               size=2.0, rh=4.8)
    # Rev. 3: conexionado de la cabecera RTV (por qué se mantiene un repartidor por cable)
    Yc = yb + 9
    sh.ptext(Lg, X, Yc, "CONEXIONADO DE LA DISTRIBUCIÓN RTV EN EL RITU (Rev. 3)", 2.8, anchor="start", weight="bold")
    col = SRV["RTV"][0]
    yA, yB = Yc + 9, Yc + 21
    sh.prect(L, X, Yc + 4, 26, 22, fill="#e3edfb", stroke="#333", sw=0.35)
    sh.ptexts(T, X + 13, Yc + 12, ["Mezclador", "3 entr. / 2 sal."], size=1.9, lead=1.4)
    for yy, cab_ in ((yA, "A"), (yB, "B")):
        sh.ppath(L, [(X + 26, yy), (X + 40, yy)], stroke=col, sw=0.6)
        sh.ptext(T, X + 33, yy - 1.2, "cable %s" % cab_, 1.6, fill=col)
        sh.prect(L, X + 40, yy - 3, 20, 6, fill="#fdecec", stroke="#333", sw=0.35)
        sh.ptext(T, X + 50, yy + 0.7, "Der. 2 s. %d dB" % json_data["rtv"]["derivadores"]["RITU"]["tap"], 1.6)
        sh.ppath(L, [(X + 50, yy + 3), (X + 50, yy + 5.2)], stroke=col, sw=0.4)
        sh.ptext(T, X + 52, yy + 5.0, "→ ZC1 (%s)" % cab_, 1.5, anchor="start", fill=col)
        sh.ppath(L, [(X + 60, yy), (X + 70, yy)], stroke=col, sw=0.6)
        sh.prect(L, X + 70, yy - 3, 16, 6, fill="#fdecec", stroke="#333", sw=0.35)
        sh.ptext(T, X + 78, yy + 0.7, "Rep. 2 s.", 1.6)
        for dy_, rm in ((-1.8, "N"), (1.8, "S")):
            sh.ppath(L, [(X + 86, yy + dy_), (X + 96, yy + dy_)], stroke=col, sw=0.6)
            sh.ptext(T, X + 97, yy + dy_ + 0.6, "troncal %s-%s" % (rm, cab_), 1.6, anchor="start", fill=col)
    sh.ptexts(Lg, X, yB + 9, ["El mezclador da 2 salidas (una por cable de la red doble) y hay 2 ramales: hacen falta 4",
                              "troncales (N-A, N-B, S-A, S-B). Cada repartidor de 2 salidas reparte un cable entre los",
                              "dos ramales; sin él, cada cable solo llegaría a un ramal y se perdería la red doble."],
              size=1.95, lead=1.5, anchor="start")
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
    blk(30, 40, 210, 150, "#fdecec", "PAU RTV", ["Distribuidor", "2 entradas / 6 sal.", "5–2150 MHz"], SRV["RTV"][0])
    blk(260, 40, 210, 150, "#eef5e8", "PAU TBA", ["Conector F", "+ distribuidor", "2 salidas"], SRV["TBA"][0])
    blk(30, 220, 210, 150, "#e8eef8", "PTR (pares)", ["Punto de terminación", "+ multiplexor",
                                                      "pasivo %d RJ45" % json_data["mediciones"]["rj45_vivienda"]],
        SRV["CPT"][0])
    blk(260, 220, 210, 150, "#f7efd9", "PAU FO", ["Roseta óptica", "2 SC/APC", "→ toma FO salón"], SRV["FO"][0])
    blk(30, 400, 440, 90, "#ffffff", "ESPACIO PARA EQUIPOS DEL OPERADOR", ["(ONT / router)"], "#555")
    blk(30, 510, 440, 70, "#fffbe0", "2 BASES DE ENCHUFE 2P+T 16 A", [], "#555")
    # tubos de entrada (secundaria) y salida (interior)
    for i, s in enumerate(("RTV", "CPT", "TBA", "FO")):
        xx = X0 + (110 + i * 95) * k
        sh.ppath(L, [(xx, Y0 + H + 2), (xx, Y0 + H + 16)], stroke=C_SEC, sw=2.0)
        sh.ptext(T, xx, Y0 + H + 19, s if s != "CPT" else "CP", 1.9, fill="#8a6a00", weight="bold")
    sh.ptext(T, X0 + W / 2, Y0 + H + 24, "Entrada: 4 tubos ø25 de la canalización secundaria (desde RS)", 2.1,
             fill="#8a6a00", weight="bold")
    outs = [("RTV", 6), ("CPT", 8), ("TBA", 2), ("FO", 1), ("CFG", 1)]
    xx = X0 + 4
    for s, n in outs:
        for i in range(n):
            sh.ppath(L, [(xx, Y0 - 2), (xx, Y0 - 13)], stroke=SRV[s][0], sw=0.9)
            xx += 6.2
        xx += 1.4
    sh.ptext(T, X0 + W / 2, Y0 - 17, "Salida: 18 tubos ø20 a los registros de toma (red interior, estrella)", 2.1,
             weight="bold")
    sh.ptext(T, X0 + W / 2, Y0 - 21.5, "6 RTV · 8 CPT (2 BAT dobles: 10 RJ45) · 2 TBA · 1 FO · 1 configurable", 2.0)
    sh.ppath(L, [(X0, Y0 + H + 29), (X0 + W, Y0 + H + 29)], sw=0.2)
    sh.ptext(T, X0 + W / 2, Y0 + H + 31.5, "500", 2.2)
    sh.ppath(L, [(X0 - 8, Y0), (X0 - 8, Y0 + H)], sw=0.2)
    sh.ptext(T, X0 - 10.5, Y0 + H / 2, "600", 2.2, rot=90)
    # conexiones (cuadro)
    Lg = "P-LEYENDA"
    X, Y = 225, 40
    sh.ptext(Lg, X, Y, "CONTENIDO Y CONEXIONES DEL RTR", 2.8, anchor="start", weight="bold")
    rows = [["RTV", "2 acometidas RG-6 → distrib. 2E/6S", "6 tomas RTV (1 por estancia)"],
            ["Pares (CP)", "Acometida 2 pares → PTR", "Multiplexor → 10 RJ45 (8 registros)"],
            ["TBA", "Acometida RG-6 → PAU coaxial", "Distribuidor 2 s. → 2 tomas TBA"],
            ["FO", "Acometida 2 fibras → roseta", "Cable interior → toma FO (salón)"],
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
           "• Siempre en el interior de la vivienda, local o estancia",
           "  común (anexo III 5.11), entre 200 y 2300 mm del suelo."]
    sh.ptexts(Lg, X, yb + 17, req, size=2.15, lead=1.55, anchor="start")
    y2 = yb + 17 + len(req) * 2.15 * 1.55 + 7
    sh.ptext(Lg, X, y2, "RTR DE LC1 Y DE LAS ESTANCIAS COMUNES", 2.8, anchor="start", weight="bold")
    rows = [["LC1", "Muro norte, interior", "RTV dist. 2E/2S · PTR 3 p. · PAU TBA · roseta", "Sin red interior"],
            ["ZC1", "Muro oeste, interior", "RTV dist. 2E/2S · PTR 2 p. · 2 PAU TBA · 2 ros.", "2 RTV, 2 RJ45, 1 TBA"],
            ["ZC2", "Gimnasio, muro sur", "RTV dist. 2E/2S · PTR 2 p. · 2 PAU TBA · 2 ros.", "2 RTV, 2 RJ45, 1 TBA"]]
    table(sh, Lg, X, y2 + 4, [("RTR", 12, "middle"), ("Ubicación", 32, "start"), ("PAU", 62, "start"),
                              ("Tomas", 34, "start")], rows, size=1.9, rh=5.0)
    sh.ptext(Lg, X, y2 + 4 + 4 * 5.0 + 4, "Todos: caja 500×600×80 empotrada en el interior, 2 bases de enchufe. "
             "Acometidas desde RS5-S (LC1), RITU (ZC1) y RS4-S (ZC2).", 2.0, anchor="start")
    frame(sh, "ICT-15", "Esquema del RTR (registro de terminación de red)", "1:4", hoja(15))
    return sh


# ================================================================ ICT-16: detalle del registro secundario
def sheet_rs():
    sh = Sheet("ICT-16", "Detalle constructivo del registro secundario")
    for n_, lab in (("ICT-SECCION", "Sección vertical: arqueta enterrada, tubos y registro de superficie"),
                    ("ICT-ALZADO", "Alzado frontal del registro de superficie y equipamiento"),
                    ("ICT-PLANTA", "Planta de situación del registro secundario"),
                    ("ICT-TEXTOS", "Rótulos y cotas"), ("P-MARCO", "Marco y cajetín"),
                    ("P-LEYENDA", "Títulos, cuadros y notas")):
        sh.layer(n_, lab)
    L, T, Lg = "ICT-SECCION", "ICT-TEXTOS", "P-LEYENDA"
    sh.ptext(Lg, 20, 19, "PUNTO DE DISTRIBUCIÓN · ARQUETA ENTERRADA RSn-I + REGISTRO SUPERIOR RSn-S", 5.0, anchor="start",
             weight="bold")
    sh.ptext(Lg, 20, 26, "Detalle tipo de RS1–RS8 (2 usuarios como máximo por punto): 8 arquetas RSn-I + 8 registros RSn-S. RSn-I: paso y acceso a "
             "los cables de la canalización principal. Elemento superior: alojamiento de derivadores, regletas y cajas "
             "de segregación.", 2.4, anchor="start")

    # ------------------------------------------------ A · sección vertical (E 1:15)
    k = 1000.0 / 15.0          # mm de papel por metro
    xmin, X0, YG = -1.75, 22.0, 130.0     # YG = nivel del suelo en papel

    def P(x, z):
        return (X0 + (x - xmin) * k, YG - z * k)

    def R(x0, z0, x1, z1, **kw):
        a, b = P(x0, z1), P(x1, z0)
        sh.prect(kw.pop("layer", L), a[0], a[1], b[0] - a[0], b[1] - a[1], **kw)

    sh.ptext(Lg, 20, 38, "A · SECCIÓN VERTICAL PERPENDICULAR A LA ACERA", 3.0, anchor="start", weight="bold")
    sh.ptext(Lg, 204, 38, "E 1:15", 2.6, anchor="end")
    # terreno, calzada, bordillo, acera y jardín de la parcela
    R(-1.75, -1.0, 1.0, 0.0, fill="#efe6d8", stroke=None)
    R(-1.75, -0.12, -1.50, 0.0, fill="#c9c9c9", stroke="#777", sw=0.2)
    R(-1.50, -0.25, -1.38, 0.10, fill="#bdbdbd", stroke="#555", sw=0.25)
    R(-1.38, -0.12, 0.0, 0.0, fill="#e2e2e2", stroke="#777", sw=0.2)
    R(0.30, -0.05, 1.0, 0.0, fill="#cfe3bd", stroke="#7a9a5a", sw=0.2)
    # arqueta enterrada 400x400x600 (interior), paredes de 0,10 m, solera drenante, marco y tapa
    ax0, ax1 = -0.95, -0.55
    R(ax0 - 0.10, -0.85, ax1 + 0.10, -0.70, fill="#d9d2c3", stroke="#777", sw=0.2, dash="1,0.6")
    R(ax0 - 0.10, -0.70, ax1 + 0.10, 0.0, fill="#bfbfbf", stroke="#333", sw=0.35)
    R(ax0, -0.60, ax1, -0.04, fill="#ffffff", stroke="#333", sw=0.3)
    R(ax0 - 0.12, -0.04, ax1 + 0.12, 0.0, fill="#555555", stroke="#000", sw=0.3)
    sh.ppath(L, [P(-1.75, 0.0), P(1.0, 0.0)], stroke="#000", sw=0.45)
    # bocas de los 6 tubos ø50 de la canalización principal (paredes anterior y posterior)
    for zc in (-0.47, -0.545):
        for xc in (-0.86, -0.75, -0.64):
            cx, cy = P(xc, zc)
            sh.pcircle(L, cx, cy, 0.025 * k, fill="#ffffff", stroke=C_PRINC, sw=0.45)
    # murete de fábrica con cimentación y registro de superficie empotrado
    R(-0.05, -0.30, 0.35, 0.0, fill="#cfc8bb", stroke="#555", sw=0.25)
    R(0.0, 0.0, 0.30, 1.10, fill="#d9b99b", stroke="#6b4a2f", sw=0.35)
    R(0.0, 0.50, 0.15, 0.95, fill=C_RSUP, stroke=C_RSUP_LN, sw=0.45)
    R(-0.02, 0.50, 0.0, 0.95, fill="#1b5e20", stroke="#000", sw=0.2)
    sh.ptext(T, P(0.075, 0.725)[0], P(0.075, 0.725)[1], "RS1-S", 1.5, weight="bold", fill=C_RSUP_LN, rot=90)
    # conexión arqueta -> registro: 4 tubos ø50 (superpuestos en la sección)
    for off in (0.0, 0.03):
        sh.ppath(L, [P(ax1, -0.42 - off), P(0.04 + off, -0.42 - off), P(0.04 + off, 0.50)], stroke="#333",
                 sw=1.3)
    # secundaria: 4 tubos ø25 por usuario, desde la base del registro hacia la parcela
    for off in (0.0, 0.025):
        sh.ppath(L, [P(0.10 + off, 0.50), P(0.10 + off, -0.25 - off), P(1.0, -0.25 - off)], stroke=C_SEC, sw=1.0)

    def vd(x, z0, z1, txt, side=-1):
        a, b = P(x, z0), P(x, z1)
        sh.ppath(T, [a, b], sw=0.18)
        for q in (a, b):
            sh.ppath(T, [(q[0] - 1.0, q[1] + 1.0), (q[0] + 1.0, q[1] - 1.0)], sw=0.35)
        sh.ptext(T, a[0] + side * 2.0, (a[1] + b[1]) / 2, txt, 1.9, rot=90)

    def hd(z, x0, x1, txt, dy=-1.8):
        a, b = P(x0, z), P(x1, z)
        sh.ppath(T, [a, b], sw=0.18)
        for q in (a, b):
            sh.ppath(T, [(q[0] - 1.0, q[1] + 1.0), (q[0] + 1.0, q[1] - 1.0)], sw=0.35)
        sh.ptext(T, (a[0] + b[0]) / 2, a[1] + dy, txt, 1.9)
    vd(-1.12, -0.60, -0.04, "600 int.")
    hd(-0.93, ax0, ax1, "400 int.", dy=2.6)
    vd(0.42, 0.0, 0.50, "500", side=1)
    vd(0.42, 0.50, 0.95, "450", side=1)
    vd(0.58, 0.0, 1.10, "1100", side=1)
    hd(1.18, 0.0, 0.15, "150")
    hd(1.18, -1.38, 0.0, "acera 1500")
    vd(0.85, -0.25, 0.0, "≥ 0,25", side=1)
    rot = [((-1.05, -0.20), "RS1-I · ARQUETA ENTERRADA 400×400×600", -8, 6),
           ((-0.95, -0.02), "Tapa B125 con cierre", -14, -9),
           ((-0.86, -0.50), "Bocas de los 6 tubos ø50 de la", -20, 14),
           ((-0.86, -0.50), "canalización principal (rojo)", -20, 17),
           ((-0.75, -0.80), "Solera drenante de grava", -12, 12),
           ((-0.20, -0.42), "4 tubos ø50 arqueta → registro", 6, 18),
           ((0.60, -0.25), "Secundaria 4 × ø25 por usuario → RTR", 0, 10),
           ((0.15, 0.85), "RS1-S · REGISTRO SUPERIOR", 24, -12),
           ((0.15, 0.85), "450×450×150 · IP55 IK10 · con llave", 24, -9),
           ((0.30, 0.25), "Murete de fábrica en el lindero", 22, 6),
           ((-1.44, 0.10), "Bordillo", -6, -8)]
    for (x, z), txt, dx, dy in rot:
        px, py = P(x, z)
        ex = px + dx
        sh.ppath(T, [(px, py), (ex, py + dy)], stroke="#555", sw=0.15)
        anc = "start" if dx >= 0 else "end"
        sh.ptext(T, ex + (1.0 if anc == "start" else -1.0), py + dy, txt, 1.9, anchor=anc, halo=True)
    sh.ptext(T, P(-1.62, 0.0)[0], P(-1.62, 0.0)[1] - 2.2, "Calzada", 1.8, fill="#444")
    sh.ptext(T, P(-0.25, 0.0)[0], P(-0.25, 0.0)[1] - 2.2, "Acera ±0,00", 1.8, fill="#444")
    sh.ptext(T, P(0.75, 0.0)[0], P(0.75, 0.0)[1] - 2.2, "Parcela", 1.8, fill="#444")

    # ------------------------------------------------ B · alzado del registro de superficie (E 1:5)
    L2 = "ICT-ALZADO"
    kb = 1.0 / 5.0
    BX, BY = 222.0, 52.0
    W = 450 * kb
    sh.ptext(Lg, 210, 38, "B · ALZADO FRONTAL CON LA PUERTA ABIERTA", 3.0, anchor="start", weight="bold")
    sh.ptext(Lg, 322, 38, "E 1:5", 2.6, anchor="end")
    sh.prect(L2, BX - 6, BY - 6, W + 12, W + 22, fill="#d9b99b", stroke="#6b4a2f", sw=0.35)
    sh.prect(L2, BX - 1.2, BY - 1.2, W + 2.4, W + 2.4, fill=C_RSUP, stroke=C_RSUP_LN, sw=0.6)
    sh.prect(L2, BX, BY, W, W, fill="#ffffff", stroke=C_RSUP_LN, sw=0.4)
    comp = [(15, 15, 200, 190, "#eef4ff", "RTV", ["Derivador o", "repartidor", "(ICT-10)"], SRV["RTV"][0]),
            (235, 15, 200, 190, "#fff3e3", "TBA", ["Derivador", "coaxial", "(ICT-12)"], SRV["TBA"][0]),
            (15, 225, 200, 160, "#eafaee", "PARES", ["Regletas 5/10 p.", "(ICT-11)"], SRV["CPT"][0]),
            (235, 225, 200, 160, "#f4ecfa", "FIBRA", ["Caja de", "segregación", "(ICT-13)"], SRV["FO"][0])]
    for x, y, w, h, fill, tit, lines, col in comp:
        sh.prect(L2, BX + x * kb, BY + y * kb, w * kb, h * kb, fill=fill, stroke=col, sw=0.35, rx=0.6)
        sh.ptext(T, BX + (x + w / 2) * kb, BY + y * kb + 4.0, tit, 2.2, weight="bold", fill=col)
        for i, ln in enumerate(lines):
            sh.ptext(T, BX + (x + w / 2) * kb, BY + y * kb + 8.5 + i * 2.6, ln, 1.75)
    sh.ppath(L2, [(BX + 225 * kb, BY + 3), (BX + 225 * kb, BY + W - 3)], stroke="#888", sw=0.3, dash="1,0.6")
    sh.ppath(L2, [(BX + 3, BY + 215 * kb), (BX + W - 3, BY + 215 * kb)], stroke="#888", sw=0.3, dash="1,0.6")
    sh.prect(L2, BX + 395 * kb, BY + 390 * kb, 40 * kb, 50 * kb, fill="#555", stroke="#000", sw=0.2)
    # entradas inferiores
    for i in range(4):
        xx = BX + (40 + i * 45) * kb
        sh.ppath(L2, [(xx, BY + W + 1.2), (xx, BY + W + 16)], stroke="#333", sw=1.6)
    for i in range(8):
        xx = BX + (250 + i * 24) * kb
        sh.ppath(L2, [(xx, BY + W + 1.2), (xx, BY + W + 16)], stroke=C_SEC, sw=0.9)
    sh.ptext(T, BX + 107 * kb, BY + W + 19, "4 × ø50 desde la arqueta", 1.8)
    sh.ptext(T, BX + 334 * kb, BY + W + 19, "2 × (4 × ø25) a los RTR", 1.8, fill="#8a6a00")
    sh.ptext(T, BX + W / 2, BY - 4.0, "450", 2.0)
    sh.ptext(T, BX - 3.5, BY + W / 2, "450", 2.0, rot=90)
    sh.ptext(T, BX + W + 3.0, BY + W - 4, "cerradura", 1.7, anchor="start")

    # ------------------------------------------------ C · planta de situación (E 1:50)
    L3 = "ICT-PLANTA"
    kp = 1000.0 / 50.0
    PX0, PY0 = 330.0, 48.0           # esquina superior izquierda de la ventana
    sh.ptext(Lg, 330, 38, "C · PLANTA (RS1 TIPO)", 3.0, anchor="start", weight="bold")
    sh.ptext(Lg, 405, 38, "E 1:50", 2.6, anchor="end")
    wx0, wy1 = 38.15, 32.6           # ventana del mundo: x 38,15–41,85 · y 27,6–32,6

    def Q(x, y):
        return (PX0 + (x - wx0) * kp, PY0 + (wy1 - y) * kp)

    def RQ(x0, y0, x1, y1, **kw):
        a, b = Q(x0, y1), Q(x1, y0)
        sh.prect(L3, a[0], a[1], b[0] - a[0], b[1] - a[1], **kw)
    RQ(38.15, 27.6, 41.85, 28.5, fill="#c9c9c9", stroke=None)
    RQ(38.15, 28.5, 41.85, 30.0, fill="#ececec", stroke="#888", sw=0.15)
    RQ(38.15, 30.0, 41.85, 32.6, fill="#f3f7ef", stroke=None)
    sh.ppath(L3, [Q(38.15, 30.0), Q(41.85, 30.0)], stroke="#5f6b55", sw=0.3, dash="1.5,0.8")
    sh.ppath(L3, [Q(40.0, 30.0), Q(40.0, 32.6)], stroke="#5f6b55", sw=0.3, dash="1.5,0.8")
    sh.ppath(L3, [Q(38.15, 29.25), Q(41.85, 29.25)], stroke=C_PRINC, sw=1.6)
    RQ(39.65, 29.05, 40.35, 29.45, fill="none", stroke=None)
    RQ(39.75, 29.05, 40.25, 29.45, fill="#ffffff", stroke="#000", sw=0.35)
    RQ(39.675, 30.0, 40.325, 30.3, fill="#d9b99b", stroke="#6b4a2f", sw=0.3)
    RQ(39.775, 30.0, 40.225, 30.15, fill=C_RSUP, stroke=C_RSUP_LN, sw=0.3)
    sh.ppath(L3, [Q(40.0, 29.45), Q(40.0, 30.0)], stroke="#333", sw=1.0)
    for sgn, xe in ((-1, 38.15), (1, 41.85)):
        sh.ppath(L3, [Q(40.0 + sgn * 0.12, 30.15), Q(xe, 30.15)], stroke=C_SEC, sw=0.9)
    tq = [(Q(40.25, 29.25), "RS1-I: arqueta enterrada", 6, 8), (Q(40.3, 30.2), "RS1-S: registro superior en murete", 8, -14),
          (Q(39.0, 29.25), "6×ø50 principal", 0, -2.5), (Q(38.6, 30.15), "4×ø25 → V01", 0, -2.2),
          (Q(41.4, 30.15), "4×ø25 → V02", 0, -2.2), (Q(40.0, 32.0), "medianería V01 | V02", 0, 0),
          (Q(40.0, 28.0), "Vial interior", 0, 0), (Q(38.9, 28.8), "Acera 1,50 m", 0, 0)]
    for (px, py), txt, dx, dy in tq:
        if dx:
            sh.ppath(T, [(px, py), (px + dx, py + dy)], stroke="#555", sw=0.15)
            sh.ptext(T, px + dx + 1.0, py + dy, txt, 1.7, anchor="start", halo=True)
        else:
            sh.ptext(T, px, py + dy, txt, 1.7, halo=True)
    sh.prect(Lg, PX0, PY0, (41.85 - 38.15) * kp, (32.6 - 27.6) * kp, stroke="#555", sw=0.3)

    # ------------------------------------------------ cuadro y notas
    X, Y = 210, 172
    sh.ptext(Lg, X, Y, "ELEMENTOS DE CADA PUNTO DE DISTRIBUCIÓN (RS1–RS8)", 2.8, anchor="start", weight="bold")
    rows = [["RSn-I", "Arqueta enterrada de hormigón o polímero", "400×400×600 int.", "Tapa B125, drenaje"],
            ["RSn-S", "Registro superior con puerta y llave", "450×450×150", "IP55 IK10 (6.6 b)"],
            ["Conexión", "Tubos lisos arqueta → registro", "4 × ø50", "%s m por RS" % fmt(D.conexion_len("RS1"), 2)],
            ["Principal", "Tubos de la red de distribución", "6 × ø50", "Pasan por la arqueta"],
            ["Secundaria", "Tubos por usuario hasta el RTR", "4 × ø25", "Salen del registro"],
            ["Equipos", "Der./rep. RTV y TBA, regletas, caja FO", "4 espacios", "Separados por servicio"]]
    table(sh, Lg, X, Y + 4, [("Elemento", 20, "start"), ("Descripción", 64, "start"), ("Dimensión", 28, "middle"),
                             ("Observación", 36, "start")], rows, size=1.9, rh=4.6)
    X2, Y2 = 20, 205
    sh.ptext(Lg, X2, Y2, "CRITERIOS Y JUSTIFICACIÓN", 2.8, anchor="start", weight="bold")
    notas = ["1. Requisito del profesor: cada punto de distribución (máx. 2 usuarios) tiene 2 registros físicos, RSn-I enterrado y RSn-S en superficie.",
             "2. RD 346/2011, anexo III 5.8: en viviendas unifamiliares el registro secundario mide como mínimo 450×450×150 y aloja",
             "   los derivadores RTV y TBA, las regletas de pares y la caja de segregación de fibra, con espacios separados por servicio.",
             "3. Anexo III 6.6 b): en unifamiliares, si el registro queda en el exterior, IP55 IK10, con cierre y llave de la propiedad.",
             "4. Anexo III 5.8 b) y c): en canalización subterránea, arquetas (mín. 400×400×400) en bifurcaciones y cada 30 m; se usa",
             "   400×400×600 para dar 0,40 m de cubrición a los tubos. No se afirma que el RS doble sea obligatorio en general: es la",
             "   solución adoptada en este proyecto para cumplir la indicación docente y separar paso de cables y conexiones.",
             "5. Los troncales suben a la caja por los tubos de conexión y vuelven a bajar: se suman 2 × %s m por RS al cálculo." %
             fmt(D.conexion_len("RS1"), 2),
             "6. Situación (Rev. 3): norte, RS1-S a RS3-S en la medianería de cada pareja y RS4-S frente a ZC2; sur, RS5-S a RS8-S",
             "   en las franjas verdes de 4 m entre parejas (LC1-V07, V08-V09, V10-V11, V12-V13). La arqueta RSn-I queda enfrente."]
    sh.ptexts(Lg, X2, Y2 + 6, notas, size=2.0, lead=1.55, anchor="start")
    frame(sh, "ICT-16", "Detalle del registro secundario (arqueta + registro)", "1:15 / 1:5 / 1:50", hoja(16))
    return sh


# ================================================================ principal
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
PAGE_CSS = "@page{size:420mm 297mm;margin:0}html,body{margin:0;padding:0;background:#fff}"


def export_pdf(svgs, target, prev, cover=None):
    """PDF vectorial A3 (una lámina por página) con Edge en modo headless y vistas previas PNG a 150 ppp."""
    import fitz  # PyMuPDF
    tmp = Path(tempfile.mkdtemp(prefix="ict_s2_"))
    book = fitz.open()
    if cover is not None:
        pdf = tmp / (Path(cover).stem + ".pdf")
        subprocess.run([EDGE, "--headless", "--disable-gpu", "--no-pdf-header-footer",
                        "--print-to-pdf=" + str(pdf), Path(cover).as_uri()], check=True, capture_output=True, timeout=180)
        with fitz.open(pdf) as d:
            book.insert_pdf(d, from_page=0, to_page=0)
    for svg in svgs:
        svg = Path(svg).resolve()
        html = tmp / (svg.stem + ".html")
        html.write_text('<!doctype html><html><head><meta charset="utf-8"><style>%s'
                        'img{display:block;width:420mm;height:297mm}</style></head><body>'
                        '<img src="%s"></body></html>' % (PAGE_CSS, svg.as_uri()), encoding="utf-8")
        pdf = tmp / (svg.stem + ".pdf")
        subprocess.run([EDGE, "--headless", "--disable-gpu", "--no-pdf-header-footer",
                        "--print-to-pdf=" + str(pdf), html.as_uri()], check=True, capture_output=True, timeout=180)
        with fitz.open(pdf) as d:
            book.insert_pdf(d, from_page=0, to_page=0)
    book.save(target)
    pages = list(book)[1:] if cover is not None else list(book)
    for page, svg in zip(pages, svgs):
        page.get_pixmap(dpi=150).save(os.path.join(prev, Path(svg).stem + ".png"))
    return book.page_count


COVER_CSS = ("@page{size:420mm 297mm;margin:0}body{margin:0;font-family:Arial,Helvetica,sans-serif;color:#111}"
             ".f{box-sizing:border-box;width:420mm;height:297mm;padding:10mm}.b{box-sizing:border-box;height:100%;"
             "border:.7mm solid #000;padding:16mm 18mm}h1{font-size:17pt;margin:8mm 0 2mm}.u{font-size:12pt;"
             "font-weight:bold}table{border-collapse:collapse;width:100%;font-size:11pt;margin-top:6mm}"
             "td,th{border:.25mm solid #777;padding:1.6mm 2.4mm;text-align:left}th{background:#eee}"
             "p{font-size:11pt;line-height:1.35}")


def cover(path, titulo, sub, filas, notas):
    rows = "".join("<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>" % r for r in filas)
    html = ('<!doctype html><html lang="es"><head><meta charset="utf-8"><style>%s</style></head><body><div class="f">'
            '<div class="b"><div class="u">UNIVERSIDAD DE HUELVA · Escuela Técnica Superior de Ingeniería</div>'
            '<div>Diseño de Infraestructura Común de Telecomunicaciones · Proyecto ICT · 13 viviendas unifamiliares, '
            'LC1, ZC1 salón social y ZC2 gimnasio</div><h1>%s</h1><div>%s · %s · %s</div>'
            '<table><tr><th>Plano</th><th>Apartado</th><th>Contenido</th><th>Escala</th></tr>%s</table>%s</div></div>'
            '</body></html>') % (COVER_CSS, titulo, sub, REV, FECHA, rows,
                                 "".join("<p>%s</p>" % n for n in notas))
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(html)


def main():
    global json_data
    os.makedirs(OUT, exist_ok=True)
    json_data = D.main_data()
    jpath = sys.argv[5] if len(sys.argv) > 5 else os.path.join(OUT, "diseno_ict.json")
    os.makedirs(os.path.dirname(os.path.abspath(jpath)), exist_ok=True)
    with open(jpath, "w", encoding="utf-8") as fh:
        json.dump(json_data, fh, ensure_ascii=False, indent=1)
    s2 = [("ICT_06_Canalizacion_Recintos_General", sheet_06()),
          ("ICT_07_Canalizacion_Recintos_Detalle", sheet_07()),
          ("ICT_08_Red_Interior_PB", sheet_riu("PB", "ICT-08", 8)),
          ("ICT_09_Red_Interior_P1", sheet_riu("P1", "ICT-09", 9)),
          ("ICT_16_Detalle_Registro_Secundario", sheet_rs())]
    s3 = [("ICT_10_Esquema_RTV", sheet_rtv()),
          ("ICT_11_Esquema_CP", sheet_cp()),
          ("ICT_12_Esquema_CC_TBA", sheet_cc()),
          ("ICT_13_Esquema_FO", sheet_fo()),
          ("ICT_14_Esquema_RITU", sheet_ritu()),
          ("ICT_15_Esquema_RTR", sheet_rtr())]
    prev = os.path.join(OUT, "previsualizacion_png")
    os.makedirs(prev, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix="ict_cov_"))
    cover(tmp / "s2.html", "Sesión 2 · Canalización, recintos y red interior de usuario",
          "Planos 2.4, 2.5 y detalle de los puntos de distribución (Rev. 3)",
          [("ICT-06", "2.4 a)", "Canalización y recintos sobre el plano general", "1:400"),
           ("ICT-07", "2.4 b)", "Detalle de LC1, ZC1 (RITU) y ZC2 con tomas de estancias comunes", "1:200"),
           ("ICT-08", "2.5 a)", "Red interior de usuario · planta baja (toma FO en el salón)", "1:50"),
           ("ICT-09", "2.5 b)", "Red interior de usuario · planta primera", "1:50"),
           ("ICT-16", "2.12", "Punto de distribución: arqueta enterrada RSn-I + registro superior RSn-S", "1:15 / 1:5 / 1:50")],
          ["Los esquemas de red (2.6–2.9), el RITU (2.10) y el RTR (2.11) se entregan en el documento de las "
           "Sesiones 3-4, donde el enunciado los desarrolla. Todas las láminas comparten numeración (hoja x/16).", "Rev. 3 (revisión del profesor): máximo 2 usuarios por punto de distribución (RS1–RS8), ZC2 con punto propio (RS4), LC1 agrupado con V07 (RS5) y cada punto con dos registros físicos, RSn-I y RSn-S."])
    cover(tmp / "s3.html", "Sesiones 3-4 · Esquemas de las redes, RITU y RTR",
          "Planos-esquema 2.6 a 2.11",
          [("ICT-10", "2.6", "Red RTV duplicada con niveles en TDT, SAT, FM y DAB", "s/e"),
           ("ICT-11", "2.7", "Red de cables de pares (CP): multipares en árbol-rama (≥ 30 pares) y asignación", "s/e"),
           ("ICT-12", "2.8", "Red coaxial TBA (árbol-rama) y atenuación RITU-PAU", "s/e"),
           ("ICT-13", "2.9", "Red de fibra óptica G.657.A2, cajas de segregación y balance", "s/e"),
           ("ICT-14", "2.10", "RITU: cabecera, registros principales y puntos de interconexión", "1:15"),
           ("ICT-15", "2.11", "RTR: PAU de cada servicio y salidas a la red interior", "1:4")],
          ["Cálculos completos en la memoria técnica (1.2.1–1.2.4) y en Calculos/Calculo_ICT.xlsx. Simulación CAST60: "
           "configuración y equivalencias en Sesion3/CAST60."])
    res = []
    for target, sheets, cov in ((sys.argv[3], s2, tmp / "s2.html"), (sys.argv[4], s3, tmp / "s3.html")):
        svgs = []
        for fname, sh in sheets:
            p = os.path.join(OUT, fname + ".svg")
            sh.write(p)
            svgs.append(p)
        os.makedirs(os.path.dirname(os.path.abspath(target)), exist_ok=True)
        res.append((target, export_pdf(svgs, target, prev, cover=cov)))
    print("OK:", res)


json_data = None

if __name__ == "__main__":
    main()
