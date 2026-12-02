# -*- coding: utf-8 -*-
"""
Convierte una lámina SVG del proyecto (generada por los scripts de las sesiones 2 y 3) a DXF R2010.
Cada grupo-capa del SVG (<g id="...">) pasa a ser una capa DXF con el mismo nombre.
Unidades: milímetros de la lámina A3 (420 x 297); la escala gráfica es la indicada en el cajetín.
Elementos admitidos (los únicos que usan los generadores): path (M, L, H, V, A, Z), rect, circle y text.
Uso: python svg_a_dxf.py <entrada.svg> <salida.dxf>
"""
import math
import re
import sys
import xml.etree.ElementTree as ET

import ezdxf

NS = "{http://www.w3.org/2000/svg}"
TOKEN = re.compile(r"[MLHVAZmlhvaz]|-?\d*\.?\d+(?:[eE][-+]?\d+)?")


def color(c):
    if not c or c == "none" or not c.startswith("#"):
        return None
    c = c[1:]
    if len(c) == 3:
        c = "".join(ch * 2 for ch in c)
    return int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)


def arc_points(p0, rx, ry, phi, large, sweep, p1, n=24):
    """Aproxima un arco elíptico SVG (parametrización por extremos) con una polilínea."""
    (x1, y1), (x2, y2) = p0, p1
    if rx == 0 or ry == 0:
        return [p1]
    phi = math.radians(phi)
    cp, sp = math.cos(phi), math.sin(phi)
    dx, dy = (x1 - x2) / 2, (y1 - y2) / 2
    x1p, y1p = cp * dx + sp * dy, -sp * dx + cp * dy
    rx, ry = abs(rx), abs(ry)
    lam = x1p ** 2 / rx ** 2 + y1p ** 2 / ry ** 2
    if lam > 1:
        rx, ry = rx * math.sqrt(lam), ry * math.sqrt(lam)
    num = rx ** 2 * ry ** 2 - rx ** 2 * y1p ** 2 - ry ** 2 * x1p ** 2
    den = rx ** 2 * y1p ** 2 + ry ** 2 * x1p ** 2
    co = math.sqrt(max(0.0, num / den)) if den else 0.0
    if large == sweep:
        co = -co
    cxp, cyp = co * rx * y1p / ry, -co * ry * x1p / rx
    cx = cp * cxp - sp * cyp + (x1 + x2) / 2
    cy = sp * cxp + cp * cyp + (y1 + y2) / 2

    def ang(ux, uy, vx, vy):
        a = math.atan2(ux * vy - uy * vx, ux * vx + uy * vy)
        return a

    t1 = ang(1, 0, (x1p - cxp) / rx, (y1p - cyp) / ry)
    dt = ang((x1p - cxp) / rx, (y1p - cyp) / ry, (-x1p - cxp) / rx, (-y1p - cyp) / ry)
    if not sweep and dt > 0:
        dt -= 2 * math.pi
    elif sweep and dt < 0:
        dt += 2 * math.pi
    pts = []
    for i in range(1, n + 1):
        t = t1 + dt * i / n
        x, y = rx * math.cos(t), ry * math.sin(t)
        pts.append((cp * x - sp * y + cx, sp * x + cp * y + cy))
    return pts


def parse_path(d):
    """Devuelve una lista de subtrayectos [(puntos, cerrado)]."""
    toks = TOKEN.findall(d)
    subs, cur, closed = [], [], False
    i, cmd, pos, start = 0, None, (0.0, 0.0), (0.0, 0.0)

    def num():
        nonlocal i
        v = float(toks[i])
        i += 1
        return v

    while i < len(toks):
        if re.match(r"[A-Za-z]", toks[i]):
            cmd = toks[i]
            i += 1
        rel = cmd.islower()
        c = cmd.upper()
        if c == "M":
            if cur:
                subs.append((cur, closed))
            x, y = num(), num()
            pos = (pos[0] + x, pos[1] + y) if rel else (x, y)
            start, cur, closed = pos, [pos], False
            cmd = "l" if rel else "L"
        elif c == "L":
            x, y = num(), num()
            pos = (pos[0] + x, pos[1] + y) if rel else (x, y)
            cur.append(pos)
        elif c == "H":
            x = num()
            pos = (pos[0] + x if rel else x, pos[1])
            cur.append(pos)
        elif c == "V":
            y = num()
            pos = (pos[0], pos[1] + y if rel else y)
            cur.append(pos)
        elif c == "A":
            rx, ry, phi, large, sweep, x, y = num(), num(), num(), num(), num(), num(), num()
            p1 = (pos[0] + x, pos[1] + y) if rel else (x, y)
            cur.extend(arc_points(pos, rx, ry, phi, int(large), int(sweep), p1))
            pos = p1
        elif c == "Z":
            closed = True
            pos = start
            subs.append((cur, closed))
            cur, closed = [], False
        else:
            raise ValueError("comando SVG no admitido: " + cmd)
    if cur:
        subs.append((cur, closed))
    return subs


def convert(svg_path, dxf_path):
    root = ET.parse(svg_path).getroot()
    H = float(root.get("viewBox").split()[3])
    doc = ezdxf.new("R2010", setup=True)
    doc.units = ezdxf.units.MM
    doc.header["$INSUNITS"] = 4
    style = doc.styles.get("Standard")
    style.dxf.font = "arial.ttf"
    msp = doc.modelspace()
    title = root.find(NS + "title")
    doc.header["$PROJECTNAME"] = title.text if title is not None else ""

    def tr(p):
        return p[0], H - p[1]

    def attribs(el, layer):
        a = {"layer": layer}
        rgb = color(el.get("stroke")) or color(el.get("fill"))
        if rgb:
            a["true_color"] = ezdxf.colors.rgb2int(rgb)
        sw = el.get("stroke-width")
        if sw:
            a["lineweight"] = min((w for w in (13, 15, 18, 20, 25, 30, 35, 40, 50, 53, 60, 70, 80, 90, 100)
                                   if w >= float(sw) * 100), default=100)
        return a

    def walk(el, layer):
        for ch in el:
            tag = ch.tag.replace(NS, "")
            if tag == "g":
                lay = ch.get("id") or layer
                if lay not in doc.layers:
                    doc.layers.add(lay)
                walk(ch, lay)
            elif tag == "path":
                for pts, closed in parse_path(ch.get("d", "")):
                    if len(pts) >= 2:
                        msp.add_lwpolyline([tr(p) for p in pts], close=closed, dxfattribs=attribs(ch, layer))
            elif tag == "rect" and ch.get("id") != "fondo":
                x, y = float(ch.get("x", 0)), float(ch.get("y", 0))
                w, h = float(ch.get("width")), float(ch.get("height"))
                msp.add_lwpolyline([tr(p) for p in [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]],
                                   close=True, dxfattribs=attribs(ch, layer))
            elif tag == "circle":
                c = tr((float(ch.get("cx")), float(ch.get("cy"))))
                msp.add_circle(c, float(ch.get("r")), dxfattribs=attribs(ch, layer))
            elif tag == "text":
                txt = "".join(ch.itertext()).strip()
                if not txt:
                    continue
                x, y = float(ch.get("x", 0)), float(ch.get("y", 0))
                size = float(ch.get("font-size", 2.5))
                rot = 0.0
                m = re.search(r"rotate\(\s*(-?[\d.]+)", ch.get("transform", ""))
                if m:
                    rot = -float(m.group(1))
                anchor = ch.get("text-anchor", "start")
                align = {"start": "MIDDLE_LEFT", "middle": "MIDDLE_CENTER", "end": "MIDDLE_RIGHT"}[anchor]
                a = attribs(ch, layer)
                a.update(height=size * 0.72, rotation=rot, style="Standard")
                t = msp.add_text(txt, dxfattribs=a)
                t.set_placement(tr((x, y)), align=ezdxf.enums.TextEntityAlignment[align])

    walk(root, "0")
    doc.saveas(dxf_path)


if __name__ == "__main__":
    convert(sys.argv[1], sys.argv[2])
    print("DXF:", sys.argv[2])
