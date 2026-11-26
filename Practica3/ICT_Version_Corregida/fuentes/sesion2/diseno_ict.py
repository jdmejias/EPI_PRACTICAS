# -*- coding: utf-8 -*-
"""
Proyecto ICT - Universidad de Huelva - Sesión 2
Diseño y dimensionado de la ICT del conjunto de 13 viviendas unifamiliares.

Fuente única de datos para los planos (generar_sesion2.py), la hoja de cálculo
y la memoria. Geometría heredada de la Sesión 1 (generar_planos.py): metros,
origen en la esquina suroeste del conjunto, eje Y hacia el norte.

Uso:  python diseno_ict.py <carpeta_salida>   -> escribe diseno_ict.json

Rev. 1 (26/11/2026), correcciones del profesor y revisión normativa (RD 346/2011):
  * ZC2 pasa a ser un gimnasio comunitario de 8 x 6 m con jardín: RTR interior y servicio RTV.
  * ZC1 se define como salón social comunitario (misma geometría).
  * Registros secundarios: arqueta enterrada 400x400x600 + registro de superficie 450x450x150
    IP55 IK10 (anexo III, 5.8 y 6.6) comunicados por 4 tubos ø50.
  * Arquetas intermedias en los tramos de canalización principal de más de 30 m (anexo III, 5.8 c).
  * Registros de toma en estancias comunes (mínimo 3, anexo III 5.13) y LC1 sin red interior.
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
N_PAU = N_VIV + N_LOC                   # 14 PAU de usuario (dato de la plantilla del profesor)
N_PAU_INFRA = N_VIV + N_LOC + N_EC      # 16: anexo III, nota 1 (cada estancia común cuenta como PAU
                                        # para dimensionar canalizaciones y registros)
GYM = (125.0, 41.0, 133.0, 47.0)        # gimnasio de ZC2 (Sesión 1, Rev. 1)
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
# Registro secundario de superficie (450x450x150, IP55 IK10) empotrado en un murete de fábrica en el
# frente de parcela, sobre la medianería de cada pareja; la arqueta enterrada queda bajo la acera.
RS_SUP = OrderedDict((k, (x, 30.15 if y > 25 else 19.85)) for k, (x, y) in RS.items())
H_RS_SUP = 0.50                    # base del registro de superficie sobre la rasante (m)
PROF_ARQ = 0.45                    # profundidad del eje de los tubos de conexión (arqueta 400x400x600)


def conexion_len(rs):
    """Tubos ø50 arqueta -> registro de superficie: tramo horizontal + bajada en arqueta + subida."""
    (x0, y0), (x1, y1) = RS[rs], RS_SUP[rs]
    return abs(y1 - y0) + abs(x1 - x0) + PROF_ARQ + H_RS_SUP + 0.15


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
MAX_TRAMO = 30.0                                  # anexo III, 5.8 c): registro cada 30 m


def arquetas_intermedias():
    """Arquetas intermedias 400x400x600 en los tramos de canalización principal de más de 30 m."""
    out = OrderedDict()
    n = 0
    for k, pts in PRINCIPAL.items():
        L = plen(pts)
        m = math.ceil(L / MAX_TRAMO) - 1
        for i in range(m):
            t = (i + 1) / (m + 1)
            (xa, ya), (xb, yb) = pts[0], pts[-1]
            n += 1
            out["AI%d" % n] = {"tramo": k, "pos": (round(xa + (xb - xa) * t, 2), round(ya + (yb - ya) * t, 2)),
                               "L_tramo": round(L, 2), "L_sub": round(L / (m + 1), 2)}
    return out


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
    # ZC2: RTR empotrado en la cara interior del muro sur del gimnasio, junto al acceso (Rev. 1)
    return {"LC1": (3.6, 14.66), "ZC1": (4.34, 36.05), "ZC2": (125.85, 41.36)}[name]


def secundaria_path(rs, pau):
    """Trazado de la canalización secundaria desde el registro de superficie del RS hasta el RTR (4 tubos ø25).
    Rev. 1: los tubos salen por la base del registro de superficie y discurren por la franja delantera de la
    parcela; como máximo 2 curvas de 90° entre registros (anexo III, 5.10)."""
    x0, y0 = RS_SUP[rs]
    if pau in HOUSES:
        row, px = HOUSES[pau]
        ex, ey = to_world(row, px, *ENTRY_LOCAL)
        rx, ry = rtr_world(pau)
        return [(x0, y0), (ex, y0), (ex, ey), (ex, ry), (rx, ry)]
    if pau == "LC1":
        rx, ry = rtr_world("LC1")
        return [(x0, y0), (rx, y0), (rx, ry)]
    if pau == "ZC2":
        rx, ry = rtr_world("ZC2")
        xm = round((x0 + rx) / 2, 2)                 # arqueta de paso intermedia (tramo > 15 m)
        return [(x0, y0), (x0, 29.75), (xm, 29.75), (rx, 29.75), (rx, GYM[1]), (rx, ry)]
    raise KeyError(pau)


def registros_paso():
    """Registros de paso de la canalización secundaria (anexo III, 5.10): uno en la fachada de cada vivienda
    (separa el tramo enterrado, con 2 curvas, del tramo interior hasta el RTR) y dos arquetas en el tramo
    de ZC2 (más de 15 m y cambio de dirección)."""
    out = OrderedDict()
    for v in HOUSES:
        row, px = HOUSES[v]
        out["RP-" + v] = {"tipo": "Registro de paso tipo A 360×360×120 empotrado en fachada",
                          "pos": to_world(row, px, *ENTRY_LOCAL), "sirve": v}
    rx, _ = rtr_world("ZC2")
    x0 = RS_SUP["RS3"][0]
    out["RP-ZC2a"] = {"tipo": "Arqueta de paso 400×400×600", "pos": (round((x0 + rx) / 2, 2), 29.75), "sirve": "ZC2"}
    out["RP-ZC2b"] = {"tipo": "Arqueta de paso 400×400×600", "pos": (rx, 29.75), "sirve": "ZC2"}
    return out


def tramos_secundaria(rs, pau):
    """Divide el trazado por los registros de paso: [(longitud, curvas de 90°)]. La salida vertical del
    registro de superficie hacia la zanja cuenta como una curva."""
    pts = secundaria_path(rs, pau)
    cortes = [tuple(v["pos"]) for v in registros_paso().values() if v["sirve"] == pau]
    secs, cur = [], [pts[0]]
    for q in pts[1:]:
        cur.append(q)
        if any(math.dist(q, c) < 1e-6 for c in cortes):
            secs.append(cur)
            cur = [q]
    if len(cur) > 1:
        secs.append(cur)
    out = []
    for i, sec in enumerate(secs):
        turns = (1 if i == 0 else 0) + sum(
            1 for a, b, c in zip(sec, sec[1:], sec[2:])
            if abs((b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])) > 1e-9)
        out.append((round(plen(sec), 2), turns))
    return out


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
    L = sum(plen(PRINCIPAL[c]) for c in chain) + conexion_len(rs) + plen(secundaria_path(rs, pau))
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

# Rev. 1: registros de toma de las estancias comunes (coordenadas del conjunto). Anexo III 5.13: mínimo
# 3 registros (pares trenzados, coaxial TBA y coaxial RTV); anexo I 3.5.3: 1 toma RTV por estancia común.
# Se proyectan 2 RTV, 2 RJ45 y 1 TBA en cada edificio, según su uso.
_R1, _R2 = (4.34, 36.05), (125.85, 41.36)
TOMAS_EC = OrderedDict([
    ("ZC1", [
        ("Salón · zona de reuniones", "RTV", (6.0, 35.36), [_R1, (4.50, 36.05), (4.50, 35.60), (6.0, 35.60), (6.0, 35.36)]),
        ("Salón · zona de reuniones", "CPT", (6.6, 35.36), [_R1, (4.55, 36.05), (4.55, 35.65), (6.6, 35.65), (6.6, 35.36)]),
        ("Salón · zona de reuniones", "TBA", (7.2, 35.36), [_R1, (4.60, 36.05), (4.60, 35.70), (7.2, 35.70), (7.2, 35.36)]),
        ("Salón · zona de celebraciones", "RTV", (15.64, 36.2),
         [_R1, (4.65, 36.05), (4.65, 35.80), (15.40, 35.80), (15.40, 36.2), (15.64, 36.2)]),
        ("Salón · zona de celebraciones", "CPT", (15.64, 36.7),
         [_R1, (4.70, 36.05), (4.70, 35.85), (15.35, 35.85), (15.35, 36.7), (15.64, 36.7)]),
    ]),
    ("ZC2", [
        ("Sala · pared de pantallas (norte)", "RTV", (127.0, 46.64),
         [_R2, (125.85, 41.60), (125.60, 41.60), (125.60, 46.40), (127.0, 46.40), (127.0, 46.64)]),
        ("Sala · pared de pantallas (norte)", "CPT", (127.6, 46.64),
         [_R2, (125.80, 41.62), (125.65, 41.62), (125.65, 46.35), (127.6, 46.35), (127.6, 46.64)]),
        ("Sala · pared de pantallas (norte)", "TBA", (130.4, 46.64),
         [_R2, (125.75, 41.64), (125.70, 41.64), (125.70, 46.30), (130.4, 46.30), (130.4, 46.64)]),
        ("Sala · pared de pantallas (norte)", "RTV", (131.0, 46.64),
         [_R2, (125.75, 41.66), (125.75, 46.25), (131.0, 46.25), (131.0, 46.64)]),
        ("Acceso · control de accesos", "CPT", (125.36, 42.0),
         [_R2, (125.85, 41.70), (125.55, 41.70), (125.55, 42.0), (125.36, 42.0)]),
    ]),
])
# LC1 sin distribución interior: no se instalan registros de toma (anexo III 5.13). Para comprobar el
# nivel RTV a la salida del PAU se supone una toma futura a 3-25 m del RTR (hipótesis de cálculo).
LC1_TOMA_FUTURA = (3.0, 25.0)


def toma_ec_len(ruta):
    """Tubo ø20 en estancia común (planta única): recorrido + bajada del RTR a solera + subida a toma."""
    return plen(ruta) + (H_RTR - H_TOMA) + H_TOMA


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
    "viv": (2, 1, 2, 1), "LC1": (3, 1, 2, 1), "ZC1": (2, 2, 4, 1), "ZC2": (2, 2, 4, 1),   # Rev. 1: RTV en ZC2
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
REP2 = [4.0, 4.0, 4.5, 5.0]           # repartidor 2 salidas (RITU y final de ramal)
REP4 = [2 * v for v in REP2]          # repartidor 4 salidas: se toma como dos de 2 salidas en cascada
D2_INS = [1.5, 1.5, 2.0, 2.5]         # derivador 2 salidas: pérdida de inserción
D4_INS = [2.0, 2.0, 2.5, 3.0]         # derivador 4 salidas: pérdida de inserción
DIST6 = [10.5, 10.5, 12.0, 13.0]      # distribuidor PAU 6 salidas (vivienda)
DIST2 = [4.0, 4.0, 4.5, 5.0]          # distribuidor PAU 2 salidas (LC1, ZC1)
TOMA = [1.0, 1.0, 1.5, 1.5]           # BAT RTV (toma final)
TAPS = [10, 15, 20, 25, 30]           # pérdidas de derivación disponibles
LIM = {"TDT": (47.0, 70.0), "SAT": (47.0, 77.0)}


def _loss(acc, tap, La, dint, dist):
    return [acc[i] + tap + ATT_RG6[i] * (La + dint) / 100.0 + dist[i] + TOMA[i] for i in range(4)]


def _loss2(acc, tl, La, dint, dist):
    """Como _loss, con la pérdida de derivación o reparto dada por frecuencia."""
    return [acc[i] + tl[i] + ATT_RG6[i] * (La + dint) / 100.0 + dist[i] + TOMA[i] for i in range(4)]


def _lv(S, loss):
    return [S[i] - loss[i] for i in range(4)]


def _margin(v):
    """Margen mínimo (dB) respecto a los límites; negativo = fuera de norma."""
    return min(v[0] - LIM["TDT"][0], v[1] - LIM["TDT"][0], LIM["TDT"][1] - v[0], LIM["TDT"][1] - v[1],
               v[2] - LIM["SAT"][0], v[3] - LIM["SAT"][0], LIM["SAT"][1] - v[2], LIM["SAT"][1] - v[3])


def int_range(p):
    """(mínimo, máximo) de cable interior RTV (m) entre el PAU y las tomas de cada usuario."""
    if p in HOUSES:
        L = [toma_len(pl, r) for pl, lst in TOMAS.items() for _, sv, _, r in lst if sv == "RTV"]
    elif p in TOMAS_EC:
        L = [toma_ec_len(r) for _, sv, _, r in TOMAS_EC[p] if sv == "RTV"]
    else:
        L = list(LC1_TOMA_FUTURA)
    return min(L), max(L)


def rtv_levels(S):
    """S = niveles de salida de cabecera [470, 694, 950, 2150 MHz] (dBµV).
    Devuelve filas (mejor/peor toma de cada PAU), derivadores elegidos y margen mínimo."""
    rows, taps_sel, worst = [], OrderedDict(), 99.0
    # ZC1: primer derivador del RITU (en cabeza del ramal Norte)
    L = plen(ZC1_PATH) + 2.0
    dmin, dmax = int_range("ZC1")
    best = None
    for tap in TAPS:
        lv = [_lv(S, _loss(REP2, tap, L, d, DIST2)) for d in (dmin, dmax)]
        m = min(_margin(v) for v in lv)
        if best is None or m > best[0]:
            best = (m, tap, lv)
    taps_sel["RITU"] = {"tap": best[1], "elemento": "derivador", "final": False, "tipo": "Derivador 2 salidas",
                        "salidas": 2, "paus": ["ZC1"], "cargas": 1}
    worst = min(worst, best[0])
    for tag, v, d in zip(("mejor", "peor"), best[2], (dmin, dmax)):
        rows.append(["ZC1", "RITU", tag, round(L, 1), round(d, 1)] + [round(x, 1) for x in v])
    for ramal, rss in RAMALES.items():
        acc = list(REP2) if ramal == "Sur" else [REP2[i] + D2_INS[i] for i in range(4)]
        for k, rs in enumerate(rss):
            seg = "RCD1-%s" % rs if k == 0 else "%s-%s" % (rss[k - 1], rs)
            Ltr = plen(PRINCIPAL[seg]) + (plen(PRINCIPAL["RITU-RCD1"]) if k == 0 else 0.0) + 1.5
            Ltr += 2 * conexion_len(rs)          # subida y bajada del troncal al registro de superficie
            acc = [acc[i] + ATT_RG11[i] * Ltr / 100.0 for i in range(4)]
            paus = [p for p in RS_PAU[rs] if needs(p)[3] > 0]
            four = len(paus) > 2
            n_out = 4 if four else 2
            final = k == len(rss) - 1
            # opciones: derivador con cada derivación disponible y, al final del ramal, repartidor
            opts = [("derivador", t, [t] * 4) for t in TAPS]
            if final:
                opts.append(("repartidor", None, REP4 if four else REP2))
            best = None
            for kind, tap, tl in opts:
                lv = []
                for p in paus:
                    La = plen(secundaria_path(rs, p)) + 2.0
                    dist = DIST6 if p in HOUSES else DIST2
                    lv += [_lv(S, _loss2(acc, tl, La, d, dist)) for d in int_range(p)]
                m = min(_margin(v) for v in lv)
                if best is None or m > best[0] + 1e-9:
                    best = (m, kind, tap, tl)
            _, kind, tap, tl = best
            taps_sel[rs] = {"tap": tap, "elemento": kind, "final": final,
                            "tipo": ("Repartidor %d salidas" if kind == "repartidor" else "Derivador %d salidas") % n_out,
                            "salidas": n_out, "paus": paus, "cargas": n_out - len(paus)}
            worst = min(worst, best[0])
            for p in paus:
                La = plen(secundaria_path(rs, p)) + 2.0
                dist = DIST6 if p in HOUSES else DIST2
                for tag, d in zip(("mejor", "peor"), int_range(p)):
                    v = _lv(S, _loss2(acc, tl, La, d, dist))
                    rows.append([p, rs, tag, round(La, 1), round(d, 1)] + [round(x, 1) for x in v])
            acc = [acc[i] + (D4_INS if four else D2_INS)[i] for i in range(4)]
    return rows, taps_sel, round(worst, 1)


_HEAD = []


def choose_head():
    """Busca los niveles de cabecera (con pendiente) que maximizan el margen mínimo."""
    if _HEAD:
        return _HEAD[0]
    best = None
    for st in range(96, 113):
        for tilt_u in (0, 2, 4):
            for ss in range(96, 113):
                for tilt_s in range(0, 16):
                    S = [st, st + tilt_u, ss, ss + tilt_s]
                    if max(S) > 118:
                        continue
                    _, _, m = rtv_levels(S)
                    if best is None or m > best[0] + 1e-9:
                        best = (m, S)
    _HEAD.append(best[1])
    return best[1]


# ------------------------------------------------------------ fibra óptica: balance
FO_BUDGET = OrderedDict([("Atenuación fibra (0,40 dB/km)", None), ("Empalmes por fusión (3 x 0,10 dB)", 0.30),
                         ("Conectores SC/APC (2 x 0,50 dB)", 1.00)])


# ------------------------------------------------------------ mediciones y presupuesto
def cab(L, extra=3.0):
    """Longitud de cable a pedir: recorrido + 10 % + coca en extremos (m, redondeo al metro)."""
    return math.ceil(L * 1.10 + extra)


def mediciones():
    conex = sum(conexion_len(r) for r in RS)            # tubos ø50 arqueta -> registro de superficie
    ramal_conex = {ram: sum(2 * conexion_len(r) for r in rss) for ram, rss in RAMALES.items()}
    tN = sum(plen(PRINCIPAL[k]) for k in ("RITU-RCD1", "RCD1-RS1", "RS1-RS2", "RS2-RS3"))
    tS = sum(plen(PRINCIPAL[k]) for k in ("RITU-RCD1", "RCD1-RS8", "RS8-RS4", "RS4-RS5", "RS5-RS6", "RS6-RS7"))
    # troncal: zanja + subida/bajada en cada registro de superficie + coca de 1,5 m por registro
    trunk = cab(tN + ramal_conex["Norte"], 3 + 1.5 * 3) + cab(tS + ramal_conex["Sur"], 3 + 1.5 * 5)
    acom = {}
    for rs, ps in RS_PAU.items():
        for p in ps:
            acom[p] = plen(secundaria_path(rs, p)) + H_RS_SUP + 0.6       # + bajada del registro a la zanja
    acom["ZC1"] = plen(ZC1_PATH)
    n_t = {s_: sum(1 for lst in TOMAS.values() for _, sv, _, _ in lst if sv == s_) for s_ in ("RTV", "CPT", "TBA", "CFG")}
    n_ec = {s_: sum(1 for lst in TOMAS_EC.values() for _, sv, _, _ in lst if sv == s_) for s_ in ("RTV", "CPT", "TBA")}

    def int_cable(srv):
        viv = N_VIV * sum(math.ceil(toma_len(pl, r) * 1.1 + 0.5) for pl, lst in TOMAS.items()
                          for _, sv, _, r in lst if sv == srv)
        ec = sum(math.ceil(toma_ec_len(r) * 1.1 + 0.5) for lst in TOMAS_EC.values() for _, sv, _, r in lst if sv == srv)
        return viv + ec
    viv = list(HOUSES)
    users = viv + ["LC1", "ZC1", "ZC2"]
    rg6_rtv = sum(cab(acom[p]) for p in users) + int_cable("RTV")
    rg6_tba = sum(cab(acom[p]) * needs(p)[1] for p in users) + int_cable("TBA")
    utp = int_cable("CPT")
    acom_cp = sum(cab(acom[p]) * (2 if p == "LC1" else 1) for p in users)
    acom_fo = sum(cab(acom[p]) * (1 if p in HOUSES or p == "LC1" else 2) for p in viv + ["LC1", "ZC2"])
    tubo20 = round(N_VIV * sum(toma_len(pl, r) for pl, lst in TOMAS.items() for _, _, _, r in lst)
                   + sum(toma_ec_len(r) for lst in TOMAS_EC.values() for _, _, _, r in lst), 1)
    n_reg_toma = N_VIV * sum(n_t.values()) + sum(n_ec.values())
    n_ai = len(arquetas_intermedias())
    # derivadores y cargas RTV a partir del cálculo de niveles
    _, taps, _ = rtv_levels(choose_head())
    d2 = sum(1 for v in taps.values() if v["salidas"] == 2 and v["elemento"] == "derivador")
    d4 = sum(1 for v in taps.values() if v["salidas"] == 4 and v["elemento"] == "derivador")
    r2 = sum(1 for v in taps.values() if v["salidas"] == 2 and v["elemento"] == "repartidor")
    r4 = sum(1 for v in taps.values() if v["salidas"] == 4 and v["elemento"] == "repartidor")
    # salidas libres + final de troncal (solo si el ramal termina en derivador)
    cargas_rtv = sum(v["cargas"] for v in taps.values()) + sum(
        1 for v in taps.values() if v["final"] and v["elemento"] == "derivador")
    tba_out = OrderedDict((rs, 4 if sum(needs(p)[1] for p in ps) > 2 else 2) for rs, ps in RS_PAU.items())
    cargas_tba = sum(tba_out[rs] - sum(needs(p)[1] for p in ps) for rs, ps in RS_PAU.items()) + 2
    I = []   # (capítulo, código, descripción, unidad, cantidad, precio unitario orientativo €)
    C = "1. Canalizaciones, recintos y registros"
    I += [(C, "1.01", "Arqueta de entrada 400×400×600 mm con tapa y marco", "ud", 1, 210.0),
          (C, "1.02", "Canalización externa y de enlace inferior 4 tubos ø63 (zanja, prisma de hormigón, guías)",
           "m", round(plen(EXTERNA) + plen(ENLACE), 1), 42.0),
          (C, "1.03", "Registro de enlace: arqueta 400×400×600 mm con tapa", "ud", 1, 120.0),
          (C, "1.04", "Canalización de enlace superior 2 tubos ø40 + pasamuros de cubierta", "m", ENLACE_SUP_LEN, 14.0),
          (C, "1.05", "RITU: armario 2000×1500×500 equipado (cuadro de protección, alumbrado y emergencia, "
                      "bases, bandejas, anillo de tierra)", "ud", 1, 1850.0),
          (C, "1.06", "Canalización principal 6 tubos ø50 en acera (zanja, prisma de hormigón, guías, reposición)",
           "m", round(sum(plen(v) for v in PRINCIPAL.values()), 1), 58.0),
          (C, "1.07", "Arqueta enterrada 400×400×600 mm con tapa B125 (RCD1, RS1–RS8 y %d intermedias)" % n_ai,
           "ud", 1 + len(RS) + n_ai, 150.0),
          (C, "1.08", "Registro secundario de superficie 450×450×150 mm IP55 IK10 con cerradura, "
                      "empotrado en murete de fábrica", "ud", len(RS), 185.0),
          (C, "1.09", "Conexión arqueta–registro de superficie 4 tubos ø50 (en murete y zanja)", "m",
           round(conex, 1), 30.0),
          (C, "1.10a", "Registro de paso tipo A 360×360×120 mm en fachada (entrada de la secundaria)", "ud",
           sum(1 for v in registros_paso().values() if "tipo A" in v["tipo"]), 25.0),
          (C, "1.10b", "Arqueta de paso 400×400×600 mm en canalización secundaria (ZC2)", "ud",
           sum(1 for v in registros_paso().values() if "Arqueta" in v["tipo"]), 150.0),
          (C, "1.10", "Canalización secundaria 4 tubos ø25 (zanja, tubos y guías)", "m",
           round(sum(plen(secundaria_path(r, p)) for r, ps in RS_PAU.items() for p in ps) + plen(ZC1_PATH), 1), 24.0),
          (C, "1.11", "RTR 500×600×80 mm empotrado con 2 bases de enchufe (13 viv., LC1, ZC1, ZC2)", "ud",
           N_VIV + 3, 95.0),
          (C, "1.12", "Tubo corrugado ø20 empotrado con hilo guía (red interior)", "m", tubo20, 2.6),
          (C, "1.13", "Registro de toma universal 64×64×42 mm", "ud", n_reg_toma, 3.5)]
    C = "2. Red de radiodifusión y televisión (RTV)"
    I += [(C, "2.01", "Mástil 3 m con garras, anclajes y conexión a tierra", "ud", 1, 145.0),
          (C, "2.02", "Antena UHF canales 21–48 (filtro LTE/5G)", "ud", 1, 75.0),
          (C, "2.03", "Antena FM omnidireccional", "ud", 1, 35.0),
          (C, "2.04", "Antena DAB+ (banda III)", "ud", 1, 40.0),
          (C, "2.05", "Soporte y anclaje para antena parabólica (previsión SAT)", "ud", 2, 35.0),
          (C, "2.06", "Amplificador programable UHF/FM/DAB con fuente de alimentación", "ud", 1, 520.0),
          (C, "2.07", "Amplificador FI-SAT con pendiente ajustable y mezclador UHF/FI", "ud", 1, 180.0),
          (C, "2.08", "Repartidor 2 salidas 5–2400 MHz (RITU y final de ramal)", "ud", 1 + r2, 9.0)]
    if r4:
        I += [(C, "2.08b", "Repartidor 4 salidas 5–2400 MHz (final de ramal)", "ud", r4, 14.0)]
    I += [(C, "2.09", "Derivador 2 salidas 5–2400 MHz (RITU y RS)", "ud", d2, 16.0)]
    if d4:
        I += [(C, "2.10", "Derivador 4 salidas 5–2400 MHz", "ud", d4, 20.0)]
    I += [
          (C, "2.11", "Cable coaxial RG-11 de exterior (troncales)", "m", trunk, 2.4),
          (C, "2.12", "Cable coaxial RG-6 (acometidas y red interior)", "m", rg6_rtv, 0.95),
          (C, "2.13", "Distribuidor PAU 6 salidas (viviendas)", "ud", N_VIV, 14.0),
          (C, "2.14", "Distribuidor PAU 2 salidas (LC1, ZC1, ZC2)", "ud", 3, 8.0),
          (C, "2.15", "Toma BAT RTV (R-TV-SAT)", "ud", N_VIV * n_t["RTV"] + n_ec["RTV"], 7.5),
          (C, "2.16", "Carga 75 Ω", "ud", cargas_rtv, 1.5)]
    C = "3. Red de cables de pares (CP)"
    I += [(C, "3.01", "Regleta de salida de 10 pares (RITU)", "ud", 6, 12.0),
          (C, "3.02", "Cable multipar 25 pares de uso exterior", "m", trunk, 3.8),
          (C, "3.03", "Regletas de 5/10 pares (punto de distribución en el registro de superficie)", "ud", len(RS), 30.0),
          (C, "3.04", "Cable de acometida de 2 pares de uso exterior", "m", acom_cp, 0.6),
          (C, "3.05", "Punto de terminación de red (PTR)", "ud", N_VIV + 3, 9.0),
          (C, "3.06", "Multiplexor pasivo 8 salidas RJ45", "ud", N_VIV, 35.0),
          (C, "3.07", "Cable UTP cat. 6 (red interior)", "m", utp, 0.75),
          (C, "3.08", "BAT RJ45 cat. 6", "ud", N_VIV * n_t["CPT"] + n_ec["CPT"], 8.0)]
    C = "4. Red de cables coaxiales (CC - TBA)"
    I += [(C, "4.01", "Distribuidor 4 salidas 5–1000 MHz con retorno (RITU)", "ud", 1, 10.0),
          (C, "4.02", "Derivador TBA 2 salidas (RS1, RS2, RS4–RS8)", "ud", sum(1 for v in tba_out.values() if v == 2), 16.0),
          (C, "4.03", "Derivador TBA 4 salidas (RS3)", "ud", sum(1 for v in tba_out.values() if v == 4), 20.0),
          (C, "4.04", "Cable coaxial RG-11 de exterior (troncales)", "m", trunk, 2.4),
          (C, "4.05", "Cable coaxial RG-6 (acometidas y red interior)", "m", rg6_tba, 0.95),
          (C, "4.06", "PAU coaxial con distribuidor 2 salidas (viviendas)", "ud", N_VIV, 12.0),
          (C, "4.07", "PAU coaxial (LC1, ZC1 ×2, ZC2 ×2)", "ud", 5, 6.0),
          (C, "4.08", "Toma TBA coaxial", "ud", N_VIV * n_t["TBA"] + n_ec["TBA"], 7.5),
          (C, "4.09", "Carga 75 Ω", "ud", cargas_tba, 1.5)]
    C = "5. Red de fibra óptica (FO)"
    I += [(C, "5.01", "Repartidor óptico 64 SC/APC (52 equipados)", "ud", 1, 480.0),
          (C, "5.02", "Cable 24 fibras G.652.D de uso exterior", "m", trunk, 2.2),
          (C, "5.03", "Cable 4 fibras (RITU → RTR ZC1)", "m", cab(acom["ZC1"]), 0.9),
          (C, "5.04", "Caja de segregación óptica (en el registro de superficie)", "ud", len(RS), 55.0),
          (C, "5.05", "Cable de acometida 2 fibras G.657.A2", "m", acom_fo, 0.55),
          (C, "5.06", "Roseta óptica 2 SC/APC (PAU FO)", "ud", N_VIV + 1 + 2 + 2, 18.0),
          (C, "5.07", "Empalme por fusión con protector", "ud", 2 * 36, 8.0)]
    C = "6. Varios"
    I += [(C, "6.01", "Medidas, protocolo de pruebas y boletín de instalación", "ud", 1, 650.0),
          (C, "6.02", "Seguridad y salud y gestión de residuos", "ud", 1, 300.0)]
    # numeración correlativa por capítulo
    cnt = {}
    for i, it in enumerate(I):
        n = cnt[it[0]] = cnt.get(it[0], 0) + 1
        I[i] = (it[0], "%s.%02d" % (it[0].split(".")[0], n)) + tuple(it[2:])
    return OrderedDict(trunkN=round(tN, 1), trunkS=round(tS, 1), cable_troncal=trunk, conexion_total=round(conex, 1),
                       cargas_rtv=cargas_rtv, cargas_tba=cargas_tba, tba_salidas=tba_out, items=I)


def comprobaciones():
    """Comprobaciones normativas automáticas (anexo III del RD 346/2011)."""
    out = OrderedDict()
    tramos = OrderedDict()
    ai = arquetas_intermedias()
    for k, pts in PRINCIPAL.items():
        L = plen(pts)
        sub = [v["L_sub"] for v in ai.values() if v["tramo"] == k]
        tramos[k] = {"L": round(L, 2), "max_entre_registros": round(sub[0] if sub else L, 2),
                     "cumple_30m": (sub[0] if sub else L) <= MAX_TRAMO}
    out["principal_30m"] = tramos
    sec = OrderedDict()
    for rs, ps in RS_PAU.items():
        for p in ps:
            tr = tramos_secundaria(rs, p)
            sec["%s-%s" % (rs, p)] = {"L": round(plen(secundaria_path(rs, p)), 2), "tramos": tr,
                                      "cumple": all(c <= 2 and L <= 15.0 for L, c in tr)}
    out["secundaria"] = sec
    out["pau_infra"] = N_PAU_INFRA
    out["tubos_principal"] = "6 (11 a 20 PAU): 1 RTV, 1 pares, 2 coaxiales, 1 fibra, 1 reserva"
    out["tomas_ec"] = OrderedDict((k, OrderedDict((s_, sum(1 for _, sv, _, _ in v if sv == s_))
                                                   for s_ in ("RTV", "CPT", "TBA"))) for k, v in TOMAS_EC.items())
    return out


_CACHE = {}


def main_data():
    if "data" in _CACHE:
        return _CACHE["data"]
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
        riu[planta] = [(e, s_, round(toma_len(planta, r), 2)) for e, s_, _, r in lst]
    t_all = [t for pl in riu.values() for t in pl]
    tubo20_viv = round(sum(t[2] for t in t_all), 1)
    by_srv = OrderedDict()
    for _, s_, L in t_all:
        by_srv.setdefault(s_, [0, 0.0])
        by_srv[s_][0] += 1
        by_srv[s_][1] += L
    riu_ec = OrderedDict((k, [(e, s_, round(toma_ec_len(r), 2)) for e, s_, _, r in v]) for k, v in TOMAS_EC.items())

    S = choose_head()
    rows, taps, margin = rtv_levels(S)

    # fibra: PAU más alejado
    fo_len_km = (dist[far] + 4.0) / 1000.0
    fo_tot = round(0.40 * fo_len_km + 0.30 + 1.00, 2)

    data = OrderedDict(
        datos=dict(N_VIV=N_VIV, N_LOC=N_LOC, N_EC=N_EC, N_PAU=N_PAU, N_PAU_INFRA=N_PAU_INFRA,
                   estancias=ESTANCIAS_VIV, principales=ESTANCIAS_PRINCIPALES),
        cables=calc_cables(), ramales=ramal_needs(),
        distancias=dist, pau_mas_alejado=[far, dist[far]],
        L_externa=round(plen(EXTERNA), 2), L_enlace=round(plen(ENLACE), 2),
        L_enlace_sup=ENLACE_SUP_LEN, L_principal=L_princ, L_principal_total=round(sum(L_princ.values()), 2),
        L_secundaria=L_sec, L_secundaria_total=round(sum(L_sec.values()) + L_zc1, 2), L_zc1=L_zc1,
        L_conexion=OrderedDict((r, round(conexion_len(r), 2)) for r in RS),
        rs_superficie=RS_SUP, arquetas_intermedias=arquetas_intermedias(), registros_paso=registros_paso(),
        riu=riu, riu_ec=riu_ec, tubo20_vivienda=tubo20_viv, tomas_por_servicio=by_srv,
        rtv=dict(S=S, margen=margin, filas=rows, derivadores=taps, limites=LIM,
                 tablas=dict(F=F, RG11=ATT_RG11, RG6=ATT_RG6, REP2=REP2, D2=D2_INS, D4=D4_INS,
                             DIST6=DIST6, DIST2=DIST2, TOMA=TOMA)),
        mediciones=mediciones(),
        fo=dict(longitud_m=round(dist[far] + 4.0, 1), atenuacion_total=fo_tot, limite=1.55),
        comprobaciones=comprobaciones(),
    )
    _CACHE["data"] = data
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
