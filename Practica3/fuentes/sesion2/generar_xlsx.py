# -*- coding: utf-8 -*-
"""Hoja de cálculo general del proyecto ICT (Rev. 3): cables (plantilla del profesor), ramales, niveles RTV
(TDT, SAT, FM y DAB), atenuación TBA, tomas, registro óptico, comprobaciones y presupuesto.
Uso: python generar_xlsx.py <salida.xlsx>"""
import os
import sys

from openpyxl import Workbook
from openpyxl.comments import Comment
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import diseno_ict as D  # noqa: E402

OUT = sys.argv[1] if len(sys.argv) > 1 else "Calculo_ICT_Sesion2.xlsx"
d = D.main_data()

F = "Arial"
BLUE = Font(name=F, color="0000FF")
BOLD = Font(name=F, bold=True)
NORM = Font(name=F)
HEAD = PatternFill("solid", start_color="D9E2F3")
INP = PatternFill("solid", start_color="FFFF00")
thin = Side(style="thin", color="999999")
BOX = Border(left=thin, right=thin, top=thin, bottom=thin)


def hdr(ws, row, titles, col=1):
    for i, t in enumerate(titles):
        c = ws.cell(row=row, column=col + i, value=t)
        c.font, c.fill, c.border = BOLD, HEAD, BOX
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)


def setw(ws, widths):
    for k, v in widths.items():
        ws.column_dimensions[k].width = v


wb = Workbook()

# ------------------------------------------------------------------ 1. Cálculo de cables
ws = wb.active
ws.title = "Cables"
ws["A1"], ws["B1"] = "Nº de viviendas", D.N_VIV
ws["A2"], ws["B2"] = "Nº de locales", D.N_LOC
ws["A3"], ws["B3"] = "Nº estancias comunes", D.N_EC
for r in (1, 2, 3):
    ws.cell(row=r, column=1).font = BOLD
    c = ws.cell(row=r, column=2)
    c.font, c.fill, c.border = BLUE, INP, BOX
ws["C1"] = "V01–V13 (Sesión 1)"
ws["C2"] = "LC1"
ws["C3"] = "ZC1 salón social y ZC2 gimnasio comunitario (Rev. 1)"
ws["A5"] = "Celdas amarillas = datos de entrada (editar). El resto son fórmulas de la plantilla del profesor."
ws["A5"].font = Font(name=F, italic=True, color="666666")
hdr(ws, 6, ["Nº de pares (CP)", "Nº de pares trenzados (CPT)", "Nº coaxial (TBA)", "Nº fibras ópticas (FO)", ""])
ws["A7"] = "=2*B1+3*B2+2*B3"
ws["B7"] = "=B1+B2+2*B3"
ws["C7"] = "=B1+B2+2*B3"
ws["D7"] = "=2*B1+2*B2+4*B3"
ws["E7"] = "Necesidades"
ws["A8"] = "=A7*1.2"
ws["B8"] = "=B7*1.2"
ws["C8"] = "No aplicable"
ws["D8"] = "=D7*1.2"
ws["E8"] = "\"+\" 20 % de reserva"
ws["A9"] = "=ROUNDUP(A8,0)"
ws["B9"] = "=ROUNDUP(B8,0)"
ws["C9"] = "=C7"
ws["D9"] = "=ROUNDUP(D8,0)"
ws["E9"] = "Total"
for r in (7, 8, 9):
    for c in range(1, 6):
        ws.cell(row=r, column=c).border = BOX
        ws.cell(row=r, column=c).font = BOLD if r == 9 else NORM
        ws.cell(row=r, column=c).alignment = Alignment(horizontal="center")
for r in (8,):
    for col in "ABD":
        ws[col + str(r)].number_format = "0.0"
notes = ["}Pares: 1 línea = 1 par", "}2 líneas / vivienda", "}3 líneas / local", "}2 líneas / estancia común",
         "}SE MULTIPLICA POR 1,2", "}Par trenzado: 1 acometida = 1 cable 4 pares cat. 6", "}1 acometida / vivienda",
         "}1 acometida / local", "}2 acometidas / estancia común", "}SE MULTIPLICA POR 1,2",
         "}Coaxial: 1 acometida = 1 cable coaxial", "}1 acometida / vivienda", "}1 acometida / local",
         "}2 acometidas / estancia común", "}Fibra óptica: 1 acometida = 2 fibras", "}1 acometida / vivienda",
         "}1 acometida / local", "}2 acometidas / estancia común", "}SE MULTIPLICA POR 1,2"]
for i, n in enumerate(notes):
    ws.cell(row=1 + i, column=7, value=n).font = NORM
ws["A11"] = "Decisión CP / CPT"
ws["A11"].font = BOLD
ws["A12"] = "Distancia RITU → PAU más alejado (m)"
ws["B12"] = d["pau_mas_alejado"][1]
ws["B12"].font = BLUE
ws["B12"].comment = Comment("Medida sobre el trazado del plano ICT-06 (%s)." % d["pau_mas_alejado"][0], "ICT")
ws["A13"] = "Red de telefonía elegida"
ws["B13"] = '=IF(B12>100,"Cables de pares (CP)","Pares trenzados (CPT)")'
ws["B13"].font = BOLD
ws["A14"] = "Pares instalados (2 cables de 25 + ZC1 2)"
ws["B14"] = "=25+25+2"
ws["A15"] = "¿Cubre la necesidad con reserva?"
ws["B15"] = '=IF(B14>=A9,"Sí","No")'
ws["A16"] = "Fibras instaladas (2 cables de 24 + ZC1 4)"
ws["B16"] = "=24+24+4"
ws["A17"] = "¿Cubre la necesidad con reserva?"
ws["B17"] = '=IF(B16>=D9,"Sí","No")'
# Rev. 3: criterio de los 30 pares (Tema 3, red CP)
ws["A19"] = "Topología de la red de pares (Rev. 3)"
ws["A19"].font = BOLD
ws["A20"] = "Umbral de pares (Tema 3)"
ws["B20"] = D.UMBRAL_PARES
ws["B20"].font = BLUE
ws["A21"] = "Pares de la red (con reserva)"
ws["B21"] = "=A9"
ws["A22"] = "Distribución"
ws["B22"] = ('=IF(B21<B20,"Estrella: cables de 1 o 2 pares desde el registro principal",'
             '"Árbol-rama: cables multipares de 25/50/75/100 pares con regletas en los RS")')
ws["B22"].font = BOLD
ws["G22"] = ("Tema 3: si el número de pares es < 30, estrella con cables de 1 o 2 pares; si no, cables normalizados "
             "de 25, 50, 75 o 100 pares. Cada usuario mantiene sus pares propios.")
setw(ws, {"A": 38, "B": 26, "C": 22, "D": 22, "E": 18, "F": 3, "G": 50})

# ------------------------------------------------------------------ 2. Ramales
ws = wb.create_sheet("Ramales")
hdr(ws, 1, ["Ramal", "Registro", "PAU / estancia", "Pares CP", "Acom. TBA", "Fibras FO", "Acom. RTV",
            "Nº usuarios", "¿≤ 2 usuarios?", "Registro inferior", "Registro superior"])
r = 2
first = {}
for ram, dd in d["ramales"].items():
    first[ram] = r
    for rs, t in dd["per_rs"].items():
        vals = [ram, rs, ", ".join(D.RS_PAU[rs])] + list(t) + [len(D.RS_PAU[rs])]
        for j, v in enumerate(vals):
            c = ws.cell(row=r, column=1 + j, value=v)
            c.border, c.font = BOX, BLUE if j >= 3 else NORM
        ws.cell(row=r, column=9, value='=IF(H%d<=2,"Sí","NO")' % r).border = BOX
        ws.cell(row=r, column=10, value=D.rs_inf(rs)).border = BOX
        ws.cell(row=r, column=11, value=D.rs_sup(rs)).border = BOX
        r += 1
    ws.cell(row=r, column=1, value="Total ramal " + ram).font = BOLD
    for j in range(4, 8):
        col = "DEFG"[j - 4]
        c = ws.cell(row=r, column=j, value="=SUM(%s%d:%s%d)" % (col, first[ram], col, r - 1))
        c.font, c.border = BOLD, BOX
    first[ram + "_tot"] = r
    r += 2
ws.cell(row=r, column=1, value="RITU (directo)")
ws.cell(row=r, column=3, value="ZC1")
for j, v in enumerate(D.needs("ZC1")):
    ws.cell(row=r, column=4 + j, value=v).font = BLUE
zr = r
r += 1
ws.cell(row=r, column=1, value="TOTAL CONJUNTO").font = BOLD
for j in range(4, 8):
    col = "DEFG"[j - 4]
    ws.cell(row=r, column=j, value="=%s%d+%s%d+%s%d" % (col, first["Norte_tot"], col, first["Sur_tot"], col, zr)
            ).font = BOLD
tr = r
r += 2
ws.cell(row=r, column=1, value="Capacidad del cable por ramal").font = BOLD
ws.cell(row=r, column=4, value=25).font = BLUE
ws.cell(row=r, column=6, value=24).font = BLUE
cap = r
r += 1
for ram in ("Norte", "Sur"):
    ws.cell(row=r, column=1, value="Reserva ramal %s (%%)" % ram)
    for col in "DF":
        c = ws.cell(row=r, column="ABCDEFG".index(col) + 1,
                    value="=(%s%d-%s%d)/%s%d" % (col, cap, col, first[ram + "_tot"], col, first[ram + "_tot"]))
        c.number_format = "0.0%"
    r += 1
ws.cell(row=r + 1, column=1, value="Comprobación: el total coincide con la hoja Cables (CP 33, TBA 18, FO 36).")
ws.cell(row=r + 2, column=1, value="CP total = Cables!A7")
ws.cell(row=r + 2, column=4, value='=IF(D%d=Cables!A7,"OK","REVISAR")' % tr)
ws.cell(row=r + 3, column=1, value="FO total = Cables!D7")
ws.cell(row=r + 3, column=6, value='=IF(F%d=Cables!D7,"OK","REVISAR")' % tr)
ws.cell(row=r + 4, column=1, value="TBA total = Cables!C7")
ws.cell(row=r + 4, column=5, value='=IF(E%d=Cables!C7,"OK","REVISAR")' % tr)
setw(ws, {"A": 30, "B": 10, "C": 22, "D": 11, "E": 11, "F": 11, "G": 11})

# ------------------------------------------------------------------ 3. Niveles RTV
ws = wb.create_sheet("Niveles RTV")
rt = d["rtv"]
ws["A1"] = "Niveles de cabecera (dBµV) · red duplicada: los dos cables siguen el mismo camino y tienen los mismos niveles"
ws["A1"].font = BOLD
for j, (f, s) in enumerate(zip(D.F, rt["S"])):
    ws.cell(row=2, column=2 + j, value="%d MHz" % f).font = BOLD
    c = ws.cell(row=3, column=2 + j, value=s)
    c.font, c.fill = BLUE, INP
ws["A3"] = "Salida amplificador"
for j, (f_, s_) in enumerate(zip(("FM 100 MHz", "DAB 200 MHz"), rt["S_lo"])):
    ws.cell(row=2, column=7 + j, value=f_).font = BOLD
    c = ws.cell(row=3, column=7 + j, value=s_)
    c.font, c.fill = BLUE, INP
ws["I4"], ws["J4"], ws["K4"] = "Límites FM (min / max)", 40, 70
ws["I5"], ws["J5"], ws["K5"] = "Límites DAB (min / max)", 30, 70
ws["A4"] = "Límites TDT (min / max)"
ws["B4"], ws["C4"] = 47, 70
ws["A5"] = "Límites SAT (min / max)"
ws["B5"], ws["C5"] = 47, 77
for c in ("B4", "C4", "B5", "C5"):
    ws[c].font = BLUE
ws["E4"] = "Fuente: límites de nivel en toma del reglamento ICT (Orden ITC/1644/2011, anexo I)."
ws["A7"] = ("Pérdidas calculadas con valores típicos de catálogo (ver memoria 1.2.1). "
            "Nivel en toma = salida − pérdida; las pérdidas se fijan para la salida de la fila 3.")
ws["A7"].font = Font(name=F, italic=True, color="666666")
hdr(ws, 9, ["PAU", "Registro", "Toma", "Acometida (m)", "Interior (m)",
            "Pérd. 470", "Pérd. 694", "Pérd. 950", "Pérd. 2150",
            "Nivel 470", "Nivel 694", "Nivel 950", "Nivel 2150", "¿Cumple TDT/SAT?",
            "Pérd. FM", "Pérd. DAB", "Nivel FM", "Nivel DAB", "¿Cumple FM/DAB?", "Toma calculada"])
r = 10
for row in rt["filas"]:
    p, rs, tag, La, Li = row[:5]
    lv = row[5:9]
    vals = [p, rs, tag, La, Li] + [round(s - v, 1) for s, v in zip(rt["S"], lv)]
    for j, v in enumerate(vals):
        c = ws.cell(row=r, column=1 + j, value=v)
        c.border = BOX
        c.font = BLUE if j >= 3 else NORM
    for j in range(4):
        col_loss = "FGHI"[j]
        col_s = "BCDE"[j]
        c = ws.cell(row=r, column=10 + j, value="=%s$3-%s%d" % (col_s, col_loss, r))
        c.number_format = "0.0"
        c.border = BOX
    ws.cell(row=r, column=14, value='=IF(AND(J{0}>=$B$4,J{0}<=$C$4,K{0}>=$B$4,K{0}<=$C$4,L{0}>=$B$5,'
                                    'L{0}<=$C$5,M{0}>=$B$5,M{0}<=$C$5),"Sí","NO")'.format(r)).border = BOX
    for j, (lvl, s_) in enumerate(zip(row[9:11], rt["S_lo"])):
        c = ws.cell(row=r, column=15 + j, value=round(s_ - lvl, 1))
        c.font, c.border = BLUE, BOX
        c = ws.cell(row=r, column=17 + j, value="=%s$3-%s%d" % ("GH"[j], "OP"[j], r))
        c.number_format, c.border = "0.0", BOX
    ws.cell(row=r, column=19, value='=IF(AND(Q{0}>=$J$4,Q{0}<=$K$4,R{0}>=$J$5,R{0}<=$K$5),"Sí","NO")'
            .format(r)).border = BOX
    ws.cell(row=r, column=20, value=row[11]).border = BOX
    r += 1
ws.cell(row=r + 1, column=1, value="Margen mínimo (dB)").font = BOLD
ws.cell(row=r + 1, column=4, value="=MIN(MIN(J10:K%d)-B4,C4-MAX(J10:K%d),MIN(L10:M%d)-B5,C5-MAX(L10:M%d))"
        % (r - 1, r - 1, r - 1, r - 1)).number_format = "0.0"
r += 3
ws.cell(row=r, column=1, value="Derivadores elegidos").font = BOLD
r += 1
hdr(ws, r, ["Ubicación", "Tipo", "Derivación (dB)"])
for k, v in rt["derivadores"].items():
    r += 1
    ws.cell(row=r, column=1, value=k)
    ws.cell(row=r, column=2, value=v["tipo"])
    ws.cell(row=r, column=3, value=v["tap"]).font = BLUE
for col in "OPQRS":
    ws.column_dimensions[col].width = 11
ws.column_dimensions["T"].width = 30
setw(ws, {"A": 22, "B": 26, "C": 15, "D": 13, "E": 12, "F": 10, "G": 10, "H": 10, "I": 10, "J": 10, "K": 10,
          "L": 10, "M": 10, "N": 10})

# ------------------------------------------------------------------ 3b. Atenuación TBA (Rev. 2)
ws = wb.create_sheet("Atenuación TBA")
tb = d["tba"]
ws["A1"] = ("Red CC-TBA en árbol-rama. Atenuación desde el registro principal coaxial (RITU) hasta la entrada del PAU "
            "(anexo II 6.4.2): ≤ 36 dB en 86-860 MHz y ≤ 29 dB en 5-65 MHz.")
ws["A1"].font = BOLD
hdr(ws, 3, ["Elemento (hipótesis de cálculo)"] + ["%d MHz" % f for f in tb["F"]])
r = 4
for k, lab in (("RG11", "Cable RG-11 (dB/100 m)"), ("RG6", "Cable RG-6 (dB/100 m)"), ("D2", "Derivador 2 s. (paso)"),
               ("REP2", "Repartidor 2 s."), ("PAU", "Distribuidor 2 s. del PAU (red interior)")):
    ws.cell(row=r, column=1, value=lab).border = BOX
    for j, v in enumerate(tb["tablas"][k]):
        c = ws.cell(row=r, column=2 + j, value=v)
        c.font, c.border = BLUE, BOX
    r += 1
r += 1
hdr(ws, r, ["Ubicación", "Elemento", "Derivación (dB)", "Salidas", "Acometidas", "Cargas 75 Ω"])
for k, v in tb["elementos"].items():
    r += 1
    for j, val in enumerate([k, v["elemento"], v["tap"] if v["tap"] else "—", v["salidas"], v["acometidas"],
                             v["cargas"]]):
        ws.cell(row=r, column=1 + j, value=val).border = BOX
r += 2
hdr(ws, r, ["PAU"] + ["Atenuación %d MHz (dB)" % f for f in tb["F"]] + ["¿Cumple?"])
r0 = r + 1
for row in tb["filas"]:
    r += 1
    for j, val in enumerate(row):
        c = ws.cell(row=r, column=1 + j, value=val)
        c.border = BOX
        if j:
            c.font = BLUE
    ws.cell(row=r, column=6, value='=IF(AND(MAX(B{0}:C{0})<=29,MAX(D{0}:E{0})<=36),"Sí","NO")'.format(r)).border = BOX
r += 2
ws.cell(row=r, column=1, value="Máximo 5-65 MHz (límite 29 dB)").font = BOLD
ws.cell(row=r, column=2, value="=MAX(B%d:C%d)" % (r0, r - 2))
ws.cell(row=r + 1, column=1, value="Máximo 86-860 MHz (límite 36 dB)").font = BOLD
ws.cell(row=r + 1, column=2, value="=MAX(D%d:E%d)" % (r0, r - 2))
setw(ws, {"A": 40, "B": 18, "C": 18, "D": 18, "E": 18, "F": 12})

# ------------------------------------------------------------------ 3c. Tomas y registro óptico (Rev. 2)
ws = wb.create_sheet("Tomas y FO")
viv = d["comprobaciones"]["vivienda"]
ws["A1"] = "Dotación de registros de toma por vivienda (anexo III 5.13, anexo II 3.5.1 y plantilla de tomas del profesor)"
ws["A1"].font = BOLD
hdr(ws, 3, ["Concepto", "Valor"])
rows = [("Registros CPT (BAT)", viv["registros_CPT"]), ("de ellos, BAT dobles", viv["BAT_dobles"]),
        ("Conectores RJ45", viv["conectores_RJ45"]), ("Tomas TBA", viv["TBA"]), ("Tomas RTV", viv["RTV"]),
        ("Registro configurable", viv["configurable"]), ("Toma de fibra óptica (salón)", viv["FO"]),
        ("Total de registros por vivienda", viv["total_registros"]),
        ("Distancia toma FO - BAT doble del salón (m, máx. 0,50)", viv["dist_FO_BATdoble_m"])]
r = 3
for k, v in rows:
    r += 1
    ws.cell(row=r, column=1, value=k).border = BOX
    ws.cell(row=r, column=2, value=v).border = BOX
r += 2
rg = d["fo"]["registro"]
ws.cell(row=r, column=1, value="Registro principal óptico (módulos de 8/16/32/48 SC/APC)").font = BOLD
for k, v in (("Conectores de salida necesarios", rg["salida"]),
             ("Módulos de salida", " + ".join(map(str, rg["mod_salida"]))),
             ("Conectores de entrada (2 × salida)", rg["entrada"]),
             ("Módulos de entrada", " + ".join(map(str, rg["mod_entrada"]))),
             ("Cajas de segregación de 4 fibras", rg["n_cajas"])):
    r += 1
    ws.cell(row=r, column=1, value=k).border = BOX
    ws.cell(row=r, column=2, value=v).border = BOX
r += 2
hdr(ws, r, ["Registro secundario", "Cajas de 4 fibras"])
for k, v in rg["cajas"].items():
    r += 1
    ws.cell(row=r, column=1, value=k).border = BOX
    ws.cell(row=r, column=2, value=v).border = BOX
setw(ws, {"A": 55, "B": 22})

# ------------------------------------------------------------------ 4. Presupuesto
ws = wb.create_sheet("Presupuesto")
ws["A1"] = "PRESUPUESTO ICT · Conjunto de 13 viviendas unifamiliares"
ws["A1"].font = Font(name=F, bold=True, size=13)
ws["A2"] = ("Precios unitarios ORIENTATIVOS (material + instalación, sin IVA), estimados para el ejercicio "
            "académico. Sustituir por los de la base de precios o catálogo indicado por el profesor (celdas azules).")
ws["A2"].font = Font(name=F, italic=True, color="666666")
hdr(ws, 4, ["Código", "Descripción", "Ud.", "Medición", "Precio (€)", "Importe (€)"])
r = 5
chap_rows = []
current = None
start = None
for cap, cod, desc, ud, q, pu in d["mediciones"]["items"]:
    if cap != current:
        if current is not None:
            ws.cell(row=r, column=2, value="Subtotal " + current).font = BOLD
            c = ws.cell(row=r, column=6, value="=SUM(F%d:F%d)" % (start, r - 1))
            c.font, c.number_format = BOLD, '#,##0.00 "€"'
            chap_rows.append(r)
            r += 2
        current = cap
        ws.cell(row=r, column=1, value=cap).font = BOLD
        r += 1
        start = r
    vals = [cod, desc, ud, q, pu]
    for j, v in enumerate(vals):
        c = ws.cell(row=r, column=1 + j, value=v)
        c.border = BOX
        c.font = BLUE if j in (3, 4) else NORM
        c.alignment = Alignment(wrap_text=(j == 1), vertical="top")
    ws.cell(row=r, column=4).number_format = "#,##0.0"
    ws.cell(row=r, column=5).number_format = '#,##0.00 "€"'
    c = ws.cell(row=r, column=6, value="=D%d*E%d" % (r, r))
    c.number_format, c.border = '#,##0.00 "€"', BOX
    r += 1
ws.cell(row=r, column=2, value="Subtotal " + current).font = BOLD
c = ws.cell(row=r, column=6, value="=SUM(F%d:F%d)" % (start, r - 1))
c.font, c.number_format = BOLD, '#,##0.00 "€"'
chap_rows.append(r)
r += 2
ws.cell(row=r, column=2, value="PRESUPUESTO DE EJECUCIÓN MATERIAL (PEM)").font = BOLD
ws.cell(row=r, column=6, value="=" + "+".join("F%d" % x for x in chap_rows)).font = BOLD
pem = r
r += 1
for lab, pct in (("Gastos generales", 0.13), ("Beneficio industrial", 0.06)):
    ws.cell(row=r, column=2, value=lab)
    c = ws.cell(row=r, column=5, value=pct)
    c.font, c.number_format = BLUE, "0%"
    ws.cell(row=r, column=6, value="=F%d*E%d" % (pem, r))
    r += 1
ws.cell(row=r, column=2, value="PRESUPUESTO DE EJECUCIÓN POR CONTRATA (PEC)").font = BOLD
ws.cell(row=r, column=6, value="=F%d+F%d+F%d" % (pem, pem + 1, pem + 2)).font = BOLD
pec = r
r += 1
ws.cell(row=r, column=2, value="IVA")
c = ws.cell(row=r, column=5, value=0.21)
c.font, c.number_format = BLUE, "0%"
ws.cell(row=r, column=6, value="=F%d*E%d" % (pec, r))
r += 1
ws.cell(row=r, column=2, value="PRESUPUESTO TOTAL (IVA incluido)").font = Font(name=F, bold=True, size=12)
ws.cell(row=r, column=6, value="=F%d+F%d" % (pec, r - 1)).font = Font(name=F, bold=True, size=12)
for rr in range(pem, r + 1):
    ws.cell(row=rr, column=6).number_format = '#,##0.00 "€"'
setw(ws, {"A": 8, "B": 70, "C": 6, "D": 11, "E": 12, "F": 15})

# ------------------------------------------------------------------ 5. Comprobaciones (Rev. 1)
ws = wb.create_sheet("Comprobaciones Rev1")
ws["A1"] = "Comprobaciones normativas automáticas (RD 346/2011, anexo III) · Rev. 1"
ws["A1"].font = Font(name=F, bold=True, size=12)
cp = d["comprobaciones"]
r = 3
ws.cell(row=r, column=1, value="Canalización principal: registro cada 30 m (5.8 c)").font = BOLD
r += 1
hdr(ws, r, ["Tramo", "Longitud (m)", "Máx. entre registros (m)", "¿Cumple?"])
for k, v in cp["principal_30m"].items():
    r += 1
    for j, val in enumerate([k, v["L"], v["max_entre_registros"], "Sí" if v["cumple_30m"] else "NO"]):
        ws.cell(row=r, column=1 + j, value=val).border = BOX
r += 2
ws.cell(row=r, column=1, value="Canalización secundaria: ≤ 15 m y ≤ 2 curvas entre registros (5.10)").font = BOLD
r += 1
hdr(ws, r, ["Tramo", "Longitud total (m)", "Subtramos (m · curvas)", "¿Cumple?"])
for k, v in cp["secundaria"].items():
    r += 1
    sub = " | ".join("%.2f m · %d" % (L, c) for L, c in v["tramos"])
    for j, val in enumerate([k, v["L"], sub, "Sí" if v["cumple"] else "NO"]):
        ws.cell(row=r, column=1 + j, value=val).border = BOX
r += 2
ws.cell(row=r, column=1, value="Registros de toma en estancias comunes (5.13: mínimo 3; anexo I 3.5.3: ≥ 1 RTV)").font = BOLD
r += 1
hdr(ws, r, ["Estancia", "RTV", "RJ45", "TBA"])
for k, v in cp["tomas_ec"].items():
    r += 1
    for j, val in enumerate([k, v["RTV"], v["CPT"], v["TBA"]]):
        ws.cell(row=r, column=1 + j, value=val).border = BOX
r += 2
ws.cell(row=r, column=1, value="PAU a efectos de canalización (nota 1)").font = BOLD
ws.cell(row=r, column=2, value=cp["pau_infra"])
ws.cell(row=r + 1, column=1, value="Tubos de la canalización principal")
ws.cell(row=r + 1, column=2, value=cp["tubos_principal"])
ws.cell(row=r + 2, column=1, value="Margen RTV mínimo (dB)")
ws.cell(row=r + 2, column=2, value=d["rtv"]["margen"])
setw(ws, {"A": 46, "B": 20, "C": 40, "D": 12})

for sh in wb.worksheets:
    for row in sh.iter_rows():
        for c in row:
            if c.font and c.font.name != F:
                c.font = Font(name=F, bold=c.font.bold, italic=c.font.italic, color=c.font.color, size=c.font.size)
wb.save(OUT)
print("OK", OUT)
