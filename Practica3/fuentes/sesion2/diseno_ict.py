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

Rev. 2 (02/12/2026), auditoría con el material oficial de la asignatura (Tema 3, plantillas y
Pendiente_por_revisar.txt):
  * Red RTV por duplicado: dos cables hasta cada PAU (anexo I, 3.3 y 4.1.3).
  * Toma de fibra óptica en el salón y 2 BAT dobles (diapositiva «registros de toma» y plantilla de tomas;
    anexo II, 3.5.1).
  * Atenuación de la red TBA en árbol-rama (≤ 36 dB en 86-860 MHz y ≤ 29 dB en 5-65 MHz, anexo II 6.4.2).
  * Niveles FM (40-70 dBµV) y DAB (30-70 dBµV) en la mejor y la peor toma (anexo I, 4.5).
  * Fibra G.657.A2 en toda la red; registro principal óptico por módulos; cajas de segregación de 4 fibras.

Rev. 3 (09/12/2026), segunda revisión del profesor:
  * Cada punto de distribución atiende como máximo a 2 usuarios. RS3 deja de servir a ZC2, que tiene su propio
    punto (RS4) frente al gimnasio; el local LC1 comparte punto con V07 (RS5) y el ramal sur se reagrupa en
    parejas (RS5 LC1-V07, RS6 V08-V09, RS7 V10-V11, RS8 V12-V13), con los RS del sur en las franjas verdes.
  * Cada punto de distribución son dos registros físicos: RSn-I (arqueta enterrada bajo la acera, paso de la
    canalización principal) y RSn-S (registro de superficie con los elementos de distribución).
  * Nueva arqueta de cambio de dirección RCD2 en el arranque del ramal sur (antes la hacía RS8).
  * Red de pares: más de 30 pares -> cables multipares de 25 pares con puntos de distribución (regletas) en los
    RS, es decir, distribución en árbol-rama con pares dedicados a cada usuario (Tema 3, red CP).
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
RCD1 = (2.8, 29.25)               # registro de cambio de dirección (acera norte, bifurcación N/S)
RCD2 = (2.8, 20.75)               # Rev. 3: cambio de dirección del ramal sur tras cruzar el vial interior

# Rev. 3: puntos de distribución (como máximo 2 usuarios cada uno, indicación del profesor).
# (x, y) = arqueta enterrada RSn-I bajo la acera. Norte: medianería de cada pareja y frente de ZC2.
# Sur: franjas verdes de 4 m entre parcelas (x = 22-26, 54-58, 86-90, 118-122), para que cada pareja quede
# a ambos lados del registro.
RS = OrderedDict([
    ("RS1", (40.0, 29.25)), ("RS2", (72.0, 29.25)), ("RS3", (104.0, 29.25)), ("RS4", (125.85, 29.25)),
    ("RS5", (24.0, 20.75)), ("RS6", (56.0, 20.75)), ("RS7", (88.0, 20.75)), ("RS8", (120.0, 20.75)),
])
RS_PAU = OrderedDict([            # usuarios de cada punto de distribución (máximo 2)
    ("RS1", ["V01", "V02"]), ("RS2", ["V03", "V04"]), ("RS3", ["V05", "V06"]), ("RS4", ["ZC2"]),
    ("RS5", ["LC1", "V07"]), ("RS6", ["V08", "V09"]), ("RS7", ["V10", "V11"]), ("RS8", ["V12", "V13"]),
])
MAX_USUARIOS_PD = 2
# Registro secundario superior RSn-S (450x450x150, IP55 IK10) empotrado en un murete de fábrica en el frente de
# parcela; la arqueta enterrada RSn-I queda bajo la acera, enfrente. Se comunican con 4 tubos ø50.
RS_SUP = OrderedDict((k, (x, 30.15 if y > 25 else 19.85)) for k, (x, y) in RS.items())


def rs_inf(rs):
    return rs + "-I"


def rs_sup(rs):
    return rs + "-S"
H_RS_SUP = 0.50                    # base del registro de superficie sobre la rasante (m)
PROF_ARQ = 0.45                    # profundidad del eje de los tubos de conexión (arqueta 400x400x600)


def conexion_len(rs):
    """Tubos ø50 arqueta -> registro de superficie: tramo horizontal + bajada en arqueta + subida."""
    (x0, y0), (x1, y1) = RS[rs], RS_SUP[rs]
    return abs(y1 - y0) + abs(x1 - x0) + PROF_ARQ + H_RS_SUP + 0.15


RAMALES = OrderedDict([("Norte", ["RS1", "RS2", "RS3", "RS4"]),
                       ("Sur", ["RS5", "RS6", "RS7", "RS8"])])
RAMAL_ORIGEN = {"Norte": "RCD1", "Sur": "RCD2"}   # registro del que arranca cada ramal

# canalización principal (trazado por tramos)
PRINCIPAL = OrderedDict([
    ("RITU-RCD1", [RITU_OUT, (5.05, 41.8), (2.8, 41.8), RCD1]),
    ("RCD1-RS1", [RCD1, RS["RS1"]]),
    ("RS1-RS2", [RS["RS1"], RS["RS2"]]),
    ("RS2-RS3", [RS["RS2"], RS["RS3"]]),
    ("RS3-RS4", [RS["RS3"], RS["RS4"]]),
    ("RCD1-RCD2", [RCD1, RCD2]),
    ("RCD2-RS5", [RCD2, RS["RS5"]]),
    ("RS5-RS6", [RS["RS5"], RS["RS6"]]),
    ("RS6-RS7", [RS["RS6"], RS["RS7"]]),
    ("RS7-RS8", [RS["RS7"], RS["RS8"]]),
])
MAX_TRAMO = 30.0                                  # anexo III, 5.8 c): registro cada 30 m


def seg_name(ramal, k):
    """Tramo de canalización principal que llega al k-ésimo RS del ramal."""
    rss = RAMALES[ramal]
    return "%s-%s" % (RAMAL_ORIGEN[ramal] if k == 0 else rss[k - 1], rss[k])


def L_cabeza(ramal):
    """Longitud de canalización principal desde el RITU hasta el registro donde arranca el ramal (m)."""
    return plen(PRINCIPAL["RITU-RCD1"]) + (plen(PRINCIPAL["RCD1-RCD2"]) if ramal == "Sur" else 0.0)


def ramal_de(rs):
    return next(k for k, v in RAMALES.items() if rs in v)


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
        # Rev. 3: desde RS5-S por la franja delantera de la explanada de LC1; arqueta de paso RP-LC1 a mitad de
        # recorrido (tramos ≤ 15 m) y entrada por el muro norte del local hasta su RTR.
        rx, ry = rtr_world("LC1")
        return [(x0, y0), RP_LC1, (rx, y0), (rx, ry)]
    if pau == "ZC2":
        # Rev. 3: RS4-S en el frente de la parcela de ZC2, enfrente del RTR del gimnasio: tramo recto
        rx, ry = rtr_world("ZC2")
        return [(x0, y0), (rx, ry)]
    raise KeyError(pau)


RP_LC1 = (12.0, 19.85)            # arqueta de paso de la secundaria de LC1 (Rev. 3)


def registros_paso():
    """Registros de paso de la canalización secundaria (anexo III, 5.10): uno en la fachada de cada vivienda
    (separa el tramo enterrado, con 2 curvas, del tramo interior hasta el RTR) y una arqueta de paso en el
    recorrido de LC1 (más de 15 m desde RS5-S)."""
    out = OrderedDict()
    for v in HOUSES:
        row, px = HOUSES[v]
        out["RP-" + v] = {"tipo": "Registro de paso tipo A 360×360×120 empotrado en fachada",
                          "pos": to_world(row, px, *ENTRY_LOCAL), "sirve": v}
    out["RP-LC1"] = {"tipo": "Arqueta de paso 400×400×600", "pos": RP_LC1, "sirve": "LC1"}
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
    ramal = ramal_de(rs)
    chain = ["RITU-RCD1"] + (["RCD1-RCD2"] if ramal == "Sur" else [])
    for k, r in enumerate(RAMALES[ramal]):
        chain.append(seg_name(ramal, k))
        if r == rs:
            break
    L = sum(plen(PRINCIPAL[c]) for c in chain) + conexion_len(rs) + plen(secundaria_path(rs, pau))
    return L, chain + ["%s-%s (secundaria)" % (rs, pau)]


# ------------------------------------------------------------ red interior de usuario
# Registros de toma de la vivienda tipo (coordenadas locales de la vivienda).
# servicio: RTV, CPT (BAT RJ45 simple), CPD (BAT RJ45 doble, 2 conectores), TBA (coaxial),
# FO (toma de fibra óptica, Rev. 2) y CFG (registro configurable)
# ruta: polilínea desde el RTR (las de P1 arrancan en la subida junto al RTR)
TOMAS = {
    "PB": [
        ("Salón-comedor", "RTV", (4.86, 6.05), [(5.14, 3.0), (4.95, 3.0), (4.95, 6.05)]),
        ("Salón-comedor", "TBA", (4.86, 6.45), [(5.14, 3.0), (4.89, 3.0), (4.89, 6.45)]),
        ("Salón-comedor", "CPD", (4.86, 5.65), [(5.14, 3.0), (5.01, 3.0), (5.01, 5.65)]),
        ("Salón-comedor", "FO", (4.86, 5.25), [(5.14, 3.0), (5.07, 3.0), (5.07, 5.25)]),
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
        ("Dormitorio 1", "CPD", (4.86, 5.65), [(5.14, 3.0), (5.01, 3.0), (5.01, 5.65)]),
        ("Dormitorio 1", "CPT", (1.30, 3.22), [(5.14, 3.0), (5.0, 3.14), (1.30, 3.14)]),
        ("Dormitorio 2", "RTV", (4.86, 1.25), [(5.14, 3.0), (4.95, 3.0), (4.95, 1.25)]),
        ("Dormitorio 2", "CPT", (4.86, 0.85), [(5.14, 3.0), (5.01, 3.0), (5.01, 0.85)]),
        ("Dormitorio 3", "RTV", (7.44, 4.25), [(5.14, 3.0), (5.14, 2.70), (7.25, 2.70), (7.25, 4.25)]),
        ("Dormitorio 3", "CPT", (7.44, 4.65), [(5.14, 3.0), (5.20, 2.64), (7.31, 2.64), (7.31, 4.65)]),
    ],
}
H_TOMA, H_RTR, H_FLOOR = 0.30, 1.80, 3.0   # alturas: toma, centro RTR, entre plantas
CONECT = {"CPT": 1, "CPD": 2}               # conectores RJ45 por registro (BAT simple / doble)


def n_rj45(lst):
    return sum(CONECT.get(sv, 0) for _, sv, _, _ in lst)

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
LIM = {"TDT": (47.0, 70.0), "SAT": (47.0, 77.0), "FM": (40.0, 70.0), "DAB": (30.0, 70.0)}
# Rev. 2: FM (100 MHz) y DAB (200 MHz). Hipótesis de cálculo coherentes con la tabla anterior; los
# elementos pasivos se toman con las pérdidas de 470 MHz (caso conservador).
F_LO = [100, 200]
LO = dict(RG11=[3.0, 4.5], RG6=[5.0, 7.0], REP2=[4.0, 4.0], REP4=[8.0, 8.0], D2=[1.5, 1.5], D4=[2.0, 2.0],
          DIST6=[10.5, 10.5], DIST2=[4.0, 4.0], TOMA=[1.0, 1.0])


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


def int_tomas(p):
    """[(longitud interior RTV en m, nombre de la toma)] de cada usuario."""
    if p in HOUSES:
        return [(toma_len(pl, r), "%s (%s)" % (e, pl)) for pl, lst in TOMAS.items() for e, sv, _, r in lst
                if sv == "RTV"]
    if p in TOMAS_EC:
        return [(toma_ec_len(r), e) for e, sv, _, r in TOMAS_EC[p] if sv == "RTV"]
    return [(LC1_TOMA_FUTURA[0], "toma futura cercana (hipótesis)"),
            (LC1_TOMA_FUTURA[1], "toma futura lejana (hipótesis)")]


def int_range(p):
    """(mínimo, máximo) de cable interior RTV (m) entre el PAU y las tomas de cada usuario."""
    L = [t[0] for t in int_tomas(p)]
    return min(L), max(L)


def toma_names(p):
    t = sorted(int_tomas(p))
    return t[0][1], t[-1][1]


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
    for tag, v, d, nm in zip(("mejor", "peor"), best[2], (dmin, dmax), toma_names("ZC1")):
        rows.append(["ZC1", "RITU", tag, round(L, 1), round(d, 1)] + [round(x, 1) for x in v] + [nm])
    for ramal, rss in RAMALES.items():
        acc = list(REP2) if ramal == "Sur" else [REP2[i] + D2_INS[i] for i in range(4)]
        for k, rs in enumerate(rss):
            seg = seg_name(ramal, k)
            Ltr = plen(PRINCIPAL[seg]) + (L_cabeza(ramal) if k == 0 else 0.0) + 1.5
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
                for tag, d, nm in zip(("mejor", "peor"), int_range(p), toma_names(p)):
                    v = _lv(S, _loss2(acc, tl, La, d, dist))
                    rows.append([p, rs, tag, round(La, 1), round(d, 1)] + [round(x, 1) for x in v] + [nm])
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


def rtv_low(taps, S_lo):
    """Niveles FM (100 MHz) y DAB (200 MHz) con los mismos elementos elegidos para TDT/SAT.
    Devuelve [(pau, registro, 'mejor'/'peor', nivel FM, nivel DAB)] en el mismo orden que rtv_levels."""
    out = []
    LOss = lambda acc, tl, La, d, dist: [acc[i] + tl[i] + LO["RG6"][i] * (La + d) / 100.0 + LO[dist][i] +
                                         LO["TOMA"][i] for i in range(2)]
    L = plen(ZC1_PATH) + 2.0
    t = taps["RITU"]["tap"]
    for tag, d in zip(("mejor", "peor"), int_range("ZC1")):
        loss = LOss(LO["REP2"], [t, t], L, d, "DIST2")
        out.append(("ZC1", "RITU", tag) + tuple(S_lo[i] - loss[i] for i in range(2)))
    for ramal, rss in RAMALES.items():
        acc = list(LO["REP2"]) if ramal == "Sur" else [LO["REP2"][i] + LO["D2"][i] for i in range(2)]
        for k, rs in enumerate(rss):
            seg = seg_name(ramal, k)
            Ltr = plen(PRINCIPAL[seg]) + (L_cabeza(ramal) if k == 0 else 0.0) + 1.5 + 2 * conexion_len(rs)
            acc = [acc[i] + LO["RG11"][i] * Ltr / 100.0 for i in range(2)]
            ts = taps[rs]
            four = ts["salidas"] == 4
            tl = (LO["REP4"] if four else LO["REP2"]) if ts["elemento"] == "repartidor" else [ts["tap"]] * 2
            for p in ts["paus"]:
                La = plen(secundaria_path(rs, p)) + 2.0
                dist = "DIST6" if p in HOUSES else "DIST2"
                for tag, d in zip(("mejor", "peor"), int_range(p)):
                    loss = LOss(acc, tl, La, d, dist)
                    out.append((p, rs, tag) + tuple(S_lo[i] - loss[i] for i in range(2)))
            acc = [acc[i] + (LO["D4"] if four else LO["D2"])[i] for i in range(2)]
    return out


def choose_head_low(taps):
    """Niveles de salida FM y DAB que centran todas las tomas en sus márgenes (40-70 y 30-70 dBµV)."""
    best = None
    for sf in range(70, 112):
        for sd in range(60, 112):
            lv = rtv_low(taps, [sf, sd])
            m = min(min(r[3] - 40, 70 - r[3], r[4] - 30, 70 - r[4]) for r in lv)
            if best is None or m > best[0] + 1e-9:
                best = (m, [sf, sd])
    return best[1], round(best[0], 1)


# ------------------------------------------------------------ red CC-TBA: atenuación (Rev. 2)
# Árbol-rama (más de 10 PAU en unifamiliares, anexo II 4.3.1). Límite: 36 dB en 86-860 MHz y 29 dB en
# 5-65 MHz entre el registro principal coaxial y el PAU (anexo II 6.4.2). Hipótesis de cálculo coherentes
# con la tabla RTV; repartidores y distribuidor del PAU con las pérdidas del material docente (2 s. 4 dB).
F_TBA = [5, 65, 86, 860]
TBA = dict(RG11=[0.6, 2.1, 2.4, 9.5], RG6=[1.3, 3.5, 4.0, 15.0], D2=[1.0, 1.0, 1.5, 1.5], D4=[1.5, 1.5, 2.0, 2.0],
           REP2=[4.0] * 4, REP4=[8.0] * 4, PAU=[4.0] * 4)
TBA_LIM = {"retorno": 29.0, "directo": 36.0}


def tba_atten():
    """Atenuación de las redes de distribución y dispersión (anexo II 6.4): desde el registro principal coaxial
    del RITU hasta la entrada del PAU de cada usuario, por PAU y banda. El distribuidor del PAU pertenece a la
    red interior y no se suma (su pérdida, 4 dB, se indica aparte)."""
    def tl_for(kind, tap, four):
        return (TBA["REP4"] if four else TBA["REP2"]) if kind == "repartidor" else [tap] * 4

    def ramal(rss, acc0, choose):
        res, acc, taps = OrderedDict(), list(acc0), OrderedDict()
        for k, rs in enumerate(rss):
            seg = seg_name(ramal_de(rs), k)
            Ltr = plen(PRINCIPAL[seg]) + (L_cabeza(ramal_de(rs)) if k == 0 else 0.0) + 1.5 + 2 * conexion_len(rs)
            acc = [acc[i] + TBA["RG11"][i] * Ltr / 100.0 for i in range(4)]
            n_acom = sum(needs(p)[1] for p in RS_PAU[rs])
            four = n_acom > 2
            final = k == len(rss) - 1
            kind, tap = choose(rs, acc, four, final)
            taps[rs] = {"elemento": kind, "tap": tap, "salidas": 4 if four else 2, "acometidas": n_acom,
                        "cargas": (4 if four else 2) - n_acom}
            tl = tl_for(kind, tap, four)
            for p in RS_PAU[rs]:
                La = plen(secundaria_path(rs, p)) + 2.0
                res[p] = [acc[i] + tl[i] + TBA["RG6"][i] * La / 100.0 for i in range(4)]
            acc = [acc[i] + (TBA["D4"] if four else TBA["D2"])[i] for i in range(4)]
        return res, taps

    accN = [TBA["REP2"][i] + TBA["D2"][i] for i in range(4)]      # repartidor N/S + paso del derivador de ZC1
    accS = list(TBA["REP2"])
    # 1) referencia: todo con la mínima derivación y repartidor final -> PAU más desfavorable
    ref = {}
    for rss, acc0 in ((RAMALES["Norte"], accN), (RAMALES["Sur"], accS)):
        r, _ = ramal(rss, acc0, lambda rs, acc, four, final: ("repartidor", None) if final else ("derivador", TAPS[0]))
        ref.update(r)
    target = max(v[3] for v in ref.values())

    # 2) en cada RS, la mayor derivación que no supere el PAU más desfavorable a 860 MHz (ecualización) ni el
    #    límite del camino de retorno (29 dB en 5-65 MHz)
    def ok_tap(acc, t, Ls):
        a = [max(acc[i] + t + TBA["RG6"][i] * L / 100.0 for L in Ls) for i in range(4)]
        return a[3] <= target + 1e-9 and max(a[0], a[1]) <= TBA_LIM["retorno"] and max(a[2], a[3]) <= TBA_LIM["directo"]

    def choose(rs, acc, four, final):
        if final:
            return "repartidor", None
        Ls = [plen(secundaria_path(rs, p)) + 2.0 for p in RS_PAU[rs]]
        best = TAPS[0]
        for t in TAPS:
            if ok_tap(acc, t, Ls):
                best = t
        return "derivador", best
    res, taps = OrderedDict(), OrderedDict()
    for rss, acc0 in ((RAMALES["Norte"], accN), (RAMALES["Sur"], accS)):
        r, t = ramal(rss, acc0, choose)
        res.update(r)
        taps.update(t)
    # ZC1: derivador de 2 salidas en el RITU, cabeza del ramal Norte (las dos salidas a ZC1)
    Lz = plen(ZC1_PATH) + 2.0
    tz = TAPS[0]
    for t in TAPS:
        if ok_tap(TBA["REP2"], t, [Lz]):
            tz = t
    res["ZC1"] = [TBA["REP2"][i] + tz + TBA["RG6"][i] * Lz / 100.0 for i in range(4)]
    taps = OrderedDict([("RITU", {"elemento": "derivador", "tap": tz, "salidas": 2, "acometidas": 2, "cargas": 0})]
                       + list(taps.items()))
    rows = [[p] + [round(v, 1) for v in a] for p, a in res.items()]
    mx_ret = max(max(a[0], a[1]) for a in res.values())
    mx_dir = max(max(a[2], a[3]) for a in res.values())
    return OrderedDict(filas=rows, elementos=taps, max_retorno=round(mx_ret, 1), max_directo=round(mx_dir, 1),
                       cumple=mx_ret <= TBA_LIM["retorno"] and mx_dir <= TBA_LIM["directo"], F=F_TBA, tablas=TBA)


# ------------------------------------------------------------ fibra óptica: registro principal y cajas (Rev. 2)
MODULOS_FO = [8, 16, 32, 48]


def modulos(n):
    """Combinación de módulos de 8/16/32/48 conectores con capacidad >= n (mínimo sobrante)."""
    best = None
    for a in range(0, 4):
        for b in range(0, 3):
            for c in range(0, 3):
                for d in range(0, 4):
                    cap = 48 * a + 32 * b + 16 * c + 8 * d
                    if cap >= n and (best is None or (cap, a + b + c + d) < (best[0], best[1])):
                        best = (cap, a + b + c + d, [48] * a + [32] * b + [16] * c + [8] * d)
    return best[2], best[0]


def fo_registro():
    salida = 24 + 24 + 4                           # fibras de la red de distribución terminadas en SC/APC
    m_out, c_out = modulos(salida)
    m_in, c_in = modulos(2 * salida)
    cajas = OrderedDict((rs, math.ceil(sum(needs(p)[2] for p in ps) / 4.0)) for rs, ps in RS_PAU.items())
    return OrderedDict(salida=salida, mod_salida=m_out, cap_salida=c_out, entrada=2 * salida, mod_entrada=m_in,
                       cap_entrada=c_in, cajas=cajas, n_cajas=sum(cajas.values()))


# ------------------------------------------------------------ fibra óptica: balance
FO_BUDGET = OrderedDict([("Atenuación fibra (0,40 dB/km)", None), ("Empalmes por fusión (3 x 0,10 dB)", 0.30),
                         ("Conectores SC/APC (2 x 0,50 dB)", 1.00)])


# ------------------------------------------------------------ red de pares: criterio de los 30 pares (Rev. 3)
UMBRAL_PARES = 30     # Tema 3 (red CP): con menos de 30 pares, estrella con cables de 1 o 2 pares desde el
                      # registro principal; si no, cables normalizados de 25, 50, 75 o 100 pares.


def regletas_rs():
    """Regleta del punto de distribución de pares de cada RSn-S: 5 pares si basta, si no 10 pares."""
    return OrderedDict((rs, 5 if sum(needs(p)[0] for p in ps) < 5 else 10) for rs, ps in RS_PAU.items())


def cp_topologia():
    c = calc_cables()["CP_pares"]
    multipar = c[2] >= UMBRAL_PARES
    return OrderedDict(
        pares_demandados=c[0], pares_con_reserva=c[2], umbral=UMBRAL_PARES, multipar=multipar,
        topologia=("árbol-rama: un cable multipar de 25 pares por ramal con puntos de distribución (regletas) en "
                   "cada RSn-S; cada usuario tiene sus pares propios" if multipar else
                   "estrella: cables de 1 o 2 pares desde el registro principal"),
        regletas_rs=regletas_rs())


def puntos_distribucion():
    """Resumen de cada punto de distribución: usuarios, registros físicos y elementos alojados en RSn-S."""
    _, taps, _ = rtv_levels(choose_head())
    te = tba_atten()["elementos"]
    cajas = fo_registro()["cajas"]
    reg = regletas_rs()
    out = OrderedDict()
    for rs, ps in RS_PAU.items():
        t = taps[rs]
        rtv = ("2 × repartidor %d s." % t["salidas"]) if t["elemento"] == "repartidor" else \
            ("2 × derivador %d s. %d dB" % (t["salidas"], t["tap"]))
        e = te[rs]
        tba = ("repartidor %d s." % e["salidas"]) if e["elemento"] == "repartidor" else \
            ("derivador %d s. %d dB" % (e["salidas"], e["tap"]))
        out[rs] = OrderedDict(ramal=ramal_de(rs), usuarios=ps, inferior=rs_inf(rs), superior=rs_sup(rs),
                              pos_inferior=RS[rs], pos_superior=RS_SUP[rs], conexion_m=round(conexion_len(rs), 2),
                              rtv=rtv, tba=tba, pares="regleta %d pares (%d en uso)" % (
                                  reg[rs], sum(needs(p)[0] for p in ps)),
                              fo="%d caja(s) de segregación de 4 fibras (%d en uso)" % (
                                  cajas[rs], sum(needs(p)[2] for p in ps)))
    return out


# ------------------------------------------------------------ mediciones y presupuesto
def cab(L, extra=3.0):
    """Longitud de cable a pedir: recorrido + 10 % + coca en extremos (m, redondeo al metro)."""
    return math.ceil(L * 1.10 + extra)


def mediciones():
    conex = sum(conexion_len(r) for r in RS)            # tubos ø50 arqueta -> registro de superficie
    ramal_conex = {ram: sum(2 * conexion_len(r) for r in rss) for ram, rss in RAMALES.items()}
    tN = L_cabeza("Norte") + sum(plen(PRINCIPAL[seg_name("Norte", k)]) for k in range(len(RAMALES["Norte"])))
    tS = L_cabeza("Sur") + sum(plen(PRINCIPAL[seg_name("Sur", k)]) for k in range(len(RAMALES["Sur"])))
    # troncal (un cable por ramal): zanja + subida/bajada en cada registro de superficie + coca de 1,5 m por registro
    trunk = (cab(tN + ramal_conex["Norte"], 3 + 1.5 * len(RAMALES["Norte"]))
             + cab(tS + ramal_conex["Sur"], 3 + 1.5 * len(RAMALES["Sur"])))
    acom = {}
    for rs, ps in RS_PAU.items():
        for p in ps:
            acom[p] = plen(secundaria_path(rs, p)) + H_RS_SUP + 0.6       # + bajada del registro a la zanja
    acom["ZC1"] = plen(ZC1_PATH)
    srvs = ("RTV", "CPT", "CPD", "TBA", "FO", "CFG")
    n_t = {s_: sum(1 for lst in TOMAS.values() for _, sv, _, _ in lst if sv == s_) for s_ in srvs}
    n_ec = {s_: sum(1 for lst in TOMAS_EC.values() for _, sv, _, _ in lst if sv == s_) for s_ in srvs}
    rj_viv = sum(n_rj45(lst) for lst in TOMAS.values())                    # conectores RJ45 por vivienda
    rj_ec = sum(n_rj45(lst) for lst in TOMAS_EC.values())

    def int_cable(srv, w=1):
        viv = N_VIV * sum(math.ceil(toma_len(pl, r) * 1.1 + 0.5) * w for pl, lst in TOMAS.items()
                          for _, sv, _, r in lst if sv == srv)
        ec = sum(math.ceil(toma_ec_len(r) * 1.1 + 0.5) * w for lst in TOMAS_EC.values() for _, sv, _, r in lst
                 if sv == srv)
        return viv + ec
    viv = list(HOUSES)
    users = viv + ["LC1", "ZC1", "ZC2"]
    # Rev. 2: red RTV por duplicado -> dos acometidas RG-6 por PAU
    rg6_rtv = 2 * sum(cab(acom[p]) for p in users) + int_cable("RTV")
    rg6_tba = sum(cab(acom[p]) * needs(p)[1] for p in users) + int_cable("TBA")
    utp = int_cable("CPT") + int_cable("CPD", 2)                          # un cable por conector
    fo_int = int_cable("FO")
    acom_cp = sum(cab(acom[p]) * (2 if p == "LC1" else 1) for p in users)
    acom_fo = sum(cab(acom[p]) * (1 if p in HOUSES or p == "LC1" else 2) for p in viv + ["LC1", "ZC2"])
    tubo20 = round(N_VIV * sum(toma_len(pl, r) for pl, lst in TOMAS.items() for _, _, _, r in lst)
                   + sum(toma_ec_len(r) for lst in TOMAS_EC.values() for _, _, _, r in lst), 1)
    n_reg_toma = N_VIV * sum(n_t.values()) + sum(n_ec.values())
    n_ai = len(arquetas_intermedias())
    # derivadores y cargas RTV a partir del cálculo de niveles (por cada uno de los dos cables)
    _, taps, _ = rtv_levels(choose_head())
    d2 = 2 * sum(1 for v in taps.values() if v["salidas"] == 2 and v["elemento"] == "derivador")
    d4 = 2 * sum(1 for v in taps.values() if v["salidas"] == 4 and v["elemento"] == "derivador")
    r2 = 2 * sum(1 for v in taps.values() if v["salidas"] == 2 and v["elemento"] == "repartidor")
    r4 = 2 * sum(1 for v in taps.values() if v["salidas"] == 4 and v["elemento"] == "repartidor")
    cargas_rtv = 2 * (sum(v["cargas"] for v in taps.values()) + sum(
        1 for v in taps.values() if v["final"] and v["elemento"] == "derivador"))
    tba = tba_atten()
    tel = tba["elementos"]
    t_d2 = sum(1 for v in tel.values() if v["elemento"] == "derivador" and v["salidas"] == 2)
    t_r2 = sum(1 for v in tel.values() if v["elemento"] == "repartidor" and v["salidas"] == 2)
    t_r4 = sum(1 for v in tel.values() if v["elemento"] == "repartidor" and v["salidas"] == 4)
    cargas_tba = sum(v["cargas"] for v in tel.values())
    fo = fo_registro()
    I = []   # (capítulo, código, descripción, unidad, cantidad, precio unitario orientativo €)
    C = "1. Canalizaciones, recintos y registros"
    I += [(C, "", "Arqueta de entrada 400×400×600 mm con tapa y marco", "ud", 1, 210.0),
          (C, "", "Canalización externa y de enlace inferior 4 tubos ø63 (zanja, prisma de hormigón, guías)",
           "m", round(plen(EXTERNA) + plen(ENLACE), 1), 42.0),
          (C, "", "Registro de enlace: arqueta 400×400×600 mm con tapa", "ud", 1, 120.0),
          (C, "", "Canalización de enlace superior 2 tubos ø40 + pasamuros de cubierta", "m", ENLACE_SUP_LEN, 14.0),
          (C, "", "RITU: armario 2000×1500×500 equipado (cuadro de protección, alumbrado y emergencia, "
                  "bases, bandejas, anillo de tierra)", "ud", 1, 1850.0),
          (C, "", "Canalización principal 6 tubos ø50 en acera (zanja, prisma de hormigón, guías, reposición)",
           "m", round(sum(plen(v) for v in PRINCIPAL.values()), 1), 58.0),
          (C, "", "Arqueta enterrada 400×400×600 mm con tapa B125 (RCD1, RCD2, RS1-I a RS8-I y %d intermedias)"
                  % n_ai, "ud", 2 + len(RS) + n_ai, 150.0),
          (C, "", "Registro secundario superior 450×450×150 mm IP55 IK10 con cerradura (RS1-S a RS8-S), "
                  "empotrado en murete de fábrica", "ud", len(RS), 185.0),
          (C, "", "Conexión arqueta–registro de superficie 4 tubos ø50 (en murete y zanja)", "m", round(conex, 1), 30.0),
          (C, "", "Registro de paso tipo A 360×360×120 mm en fachada (entrada de la secundaria)", "ud",
           sum(1 for v in registros_paso().values() if "tipo A" in v["tipo"]), 25.0),
          (C, "", "Arqueta de paso 400×400×600 mm en canalización secundaria (RP-LC1)", "ud",
           sum(1 for v in registros_paso().values() if "Arqueta" in v["tipo"]), 150.0),
          (C, "", "Canalización secundaria 4 tubos ø25 (zanja, tubos y guías)", "m",
           round(sum(plen(secundaria_path(r, p)) for r, ps in RS_PAU.items() for p in ps) + plen(ZC1_PATH), 1), 24.0),
          (C, "", "RTR 500×600×80 mm empotrado con 2 bases de enchufe (13 viv., LC1, ZC1, ZC2)", "ud", N_VIV + 3, 95.0),
          (C, "", "Tubo corrugado ø20 empotrado con hilo guía (red interior)", "m", tubo20, 2.6),
          (C, "", "Registro de toma universal 64×64×42 mm", "ud", n_reg_toma, 3.5)]
    C = "2. Red de radiodifusión y televisión (RTV)"
    I += [(C, "", "Mástil 3 m (viento 130 km/h) con garras, anclajes y conductor de tierra de 25 mm²", "ud", 1, 145.0),
          (C, "", "Antena UHF canales 21–48 (filtro LTE/5G)", "ud", 1, 75.0),
          (C, "", "Antena FM omnidireccional", "ud", 1, 35.0),
          (C, "", "Antena DAB+ (banda III)", "ud", 1, 40.0),
          (C, "", "Soporte y anclaje para antena parabólica (previsión SAT)", "ud", 2, 35.0),
          (C, "", "Amplificadores monocanal UHF/FM/DAB programables con fuente de alimentación", "ud", 1, 520.0),
          (C, "", "Amplificador FI-SAT con pendiente ajustable", "ud", 1, 140.0),
          (C, "", "Mezclador 3 entradas (TER, SAT 1, SAT 2) y 2 salidas (red duplicada)", "ud", 1, 45.0),
          (C, "", "Repartidor 2 salidas 5–2400 MHz (RITU: 1 por cable; final de ramal)", "ud", 2 + r2, 9.0)]
    if r4:
        I += [(C, "", "Repartidor 4 salidas 5–2400 MHz (final de ramal, 1 por cable)", "ud", r4, 14.0)]
    I += [(C, "", "Derivador 2 salidas 5–2400 MHz (RITU y RS, 1 por cable)", "ud", d2, 16.0)]
    if d4:
        I += [(C, "", "Derivador 4 salidas 5–2400 MHz", "ud", d4, 20.0)]
    I += [(C, "", "Cable coaxial RG-11 de exterior (2 troncales por ramal)", "m", 2 * trunk, 2.4),
          (C, "", "Cable coaxial RG-6 (2 acometidas por PAU y red interior)", "m", rg6_rtv, 0.95),
          (C, "", "PAU RTV: distribuidor de 2 entradas y 6 salidas (viviendas)", "ud", N_VIV, 18.0),
          (C, "", "PAU RTV: distribuidor de 2 entradas y 2 salidas (LC1, ZC1, ZC2)", "ud", 3, 12.0),
          (C, "", "Toma BAT RTV (R-TV-SAT)", "ud", N_VIV * n_t["RTV"] + n_ec["RTV"], 7.5),
          (C, "", "Carga 75 Ω", "ud", cargas_rtv, 1.5)]
    C = "3. Red de cables de pares (CP)"
    I += [(C, "", "Regleta de salida de 10 pares (RITU)", "ud", 6, 12.0),
          (C, "", "Cable multipar 25 pares de uso exterior", "m", trunk, 3.8),
          (C, "", "Regleta de 5 pares (punto de distribución en RSn-S, hasta 4 pares)", "ud",
           sum(1 for v in regletas_rs().values() if v == 5), 22.0),
          (C, "", "Regleta de 10 pares (punto de distribución en RS5-S: LC1 + V07, 5 pares)", "ud",
           sum(1 for v in regletas_rs().values() if v == 10), 30.0),
          (C, "", "Cable de acometida de 2 pares de uso exterior", "m", acom_cp, 0.6),
          (C, "", "Punto de terminación de red (PTR)", "ud", N_VIV + 3, 9.0),
          (C, "", "Multiplexor pasivo con %d salidas RJ45 como mínimo (viviendas)" % rj_viv, "ud", N_VIV, 45.0),
          (C, "", "Cable U/UTP cat. 6 LSFH (red interior, 1 por conector)", "m", utp, 0.75),
          (C, "", "BAT RJ45 cat. 6 simple", "ud", N_VIV * n_t["CPT"] + n_ec["CPT"], 8.0),
          (C, "", "BAT RJ45 cat. 6 doble", "ud", N_VIV * n_t["CPD"] + n_ec["CPD"], 11.0)]
    C = "4. Red de cables coaxiales (CC - TBA)"
    I += [(C, "", "Repartidor 2 salidas 5–1000 MHz con retorno (RITU, ramales N/S)", "ud", 1, 9.0),
          (C, "", "Derivador TBA 2 salidas 5–1000 MHz con retorno (RITU-ZC1 y RS)", "ud", t_d2, 16.0)]
    if t_r2:
        I += [(C, "", "Repartidor TBA 2 salidas (final de ramal)", "ud", t_r2, 9.0)]
    if t_r4:
        I += [(C, "", "Repartidor TBA 4 salidas (final de ramal)", "ud", t_r4, 14.0)]
    I += [(C, "", "Cable coaxial RG-11 de exterior (troncales)", "m", trunk, 2.4),
          (C, "", "Cable coaxial RG-6 (acometidas y red interior)", "m", rg6_tba, 0.95),
          (C, "", "PAU coaxial con distribuidor 2 salidas (viviendas)", "ud", N_VIV, 12.0),
          (C, "", "PAU coaxial (LC1, ZC1 ×2, ZC2 ×2)", "ud", 5, 6.0),
          (C, "", "Toma TBA coaxial", "ud", N_VIV * n_t["TBA"] + n_ec["TBA"], 7.5),
          (C, "", "Carga 75 Ω", "ud", cargas_tba, 1.5)]
    C = "5. Red de fibra óptica (FO)"
    I += [(C, "", "Registro principal óptico: salida %s conectores SC/APC (%d usados), zona propiedad" % (
              " + ".join(map(str, fo["mod_salida"])), fo["salida"]), "ud", 1, 420.0),
          (C, "", "Registro principal óptico: entrada %s conectores SC/APC (2 × salida), zona operador" % (
              " + ".join(map(str, fo["mod_entrada"]))), "ud", 1, 380.0),
          (C, "", "Cable 24 fibras monomodo G.657.A2 de uso exterior", "m", trunk, 2.4),
          (C, "", "Cable 4 fibras G.657.A2 (RITU → RTR ZC1)", "m", cab(acom["ZC1"]), 0.9),
          (C, "", "Caja de segregación óptica de 4 fibras (en el registro de superficie)", "ud", fo["n_cajas"], 55.0),
          (C, "", "Cable de acometida 2 fibras G.657.A2", "m", acom_fo, 0.55),
          (C, "", "Roseta óptica 2 SC/APC (PAU FO)", "ud", N_VIV + 1 + 2 + 2, 18.0),
          (C, "", "Toma de fibra óptica SC/APC en el salón (registro de toma FO)", "ud", N_VIV * n_t["FO"], 16.0),
          (C, "", "Cable de fibra G.657.A2 de interior (roseta del RTR → toma FO)", "m", fo_int, 0.6),
          (C, "", "Empalme por fusión con protector", "ud", 2 * 36, 8.0)]
    C = "6. Varios"
    I += [(C, "", "Medidas, protocolo de pruebas y boletín de instalación", "ud", 1, 650.0),
          (C, "", "Seguridad y salud y gestión de residuos", "ud", 1, 300.0)]
    # numeración correlativa por capítulo
    cnt = {}
    for i, it in enumerate(I):
        n = cnt[it[0]] = cnt.get(it[0], 0) + 1
        I[i] = (it[0], "%s.%02d" % (it[0].split(".")[0], n)) + tuple(it[2:])
    return OrderedDict(trunkN=round(tN, 1), trunkS=round(tS, 1), cable_troncal=trunk, conexion_total=round(conex, 1),
                       cargas_rtv=cargas_rtv, cargas_tba=cargas_tba, rj45_vivienda=rj_viv, rj45_ec=rj_ec,
                       acometidas_rtv=2 * len(users), items=I)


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
    out["usuarios_por_punto"] = OrderedDict((rs, len(ps)) for rs, ps in RS_PAU.items())
    out["max_usuarios_por_punto"] = max(len(ps) for ps in RS_PAU.values())
    out["cumple_max_2_usuarios"] = out["max_usuarios_por_punto"] <= MAX_USUARIOS_PD
    out["pau_infra"] = N_PAU_INFRA
    out["tubos_principal"] = "6 (11 a 20 PAU): 1 RTV, 1 pares, 2 coaxiales, 1 fibra, 1 reserva"
    out["tomas_ec"] = OrderedDict((k, OrderedDict((s_, sum(1 for _, sv, _, _ in v if sv == s_))
                                                   for s_ in ("RTV", "CPT", "TBA"))) for k, v in TOMAS_EC.items())
    tb = tba_atten()
    out["tba"] = {"max_directo": tb["max_directo"], "max_retorno": tb["max_retorno"], "cumple": tb["cumple"]}
    # dotación de la vivienda frente a la plantilla del profesor y al anexo III 5.13 / anexo II 3.5.1
    allt = [t for lst in TOMAS.values() for t in lst]
    cnt = lambda *k: sum(1 for t in allt if t[1] in k)
    out["vivienda"] = OrderedDict(registros_CPT=cnt("CPT", "CPD"), BAT_dobles=cnt("CPD"),
                                  conectores_RJ45=sum(n_rj45(l) for l in TOMAS.values()), TBA=cnt("TBA"),
                                  RTV=cnt("RTV"), configurable=cnt("CFG"), FO=cnt("FO"), total_registros=len(allt))
    pb = TOMAS["PB"]
    fo_xy = [t[2] for t in pb if t[1] == "FO"][0]
    cpd_xy = [t[2] for t in pb if t[1] == "CPD"][0]
    out["vivienda"]["dist_FO_BATdoble_m"] = round(math.dist(fo_xy, cpd_xy), 2)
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
    S_lo, margin_lo = choose_head_low(taps)
    low = rtv_low(taps, S_lo)
    for r, l in zip(rows, low):            # FM y DAB al final de cada fila (mismo orden)
        assert r[0] == l[0] and r[2] == l[2]
        r[-1:-1] = [round(l[3], 1), round(l[4], 1)]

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
        rtv=dict(S=S, margen=margin, filas=rows, derivadores=taps, limites=LIM, S_lo=S_lo, margen_lo=margin_lo,
                 tablas_lo=LO,
                 columnas=["PAU", "registro", "toma", "acometida_m", "interior_m", "470", "694", "950", "2150",
                           "FM_100", "DAB_200", "nombre_toma"],
                 tablas=dict(F=F, RG11=ATT_RG11, RG6=ATT_RG6, REP2=REP2, D2=D2_INS, D4=D4_INS,
                             DIST6=DIST6, DIST2=DIST2, TOMA=TOMA)),
        mediciones=mediciones(),
        fo=dict(longitud_m=round(dist[far] + 4.0, 1), atenuacion_total=fo_tot, limite=1.55, registro=fo_registro()),
        tba=tba_atten(),
        comprobaciones=comprobaciones(),
        puntos_distribucion=puntos_distribucion(),
        cp=cp_topologia(),
        registros_cambio_direccion=OrderedDict([("RCD1", RCD1), ("RCD2", RCD2)]),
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
