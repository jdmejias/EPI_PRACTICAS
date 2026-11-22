# -*- coding: utf-8 -*-
"""
Proyecto ICT - Universidad de Huelva - Sesión 2
Diseño y dimensionado de la ICT del conjunto de 13 viviendas unifamiliares.

Fuente única de datos para los planos (generar_sesion2.py), la hoja de cálculo
y la memoria. Geometría heredada de la Sesión 1 (generar_planos.py): metros,
origen en la esquina suroeste del conjunto, eje Y hacia el norte.

Uso:  python diseno_ict.py <carpeta_salida>   -> escribe diseno_ict.json
"""
import json
import math
import os
import sys
from collections import OrderedDict

# ------------------------------------------------------------ geometría Sesión 1
PARCEL_W = 14.0
HOUSES = OrderedDict()
for _i, _px in enumerate([26.0, 40.0, 58.0, 72.0, 90.0, 104.0]):
    HOUSES["V%02d" % (_i + 1)] = ("N", _px)
for _i, _px in enumerate([26.0, 40.0, 58.0, 72.0, 90.0, 104.0]):
    HOUSES["V%02d" % (_i + 7)] = ("S", _px)
HOUSES["V13"] = ("S", 122.0)


def to_world(row, px, lx, ly):
    """Vivienda tipo (fachada principal en y=0) -> coordenadas del conjunto."""
    if row == "N":
        return (px + 1.5 + lx, 34.0 + ly)
    return (px + 1.5 + 11.0 - lx, 16.0 - ly)


# ------------------------------------------------------------ datos de partida
N_VIV, N_LOC, N_EC = 13, 1, 2          # viviendas, locales, estancias comunes (ZC1, ZC2)
N_PAU = N_VIV + N_LOC                   # 14 PAU (las estancias comunes no son PAU)
ESTANCIAS_VIV = ["Salón-comedor", "Dormitorio 4", "Cocina",
                 "Dormitorio 1", "Dormitorio 2", "Dormitorio 3"]
ESTANCIAS_PRINCIPALES = ["Salón-comedor", "Dormitorio 1"]

# ------------------------------------------------------------ recintos y registros
# (x, y) del centro, en metros. Ver plano ICT-06 / ICT-07.
AE = (-0.6, 44.5)                 # arqueta de entrada (acera del vial público)
RE = (2.8, 44.5)                  # registro de enlace (arqueta) en parcela ZC1
RITU = (4.3, 42.2, 5.8, 42.7)     # armario RITU 1500 (ancho) x 500 (fondo), muro norte de ZC1
RITU_IN = (4.6, 42.7)             # entrada canalización de enlace inferior
RITU_OUT = (5.05, 42.2)           # salida canalización principal
MASTIL = (6.6, 41.6)              # mástil de captación en cubierta de ZC1
RCD1 = (2.8, 29.25)               # registro de cambio de dirección (acera norte)

RS = OrderedDict([                # registros secundarios (arquetas 400x400x600) en aceras
    ("RS1", (40.0, 29.25)), ("RS2", (72.0, 29.25)), ("RS3", (104.0, 29.25)),
    ("RS4", (40.0, 20.75)), ("RS5", (72.0, 20.75)), ("RS6", (104.0, 20.75)),
    ("RS7", (126.0, 20.75)), ("RS8", (2.8, 20.75)),
])
RS_PAU = OrderedDict([            # asignación (grupos de la Sesión 1 + LC1 + ZC2)
    ("RS1", ["V01", "V02"]), ("RS2", ["V03", "V04"]), ("RS3", ["V05", "V06", "ZC2"]),
    ("RS4", ["V07", "V08"]), ("RS5", ["V09", "V10"]), ("RS6", ["V11", "V12"]),
    ("RS7", ["V13"]), ("RS8", ["LC1"]),
])
RAMALES = OrderedDict([("Norte", ["RS1", "RS2", "RS3"]),
                       ("Sur", ["RS8", "RS4", "RS5", "RS6", "RS7"])])

# canalización principal (trazado por tramos)
PRINCIPAL = OrderedDict([
    ("RITU-RCD1", [RITU_OUT, (5.05, 41.8), (2.8, 41.8), RCD1]),
    ("RCD1-RS1", [RCD1, RS["RS1"]]),
    ("RS1-RS2", [RS["RS1"], RS["RS2"]]),
    ("RS2-RS3", [RS["RS2"], RS["RS3"]]),
    ("RCD1-RS8", [RCD1, RS["RS8"]]),
    ("RS8-RS4", [RS["RS8"], RS["RS4"]]),
    ("RS4-RS5", [RS["RS4"], RS["RS5"]]),
    ("RS5-RS6", [RS["RS5"], RS["RS6"]]),
    ("RS6-RS7", [RS["RS6"], RS["RS7"]]),
])
EXTERNA = [AE, (0.0, 44.5)]                       # canalización externa (hasta límite)
ENLACE = [(0.0, 44.5), RE, (4.6, 44.5), RITU_IN]  # canalización de enlace inferior
ENLACE_SUP_LEN = 4.5                              # mástil -> RITU (2 tubos ø40), m

# RTR de las viviendas: tabique izquierdo del vestíbulo (cara vestíbulo), PB
RTR_LOCAL = (5.14, 3.0)
ENTRY_LOCAL = (5.27, 0.0)         # entrada de la canalización secundaria por fachada


def rtr_world(name):
    if name in HOUSES:
        row, px = HOUSES[name]
        return to_world(row, px, *RTR_LOCAL)
    return {"LC1": (3.6, 14.66), "ZC1": (4.34, 36.05), "ZC2": (123.0, 31.0)}[name]


def secundaria_path(rs, pau):
    """Trazado de la canalización secundaria RS -> RTR (4 tubos ø25)."""
    x0, y0 = RS[rs]
    if pau in HOUSES:
        row, px = HOUSES[pau]
        ex, ey = to_world(row, px, *ENTRY_LOCAL)
        rx, ry = rtr_world(pau)
        ys = 31.0 if row == "N" else 19.0          # zanja paralela al frente de parcela
        return [(x0, y0), (x0, ys), (ex, ys), (ex, ey), (ex, ry), (rx, ry)]
    if pau == "LC1":
        return [(x0, y0), (x0, 17.0), (3.6, 17.0), rtr_world("LC1")]
    if pau == "ZC2":
        return [(x0, y0), (x0, 29.75), (123.0, 29.75), rtr_world("ZC2")]
    raise KeyError(pau)


ZC1_PATH = [RITU_IN, (4.45, 42.7), (4.45, 36.05), rtr_world("ZC1")]   # RITU -> RTR ZC1 (interior)


def plen(pts):
    return sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))


def route_to(pau):
    """Longitud de canalización RITU -> RTR del PAU (m) y lista de tramos."""
    if pau == "ZC1":
        return plen(ZC1_PATH), ["RITU-RTR ZC1"]
    rs = next(k for k, v in RS_PAU.items() if pau in v)
    ramal = next(k for k, v in RAMALES.items() if rs in v)
    chain = ["RITU-RCD1"]
    prev = "RCD1"
    for r in RAMALES[ramal]:
        chain.append("%s-%s" % (prev, r))
        prev = r
        if r == rs:
            break
    L = sum(plen(PRINCIPAL[c]) for c in chain) + plen(secundaria_path(rs, pau))
    return L, chain + ["%s-%s (secundaria)" % (rs, pau)]


# ------------------------------------------------------------ red interior de usuario
# Registros de toma de la vivienda tipo (coordenadas locales de la vivienda).
# servicio: RTV, CPT (BAT RJ45 cat.6), TBA (coaxial), CFG (registro configurable)
# ruta: polilínea desde el RTR (las de P1 arrancan en la subida junto al RTR)
TOMAS = {
    "PB": [
        ("Salón-comedor", "RTV", (4.86, 6.05), [(5.14, 3.0), (4.95, 3.0), (4.95, 6.05)]),
        ("Salón-comedor", "TBA", (4.86, 6.45), [(5.14, 3.0), (4.89, 3.0), (4.89, 6.45)]),
        ("Salón-comedor", "CPT", (4.86, 5.65), [(5.14, 3.0), (5.01, 3.0), (5.01, 5.65)]),
        ("Salón-comedor", "CPT", (1.30, 3.22), [(5.14, 3.0), (5.0, 3.14), (1.30, 3.14)]),
        ("Dormitorio 4", "RTV", (4.86, 1.25), [(5.14, 3.0), (4.95, 3.0), (4.95, 1.25)]),
        ("Dormitorio 4", "CPT", (4.86, 0.85), [(5.14, 3.0), (5.01, 3.0), (5.01, 0.85)]),
        ("Cocina", "RTV", (7.44, 4.25), [(5.14, 3.0), (5.14, 2.70), (7.25, 2.70), (7.25, 4.25)]),
        ("Cocina", "CPT", (7.44, 4.65), [(5.14, 3.0), (5.20, 2.64), (7.31, 2.64), (7.31, 4.65)]),
        ("Vestíbulo (junto RTR)", "CFG", (5.22, 3.65), [(5.14, 3.0), (5.14, 3.65)]),
    ],
    "P1": [
        ("Dormitorio 1", "RTV", (4.86, 6.05), [(5.14, 3.0), (4.95, 3.0), (4.95, 6.05)]),
        ("Dormitorio 1", "TBA", (4.86, 6.45), [(5.14, 3.0), (4.89, 3.0), (4.89, 6.45)]),
        ("Dormitorio 1", "CPT", (4.86, 5.65), [(5.14, 3.0), (5.01, 3.0), (5.01, 5.65)]),
        ("Dormitorio 1", "CPT", (1.30, 3.22), [(5.14, 3.0), (5.0, 3.14), (1.30, 3.14)]),
        ("Dormitorio 2", "RTV", (4.86, 1.25), [(5.14, 3.0), (4.95, 3.0), (4.95, 1.25)]),
        ("Dormitorio 2", "CPT", (4.86, 0.85), [(5.14, 3.0), (5.01, 3.0), (5.01, 0.85)]),
        ("Dormitorio 3", "RTV", (7.44, 4.25), [(5.14, 3.0), (5.14, 2.70), (7.25, 2.70), (7.25, 4.25)]),
        ("Dormitorio 3", "CPT", (7.44, 4.65), [(5.14, 3.0), (5.20, 2.64), (7.31, 2.64), (7.31, 4.65)]),
    ],
}
H_TOMA, H_RTR, H_FLOOR = 0.30, 1.80, 3.0   # alturas: toma, centro RTR, entre plantas


def toma_len(planta, ruta):
    """Tubo ø20 (m): recorrido en planta + bajadas/subidas verticales."""
    L = plen(ruta)
    if planta == "PB":
        return L + (H_RTR - H_TOMA) + H_TOMA          # baja a solera y sube a la toma
    return L + (H_FLOOR - H_RTR) + H_TOMA + 0.3        # sube a P1 por forjado


# ------------------------------------------------------------ cálculo de cables (plantilla del profesor)
def calc_cables():
    cp = 2 * N_VIV + 3 * N_LOC + 2 * N_EC
    cpt = N_VIV + N_LOC + 2 * N_EC
    tba = N_VIV + N_LOC + 2 * N_EC
    fo = 2 * N_VIV + 2 * N_LOC + 4 * N_EC
    r = lambda v: math.ceil(round(v * 1.2, 6))
    return OrderedDict([("CP_pares", (cp, cp * 1.2, r(cp))), ("CPT_cables", (cpt, cpt * 1.2, r(cpt))),
                        ("TBA_coax", (tba, None, tba)), ("FO_fibras", (fo, fo * 1.2, r(fo)))])


PAU_NEEDS = {  # (pares CP, acometidas TBA, fibras FO, acometidas RTV)
    "viv": (2, 1, 2, 1), "LC1": (3, 1, 2, 1), "ZC1": (2, 2, 4, 1), "ZC2": (2, 2, 4, 0),
}


def needs(p):
    return PAU_NEEDS["viv"] if p in HOUSES else PAU_NEEDS[p]


def ramal_needs():
    out = OrderedDict()
    for ramal, rss in RAMALES.items():
        tot = [0, 0, 0, 0]
        per_rs = OrderedDict()
        for rs in rss:
            t = [0, 0, 0, 0]
            for p in RS_PAU[rs]:
                t = [a + b for a, b in zip(t, needs(p))]
            per_rs[rs] = t
            tot = [a + b for a, b in zip(tot, t)]
        out[ramal] = {"per_rs": per_rs, "total": tot}
    return out


# ------------------------------------------------------------ red RTV: niveles
# Valores típicos de catálogo (hipótesis de cálculo, a sustituir por los del
# fabricante elegido). Frecuencias: 470 / 694 MHz (UHF tras 2º dividendo) y
# 950 / 2150 MHz (FI satélite).
F = [470, 694, 950, 2150]
ATT_RG11 = [7.0, 8.5, 10.0, 16.0]     # dB/100 m  (troncales de distribución)
ATT_RG6 = [11.0, 13.5, 16.0, 25.0]    # dB/100 m  (dispersión e interior)
REP2 = [4.0, 4.0, 4.5, 5.0]           # repartidor 2 salidas (RITU)
D2_INS = [1.5, 1.5, 2.0, 2.5]         # derivador 2 salidas: pérdida de inserción
D4_INS = [2.0, 2.0, 2.5, 3.0]         # derivador 4 salidas: pérdida de inserción
DIST6 = [10.5, 10.5, 12.0, 13.0]      # distribuidor PAU 6 salidas (vivienda)
DIST2 = [4.0, 4.0, 4.5, 5.0]          # distribuidor PAU 2 salidas (LC1, ZC1)
TOMA = [1.0, 1.0, 1.5, 1.5]           # BAT RTV (toma final)
TAPS = [10, 15, 20, 25, 30]           # pérdidas de derivación disponibles
LIM = {"TDT": (47.0, 70.0), "SAT": (47.0, 77.0)}


def _loss(acc, tap, La, dint, dist):
    return [acc[i] + tap + ATT_RG6[i] * (La + dint) / 100.0 + dist[i] + TOMA[i] for i in range(4)]


def _lv(S, loss):
    return [S[i] - loss[i] for i in range(4)]


def _margin(v):
    """Margen mínimo (dB) respecto a los límites; negativo = fuera de norma."""
    return min(v[0] - LIM["TDT"][0], v[1] - LIM["TDT"][0], LIM["TDT"][1] - v[0], LIM["TDT"][1] - v[1],
               v[2] - LIM["SAT"][0], v[3] - LIM["SAT"][0], LIM["SAT"][1] - v[2], LIM["SAT"][1] - v[3])


def rtv_levels(S, dmax_int, dmin_int):
    """S = niveles de salida de cabecera [470, 694, 950, 2150 MHz] (dBµV).
    Devuelve filas (mejor/peor toma de cada PAU), derivadores elegidos y margen mínimo."""
    rows, taps_sel, worst = [], OrderedDict(), 99.0
    # ZC1: primer derivador del RITU (en cabeza del ramal Norte)
    L = plen(ZC1_PATH) + 2.0
    best = None
    for tap in TAPS:
        lv = [_lv(S, _loss(REP2, tap, L, d, DIST2)) for d in (dmin_int, dmax_int)]
        m = min(_margin(v) for v in lv)
        if best is None or m > best[0]:
            best = (m, tap, lv)
    taps_sel["RITU"] = {"tap": best[1], "tipo": "2 salidas (1 con carga 75 Ω)", "paus": ["ZC1"]}
    worst = min(worst, best[0])
    for tag, v in zip(("mejor", "peor"), best[2]):
        rows.append(["ZC1", "RITU", tag, round(L, 1), round(dmin_int if tag == "mejor" else dmax_int, 1)]
                    + [round(x, 1) for x in v])
    for ramal, rss in RAMALES.items():
        acc = list(REP2) if ramal == "Sur" else [REP2[i] + D2_INS[i] for i in range(4)]
        for k, rs in enumerate(rss):
            seg = "RCD1-%s" % rs if k == 0 else "%s-%s" % (rss[k - 1], rs)
            Ltr = plen(PRINCIPAL[seg]) + (plen(PRINCIPAL["RITU-RCD1"]) if k == 0 else 0.0) + 1.5
            acc = [acc[i] + ATT_RG11[i] * Ltr / 100.0 for i in range(4)]
            paus = [p for p in RS_PAU[rs] if needs(p)[3] > 0]
            four = len(paus) > 2
            best = None
            for tap in TAPS:
                lv = []
                for p in paus:
                    La = plen(secundaria_path(rs, p)) + 2.0
                    dist = DIST6 if p in HOUSES else DIST2
                    lv += [_lv(S, _loss(acc, tap, La, d, dist)) for d in (dmin_int, dmax_int)]
                m = min(_margin(v) for v in lv)
                if best is None or m > best[0]:
                    best = (m, tap)
            taps_sel[rs] = {"tap": best[1], "tipo": "4 salidas" if four else "2 salidas", "paus": paus}
            worst = min(worst, best[0])
            for p in paus:
                La = plen(secundaria_path(rs, p)) + 2.0
                dist = DIST6 if p in HOUSES else DIST2
                for tag, d in (("mejor", dmin_int), ("peor", dmax_int)):
                    v = _lv(S, _loss(acc, best[1], La, d, dist))
                    rows.append([p, rs, tag, round(La, 1), round(d, 1)] + [round(x, 1) for x in v])
            acc = [acc[i] + (D4_INS if four else D2_INS)[i] for i in range(4)]
    return rows, taps_sel, round(worst, 1)


def choose_head(dmax_int, dmin_int):
    """Busca los niveles de cabecera (con pendiente) que maximizan el margen mínimo."""
    best = None
    for st in range(96, 113):
        for tilt_u in (0, 2, 4):
            for ss in range(96, 113):
                for tilt_s in range(0, 16):
                    S = [st, st + tilt_u, ss, ss + tilt_s]
                    if max(S) > 118:
                        continue
                    _, _, m = rtv_levels(S, dmax_int, dmin_int)
                    if best is None or m > best[0] + 1e-9:
                        best = (m, S)
    return best[1]


# ------------------------------------------------------------ fibra óptica: balance
FO_BUDGET = OrderedDict([("Atenuación fibra (0,40 dB/km)", None), ("Empalmes por fusión (3 x 0,10 dB)", 0.30),
                         ("Conectores SC/APC (2 x 0,50 dB)", 1.00)])


# ------------------------------------------------------------ mediciones y presupuesto
def cab(L, extra=3.0):
    """Longitud de cable a pedir: recorrido + 10 % + coca en extremos (m, redondeo al metro)."""
    return math.ceil(L * 1.10 + extra)


def mediciones():
    tN = sum(plen(PRINCIPAL[k]) for k in ("RITU-RCD1", "RCD1-RS1", "RS1-RS2", "RS2-RS3"))
    tS = sum(plen(PRINCIPAL[k]) for k in ("RITU-RCD1", "RCD1-RS8", "RS8-RS4", "RS4-RS5", "RS5-RS6", "RS6-RS7"))
    trunk = cab(tN, 3 + 1.5 * 3) + cab(tS, 3 + 1.5 * 5)
    acom = {}
    for rs, ps in RS_PAU.items():
        for p in ps:
            acom[p] = plen(secundaria_path(rs, p)) + 1.2      # + bajada/subida en arqueta
    acom["ZC1"] = plen(ZC1_PATH)
    tl = {s: sum(toma_len(pl, r) for pl, lst in TOMAS.items() for _, sv, _, r in lst if sv == s)
          for s in ("RTV", "CPT", "TBA")}
    n_t = {s: sum(1 for lst in TOMAS.values() for _, sv, _, _ in lst if sv == s) for s in ("RTV", "CPT", "TBA", "CFG")}
    viv = list(HOUSES)
    rg6_rtv = sum(cab(acom[p]) for p in viv + ["LC1", "ZC1"]) + N_VIV * sum(
        math.ceil(L * 1.1 + 0.5) for L in [toma_len(pl, r) for pl, lst in TOMAS.items()
                                                       for _, sv, _, r in lst if sv == "RTV"])
    rg6_tba = sum(cab(acom[p]) * needs(p)[1] for p in viv + ["LC1", "ZC1", "ZC2"]) + N_VIV * sum(
        math.ceil(L * 1.1 + 0.5) for L in [toma_len(pl, r) for pl, lst in TOMAS.items()
                                            for _, sv, _, r in lst if sv == "TBA"])
    utp = N_VIV * sum(math.ceil(L * 1.1 + 0.5) for L in [toma_len(pl, r) for pl, lst in TOMAS.items()
                                                         for _, sv, _, r in lst if sv == "CPT"])
    acom_cp = sum(cab(acom[p]) * (2 if p == "LC1" else 1) for p in viv + ["LC1", "ZC1", "ZC2"])
    acom_fo = sum(cab(acom[p]) * (1 if p in HOUSES or p == "LC1" else 2) for p in viv + ["LC1", "ZC2"])
    tubo20 = round(N_VIV * sum(toma_len(pl, r) for pl, lst in TOMAS.items() for _, _, _, r in lst), 1)
    n_reg_toma = N_VIV * sum(n_t.values())
    I = []   # (capítulo, código, descripción, unidad, cantidad, precio unitario orientativo €)
    C = "1. Canalizaciones, recintos y registros"
    I += [(C, "1.01", "Arqueta de entrada 400×400×600 mm con tapa y marco", "ud", 1, 210.0),
          (C, "1.02", "Canalización externa y de enlace inferior 4 tubos ø63 (zanja, prisma de hormigón, guías)",
           "m", round(plen(EXTERNA) + plen(ENLACE), 1), 42.0),
          (C, "1.03", "Registro de enlace (arqueta) 450×450×150 mm con tapa", "ud", 1, 110.0),
          (C, "1.04", "Canalización de enlace superior 2 tubos ø40 + pasamuros de cubierta", "m", ENLACE_SUP_LEN, 14.0),
          (C, "1.05", "RITU: armario 2000×1500×500 equipado (cuadro de protección, alumbrado y emergencia, "
                      "bases, bandejas, anillo de tierra)", "ud", 1, 1850.0),
          (C, "1.06", "Canalización principal 6 tubos ø50 en acera (zanja, prisma de hormigón, guías, reposición)",
           "m", round(sum(plen(v) for v in PRINCIPAL.values()), 1), 58.0),
          (C, "1.07", "Arqueta 400×400×600 mm con tapa (RCD1 y RS1–RS8)", "ud", 1 + len(RS), 165.0),
          (C, "1.08", "Canalización secundaria 4 tubos ø25 (zanja, tubos y guías)", "m",
           round(sum(plen(secundaria_path(r, p)) for r, ps in RS_PAU.items() for p in ps) + plen(ZC1_PATH), 1), 24.0),
          (C, "1.09", "RTR 500×600×80 mm empotrado con 2 bases de enchufe", "ud", N_VIV + 2, 95.0),
          (C, "1.10", "Armario exterior estanco IP55 sobre peana (RTR de ZC2)", "ud", 1, 260.0),
          (C, "1.11", "Tubo corrugado ø20 empotrado con hilo guía (red interior)", "m", tubo20, 2.6),
          (C, "1.12", "Registro de toma universal 64×64×42 mm", "ud", n_reg_toma, 3.5)]
    C = "2. Red de radiodifusión y televisión (RTV)"
    I += [(C, "2.01", "Mástil 3 m con garras, anclajes y conexión a tierra", "ud", 1, 145.0),
          (C, "2.02", "Antena UHF canales 21–48 (filtro LTE/5G)", "ud", 1, 75.0),
          (C, "2.03", "Antena FM omnidireccional", "ud", 1, 35.0),
          (C, "2.04", "Antena DAB+ (banda III)", "ud", 1, 40.0),
          (C, "2.05", "Soporte y anclaje para antena parabólica (previsión SAT)", "ud", 2, 35.0),
          (C, "2.06", "Amplificador programable UHF/FM/DAB con fuente de alimentación", "ud", 1, 520.0),
          (C, "2.07", "Amplificador FI-SAT con pendiente ajustable y mezclador UHF/FI", "ud", 1, 180.0),
          (C, "2.08", "Repartidor 2 salidas 5–2400 MHz", "ud", 1, 9.0),
          (C, "2.09", "Derivador 2 salidas 5–2400 MHz (RITU y RS)", "ud", 1 + len(RS), 16.0),
          (C, "2.10", "Caja estanca IP55 para derivador en arqueta", "ud", len(RS), 28.0),
          (C, "2.11", "Cable coaxial RG-11 de exterior (troncales)", "m", trunk, 2.4),
          (C, "2.12", "Cable coaxial RG-6 (acometidas y red interior)", "m", rg6_rtv, 0.95),
          (C, "2.13", "Distribuidor PAU 6 salidas (viviendas)", "ud", N_VIV, 14.0),
          (C, "2.14", "Distribuidor PAU 2 salidas (LC1, ZC1)", "ud", 2, 8.0),
          (C, "2.15", "Toma BAT RTV (R-TV-SAT)", "ud", N_VIV * n_t["RTV"], 7.5),
          (C, "2.16", "Carga 75 Ω", "ud", 5, 1.5)]
    C = "3. Red de cables de pares (CP)"
    I += [(C, "3.01", "Regleta de salida de 10 pares (RITU)", "ud", 6, 12.0),
          (C, "3.02", "Cable multipar 25 pares de uso exterior", "m", trunk, 3.8),
          (C, "3.03", "Caja de segregación estanca IP55 con regletas (RS)", "ud", len(RS), 45.0),
          (C, "3.04", "Cable de acometida de 2 pares de uso exterior", "m", acom_cp, 0.6),
          (C, "3.05", "Punto de terminación de red (PTR)", "ud", N_VIV + 1 + 1 + 1, 9.0),
          (C, "3.06", "Multiplexor pasivo 8 salidas RJ45", "ud", N_VIV, 35.0),
          (C, "3.07", "Cable UTP cat. 6 (red interior)", "m", utp, 0.75),
          (C, "3.08", "BAT RJ45 cat. 6", "ud", N_VIV * n_t["CPT"], 8.0)]
    C = "4. Red de cables coaxiales (CC - TBA)"
    I += [(C, "4.01", "Distribuidor 4 salidas 5–1000 MHz con retorno (RITU)", "ud", 1, 10.0),
          (C, "4.02", "Derivador TBA 2 salidas (RS1, RS2, RS4–RS8)", "ud", len(RS) - 1, 16.0),
          (C, "4.03", "Derivador TBA 4 salidas (RS3)", "ud", 1, 20.0),
          (C, "4.04", "Caja estanca IP55 para derivador en arqueta", "ud", len(RS), 28.0),
          (C, "4.05", "Cable coaxial RG-11 de exterior (troncales)", "m", trunk, 2.4),
          (C, "4.06", "Cable coaxial RG-6 (acometidas y red interior)", "m", rg6_tba, 0.95),
          (C, "4.07", "PAU coaxial con distribuidor 2 salidas (viviendas)", "ud", N_VIV, 12.0),
          (C, "4.08", "PAU coaxial (LC1, ZC1 ×2, ZC2 ×2)", "ud", 5, 6.0),
          (C, "4.09", "Toma TBA coaxial", "ud", N_VIV * n_t["TBA"], 7.5),
          (C, "4.10", "Carga 75 Ω", "ud", 4, 1.5)]
    C = "5. Red de fibra óptica (FO)"
    I += [(C, "5.01", "Repartidor óptico 64 SC/APC (52 equipados)", "ud", 1, 480.0),
          (C, "5.02", "Cable 24 fibras G.652.D de uso exterior", "m", trunk, 2.2),
          (C, "5.03", "Cable 4 fibras (RITU → RTR ZC1)", "m", cab(acom["ZC1"]), 0.9),
          (C, "5.04", "Caja de segregación óptica estanca IP55", "ud", len(RS), 65.0),
          (C, "5.05", "Cable de acometida 2 fibras G.657.A2", "m", acom_fo, 0.55),
          (C, "5.06", "Roseta óptica 2 SC/APC (PAU FO)", "ud", N_VIV + 1 + 2 + 2, 18.0),
          (C, "5.07", "Empalme por fusión con protector", "ud", 2 * 36, 8.0)]
    C = "6. Varios"
    I += [(C, "6.01", "Medidas, protocolo de pruebas y boletín de instalación", "ud", 1, 650.0),
          (C, "6.02", "Seguridad y salud y gestión de residuos", "ud", 1, 300.0)]
    return OrderedDict(trunkN=round(tN, 1), trunkS=round(tS, 1), cable_troncal=trunk, items=I)


def main_data():
    paus = list(HOUSES) + ["LC1", "ZC1", "ZC2"]
    dist = OrderedDict((p, round(route_to(p)[0], 1)) for p in paus)
    far = max(dist, key=dist.get)

    # longitudes de canalización
    L_princ = OrderedDict((k, round(plen(v), 2)) for k, v in PRINCIPAL.items())
    L_sec = OrderedDict()
    for rs, ps in RS_PAU.items():
        for p in ps:
            L_sec["%s-%s" % (rs, p)] = round(plen(secundaria_path(rs, p)), 2)
    L_zc1 = round(plen(ZC1_PATH), 2)

    # red interior
    riu = OrderedDict()
    for planta, lst in TOMAS.items():
        riu[planta] = [(e, s, round(toma_len(planta, r), 2)) for e, s, _, r in lst]
    t_all = [t for pl in riu.values() for t in pl]
    tubo20_viv = round(sum(t[2] for t in t_all), 1)
    by_srv = OrderedDict()
    for _, s, L in t_all:
        by_srv.setdefault(s, [0, 0.0])
        by_srv[s][0] += 1
        by_srv[s][1] += L
    rtv_int = [t[2] for t in t_all if t[1] == "RTV"]

    S = choose_head(max(rtv_int), min(rtv_int))
    rows, taps, margin = rtv_levels(S, max(rtv_int), min(rtv_int))

    # fibra: PAU más alejado
    fo_len_km = (dist[far] + 4.0) / 1000.0
    fo_tot = round(0.40 * fo_len_km + 0.30 + 1.00, 2)

    data = OrderedDict(
        datos=dict(N_VIV=N_VIV, N_LOC=N_LOC, N_EC=N_EC, N_PAU=N_PAU, estancias=ESTANCIAS_VIV,
                   principales=ESTANCIAS_PRINCIPALES),
        cables=calc_cables(), ramales=ramal_needs(),
        distancias=dist, pau_mas_alejado=[far, dist[far]],
        L_externa=round(plen(EXTERNA), 2), L_enlace=round(plen(ENLACE), 2),
        L_enlace_sup=ENLACE_SUP_LEN, L_principal=L_princ, L_principal_total=round(sum(L_princ.values()), 2),
        L_secundaria=L_sec, L_secundaria_total=round(sum(L_sec.values()) + L_zc1, 2), L_zc1=L_zc1,
        riu=riu, tubo20_vivienda=tubo20_viv, tomas_por_servicio=by_srv,
        rtv=dict(S=S, margen=margin, filas=rows, derivadores=taps, limites=LIM,
                 tablas=dict(F=F, RG11=ATT_RG11, RG6=ATT_RG6, REP2=REP2, D2=D2_INS, D4=D4_INS,
                             DIST6=DIST6, DIST2=DIST2, TOMA=TOMA)),
        mediciones=mediciones(),
        fo=dict(longitud_m=round(dist[far] + 4.0, 1), atenuacion_total=fo_tot, limite=1.55),
    )
    return data


def main():
    out_dir = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(out_dir, exist_ok=True)
    data = main_data()
    with open(os.path.join(out_dir, "diseno_ict.json"), "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=1)
    return data


if __name__ == "__main__":
    d = main()
    print("PAU más alejado:", d["pau_mas_alejado"])
    print("Cables:", dict(d["cables"]))
    print("Principal total:", d["L_principal_total"], "| secundaria total:", d["L_secundaria_total"])
    print("Tubo ø20 por vivienda:", d["tubo20_vivienda"], dict(d["tomas_por_servicio"]))
    print("Derivadores:", dict(d["rtv"]["derivadores"]), "S:", d["rtv"]["S"], "margen", d["rtv"]["margen"])
    for r in d["rtv"]["filas"]:
        print(r)
    print("FO:", d["fo"])
    print("Ramales:", json.dumps(d["ramales"], ensure_ascii=False))
