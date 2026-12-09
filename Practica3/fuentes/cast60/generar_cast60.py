# -*- coding: utf-8 -*-
"""
Material de la simulación RTV con CAST60 (Televés Cast60 v3.4.1.0, demo), a partir de Calculos/diseno_ict.json.

  Sesion3/CAST60/Guia_Configuracion/Guia_Configuracion_CAST60.pdf  guía pantalla a pantalla con los valores exactos
  Sesion3/CAST60/Guia_Configuracion/Guia_Configuracion_CAST60.md   versión editable
  Sesion3/CAST60/Guia_Configuracion/Valores_CAST60.xlsx            tabla de valores y equivalencias (editable)
  Sesion3/CAST60/Resultados/Referencia_Calculo_Teorico.csv         cálculo propio para comparar (NO es CAST60)
  Sesion3/CAST60/Resultados/Registro_Resultados_CAST60.xlsx        plantilla vacía para anotar lo que muestre CAST60
  Sesion3/CAST60/Resultados/estado_cast60.json                     estado de la simulación (lo leen los demás scripts)

Este script no simula nada ni escribe resultados de CAST60: solo prepara la entrada y la referencia teórica.
Uso (desde Practica3): python fuentes/cast60/generar_cast60.py
"""
import csv
import json
import subprocess
import tempfile
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "Sesion3" / "CAST60"
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
FECHA = "09/12/2026"
d = json.loads((ROOT / "Calculos" / "diseno_ict.json").read_text(encoding="utf-8"))
LP, LS, LCX = d["L_principal"], d["L_secundaria"], d["L_conexion"]
RTV = d["rtv"]
COCA = 1.5          # coca de reserva por registro (igual que en diseno_ict.rtv_levels)
SUBIDA = 2.0        # subida del registro de superficie a la acometida (diseno_ict.rtv_levels: + 2,0 m)


def f(v, n=2):
    return ("%.*f" % (n, v)).replace(".", ",")


def entero(v):
    return str(int(v + 0.5))


# ----------------------------------------------------------------- distancias del modelo (mismas que el cálculo)
# Rev. 3: los ramales y sus puntos de distribución (máximo 2 usuarios) se leen de diseno_ict.json.
RAMS = {ram: list(v["per_rs"]) for ram, v in d["ramales"].items()}
ORIGEN = {"Norte": "RCD1", "Sur": "RCD2"}
CABEZA = {"Norte": LP["RITU-RCD1"], "Sur": LP["RITU-RCD1"] + LP["RCD1-RCD2"]}
PD = d["puntos_distribucion"]


def tramo(ram, k):
    """Longitud del troncal RG-11 hasta el k-ésimo RS del ramal, como en diseno_ict.rtv_levels."""
    rss = RAMS[ram]
    seg = "%s-%s" % (ORIGEN[ram] if k == 0 else rss[k - 1], rss[k])
    return LP[seg] + (CABEZA[ram] if k == 0 else 0.0) + COCA + 2 * LCX[rss[k]]


L_RITU = 1.0        # latiguillo del repartidor de cabecera al derivador de ZC1 (hipótesis del modelo, ver guía)


def acom(rs, pau):
    return LS["%s-%s" % (rs, pau)] + SUBIDA


TOMAS_VIV = [("Salón-comedor (PB)", 5.04), ("Dormitorio 4 (PB)", 3.74), ("Cocina (PB)", 5.76),
             ("Dormitorio 1 (P1)", 5.04), ("Dormitorio 2 (P1)", 3.74), ("Dormitorio 3 (P1)", 5.76)]
RIU = {k: [r for r in v if r[1] == "RTV"] for k, v in d["riu"].items()}
assert [r[2] for r in RIU["PB"] + RIU["P1"]] == [t[1] for t in TOMAS_VIV], "tomas RTV de la vivienda cambiadas"
TOMAS_EC = {k: [(r[0], r[2]) for r in v if r[1] == "RTV"] for k, v in d["riu_ec"].items()}
ZC1_ACOM = RTV["filas"][0][3]    # 8,9 m: cable RITU -> PAU de ZC1 (diseno_ict: ZC1_PATH + 2,0)

# Portal, planta equivalente (orden desde la cabecera: 1 = primer derivador), usuario CAST60, usuario real...
def _usuarios(rs):
    return [(u, acom(rs, u), TOMAS_EC[u] if u in TOMAS_EC else ("PAU" if u == "LC1" else None))
            for u in PD[rs]["usuarios"]]


def _plantas(ram):
    rss = RAMS[ram]
    return [(rs, _usuarios(rs), tramo(ram, k + 1) if k + 1 < len(rss) else None) for k, rs in enumerate(rss)]


# Portal 1 = ramal Norte (con ZC1 derivado en el RITU como primera planta); portal 2 = ramal Sur.
PORTALES = [
    {"n": 1, "nombre": "Norte", "primer": L_RITU,
     "plantas": [("RITU (ZC1)", [("ZC1", ZC1_ACOM, TOMAS_EC["ZC1"])], tramo("Norte", 0))] + _plantas("Norte")},
    {"n": 2, "nombre": "Sur", "primer": tramo("Sur", 0), "plantas": _plantas("Sur")},
]
NP = {p["nombre"]: len(p["plantas"]) for p in PORTALES}
assert max(len(PD[rs]["usuarios"]) for rs in PD) <= 2, "más de 2 usuarios en un punto de distribución"


def filas_equivalencias():
    rows = []
    for p in PORTALES:
        n = len(p["plantas"])
        for k, (reg, users, _) in enumerate(p["plantas"]):
            planta = n - k            # el asistente numera de arriba (primer derivador) abajo: Planta n ... Planta 1
            for j, (u, L, tomas) in enumerate(users, start=1):
                if u == "ZC1":
                    obs = "Derivador en el RITU, en cabeza del ramal Norte (conexión directa desde la cabecera); 2 tomas"
                elif u == "ZC2":
                    obs = "Único usuario del RS4, punto propio al final del ramal Norte (repartidor); 2 tomas"
                elif u == "LC1":
                    obs = ("Comparte RS5 con V07. Local sin red interior: tras generar, borrar repartidor y toma y dejar "
                           "el PAU con cargas 75 Ω")
                else:
                    obs = "Vivienda unifamiliar (PB + P1), 6 tomas RTV"
                rows.append(["Portal %d (%s)" % (p["n"], p["nombre"]), "Planta %d" % planta, "Vivienda %d" % j, u, reg,
                             d["distancias"][u], L, obs])
    return rows


# ----------------------------------------------------------------- referencia teórica (cálculo propio)
BANDAS = [("TDT 470 MHz", 5, 0, "TDT"), ("TDT 694 MHz", 6, 1, "TDT"), ("SAT FI 950 MHz", 7, 2, "SAT"),
          ("SAT FI 2150 MHz", 8, 3, "SAT"), ("FM 100 MHz", 9, None, "FM"), ("DAB 200 MHz", 10, None, "DAB")]


def salida(banda_idx, s_idx, servicio):
    if s_idx is not None:
        return RTV["S"][s_idx]
    return RTV["S_lo"][0 if servicio == "FM" else 1]


def referencia():
    filas = [r for r in RTV["filas"] if r[0] != "LC1"]     # LC1 no tiene tomas (local sin red interior)
    out = []
    for nombre, col, s_idx, serv in BANDAS:
        lo, hi = RTV["limites"][serv]
        S = salida(col, s_idx, serv)
        best = max(filas, key=lambda r: r[col])
        worst = min(filas, key=lambda r: r[col])
        marg = min(filas, key=lambda r: min(r[col] - lo, hi - r[col]))
        for tipo, r in (("Mejor nivel / menor atenuación", best), ("Peor nivel / mayor atenuación", worst),
                        ("Menor margen frente a los límites", marg)):
            m = min(r[col] - lo, hi - r[col])
            out.append([nombre, tipo, r[0], r[1], r[11], f(r[3], 1), f(r[4], 1), S, f(r[col], 1), f(S - r[col], 1),
                        "%s–%s" % (f(lo, 0), f(hi, 0)), f(m, 1)])
    return out


# ----------------------------------------------------------------- HTML -> PDF
CSS = """
@page { size: A4; margin: 18mm 16mm 17mm 16mm }
body { font-family: Arial, Helvetica, sans-serif; font-size: 10pt; line-height: 1.36; color: #111 }
h1 { font-size: 16.5pt; margin: 0 0 1.5mm; color: #1F3864 }
h2 { font-size: 12.5pt; margin: 6mm 0 2mm; color: #1F3864; border-bottom: .3mm solid #8c8c8c; padding-bottom: 1mm;
     break-after: avoid }
h3 { font-size: 10.6pt; margin: 4mm 0 1.5mm; color: #2F5496; break-after: avoid }
p { margin: 0 0 2mm; text-align: justify }
.sub { color: #444; margin-bottom: 4mm }
table { border-collapse: collapse; width: 100%; margin: 1.5mm 0 3.5mm; font-size: 8.6pt }
tr { break-inside: avoid }
th, td { border: .25mm solid #8c8c8c; padding: 1mm 1.5mm; vertical-align: top; text-align: left }
th { background: #D9E2F3 }
td.n { text-align: right; white-space: nowrap }
ol, ul { margin: 0 0 2.2mm; padding-left: 6mm } li { margin-bottom: 1mm }
.box { border: .3mm solid #2F5496; background: #f3f6fb; padding: 2.2mm 3.2mm; margin: 2.5mm 0; break-inside: avoid }
.warn { border-color: #b26a00; background: #fff7e8 }
.cover { border-bottom: .5mm solid #1F3864; padding-bottom: 2.5mm; margin-bottom: 3.5mm }
code, .k { font-family: Consolas, monospace; font-size: 9pt } .k { background: #eef; padding: 0 1mm }
"""


def table(head, rows, num=()):
    h = "".join("<th>%s</th>" % x for x in head)
    b = "".join("<tr>%s</tr>" % "".join('<td class="n">%s</td>' % c if i in num else "<td>%s</td>" % c
                                         for i, c in enumerate(r)) for r in rows)
    return "<table><tr>%s</tr>%s</table>" % (h, b)


CAPTURAS = [
    ("01_Configuracion_General.png", "Configuración › Configuración personalizada (tipo de red ICT, Niveles, «Visualizar número de toma» activado)"),
    ("02_Portales.png", "Asistente ICT, pantalla 2, con los dos portales rellenos"),
    ("03_Plantas_Equivalentes.png", "Editar Portal (Bajante) del portal 2 (o del 1) con viviendas y metros entre plantas"),
    ("04_Cabecera.png", "Doble clic en la cabecera: canales asignados y niveles calculados por CAST60"),
    ("05_Esquema_General.png", "Esquema generado completo (zoom para que quepa todo)"),
    ("06_Portal_Norte.png", "Esquema del portal 1 con niveles visibles"),
    ("07_Portal_Sur.png", "Esquema del portal 2 con niveles visibles"),
    ("08_Mejor_Toma.png", "Cálculos en la red › Atenuaciones en toma… › Buscar la Mejor Toma"),
    ("09_Peor_Toma.png", "Cálculos en la red › Atenuaciones en toma… › Buscar la Peor Toma"),
    ("10_Niveles_Senal.png", "Clic derecho en la peor toma (y en la mejor) con «Niveles»: niveles en todas las bandas"),
    ("11_Comprobacion_Normativa_ICT.png", "Cálculos en la red › Comprobar el Nivel de Calidad › Comprobar según normas ICT"),
]


def guia_html(eq, ref):
    b = []
    b.append('<div class="box warn"><b>Estado:</b> CAST60 v3.4.1.0 (demo de Televés) está instalado en este equipo '
             "(<code>C:\\Program Files (x86)\\Televes\\Cast30\\cast30.exe</code>). La simulación de la <b>Rev. 3</b> "
             "(máximo 2 usuarios por punto) <b>todavía no se ha ejecutado</b>: se hace a mano siguiendo esta guía. El proyecto "
             "<code>Proyecto/Anterior_Rev2/PRACTICACAST.rtv</code> corresponde a la agrupación anterior y no es válido. Ningún valor de este documento es un resultado de CAST60; "
             "las tablas de la sección 6 son el cálculo propio de la memoria, para comparar.</div>")
    b.append("<h2>1. Qué se va a simular y cómo se adapta la urbanización</h2>")
    b.append("<p>CAST60 está pensado para edificios: un asistente pide portales, plantas por portal y viviendas por planta, "
             "y genera una bajante con un derivador por planta. Siguiendo las instrucciones del profesor, el conjunto de "
             "viviendas unifamiliares se introduce como un edificio en el que <b>cada registro secundario (RS) es una "
             "«planta equivalente»</b> con sus dos viviendas, y <b>cada ramal es un portal</b>, con una única cabecera. "
             "Las plantas equivalentes no son plantas arquitectónicas: las viviendas siguen teniendo planta baja y primera, "
             "y sus 6 tomas se introducen en la propia vivienda.</p>")
    b.append(table(["Decisión", "Valor", "Justificación"], [
        ["Portales", "2: portal 1 = ramal Norte; portal 2 = ramal Sur", "Un portal por ramal (instrucciones: «tantos portales como hileras»)"],
        ["Cabecera", "Una, en el portal 1", "El RITU (en ZC1) alimenta los dos ramales"],
        ["Plantas del portal 1", "%d: RITU-ZC1, %s" % (NP["Norte"], ", ".join(RAMS["Norte"])),
         "ZC1 se deriva en el RITU, en cabeza del ramal Norte (ICT-10); el programa no admite usuarios fuera de un portal"],
        ["Plantas del portal 2", "%d: %s" % (NP["Sur"], ", ".join(RAMS["Sur"])), "Un punto de distribución por planta"],
        ["Viviendas por planta", "2 (1 en RS4 y en RITU-ZC1)",
         "Rev. 3: como máximo 2 usuarios por punto (indicación del profesor). RS4 solo ZC2; RS5 = LC1 + V07; "
         "las 13 viviendas quedan en parejas"],
        ["Local LC1", "Usuario 1 de RS5; después solo PAU con cargas", "Sin red interior; instrucciones del profesor, pasos 23 y 24"],
        ["ZC1 y ZC2", "1 usuario con 2 tomas cada una", "Dos tomas RTV previstas en cada zona común (ICT-08/09 y memoria)"],
        ["Red RTV doble", "Se simula una de las dos redes", "Las dos redes (cabecera A y B) son idénticas en recorrido y elementos; "
                                                            "CAST60 dibuja una sola bajante por portal"],
    ]))
    b.append("<h2>2. Significado de las distancias del profesor (11–13 m, 10 m, 3 m, 5 m, 7 m)</h2>")
    b.append(table(["Valor de las instrucciones", "Campo de CAST60", "Valor en este proyecto", "Por qué"], [
        ["5 m (edificio) · 11–13 m (unifamiliares)", "Mts hasta primer elemento de la bajante (pantalla 2)",
         "Portal 1: %s m · Portal 2: %s m" % (f(L_RITU, 1), f(tramo("Sur", 0), 1)),
         "Es la distancia de la cabecera al primer derivador del portal. Aquí se mide sobre ICT-06; en el portal 1 el primer "
         "derivador (ZC1) está en el propio RITU"],
        ["3 m (edificio) · 10 m (unifamiliares)", "Metros entre plantas (Editar Portal)",
         "%s m" % " / ".join(f(Ln, 1) for p in PORTALES for _, _, Ln in p["plantas"] if Ln),
         "Es el cable troncal entre dos plantas equivalentes, es decir, entre dos RS. Los 3 m son la altura de una planta de "
         "un edificio; en la urbanización los RS están a 32–37 m, más la coca y las subidas a los registros de superficie"],
        ["5 m", "Metros entre Reg. secundario y terminación de red", "%s–%s m (LC1: %s m)" % (
            f(min(acom(rs, u) for rs in PD for u in PD[rs]["usuarios"] if u != "LC1"), 1),
            f(max(acom(rs, u) for rs in PD for u in PD[rs]["usuarios"] if u != "LC1"), 1), f(acom("RS5", "LC1"), 1)),
         "Acometida RS → PAU: canalización secundaria medida + 2 m de subida al registro de superficie"],
        ["7 m", "Metros entre TOMA n y terminación de red (PAU)", "3,74 / 5,04 / 5,76 m", "Cable interior medido en ICT-08 e ICT-09"],
    ]))
    b.append("<p>Los 11 y 13 m de las notas son, por tanto, la distancia orientativa entre la cabecera y el primer RS de una "
             "urbanización tipo, y los 3 m son la separación entre plantas de un edificio. Este proyecto no usa esos valores "
             "orientativos porque tiene las distancias medidas: así la simulación representa la infraestructura diseñada y se "
             "puede comparar con el cálculo de la memoria. Los tramos incluyen la coca de 1,5 m por registro y la subida y "
             "bajada al registro de superficie (2 × %s m), igual que el cálculo teórico.</p>" % f(LCX["RS1"], 1))
    b.append("<h2>3. Tabla de equivalencias CAST60 ↔ urbanización</h2>")
    b.append("<p>El asistente numera las plantas de arriba abajo: la planta de número más alto es la que tiene el primer "
             "derivador (la más cercana a la cabecera). Si al generar el esquema el orden fuese otro, se cambian las filas "
             "manteniendo el orden de la bajante.</p>")
    b.append(table(["Portal CAST60", "Planta equivalente", "Usuario CAST60", "Usuario real", "Registro",
                    "Distancia real RITU–PAU (m)", "Acometida RS–PAU (m)", "Observaciones"],
                   [[r[0], r[1], r[2], r[3], r[4], f(r[5], 1), f(r[6], 2), r[7]] for r in eq], num=(5, 6)))
    b.append("<h2>4. Valores exactos, pantalla por pantalla</h2>")
    b.append('<div class="box">Si un campo no admite decimales, se escribe el valor redondeado de la columna «entero». '
             "La diferencia es de 0,5 m como máximo (≤ 0,1 dB en TDT).</div>")
    b.append("<h3>4.0 Antes de empezar</h3><ol>"
             "<li>Abre CAST60 desde el menú Inicio con doble clic normal, <b>sin «Ejecutar como administrador»</b>. Si la primera "
             "vez no se abre, ábrelo otra vez (instrucciones del profesor).</li>"
             "<li>Comprueba en el panel izquierdo que pone <b>Tipo de red: ICT</b>. Si no, ve a <i>Configuración › Configuración "
             "personalizada</i>, elige ICT y reinicia el programa.</li>"
             "<li>En <i>Configuración › Configuración personalizada</i>: selecciona <b>Niveles</b> y activa <b>Visualizar el número de "
             "toma/caja de paso</b>. Captura <code>01_Configuracion_General.png</code>.</li></ol>")
    b.append("<h3>4.1 Asistente, pantalla 1 (Archivo › Asistente ICT)</h3>")
    b.append(table(["Campo", "Valor", "Motivo"], [
        ["Nº de Portales", "2", "Dos ramales"],
        ["Portal en el que está la cabecera", "1", "El RITU está en ZC1, al inicio del ramal Norte"],
        ["Reamplificación en todos los portales", "Sin marcar", "La red de distribución es pasiva (sin amplificadores de línea)"],
    ]))
    b.append("<h3>4.2 Asistente, pantalla 2</h3>")
    b.append(table(["Portal", "Nº de plantas", "Mts hasta primer elemento de la bajante", "entero", "Reamplificación"], [
        ["1 (Norte)", str(NP["Norte"]), f(L_RITU, 1), entero(L_RITU), "Sin marcar"],
        ["2 (Sur)", str(NP["Sur"]), f(tramo("Sur", 0), 1), entero(tramo("Sur", 0)), "Sin marcar"]]))
    b.append("<p>Captura <code>02_Portales.png</code>. El 1 m del portal 1 es una hipótesis del modelo: el latiguillo entre el "
             "repartidor de cabecera y el derivador de ZC1 dentro del RITU (en el cálculo teórico vale 0 m; 1 m de RG-11 son "
             "0,07 dB a 470 MHz y 0,16 dB a 2150 MHz).</p>")
    for p in PORTALES:
        n = len(p["plantas"])
        b.append("<h3>4.%d Editar Portal (Bajante) · portal %d (%s)</h3>" % (2 + p["n"], p["n"], p["nombre"]))
        rows = []
        for k, (reg, users, Lnext) in enumerate(p["plantas"]):
            rows.append(["Planta %d" % (n - k), reg, str(len(users)), " + ".join(u[0] for u in users),
                         f(Lnext, 1) if Lnext else "— (última de la bajante)", entero(Lnext) if Lnext else "—"])
        b.append(table(["Planta", "Registro", "Nº de viviendas", "Usuarios", "Metros entre plantas (hasta la siguiente)",
                        "entero"], rows))
        b.append("<p><b>Editar tomas de Viviendas</b> de cada planta (clic en cada dato para cambiarlo):</p>")
        rows = []
        for k, (reg, users, _) in enumerate(p["plantas"]):
            for j, (u, L, tomas) in enumerate(users, start=1):
                if tomas is None:
                    est, nt, dist = "6", "6", "5,04 · 3,74 · 5,76 · 5,04 · 3,74 · 5,76 (entero: 5 · 4 · 6 · 5 · 4 · 6)"
                elif tomas == "PAU":
                    est, nt, dist = "1", "1", "3 (provisional: la toma se borra después)"
                else:
                    est, nt = "2", "2"
                    dist = " · ".join(f(t[1]) for t in tomas) + " (entero: %s)" % " · ".join(entero(t[1]) for t in tomas)
                rows.append(["Planta %d" % (n - k), "Vivienda %d = %s" % (j, u), f(L, 2), entero(L), est, nt, dist])
        b.append(table(["Planta", "Vivienda", "Metros entre Reg. secundario y terminación de red", "entero",
                        "Nº estancias computables", "Nº de tomas", "Metros entre TOMA 1…n y PAU"], rows))
    b.append('<div class="box"><b>Para no escribir tanto:</b> rellena la vivienda 1 de una planta de dos viviendas, pulsa '
             "<b>Copia Viviendas</b> (copia a toda la planta), <b>Aplicar</b> y <b>Volver</b>; después <b>Copiar Plantas</b> y "
             "corrige en cada planta lo que cambia: nº de viviendas, metros entre plantas, metros RS–PAU de cada vivienda y "
             "las plantas especiales (RITU-ZC1, RS4 con ZC2 sola y RS5 con LC1 + V07). Copiar plantas sobrescribe los "
             "datos de destino.</div>")
    b.append("<h3>4.5 Comprobación del sentido de «Metros entre plantas» (2 minutos)</h3>"
             "<p>El manual no aclara si la barra situada bajo una planta es el tramo hacia la planta inferior o hacia la "
             "superior. Tras generar el esquema, lee las etiquetas de longitud de los cables (CAST60 escribe «x m.» sobre cada "
             "cable): en el portal 2, el cable entre la cabecera y el derivador de RS5 debe medir %s m y el de RS5 a RS6, %s m. "
             "Si aparecen desplazados una planta, vuelve al asistente y corrige las barras.</p>" % (entero(tramo("Sur", 0)),
                                                                                                   entero(tramo("Sur", 1))))
    b.append("<h3>4.6 Generar el esquema y ajustar el local</h3><ol>"
             "<li>Pulsa <b>Generar esquema</b>.</li>"
             "<li>Local LC1 (portal 2, planta %d, vivienda 1 de RS5): selecciona el repartidor y la toma de LC1," % NP["Sur"] +
             " pulsa Supr y deja solo el PAU. En "
             "el árbol de productos abre <b>Carga › Cargas 75 ohmios › 4058 Carga F</b> y colócala en cada salida libre del "
             "PAU (u otra carga si el programa la pide). Es lo que indican los pasos 23 y 24 de las instrucciones.</li>"
             "<li>Opcional: cambia los nombres de las estancias de las tomas (Salón, Dormitorio 4, Cocina, Dormitorio 1, 2 y "
             "3; en ZC1 y ZC2 «Salón» y «Sala»).</li></ol>")
    b.append("<h3>4.7 Cabecera</h3><ol>"
             "<li>Doble clic en el símbolo de la cabecera.</li>"
             "<li>Añade (botón <b>+ &gt;&gt;&gt;</b>) los canales: <b>21</b> (471,25 MHz), <b>48</b> (687,25 MHz), <b>FI_1</b> "
             "(950 MHz) y <b>FI_4</b> (2150 MHz). Si en la lista aparecen FM o DAB, añádelos también.</li>"
             "<li>Deja que CAST60 calcule los niveles óptimos (no los fuerces a los del cálculo teórico) y anótalos. Captura "
             "<code>04_Cabecera.png</code>. Si quieres, pulsa ahí <b>Comprobar según normas ICT</b>.</li></ol>")
    b.append("<h3>4.8 Resultados y capturas</h3><ol>"
             "<li>En la barra superior elige <i>Primer canal</i> = 21 y <i>Segundo canal</i> = FI_4 para ver niveles TDT y SAT "
             "en cada producto. Capturas <code>05_Esquema_General.png</code>, <code>06_Portal_Norte.png</code> y "
             "<code>07_Portal_Sur.png</code> (amplía con la lupa para que se lean los números).</li>"
             "<li><i>Cálculos en la red › Atenuaciones en toma para todas las Bandas › Buscar la Mejor Toma</i> → "
             "<code>08_Mejor_Toma.png</code>; <i>Buscar la Peor Toma</i> → <code>09_Peor_Toma.png</code>; <i>Mostrar Tabla de "
             "Atenuaciones</i> → anota o captura la tabla. Si el menú está desactivado, cambia a «Atenuaciones» en la "
             "configuración personalizada.</li>"
             "<li>Con «Niveles» activado, clic derecho en la peor toma y en la mejor: muestra los niveles de todas las bandas → "
             "<code>10_Niveles_Senal.png</code>.</li>"
             "<li><i>Cálculos en la red › Comprobar el Nivel de Calidad › Comprobar según normas ICT</i>: debe salir el mensaje de "
             "aceptación → <code>11_Comprobacion_Normativa_ICT.png</code>.</li>"
             "<li><i>Archivo › Guardar Como…</i> en <code>Practica3\\Sesion3\\CAST60\\Proyecto\\ICT_Urbanizacion_Rev3.rtv</code> "
             "(por defecto CAST60 propone su carpeta Esquemas, dentro de Archivos de programa).</li></ol>")
    b.append("<h2>5. Capturas que hay que guardar</h2>")
    b.append("<p>Guárdalas en <code>Practica3\\Sesion3\\CAST60\\Capturas</code> con la herramienta Recortes de Windows "
             "(Win + Mayús + S) y estos nombres exactos:</p>")
    b.append(table(["Archivo", "Qué debe verse"], CAPTURAS))
    b.append("<h2>6. Referencia del cálculo teórico (para comparar; no son resultados de CAST60)</h2>")
    b.append("<p>Cálculo de la memoria (<code>Calculos/Calculo_ICT.xlsx</code>, hoja «Niveles RTV») con hipótesis de "
             "catálogo y niveles de cabecera elegidos por el propio cálculo. Atenuación = nivel de salida de cabecera − nivel en "
             "toma. LC1 no tiene tomas y no entra. La mejor y la peor toma <b>cambian con la banda</b> (ver la columna Usuario): "
             "la toma eléctricamente peor no es necesariamente la más alejada.</p>")
    b.append(table(["Banda", "Criterio", "Usuario", "Registro", "Toma", "Acometida (m)", "Interior (m)", "Salida cab. (dBµV)",
                    "Nivel (dBµV)", "Atenuación (dB)", "Límites (dBµV)", "Margen (dB)"], ref, num=(5, 6, 7, 8, 9, 11)))
    b.append("<p>CAST60 usa sus propios productos (catálogo Televés) y sus niveles de cabecera, por lo que los valores "
             "absolutos pueden diferir. Lo que se compara es: cumplimiento ICT, identidad de la mejor y la peor toma por banda, "
             "atenuaciones a 470/950/2150 MHz (CAST60 calcula en 471,25, 950 y 2150 MHz) y elementos elegidos en cada RS "
             "(teórico: %s).</p>" % "; ".join("%s %s" % (k, ("derivador %d dB" % v["tap"]) if v["tap"] else v["tipo"].lower())
                                              for k, v in RTV["derivadores"].items()))
    b.append("<h2>7. Qué hacer con los resultados</h2><p>Envía las 11 capturas, el archivo <code>.rtv</code> y, si puedes, la "
             "hoja <code>Resultados/Registro_Resultados_CAST60.xlsx</code> rellenada con lo que muestre el programa. Con eso se "
             "redactan la memoria de la simulación, la tabla de comparación y la integración en la memoria general. Si CAST60 "
             "elige derivadores distintos o detecta un incumplimiento, se actualizan ICT-10, el Excel y el presupuesto.</p>")
    return ('<!doctype html><html lang="es"><head><meta charset="utf-8"><title>Guía CAST60</title><style>%s</style></head>'
            '<body><div class="cover"><h1>Guía de configuración de la simulación RTV con CAST60</h1><div class="sub">Proyecto '
            "ICT · 13 viviendas unifamiliares, local LC1, ZC1 salón social y ZC2 gimnasio · Rev. 3 · %s</div></div>%s"
            "</body></html>" % (CSS, FECHA, "".join(b)))


def html_a_md(eq, ref):
    """Versión editable en Markdown con las mismas tablas principales."""
    L = ["# Guía de configuración de la simulación RTV con CAST60", "",
         "Proyecto ICT · Rev. 3 · %s. Versión editable de `Guia_Configuracion_CAST60.pdf` (mismo contenido técnico)." % FECHA,
         "", "> **Estado:** CAST60 v3.4.1.0 instalado; la simulación todavía no se ha ejecutado. Ningún valor de este "
             "documento es un resultado de CAST60.", "",
         "## Equivalencias CAST60 ↔ urbanización", "",
         "| Portal CAST60 | Planta equivalente | Usuario CAST60 | Usuario real | Registro | Distancia real RITU–PAU (m) | "
         "Acometida RS–PAU (m) | Observaciones |", "|---|---|---|---|---|---|---|---|"]
    for r in eq:
        L.append("| %s | %s | %s | %s | %s | %s | %s | %s |" % (r[0], r[1], r[2], r[3], r[4], f(r[5], 1), f(r[6], 2), r[7]))
    L += ["", "## Asistente ICT", "", "- Pantalla 1: Nº de portales = 2; portal con la cabecera = 1; reamplificación sin marcar.",
          "- Pantalla 2: portal 1 → %d plantas, %s m hasta el primer elemento; portal 2 → %d plantas, %s m." % (
              NP["Norte"], f(L_RITU, 1), NP["Sur"], f(tramo("Sur", 0), 1)), ""]
    for p in PORTALES:
        n = len(p["plantas"])
        L += ["### Portal %d (%s)" % (p["n"], p["nombre"]), "",
              "| Planta | Registro | Nº viviendas | Metros entre plantas | Vivienda: metros RS–PAU · tomas |", "|---|---|---|---|---|"]
        for k, (reg, users, Ln) in enumerate(p["plantas"]):
            us = "; ".join("%s: %s m · %s" % (u, f(Lu, 2), "6 tomas (5,04 · 3,74 · 5,76 · 5,04 · 3,74 · 5,76)" if t is None else
                                              ("PAU con cargas 75 Ω" if t == "PAU" else
                                               "2 tomas (" + " · ".join(f(x[1]) for x in t) + ")"))
                           for u, Lu, t in users)
            L.append("| Planta %d | %s | %d | %s | %s |" % (n - k, reg, len(users), f(Ln, 1) if Ln else "—", us))
        L.append("")
    L += ["## Capturas", ""] + ["- `%s`: %s" % c for c in CAPTURAS]
    L += ["", "## Referencia del cálculo teórico (no es CAST60)", "",
          "| Banda | Criterio | Usuario | Registro | Toma | Nivel (dBµV) | Atenuación (dB) | Margen (dB) |",
          "|---|---|---|---|---|---|---|---|"]
    for r in ref:
        L.append("| %s | %s | %s | %s | %s | %s | %s | %s |" % (r[0], r[1], r[2], r[3], r[4], r[8], r[9], r[11]))
    return "\n".join(L) + "\n"


def xlsx_valores(eq, path):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Equivalencias"
    head = ["Portal CAST60", "Planta equivalente", "Usuario CAST60", "Usuario real", "Registro",
            "Distancia real RITU–PAU (m)", "Metros RS–PAU (CAST60)", "Observaciones"]
    ws.append(head)
    for r in eq:
        ws.append(r[:5] + [round(r[5], 1), round(r[6], 2), r[7]])
    ws2 = wb.create_sheet("Asistente")
    ws2.append(["Portal", "Planta", "Registro", "Nº viviendas", "Metros entre plantas (hasta la siguiente)",
                "Mts hasta primer elemento"])
    for p in PORTALES:
        n = len(p["plantas"])
        for k, (reg, users, Ln) in enumerate(p["plantas"]):
            ws2.append([p["n"], n - k, reg, len(users), round(Ln, 1) if Ln else None, round(p["primer"], 1) if k == 0 else None])
    ws3 = wb.create_sheet("Tomas")
    ws3.append(["Usuario", "Toma", "Estancia", "Metros toma–PAU"])
    for i, (n_, L_) in enumerate(TOMAS_VIV, 1):
        ws3.append(["Cada vivienda V01–V13", i, n_, L_])
    for ec in ("ZC1", "ZC2"):
        for i, (n_, L_) in enumerate(TOMAS_EC[ec], 1):
            ws3.append([ec, i, n_, L_])
    for w in (ws, ws2, ws3):
        for c in w[1]:
            c.font = Font(bold=True)
            c.fill = PatternFill("solid", fgColor="D9E2F3")
            c.alignment = Alignment(wrap_text=True, vertical="top")
        for col in w.columns:
            w.column_dimensions[col[0].column_letter].width = max(12, min(60, max(len(str(c.value or "")) for c in col) + 2))
    wb.save(path)


def xlsx_registro(path):
    """Plantilla vacía para anotar lo que muestre CAST60 (no contiene ningún resultado)."""
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Resultados CAST60"
    thin = Side(style="thin", color="999999")
    ws.append(["Anotar SOLO lo que muestre CAST60 (capturas 04, 08–11). Dejar vacío lo que el programa no muestre."])
    ws["A1"].font = Font(bold=True, color="B00020")
    ws.append([])
    ws.append(["Criterio", "Banda CAST60", "Frecuencia (MHz)", "Usuario / toma", "Portal", "Planta", "Atenuación (dB)",
               "Nivel (dBµV)", "Captura"])
    for crit in ("Mejor toma", "Peor toma"):
        for banda, fr in (("FM", 99), ("DAB", 210), ("BIV", 471.25), ("BIV_BV", 607.25), ("BV", 855.25),
                          ("FI_1", 950), ("FI_2", 1350), ("FI_3", 1750), ("FI_4", 2150)):
            ws.append([crit, banda, fr, None, None, None, None, None, "08_Mejor_Toma.png" if crit == "Mejor toma" else "09_Peor_Toma.png"])
    ws.append([])
    ws.append(["Cabecera", "Canal", "Frecuencia (MHz)", "Nivel de salida calculado por CAST60 (dBµV)"])
    for ch, fr in (("21", 471.25), ("48", 687.25), ("FI_1", 950), ("FI_4", 2150), ("FM", None), ("DAB", None)):
        ws.append(["Cabecera", ch, fr, None])
    ws.append([])
    ws.append(["Comprobar según normas ICT", "Mensaje mostrado (copiar literal)", None])
    ws.append(["Elementos elegidos", "RS / planta", "Referencia Televés", "Tipo (derivador, repartidor, PAU…)"])
    for rs in ["RITU-ZC1"] + RAMS["Norte"] + RAMS["Sur"]:
        ws.append(["Elemento", rs, None, None])
    for row in ws.iter_rows(min_row=3):
        for c in row:
            if c.value is not None or c.column <= 9:
                c.border = Border(top=thin, bottom=thin, left=thin, right=thin)
    for c in ws[3]:
        c.font = Font(bold=True)
        c.fill = PatternFill("solid", fgColor="D9E2F3")
    for col, w in zip("ABCDEFGHI", (26, 30, 18, 34, 10, 10, 16, 14, 26)):
        ws.column_dimensions[col].width = w
    wb.save(path)


def leeme(carpeta, texto):
    carpeta.mkdir(parents=True, exist_ok=True)
    (carpeta / "LEEME.md").write_text(texto.strip() + "\n", encoding="utf-8")


def main():
    eq = filas_equivalencias()
    ref = referencia()
    gdir, rdir = BASE / "Guia_Configuracion", BASE / "Resultados"
    for c in (gdir, rdir):
        c.mkdir(parents=True, exist_ok=True)
    # estado: solo cambia a «realizada» cuando existan el .rtv y las capturas reales
    rtv = sorted((BASE / "Proyecto").glob("*.rtv")) if (BASE / "Proyecto").exists() else []
    caps = [c for c, _ in CAPTURAS if (BASE / "Capturas" / c).exists()]
    estado = {"programa": "Televés Cast60 v3.4.1.0 (demo)", "instalado": True,
              "simulacion_realizada": bool(rtv) and len(caps) == len(CAPTURAS),
              "proyecto_rtv": [p.name for p in rtv], "capturas_presentes": caps,
              "capturas_pendientes": [c for c, _ in CAPTURAS if c not in caps]}
    (rdir / "estado_cast60.json").write_text(json.dumps(estado, ensure_ascii=False, indent=1), encoding="utf-8")
    with open(rdir / "Referencia_Calculo_Teorico.csv", "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(["# Cálculo teórico de la memoria (hipótesis de catálogo). NO son resultados de CAST60."])
        w.writerow(["Banda", "Criterio", "Usuario", "Registro", "Toma", "Acometida (m)", "Interior (m)",
                    "Salida cabecera (dBuV)", "Nivel (dBuV)", "Atenuación (dB)", "Límites (dBuV)", "Margen (dB)"])
        w.writerows(ref)
    xlsx_valores(eq, gdir / "Valores_CAST60.xlsx")
    if not (rdir / "Registro_Resultados_CAST60.xlsx").exists():      # no sobrescribir lo que anote el grupo
        xlsx_registro(rdir / "Registro_Resultados_CAST60.xlsx")
    (gdir / "Guia_Configuracion_CAST60.md").write_text(html_a_md(eq, ref), encoding="utf-8")
    tmp = Path(tempfile.mkdtemp(prefix="cast60_")) / "guia.html"
    tmp.write_text(guia_html(eq, ref), encoding="utf-8")
    subprocess.run([EDGE, "--headless", "--disable-gpu", "--no-pdf-header-footer",
                    "--print-to-pdf=" + str(gdir / "Guia_Configuracion_CAST60.pdf"), tmp.as_uri()],
                   check=True, capture_output=True, timeout=180)
    leeme(BASE / "Proyecto", "# Proyecto nativo de CAST60\nAquí va el archivo `.rtv` guardado con *Archivo › Guardar Como…* "
                             "(nombre propuesto: `ICT_Urbanizacion_Rev3.rtv`). " +
          ("Presente: " + ", ".join(estado["proyecto_rtv"]) if rtv else "**Pendiente:** la simulación de la Rev. 3 aún no "
                                                                         "se ha ejecutado.") +
          "\n\n`Anterior_Rev2/PRACTICACAST.rtv`: proyecto guardado por el grupo el 04/12/2026 con la agrupación anterior "
          "(RS3 con tres usuarios, LC1 y V13 en puntos propios). Se conserva como histórico; **no** sirve para justificar la "
          "Rev. 3 y no se usa en ningún documento.")
    leeme(BASE / "Capturas", "# Capturas reales de CAST60\nSolo capturas hechas en el programa (herramienta Recortes). "
                             "Nombres y contenido en `../Guia_Configuracion/Guia_Configuracion_CAST60.pdf`, sección 5.\n\n" +
          "\n".join("- [%s] `%s`" % ("x" if c in caps else " ", c) for c, _ in CAPTURAS))
    leeme(BASE / "Memoria", "# Memoria de la simulación\n`Memoria_Simulacion_CAST60.pdf` y su versión editable se generan "
                            "cuando existan el proyecto `.rtv` y las capturas reales. " +
          ("" if estado["simulacion_realizada"] else "**Pendiente.**"))
    leeme(BASE, "# Simulación RTV con CAST60\n\n| Carpeta | Contenido |\n|---|---|\n"
                "| `Guia_Configuracion/` | Guía pantalla a pantalla (PDF y Markdown) y valores exactos (Excel) |\n"
                "| `Proyecto/` | Proyecto nativo `.rtv` de CAST60 |\n| `Capturas/` | Capturas reales del programa |\n"
                "| `Resultados/` | Estado, referencia del cálculo teórico y registro de resultados de CAST60 |\n"
                "| `Memoria/` | Memoria de la simulación |\n\n**Estado:** " +
          ("simulación realizada." if estado["simulacion_realizada"] else
           "CAST60 instalado; simulación pendiente de ejecutar en el programa (faltan %d capturas y el .rtv)."
           % len(estado["capturas_pendientes"])))
    print("CAST60:", "simulación realizada" if estado["simulacion_realizada"] else "guía preparada, simulación pendiente")


if __name__ == "__main__":
    main()
