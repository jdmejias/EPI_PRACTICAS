# -*- coding: utf-8 -*-
"""
Genera Calculos/Calculos_Tablas_Memoria.xlsx: un libro con FÓRMULAS que reproduce, paso a paso, el cálculo de
las tablas numéricas de la memoria técnica (Tablas 1-8, 10, 11 y 15-21) y el balance óptico.

  - Celdas amarillas: datos de entrada (trazado, hipótesis de catálogo, elementos elegidos, precios).
  - Celdas verdes: resultados que aparecen en la memoria.
  - Todo lo demás se calcula con fórmulas de Excel: si se cambia un dato, se recalcula.

Los datos de entrada se leen de Calculos/diseno_ict.json (salida de fuentes/sesion2/diseno_ict.py). El libro se
escribe directamente en formato .xlsx (sin openpyxl) y Excel recalcula todas las fórmulas al abrirlo.

Uso: python generar_calculos_tablas.py [diseno_ict.json] [salida.xlsx]
"""
import json
import os
import sys
import zipfile
from xml.sax.saxutils import escape

AQUI = os.path.dirname(os.path.abspath(__file__))
JSON = sys.argv[1] if len(sys.argv) > 1 else os.path.join(AQUI, "..", "..", "Calculos", "diseno_ict.json")
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(AQUI, "..", "..", "Calculos", "Calculos_Tablas_Memoria.xlsx")
D = json.load(open(JSON, encoding="utf-8-sig"))

# ------------------------------------------------------------------ estilos (índices de cellXfs)
ST = dict(default=0, title=1, head=2, text=3, inp=4, inp_g=5, f1=6, res=7, note=8, f2=9, eur=10, eur_res=11,
          inp_t=12, f_c=13, bold=14, inp_eur=15, f0=16, res_t=17, sub=18)

STYLES = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
<numFmts count="3"><numFmt numFmtId="164" formatCode="0.0"/><numFmt numFmtId="165" formatCode="0.00"/>
<numFmt numFmtId="166" formatCode="#,##0.00\\ &quot;€&quot;"/></numFmts>
<fonts count="5">
<font><sz val="10"/><name val="Calibri"/><family val="2"/></font>
<font><b/><sz val="10"/><name val="Calibri"/><family val="2"/></font>
<font><b/><sz val="13"/><color rgb="FF1F3864"/><name val="Calibri"/><family val="2"/></font>
<font><i/><sz val="9"/><color rgb="FF595959"/><name val="Calibri"/><family val="2"/></font>
<font><b/><sz val="11"/><color rgb="FF1F3864"/><name val="Calibri"/><family val="2"/></font>
</fonts>
<fills count="5">
<fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill>
<fill><patternFill patternType="solid"><fgColor rgb="FFDDEBF7"/><bgColor indexed="64"/></patternFill></fill>
<fill><patternFill patternType="solid"><fgColor rgb="FFFFF2CC"/><bgColor indexed="64"/></patternFill></fill>
<fill><patternFill patternType="solid"><fgColor rgb="FFE2EFDA"/><bgColor indexed="64"/></patternFill></fill>
</fills>
<borders count="2"><border><left/><right/><top/><bottom/><diagonal/></border>
<border><left style="thin"><color rgb="FFA6A6A6"/></left><right style="thin"><color rgb="FFA6A6A6"/></right>
<top style="thin"><color rgb="FFA6A6A6"/></top><bottom style="thin"><color rgb="FFA6A6A6"/></bottom><diagonal/></border></borders>
<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>
<cellXfs count="19">
<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>
<xf numFmtId="0" fontId="2" fillId="0" borderId="0" xfId="0" applyFont="1"/>
<xf numFmtId="0" fontId="1" fillId="2" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="center" wrapText="1"/></xf>
<xf numFmtId="0" fontId="0" fillId="0" borderId="1" xfId="0" applyBorder="1" applyAlignment="1"><alignment vertical="center" wrapText="1"/></xf>
<xf numFmtId="164" fontId="0" fillId="3" borderId="1" xfId="0" applyNumberFormat="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center"/></xf>
<xf numFmtId="0" fontId="0" fillId="3" borderId="1" xfId="0" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center"/></xf>
<xf numFmtId="164" fontId="0" fillId="0" borderId="1" xfId="0" applyNumberFormat="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center"/></xf>
<xf numFmtId="164" fontId="1" fillId="4" borderId="1" xfId="0" applyNumberFormat="1" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center"/></xf>
<xf numFmtId="0" fontId="3" fillId="0" borderId="0" xfId="0" applyFont="1" applyAlignment="1"><alignment vertical="top" wrapText="0"/></xf>
<xf numFmtId="165" fontId="0" fillId="0" borderId="1" xfId="0" applyNumberFormat="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center"/></xf>
<xf numFmtId="166" fontId="0" fillId="0" borderId="1" xfId="0" applyNumberFormat="1" applyBorder="1"/>
<xf numFmtId="166" fontId="1" fillId="4" borderId="1" xfId="0" applyNumberFormat="1" applyFont="1" applyFill="1" applyBorder="1"/>
<xf numFmtId="0" fontId="0" fillId="3" borderId="1" xfId="0" applyFill="1" applyBorder="1" applyAlignment="1"><alignment vertical="center" wrapText="1"/></xf>
<xf numFmtId="0" fontId="0" fillId="0" borderId="1" xfId="0" applyBorder="1" applyAlignment="1"><alignment horizontal="center"/></xf>
<xf numFmtId="0" fontId="1" fillId="0" borderId="1" xfId="0" applyFont="1" applyBorder="1" applyAlignment="1"><alignment vertical="center" wrapText="1"/></xf>
<xf numFmtId="166" fontId="0" fillId="3" borderId="1" xfId="0" applyNumberFormat="1" applyFill="1" applyBorder="1"/>
<xf numFmtId="1" fontId="0" fillId="0" borderId="1" xfId="0" applyNumberFormat="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center"/></xf>
<xf numFmtId="0" fontId="1" fillId="4" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center"/></xf>
<xf numFmtId="0" fontId="4" fillId="0" borderId="0" xfId="0" applyFont="1"/>
</cellXfs>
<cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles>
</styleSheet>"""


def col(n):
    s = ""
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


class Sheet:
    def __init__(self, name, widths):
        self.name, self.widths, self.cells, self.merges = name, widths, {}, []

    def ref(self, r, c, absolute=False):
        """Referencia a esta hoja desde otra (con comillas, siempre válida)."""
        a = "$%s$%d" % (col(c), r) if absolute else "%s%d" % (col(c), r)
        return "'%s'!%s" % (self.name, a)

    def put(self, r, c, v, st="default"):
        self.cells[(r, c)] = (v, ST[st])

    def row(self, r, c0, values, st="default"):
        for i, v in enumerate(values):
            self.put(r, c0 + i, v, st if isinstance(st, str) else st[i])

    def xml(self):
        rows = {}
        for (r, c), v in self.cells.items():
            rows.setdefault(r, []).append((c, v))
        out = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
               '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
               'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">',
               '<sheetViews><sheetView workbookViewId="0" zoomScale="100"/></sheetViews>',
               '<sheetFormatPr defaultRowHeight="13.8"/><cols>']
        for i, w in enumerate(self.widths, 1):
            out.append('<col min="%d" max="%d" width="%s" customWidth="1"/>' % (i, i, w))
        out.append('</cols><sheetData>')
        for r in sorted(rows):
            out.append('<row r="%d">' % r)
            for c, (v, s) in sorted(rows[r]):
                a = "%s%d" % (col(c), r)
                if v is None or v == "":
                    out.append('<c r="%s" s="%d"/>' % (a, s))
                elif isinstance(v, str) and v.startswith("="):
                    out.append('<c r="%s" s="%d"><f>%s</f></c>' % (a, s, escape(v[1:])))
                elif isinstance(v, str):
                    out.append('<c r="%s" s="%d" t="inlineStr"><is><t xml:space="preserve">%s</t></is></c>'
                               % (a, s, escape(v)))
                else:
                    out.append('<c r="%s" s="%d"><v>%r</v></c>' % (a, s, float(v) if isinstance(v, float) else v))
            out.append('</row>')
        out.append('</sheetData>')
        if self.merges:
            out.append('<mergeCells count="%d">%s</mergeCells>' % (
                len(self.merges), "".join('<mergeCell ref="%s"/>' % m for m in self.merges)))
        out.append('<pageMargins left="0.5" right="0.5" top="0.6" bottom="0.6" header="0.3" footer="0.3"/>'
                   '<pageSetup paperSize="9" orientation="landscape" fitToHeight="0"/></worksheet>')
        return "".join(out)


def save(sheets, path):
    ct = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
          '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">',
          '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>',
          '<Default Extension="xml" ContentType="application/xml"/>',
          '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>',
          '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>']
    wb = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
          '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
          'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets>']
    rels = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">']
    for i, s in enumerate(sheets, 1):
        ct.append('<Override PartName="/xl/worksheets/sheet%d.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>' % i)
        wb.append('<sheet name="%s" sheetId="%d" r:id="rId%d"/>' % (escape(s.name), i, i))
        rels.append('<Relationship Id="rId%d" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet%d.xml"/>' % (i, i))
    n = len(sheets) + 1
    rels.append('<Relationship Id="rId%d" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>' % n)
    ct.append('</Types>')
    wb.append('</sheets><calcPr calcId="191029" fullCalcOnLoad="1"/></workbook>')
    rels.append('</Relationships>')
    root = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>'
            '</Relationships>')
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", "".join(ct))
        z.writestr("_rels/.rels", root)
        z.writestr("xl/workbook.xml", "".join(wb))
        z.writestr("xl/_rels/workbook.xml.rels", "".join(rels))
        z.writestr("xl/styles.xml", STYLES)
        for i, s in enumerate(sheets, 1):
            z.writestr("xl/worksheets/sheet%d.xml" % i, s.xml())


# ================================================================== datos comunes
HOUSES = ["V%02d" % i for i in range(1, 14)]
LSEC = D["L_secundaria"]                     # RS-PAU (canalización secundaria, m)
EXTRA_ACOM = 2.0                             # m que el cálculo añade a la secundaria (subida al RTR y coca)
L_ZC1 = D["L_zc1"]                           # RITU -> RTR de ZC1 (m)
RIU = {pl: {e: L for e, sv, L in lst if sv == "RTV"} for pl, lst in D["riu"].items()}
INT_HOUSE = (min(min(v.values()) for v in RIU.values()), max(max(v.values()) for v in RIU.values()))
INT_EC = {k: sorted(L for e, sv, L in lst if sv == "RTV") for k, lst in D["riu_ec"].items()}
NAMES_EC = {k: [e for e, sv, L in sorted(lst, key=lambda t: t[2]) if sv == "RTV"] for k, lst in D["riu_ec"].items()}
DER = D["rtv"]["derivadores"]
TBA = D["tba"]
RS_OF = {p: rs for rs, v in DER.items() for p in v["paus"]}
# Ramales en el orden de la señal (Rev. 3: Norte RS1-RS4 desde RCD1, Sur RS5-RS8 desde RCD2)
RAMAL_RS = {k: list(v["per_rs"].keys()) for k, v in D["ramales"].items()}
RAMAL_OF = {rs: k for k, v in RAMAL_RS.items() for rs in v}
ORIGEN = {"Norte": "RCD1", "Sur": "RCD2"}
FIRST_SEG = {}
for _ram, _rss in RAMAL_RS.items():
    for _k, _rs in enumerate(_rss):
        FIRST_SEG[_rs] = "%s-%s" % (ORIGEN[_ram] if _k == 0 else _rss[_k - 1], _rs)
ORDER_RTV = ["ZC1"] + [p for ram in ("Norte", "Sur") for rs in RAMAL_RS[ram] for p in DER[rs]["paus"]]
USES = {"REP2": ", ".join(["RITU (separa Norte y Sur)"] + [rs for rs, v in DER.items()
                                                           if v["elemento"] == "repartidor" and v["salidas"] == 2]),
        "REP4": ", ".join(rs for rs, v in DER.items() if v["elemento"] == "repartidor" and v["salidas"] == 4)
        or "No se usa en la Rev. 3"}


def acometida(p):
    if p == "ZC1":
        return round(L_ZC1 + EXTRA_ACOM, 2)
    return round(LSEC["%s-%s" % (RS_OF[p], p)] + EXTRA_ACOM, 2)


def interior(p):
    if p in HOUSES:
        return INT_HOUSE, ("Dormitorio 2 (P1)", "Dormitorio 3 (P1)")
    if p == "LC1":
        return (3.0, 25.0), ("toma futura cercana (hipótesis)", "toma futura lejana (hipótesis)")
    n = NAMES_EC[p]
    return (INT_EC[p][0], INT_EC[p][-1]), (n[0], n[-1])


sheets = []

# ================================================================== Hoja: hipótesis (Tabla 6)
H = Sheet("T6 Hipótesis", [42, 11, 11, 11, 11, 11, 11, 46])
FREQ = ["470 MHz", "694 MHz", "950 MHz", "2150 MHz", "FM 100 MHz", "DAB 200 MHz"]
t, lo = D["rtv"]["tablas"], D["rtv"]["tablas_lo"]
H.put(1, 1, "Tabla 6 · Hipótesis de cálculo de la red RTV (valores típicos de catálogo, dB)", "title")
H.put(2, 1, "Datos de entrada (amarillo). Las pérdidas de los elementos son hipótesis: se sustituyen por las del "
            "fabricante elegido y todo el libro se recalcula.", "note")
H.row(4, 1, ["Elemento"] + FREQ + ["Dónde se usa"], "head")
HROW = {}
hyp = [("RG11", "Cable RG-11 (dB/100 m)", t["RG11"] + lo["RG11"], "Troncal de distribución (hoja Troncal)"),
       ("RG6", "Cable RG-6 (dB/100 m)", t["RG6"] + lo["RG6"], "Acometida RS → PAU y cable interior PAU → toma"),
       ("REP2", "Repartidor 2 salidas", t["REP2"] + lo["REP2"], USES["REP2"] + " (final de ramal)"),
       ("REP4", "Repartidor 4 salidas (2 de 2 s. en cascada)", None, USES["REP4"]),
       ("D2", "Derivador 2 salidas: pérdida de inserción", t["D2"] + lo["D2"], "Cada derivador que se atraviesa (paso)"),
       ("D4", "Derivador 4 salidas: pérdida de inserción", t["D4"] + lo["D4"], "No se usa (no hay derivadores de 4 s.)"),
       ("DIST6", "Distribuidor 6 salidas (PAU de vivienda)", t["DIST6"] + lo["DIST6"], "RTR de las viviendas V01–V13"),
       ("DIST2", "Distribuidor 2 salidas (PAU de LC1, ZC1, ZC2)", t["DIST2"] + lo["DIST2"], "RTR de LC1, ZC1 y ZC2"),
       ("TOMA", "Toma BAT RTV", t["TOMA"] + lo["TOMA"], "Toma final")]
r = 5
for key, label, vals, use in hyp:
    HROW[key] = r
    H.put(r, 1, label, "text")
    for i in range(6):
        if key == "REP4":
            H.put(r, 2 + i, "=2*%s%d" % (col(2 + i), HROW["REP2"]), "f1")
        else:
            H.put(r, 2 + i, vals[i], "inp")
    H.put(r, 8, use, "text")
    r += 1
H.put(15, 1, "Cabecera y límites del anexo I 4.5", "sub")
H.row(16, 1, ["Concepto"] + FREQ + ["Origen"], "head")
S_all = D["rtv"]["S"] + D["rtv"]["S_lo"]
HROW["S"], HROW["MIN"], HROW["MAX"] = 17, 18, 19
H.put(17, 1, "Nivel de salida de cabecera (dBµV)", "text")
H.put(18, 1, "Nivel mínimo en toma (dBµV)", "text")
H.put(19, 1, "Nivel máximo en toma (dBµV)", "text")
for i in range(6):
    H.put(17, 2 + i, S_all[i], "inp")
    H.put(18, 2 + i, [47, 47, 47, 47, 40, 30][i], "inp")
    H.put(19, 2 + i, [70, 70, 77, 77, 70, 70][i], "inp")
H.put(17, 8, "Elegido por el script para maximizar el margen mínimo", "text")
H.put(18, 8, "TDT 47–70 · FI-SAT 47–77 · FM 40–70 · DAB 30–70", "text")
H.put(19, 8, "Anexo I 4.5 del RD 346/2011", "text")
H.put(21, 1, "Longitudes fijas del trazado", "sub")
H.row(22, 1, ["Concepto", "Valor (m)"], "head")
HROW["EXTRA"], HROW["COCA"], HROW["CONEX"] = 23, 24, 25
H.row(23, 1, ["Metros añadidos a la canalización secundaria (subida al RTR y coca)", EXTRA_ACOM], ["text", "inp"])
H.row(24, 1, ["Coca del troncal en cada registro secundario", 1.5], ["text", "inp"])
H.row(25, 1, ["Tubo de conexión arqueta → registro de superficie (por RS, se sube y se baja)",
              D["L_conexion"]["RS1"]], ["text", "inp"])


def hp(key, i, absolute=True):
    """Referencia a la hipótesis 'key' en la frecuencia i (0..5)."""
    return H.ref(HROW[key], 2 + i, absolute)


# ================================================================== Hoja: troncal
T = Sheet("Troncal", [10, 10, 14, 16, 16, 12, 18, 16, 18, 20])
T.put(1, 1, "Troncal RG-11: metros desde el RITU hasta cada registro secundario", "title")
T.put(2, 1, "Troncal del tramo = canalización del tramo + cabeza del ramal (solo en el 1.er RS: RITU–RCD1, y en el "
            "Sur además RCD1–RCD2) + coca + subida y bajada al registro de superficie. Se acumula por ramal.", "note")
T.row(4, 1, ["Ramal", "Registro", "Tramo", "Canalización del tramo (m)", "Cabeza del ramal (m)", "Coca (m)",
             "Subida + bajada al registro de superficie (m)", "Troncal del tramo (m)",
             "Troncal acumulada hasta el RS (m)", "Derivadores atravesados antes del RS"], "head")
T.put(3, 1, "RITU–RCD1 (m):", "bold")
T.put(3, 4, D["L_principal"]["RITU-RCD1"], "inp")
T.put(3, 5, "RCD1–RCD2 (m):", "bold")
T.put(3, 6, D["L_principal"]["RCD1-RCD2"], "inp")
TROW = {}
r = 5
for ramal, rss in RAMAL_RS.items():
    for k, rs in enumerate(rss):
        TROW[rs] = r
        T.put(r, 1, ramal, "f_c")
        T.put(r, 2, rs, "f_c")
        T.put(r, 3, FIRST_SEG[rs], "f_c")
        T.put(r, 4, D["L_principal"][FIRST_SEG[rs]], "inp")
        T.put(r, 5, (("=$D$3" if ramal == "Norte" else "=$D$3+$F$3") if k == 0 else 0), "f1")
        T.put(r, 6, "=" + H.ref(HROW["COCA"], 2, True), "f1")
        T.put(r, 7, "=2*" + H.ref(HROW["CONEX"], 2, True), "f1")
        T.put(r, 8, "=D%d+E%d+F%d+G%d" % (r, r, r, r), "f1")
        T.put(r, 9, ("=H%d" % r) if k == 0 else ("=I%d+H%d" % (r - 1, r)), "res")
        T.put(r, 10, 0 if k == 0 else "=J%d+1" % (r - 1), "f0")
        r += 1
T.put(r + 1, 1, "Ejemplo: hasta RS1 hay 15,2 + 37,2 + 1,5 + 2 × 2,0 = 57,9 m de RG-11; hasta RS5, 15,2 + 8,5 + 21,2 + "
                "5,5 = 50,4 m. Son los «metros hasta el primer elemento» y «entre plantas» de CAST60.", "note")

# ================================================================== Hoja: Tablas 4 y 5 (niveles RTV)
N = Sheet("T4-T5 Niveles RTV", [8, 9, 8, 8, 30, 12, 9, 10, 10, 10, 10, 10, 10, 8] + [9] * 12 + [9, 10, 10])
N.put(1, 1, "Tablas 4 y 5 · Elementos de cada registro y nivel en la mejor y la peor toma de cada PAU", "title")
N.put(2, 1, "Pérdida = repartidor RITU + paso derivador ZC1 (ramal Norte) + RG-11 × m/100 + derivadores atravesados × "
            "inserción + derivación o reparto del RS + RG-6 × (acometida + interior)/100 + PAU + toma.  "
            "Nivel = salida de cabecera − pérdida.", "note")
N.put(4, 1, "Tabla 4 · Derivadores y repartidores (uno por cable)", "sub")
N.row(5, 1, ["Ubicación", "Código", "Derivación (dB)", "Salidas", "Sirve a", "Salidas libres"], "head")
N4 = {}
r = 6
for k, v in DER.items():
    N4[k] = r
    code = "DER" if v["elemento"] == "derivador" else ("REP4" if v["salidas"] == 4 else "REP2")
    N.put(r, 1, k, "f_c")
    N.put(r, 2, code, "inp_g")
    N.put(r, 3, v["tap"] if v["tap"] is not None else 0, "inp_g")
    N.put(r, 4, v["salidas"], "inp_g")
    N.put(r, 5, ", ".join(v["paus"]), "text")
    N.put(r, 6, "=D%d-%d" % (r, len(v["paus"])), "f0")
    r += 1
T4_END = r - 1
N.put(r, 1, "Código: DER = derivador de 2 salidas (se usa su derivación); REP2 / REP4 = repartidor final de ramal "
            "(se usa la pérdida de la Tabla 6). La derivación la elige el script probando 10–30 dB y quedándose con la de "
            "más margen.", "note")

R0 = 18
N.put(R0 - 2, 1, "Tabla 5 · Cálculo de la mejor y la peor toma de cada PAU", "sub")
hdr = ["PAU", "Registro", "Toma", "Ramal", "Estancia (toma calculada)", "Clave",
       "Paso deriv. ZC1 (0/1)", "Troncal RG-11 (m)", "Deriv. atravesados", "Código RS",
       "Derivación (dB)", "Acometida RG-6 (m)", "Interior RG-6 (m)", "Salidas PAU"]
hdr += ["Pérdida " + f for f in FREQ] + ["Nivel " + f for f in FREQ] + ["¿Cumple?", "Margen TDT/SAT (dB)",
                                                                         "Margen FM/DAB (dB)"]
N.row(R0 - 1, 1, hdr, "head")
r = R0
NROWS = []
for p in ORDER_RTV:
    rs = "RITU" if p == "ZC1" else RS_OF[p]
    (dmin, dmax), (nm0, nm1) = interior(p)
    for tag, dint, nm in (("mejor", dmin, nm0), ("peor", dmax, nm1)):
        NROWS.append((p, tag, r))
        N.put(r, 1, p, "f_c")
        N.put(r, 2, rs, "f_c")
        N.put(r, 3, tag, "f_c")
        N.put(r, 4, "—" if p == "ZC1" else RAMAL_OF[rs], "f_c")
        N.put(r, 5, nm, "text")
        N.put(r, 6, '=A%d&"·"&C%d' % (r, r), "f_c")
        N.put(r, 7, '=IF(D%d="Norte",1,0)' % r, "f0")
        tr = "%s:%s" % (T.ref(5, 2, True).split("!")[1], T.ref(max(TROW.values()), 10, True).split("!")[1])
        N.put(r, 8, "=IFERROR(VLOOKUP(B%d,'Troncal'!%s,8,FALSE),0)" % (r, tr), "f1")
        N.put(r, 9, "=IFERROR(VLOOKUP(B%d,'Troncal'!%s,9,FALSE),0)" % (r, tr), "f0")
        N.put(r, 10, "=VLOOKUP(B%d,$A$6:$C$%d,2,FALSE)" % (r, T4_END), "f_c")
        N.put(r, 11, "=VLOOKUP(B%d,$A$6:$C$%d,3,FALSE)" % (r, T4_END), "f0")
        N.put(r, 12, acometida(p), "inp")
        N.put(r, 13, round(dint, 2), "inp")
        N.put(r, 14, 6 if p in HOUSES else 2, "inp_g")
        for i in range(6):
            c = 15 + i
            f = ("={rep2}+G{r}*{d2}+{rg11}*H{r}/100+I{r}*{d2}"
                 "+IF(J{r}=\"REP4\",{rep4},IF(J{r}=\"REP2\",{rep2},K{r}))"
                 "+{rg6}*(L{r}+M{r})/100+IF(N{r}=6,{d6},{d2p})+{toma}").format(
                r=r, rep2=hp("REP2", i), d2=hp("D2", i), rg11=hp("RG11", i), rep4=hp("REP4", i), rg6=hp("RG6", i),
                d6=hp("DIST6", i), d2p=hp("DIST2", i), toma=hp("TOMA", i))
            N.put(r, c, f, "f1")
            N.put(r, c + 6, "=%s-%s%d" % (hp("S", i), col(c), r), "res")
        lv = [col(21 + i) for i in range(6)]
        conds = ",".join("%s%d>=%s,%s%d<=%s" % (lv[i], r, hp("MIN", i), lv[i], r, hp("MAX", i)) for i in range(6))
        N.put(r, 27, '=IF(AND(%s),"Sí","NO")' % conds, "res_t")
        m4 = ",".join("%s%d-%s,%s-%s%d" % (lv[i], r, hp("MIN", i), hp("MAX", i), lv[i], r) for i in range(4))
        m2 = ",".join("%s%d-%s,%s-%s%d" % (lv[i], r, hp("MIN", i), hp("MAX", i), lv[i], r) for i in (4, 5))
        N.put(r, 28, "=MIN(%s)" % m4, "f1")
        N.put(r, 29, "=MIN(%s)" % m2, "f1")
        r += 1
NEND = r - 1
r += 1
N.put(r, 1, "Resumen (texto del apartado 1.2.1)", "sub")
N.row(r + 1, 5, ["Concepto"] + [""] * 9, "head")
for i in range(6):
    N.put(r + 1, 21 + i, FREQ[i], "head")
N.put(r + 2, 5, "Nivel mínimo en toma (dBµV)", "bold")
N.put(r + 3, 5, "Nivel máximo en toma (dBµV)", "bold")
for i in range(6):
    c = col(21 + i)
    N.put(r + 2, 21 + i, "=MIN(%s%d:%s%d)" % (c, R0, c, NEND), "res")
    N.put(r + 3, 21 + i, "=MAX(%s%d:%s%d)" % (c, R0, c, NEND), "res")
N.put(r + 4, 5, "Margen mínimo TDT/SAT y FM/DAB (dB)", "bold")
N.put(r + 4, 28, "=MIN(AB%d:AB%d)" % (R0, NEND), "res")
N.put(r + 4, 29, "=MIN(AC%d:AC%d)" % (R0, NEND), "res")
N.put(r + 5, 5, "PAU con el margen mínimo", "bold")
N.put(r + 5, 28, "=INDEX(F%d:F%d,MATCH(AB%d,AB%d:AB%d,0))" % (R0, NEND, r + 4, R0, NEND), "res_t")
NSUM = r + 2

# ================================================================== Hoja: desglose de una toma
X = Sheet("Desglose toma", [46, 12, 12, 12, 12, 12, 12, 40])
X.put(1, 1, "Desglose de la pérdida de una toma, elemento por elemento", "title")
X.put(2, 1, "Escribe el PAU y la toma (mejor / peor) en las celdas amarillas: la tabla sigue el camino de la señal "
            "desde la cabecera hasta esa toma.", "note")
X.row(4, 1, ["PAU", "ZC2"], ["bold", "inp_g"])
X.row(5, 1, ["Toma (mejor / peor)", "peor"], ["bold", "inp_g"])
X.row(6, 1, ["Fila en la hoja «T4-T5 Niveles RTV»",
             "=MATCH(B4&\"·\"&B5,'T4-T5 Niveles RTV'!$F$1:$F$%d,0)" % NEND], ["bold", "f0"])


def nv(c):
    return "INDEX('T4-T5 Niveles RTV'!$%s$1:$%s$%d,$B$6)" % (col(c), col(c), NEND)


X.row(7, 1, ["Estancia", "=" + nv(5)], ["bold", "text"])
X.row(9, 1, ["Elemento del camino"] + FREQ + ["Cómo se calcula"], "head")
steps = [
    ("Salida de cabecera (dBµV)", lambda i: "=" + hp("S", i), "Tabla 6"),
    ("Repartidor de 2 salidas del RITU", lambda i: "=-" + hp("REP2", i), "Separa los ramales Norte y Sur"),
    ("Paso por el derivador de ZC1 (solo ramal Norte)", lambda i: "=-%s*%s" % (nv(7), hp("D2", i)),
     "Inserción del derivador del RITU"),
    ("=\"Troncal RG-11 (\"&FIXED(%s,1)&\" m)\"" % nv(8), lambda i: "=-%s*%s/100" % (hp("RG11", i), nv(8)),
     "dB/100 m × metros (hoja Troncal)"),
    ("=\"Derivadores atravesados (\"&%s&\")\"" % nv(9), lambda i: "=-%s*%s" % (nv(9), hp("D2", i)),
     "nº de RS anteriores × inserción"),
    ("=\"Elemento del \"&%s&\" (\"&%s&\")\"" % (nv(2), nv(10)),
     lambda i: "=-IF({j}=\"REP4\",{r4},IF({j}=\"REP2\",{r2},{k}))".format(j=nv(10), r4=hp("REP4", i), r2=hp("REP2", i),
                                                                         k=nv(11)),
     "Derivación (DER) o pérdida del repartidor final"),
    ("=\"Acometida RG-6 (\"&FIXED(%s,2)&\" m)\"" % nv(12), lambda i: "=-%s*%s/100" % (hp("RG6", i), nv(12)),
     "dB/100 m × metros"),
    ("=\"PAU de \"&%s&\" salidas\"" % nv(14), lambda i: "=-IF(%s=6,%s,%s)" % (nv(14), hp("DIST6", i), hp("DIST2", i)),
     "Distribuidor del RTR"),
    ("=\"Cable interior RG-6 (\"&FIXED(%s,2)&\" m)\"" % nv(13), lambda i: "=-%s*%s/100" % (hp("RG6", i), nv(13)),
     "dB/100 m × metros hasta la toma"),
    ("Toma BAT", lambda i: "=-" + hp("TOMA", i), "Tabla 6"),
]
r = 10
for label, fn, how in steps:
    X.put(r, 1, label, "text")
    for i in range(6):
        X.put(r, 2 + i, fn(i), "inp" if r == 10 else "f2")
    X.put(r, 8, how, "text")
    r += 1
X.put(r, 1, "Pérdida total (dB)", "bold")
X.put(r + 1, 1, "Nivel en la toma (dBµV)", "bold")
X.put(r + 2, 1, "Límites (dBµV)", "bold")
X.put(r + 3, 1, "¿Cumple?", "bold")
for i in range(6):
    c = col(2 + i)
    X.put(r, 2 + i, "=-SUM(%s11:%s%d)" % (c, c, r - 1), "f1")
    X.put(r + 1, 2 + i, "=SUM(%s10:%s%d)" % (c, c, r - 1), "res")
    X.put(r + 2, 2 + i, '=%s&" – "&%s' % (hp("MIN", i), hp("MAX", i)), "f_c")
    X.put(r + 3, 2 + i, '=IF(AND(%s%d>=%s,%s%d<=%s),"Sí","NO")' % (c, r + 1, hp("MIN", i), c, r + 1, hp("MAX", i)),
          "res_t")
X.put(r + 1, 8, "Debe coincidir con la Tabla 5", "text")

# ================================================================== Hoja: Tabla 7 (cabecera)
C = Sheet("T7 Cabecera", [24, 10, 10, 10, 10, 10, 10, 11, 11, 12, 11, 12, 11, 12, 11, 11, 9])
C.put(1, 1, "Tabla 7 · Ganancia, C/N e intermodulación (C/I) de la cabecera en la peor toma", "title")
C.put(2, 1, "G = salida − entrada · A = pérdida hasta la peor toma = S − nivel mínimo + L mezclador · Friis: F = F amp "
            "+ (A − 1)/G · C/N = entrada − ruido térmico − F · C/I = 35 + 2 × (S máx − salida)", "note")
C.row(4, 1, ["Constante", "Valor"], "head")
consts = [("Pérdida del mezclador L (dB)", 4), ("Figura de ruido del amplificador F (dB)", 9),
          ("C/I de referencia a la salida máxima (dB)", 35), ("C/N del enlace de satélite (dB, parábola 80 cm)", 14),
          ("Constante de Boltzmann k (J/K)", 1.380649e-23), ("Temperatura T (K)", 290), ("Impedancia R (Ω)", 75)]
for k, (lab, v) in enumerate(consts):
    C.put(5 + k, 1, lab, "text")
    C.put(5 + k, 2, v, "inp_g")
LM, FA, CI, CNS, KB, TK, RZ = ("$B$%d" % (5 + k) for k in range(7))
C.row(13, 1, ["Banda", "Salida cabecera S (dBµV)", "Entrada amplif. (dBµV)", "Ancho de banda (MHz)",
              "S máx para C/I ref. (dBµV)", "C/N mín. (dB)", "C/I mín. (dB)", "Salida amplif. (dBµV)",
              "Ganancia G (dB)", "Peor nivel en toma (dBµV)", "A hasta la peor toma (dB)", "F conjunto (dB)",
              "Ruido térmico (dBµV)", "C/N (dB)", "C/I (dB)", "¿Cumple?"], "head")
bands = [("TDT 470 MHz (canal 21)", 0, 60, 7.61, 110, 25, 30), ("TDT 694 MHz (canal 48)", 1, 58, 7.61, 110, 25, 30),
         ("FI-SAT 950 MHz", 2, 75, 36, 125, 11, 18), ("FI-SAT 2150 MHz", 3, 72, 36, 125, 11, 18),
         ("FM 100 MHz", 4, 55, 0.2, 110, 38, None), ("DAB 200 MHz", 5, 45, 1.536, 110, 18, 30)]
r = 14
for name, i, sin, bw, smax, cnm, cim in bands:
    C.put(r, 1, name, "text")
    C.put(r, 2, "=" + hp("S", i), "f1")
    C.put(r, 3, sin, "inp")
    C.put(r, 4, bw, "inp_g")
    C.put(r, 5, smax, "inp")
    C.put(r, 6, cnm, "inp")
    C.put(r, 7, cim if cim is not None else "—", "inp" if cim is not None else "inp_g")
    C.put(r, 8, "=B%d+%s" % (r, LM), "f1")
    C.put(r, 9, "=H%d-C%d" % (r, r), "res")
    lvc = col(21 + i)
    C.put(r, 10, "=MIN('T4-T5 Niveles RTV'!%s%d:%s%d)" % (lvc, R0, lvc, NEND), "f1")
    C.put(r, 11, "=B%d-J%d+%s" % (r, r, LM), "f1")
    C.put(r, 12, "=10*LOG10(10^(%s/10)+(10^(K%d/10)-1)/10^(I%d/10))" % (FA, r, r), "f2")
    C.put(r, 13, "=10*LOG10(%s*%s*D%d*1E6*%s)+120" % (KB, TK, r, RZ), "f2")
    cn = "C%d-M%d-L%d" % (r, r, r)
    if name.startswith("FI-SAT"):
        C.put(r, 14, "=-10*LOG10(10^(-%s/10)+10^(-(%s)/10))" % (CNS, cn), "res")
    else:
        C.put(r, 14, "=" + cn, "res")
    C.put(r, 15, "=%s+2*(E%d-H%d)" % (CI, r, r), "res")
    ci_ok = "TRUE" if cim is None else "O%d>=G%d" % (r, r)
    C.put(r, 16, '=IF(AND(N%d>=F%d,%s),"Sí","NO")' % (r, r, ci_ok), "res_t")
    r += 1
C.put(r + 1, 1, "En satélite la C/N del amplificador se combina con la del enlace: C/N = −10·log(10^(−C/N enlace/10) "
                "+ 10^(−C/N amp/10)). Las entradas y S máx son hipótesis de diseño (medida de campo y catálogo).", "note")

# ================================================================== Hoja: Tabla 8 (TBA)
B = Sheet("T8 TBA", [10, 10, 9, 10, 10, 11, 11, 11, 12, 12, 12, 12, 10])
B.put(1, 1, "Tabla 8 · Atenuación TBA del registro principal coaxial a la entrada de cada PAU (dB)", "title")
B.put(2, 1, "Atenuación = repartidor RITU + paso derivador ZC1 (Norte) + RG-11 × m/100 + derivadores atravesados × "
            "inserción + derivación o reparto + RG-6 × acometida/100.  Límites: 29 dB en 5–65 MHz y 36 dB en 86–860 MHz.",
      "note")
FT = ["5 MHz", "65 MHz", "86 MHz", "860 MHz"]
B.row(4, 1, ["Hipótesis"] + FT, "head")
tt = TBA["tablas"]
BROW = {}
for k, (key, lab) in enumerate([("RG11", "RG-11 (dB/100 m)"), ("RG6", "RG-6 (dB/100 m)"), ("D2", "Deriv. 2 s. inserción"),
                                ("REP2", "Repartidor 2 s."), ("REP4", "Repartidor 4 s.")]):
    BROW[key] = 5 + k
    B.put(5 + k, 1, lab, "text")
    for i in range(4):
        B.put(5 + k, 2 + i, tt[key][i], "inp")
B.row(11, 1, ["Límite (dB)", 29, 29, 36, 36], ["bold", "inp", "inp", "inp", "inp"])


def bp(key, i):
    return "$%s$%d" % (col(2 + i), BROW[key])


B.row(13, 1, ["Ubicación", "Código", "Derivación (dB)"], "head")
B13 = {}
r = 14
for k, v in TBA["elementos"].items():
    B13[k] = r
    code = "DER" if v["elemento"] == "derivador" else ("REP4" if v["salidas"] == 4 else "REP2")
    B.row(r, 1, [k, code, v["tap"] if v["tap"] is not None else 0], ["f_c", "inp_g", "inp_g"])
    r += 1
B13_END = r - 1
r += 1
B.row(r, 1, ["PAU", "Registro", "Ramal", "Paso deriv. ZC1", "Troncal RG-11 (m)", "Deriv. atravesados", "Código RS",
             "Derivación (dB)", "Acometida RG-6 (m)"] + FT + ["¿Cumple?"], "head")
r += 1
BR0 = r
tr = "%s:%s" % (T.ref(5, 2, True).split("!")[1], T.ref(max(TROW.values()), 10, True).split("!")[1])
for row in TBA["filas"]:
    p = row[0]
    rs = "RITU" if p == "ZC1" else RS_OF[p]
    B.put(r, 1, p, "f_c")
    B.put(r, 2, rs, "f_c")
    B.put(r, 3, "—" if p == "ZC1" else RAMAL_OF[rs], "f_c")
    B.put(r, 4, '=IF(C%d="Norte",1,0)' % r, "f0")
    B.put(r, 5, "=IFERROR(VLOOKUP(B%d,'Troncal'!%s,8,FALSE),0)" % (r, tr), "f1")
    B.put(r, 6, "=IFERROR(VLOOKUP(B%d,'Troncal'!%s,9,FALSE),0)" % (r, tr), "f0")
    B.put(r, 7, "=VLOOKUP(B%d,$A$14:$C$%d,2,FALSE)" % (r, B13_END), "f_c")
    B.put(r, 8, "=VLOOKUP(B%d,$A$14:$C$%d,3,FALSE)" % (r, B13_END), "f0")
    B.put(r, 9, acometida(p), "inp")
    for i in range(4):
        f = ("={rep2}+D{r}*{d2}+{rg11}*E{r}/100+F{r}*{d2}+IF(G{r}=\"REP4\",{rep4},IF(G{r}=\"REP2\",{rep2},H{r}))"
             "+{rg6}*I{r}/100").format(r=r, rep2=bp("REP2", i), d2=bp("D2", i), rg11=bp("RG11", i),
                                        rep4=bp("REP4", i), rg6=bp("RG6", i))
        B.put(r, 10 + i, f, "res")
    B.put(r, 14, '=IF(AND(MAX(J%d:K%d)<=$B$11,MAX(L%d:M%d)<=$D$11),"Sí","NO")' % (r, r, r, r), "res_t")
    r += 1
BEND = r - 1
B.put(r + 1, 1, "Máximo retorno 5–65 MHz (dB)", "bold")
B.put(r + 1, 10, "=MAX(J%d:K%d)" % (BR0, BEND), "res")
B.put(r + 2, 1, "Máximo directo 86–860 MHz (dB)", "bold")
B.put(r + 2, 10, "=MAX(L%d:M%d)" % (BR0, BEND), "res")

# ================================================================== Hoja: Tablas 1-3
A = Sheet("T1-T3 Datos y cables", [34, 13, 13, 13, 13, 13, 13, 30])
A.put(1, 1, "Tablas 1, 2 y 3 · Datos de partida, dimensionado de cables y reparto por registro secundario", "title")
dd = D["datos"]
A.put(3, 1, "Tabla 1 · Datos de partida", "sub")
A.row(4, 1, ["Concepto", "Valor"], "head")
A.row(5, 1, ["Viviendas", dd["N_VIV"]], ["text", "inp_g"])
A.row(6, 1, ["Locales", dd["N_LOC"]], ["text", "inp_g"])
A.row(7, 1, ["Estancias comunes", dd["N_EC"]], ["text", "inp_g"])
A.row(8, 1, ["Estancias computables por vivienda", len(dd["estancias"])], ["text", "inp_g"])
A.row(9, 1, ["PAU de usuario (viviendas + locales)", "=B5+B6"], ["text", "res"])
A.row(10, 1, ["PAU a efectos de canalización (+ estancias comunes)", "=B9+B7"], ["text", "res"])
A.put(12, 1, "Tabla 2 · Dimensionado de cables (plantilla de la asignatura)", "sub")
A.row(13, 1, ["Red", "Por vivienda", "Por local", "Por est. común", "Necesidad", "Con 20 % reserva",
              "Redondeado", "Instalado"], "head")
A.row(14, 1, ["Pares CP (pares)", 2, 3, 2, "=B14*$B$5+C14*$B$6+D14*$B$7", "=E14*1.2", "=ROUNDUP(F14,0)",
              "52 pares (2 × 25 + 2)"], ["text", "inp_g", "inp_g", "inp_g", "res", "f1", "res", "text"])
A.row(15, 1, ["Pares trenzados CPT (cables)", 1, 1, 2, "=B15*$B$5+C15*$B$6+D15*$B$7", "=E15*1.2",
              "=ROUNDUP(F15,0)", "No se usa (> 100 m)"], ["text", "inp_g", "inp_g", "inp_g", "res", "f1", "res", "text"])
A.row(16, 1, ["Coaxial TBA (acometidas)", 1, 1, 2, "=B16*$B$5+C16*$B$6+D16*$B$7", "No aplicable", "=E16",
              "18 acometidas"], ["text", "inp_g", "inp_g", "inp_g", "res", "f_c", "res", "text"])
A.row(17, 1, ["Fibra óptica FO (fibras, 2 por acometida)", 2, 2, 4, "=B17*$B$5+C17*$B$6+D17*$B$7", "=E17*1.2",
              "=ROUNDUP(F17,0)", "52 fibras (2 × 24 + 4)"], ["text", "inp_g", "inp_g", "inp_g", "res", "f1", "res",
                                                            "text"])
A.put(19, 1, "Tabla 3 · Reparto por registro secundario", "sub")
A.row(20, 1, ["Ramal / registro", "Viviendas", "Locales", "Est. comunes", "Pares CP", "Acom. TBA", "Fibras FO",
              "PAU RTV (×2 cables)"], "head")
reparto = []
for _ram in ("Norte", "Sur"):
    for _rs in RAMAL_RS[_ram]:
        _ps = DER[_rs]["paus"]
        reparto.append(("%s · %s (%s)" % (_ram, _rs, ", ".join(_ps)), sum(p in HOUSES for p in _ps),
                        sum(p.startswith("LC") for p in _ps), sum(p.startswith("ZC") for p in _ps)))
    reparto.append(None)
reparto.append(("RITU (ZC1)", 0, 0, 1))
r = 21
start, totals = r, []
for it in reparto:
    if it is None:
        A.put(r, 1, "Total " + ("Norte" if not totals else "Sur"), "bold")
        for c in range(2, 9):
            A.put(r, c, "=SUM(%s%d:%s%d)" % (col(c), start, col(c), r - 1), "res")
        totals.append(r)
        start = r + 1
    else:
        lab, v, l_, e = it
        A.row(r, 1, [lab, v, l_, e], ["text", "inp_g", "inp_g", "inp_g"])
        A.put(r, 5, "=B%d*$B$14+C%d*$C$14+D%d*$D$14" % (r, r, r), "f0")
        A.put(r, 6, "=B%d*$B$16+C%d*$C$16+D%d*$D$16" % (r, r, r), "f0")
        A.put(r, 7, "=B%d*$B$17+C%d*$C$17+D%d*$D$17" % (r, r, r), "f0")
        A.put(r, 8, "=B%d+C%d+D%d" % (r, r, r), "f0")
    r += 1
A.put(r, 1, "Total conjunto", "bold")
for c in range(2, 9):
    A.put(r, c, "=%s%d+%s%d+%s%d" % (col(c), totals[0], col(c), totals[1], col(c), r - 1), "res")
A.put(r + 2, 1, "Comprobación: el total de pares, acometidas TBA y fibras coincide con la «Necesidad» de la Tabla 2.",
      "note")

# ================================================================== Hoja: Tablas 10 y 11
K = Sheet("T10-T11 Canalización", [18, 12, 12, 12, 12, 12, 12, 12, 12, 11])
K.put(1, 1, "Tablas 10 y 11 · Comprobación de la canalización principal y secundaria", "title")
K.put(3, 1, "Tabla 10 · Distancia entre registros de la principal (anexo III 5.8 c: máx. 30 m)", "sub")
K.row(4, 1, ["Tramo", "Longitud (m)", "Arquetas intermedias", "Máx. entre registros (m)", "Límite (m)", "¿Cumple?"],
      "head")
ai_count = {}
for v in D["arquetas_intermedias"].values():
    ai_count[v["tramo"]] = ai_count.get(v["tramo"], 0) + 1
r = 5
for tramo, v in D["comprobaciones"]["principal_30m"].items():
    K.row(r, 1, [tramo, v["L"], ai_count.get(tramo, 0)], ["f_c", "inp", "inp_g"])
    K.put(r, 4, "=B%d/(C%d+1)" % (r, r), "res")
    K.put(r, 5, 30, "inp_g")
    K.put(r, 6, '=IF(D%d<=E%d,"Sí","NO")' % (r, r), "res_t")
    r += 1
r += 1
K.put(r, 1, "Tabla 11 · Canalización secundaria (anexo III 5.10: máx. 15 m y 2 curvas entre registros)", "sub")
r += 1
K.row(r, 1, ["Tramo", "Subtramo 1 (m)", "Curvas", "Subtramo 2 (m)", "Curvas", "Subtramo 3 (m)", "Curvas",
             "Longitud total (m)", "Máx. subtramo (m)", "¿Cumple?"], "head")
r += 1
for tramo, v in D["comprobaciones"]["secundaria"].items():
    K.put(r, 1, tramo, "f_c")
    for j in range(3):
        if j < len(v["tramos"]):
            K.put(r, 2 + 2 * j, v["tramos"][j][0], "inp")
            K.put(r, 3 + 2 * j, v["tramos"][j][1], "inp_g")
        else:
            K.put(r, 2 + 2 * j, "", "text")
            K.put(r, 3 + 2 * j, "", "text")
    K.put(r, 8, "=SUM(B%d,D%d,F%d)" % (r, r, r), "res")
    K.put(r, 9, "=MAX(B%d,D%d,F%d)" % (r, r, r), "f1")
    K.put(r, 10, '=IF(AND(I%d<=15,MAX(C%d,E%d,G%d)<=2),"Sí","NO")' % (r, r, r, r), "res_t")
    r += 1

# ================================================================== Hoja: presupuesto (Tablas 15-21)
P = Sheet("T15-T21 Presupuesto", [34, 8, 70, 6, 11, 12, 14])
P.put(1, 1, "Tablas 15 a 21 · Presupuesto (mediciones del trazado × precios orientativos, sin IVA)", "title")
P.row(3, 1, ["Capítulo", "Código", "Partida", "Ud", "Medición", "Precio (€)", "Importe (€)"], "head")
r = 4
chapters = []
for cap, code, desc, ud, q, pr in D["mediciones"]["items"]:
    if cap not in chapters:
        chapters.append(cap)
    P.row(r, 1, [cap, code, desc, ud, q, pr], ["text", "f_c", "text", "f_c", "inp_g", "inp_eur"])
    P.put(r, 7, "=E%d*F%d" % (r, r), "eur")
    r += 1
PEND = r - 1
r += 1
P.put(r, 1, "Presupuestos parciales (Tablas 15–20)", "sub")
r += 1
P.row(r, 1, ["Capítulo", "", "", "", "", "", "Importe (€)"], "head")
r += 1
cap0 = r
for k, cap in enumerate(chapters):
    P.put(r, 1, "Tabla %d · %s" % (15 + k, cap), "text")
    P.put(r, 7, '=SUMIF($A$4:$A$%d,"%s",$G$4:$G$%d)' % (PEND, cap.replace('"', '""'), PEND), "eur_res")
    r += 1
cap1 = r - 1
r += 1
P.put(r, 1, "Tabla 21 · Resumen del presupuesto", "sub")
r += 1
P.row(r, 1, ["Concepto", "", "", "", "", "%", "Importe (€)"], "head")
r += 1
P.row(r, 1, ["Presupuesto de ejecución material (PEM)"], ["text"])
P.put(r, 7, "=SUM(G%d:G%d)" % (cap0, cap1), "eur_res")
pem = r
P.row(r + 1, 1, ["Gastos generales"], ["text"]); P.put(r + 1, 6, 0.13, "inp_g"); P.put(r + 1, 7, "=G%d*F%d" % (pem, r + 1), "eur")
P.row(r + 2, 1, ["Beneficio industrial"], ["text"]); P.put(r + 2, 6, 0.06, "inp_g"); P.put(r + 2, 7, "=G%d*F%d" % (pem, r + 2), "eur")
P.row(r + 3, 1, ["Presupuesto de ejecución por contrata (PEC)"], ["bold"]); P.put(r + 3, 7, "=SUM(G%d:G%d)" % (pem, r + 2), "eur_res")
P.row(r + 4, 1, ["IVA"], ["text"]); P.put(r + 4, 6, 0.21, "inp_g"); P.put(r + 4, 7, "=G%d*F%d" % (r + 3, r + 4), "eur")
P.row(r + 5, 1, ["TOTAL (IVA incluido)"], ["bold"]); P.put(r + 5, 7, "=G%d+G%d" % (r + 3, r + 4), "eur_res")
PTOT = r + 5

# ================================================================== Hoja: balance de fibra
F = Sheet("Balance FO", [46, 14, 40])
F.put(1, 1, "Balance óptico del PAU más alejado (apartado 1.2.4)", "title")
F.row(3, 1, ["Concepto", "Valor", "Origen"], "head")
far = D["pau_mas_alejado"]
F.row(4, 1, ["Distancia RITU–RTR de %s (m)" % far[0], far[1], "Trazado (incluye la subida al registro de superficie)"],
      ["text", "inp", "text"])
F.row(5, 1, ["Coca (m)", 4, "Reserva en extremos"], ["text", "inp", "text"])
F.row(6, 1, ["Longitud de fibra (m)", "=B4+B5", ""], ["text", "f1", "text"])
F.row(7, 1, ["Atenuación de la fibra (dB/km)", 0.40, "G.657.A2 a 1310 nm"], ["text", "inp", "text"])
F.row(8, 1, ["Empalmes por fusión (nº × dB)", 3, "0,10 dB cada uno"], ["text", "inp_g", "text"])
F.row(9, 1, ["Conectores SC/APC (nº × dB)", 2, "0,50 dB cada uno"], ["text", "inp_g", "text"])
F.row(10, 1, ["Atenuación total (dB)", "=B7*B6/1000+B8*0.1+B9*0.5", ""], ["bold", "f2", "text"])
F.row(11, 1, ["Límite de referencia (dB)", D["fo"]["limite"], ""], ["text", "inp", "text"])
F.row(12, 1, ["¿Cumple?", '=IF(B10<=B11,"Sí","NO")', ""], ["bold", "res_t", "text"])

# ================================================================== Hoja: índice
I = Sheet("Índice", [30, 30, 80])
I.put(1, 1, "Cálculos de las tablas de la memoria técnica · Proyecto ICT", "title")
I.put(2, 1, "Cada hoja reproduce con fórmulas una o varias tablas de la memoria. Amarillo = dato de entrada; "
            "verde = resultado que aparece en la memoria; blanco = cálculo intermedio.", "note")
I.row(4, 1, ["Tabla de la memoria", "Hoja", "Qué se calcula"], "head")
idx = [("Tablas 1, 2 y 3", "T1-T3 Datos y cables", "PAU, cables necesarios con 20 % de reserva y reparto por RS"),
       ("Tabla 6", "T6 Hipótesis", "Pérdidas de catálogo por frecuencia, salida de cabecera y límites en toma"),
       ("(apoyo a Tablas 5 y 8)", "Troncal", "Metros de RG-11 desde el RITU hasta cada RS y derivadores atravesados"),
       ("Tablas 4 y 5", "T4-T5 Niveles RTV", "Pérdida y nivel en la mejor y la peor toma de cada PAU, en 6 frecuencias"),
       ("(explicación)", "Desglose toma", "Camino de la señal hasta una toma, elemento por elemento"),
       ("Tabla 7", "T7 Cabecera", "Ganancia, C/N (Friis) y C/I de la cabecera"),
       ("Tabla 8", "T8 TBA", "Atenuación TBA en directo y retorno hasta cada PAU"),
       ("Tablas 10 y 11", "T10-T11 Canalización", "Distancia entre registros de la principal y subtramos de la secundaria"),
       ("Tablas 15 a 21", "T15-T21 Presupuesto", "Mediciones × precios, parciales por capítulo, PEM, GG, BI, PEC e IVA"),
       ("Apartado 1.2.4", "Balance FO", "Atenuación óptica del PAU más alejado")]
for k, row in enumerate(idx):
    I.row(5 + k, 1, list(row), "text")
I.put(16, 1, "Las Tablas 9 y 12 a 14 son descriptivas (elementos y especificaciones del pliego): no llevan cálculo.",
      "note")
I.put(17, 1, "Datos de entrada tomados de Calculos/diseno_ict.json (trazado y elecciones de fuentes/sesion2/diseno_ict.py). "
             "Libro generado con fuentes/calculos/generar_calculos_tablas.py.", "note")

sheets = [I, A, H, T, N, X, C, B, K, P, F]
save(sheets, OUT)
print("OK", os.path.abspath(OUT))
print("REF", json.dumps({"niveles": [R0, NEND], "nsum": NSUM, "tba": [BR0, BEND], "ptot": PTOT}))
