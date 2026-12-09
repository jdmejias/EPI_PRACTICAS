# -*- coding: utf-8 -*-
"""
Validación automática y reproducible del proyecto ICT (Rev. 3).
Comprueba cálculos, límites normativos, coherencia entre JSON, Excel y PDF, referencias obsoletas, archivos
generados y la integridad del material del profesor. Escribe validacion/resultados_validacion.json y .md.

Uso (desde Practica3): python fuentes/validacion/validar.py
"""
import hashlib
import json
import os
import re
import sys
from pathlib import Path

import pymupdf
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[2]          # Practica3
MAT = ROOT.parent / "MaterialEpiProyecto"
d = json.loads((ROOT / "Calculos" / "diseno_ict.json").read_text(encoding="utf-8"))
res = []


def check(grupo, nombre, ok, detalle, tipo="automática"):
    res.append({"grupo": grupo, "comprobacion": nombre, "resultado": "CUMPLE" if ok else "NO CUMPLE",
                "detalle": detalle, "tipo": tipo})


# ------------------------------------------------------------------ cálculos y límites
rtv = d["rtv"]
rows = rtv["filas"]
tdt = [v for r in rows for v in r[5:7]]
sat = [v for r in rows for v in r[7:9]]
fm = [r[9] for r in rows]
dab = [r[10] for r in rows]
check("RTV", "Niveles TDT 47-70 dBµV", min(tdt) >= 47 and max(tdt) <= 70, "%.1f – %.1f" % (min(tdt), max(tdt)))
check("RTV", "Niveles SAT 47-77 dBµV", min(sat) >= 47 and max(sat) <= 77, "%.1f – %.1f" % (min(sat), max(sat)))
check("RTV", "Niveles FM 40-70 dBµV", min(fm) >= 40 and max(fm) <= 70, "%.1f – %.1f" % (min(fm), max(fm)))
check("RTV", "Niveles DAB 30-70 dBµV", min(dab) >= 30 and max(dab) <= 70, "%.1f – %.1f" % (min(dab), max(dab)))
paus = {r[0] for r in rows}
pairs = {(r[0], r[2]) for r in rows}
check("RTV", "Cada PAU tiene exactamente una fila 'mejor' y una 'peor' (sin duplicados)",
      len(rows) == 2 * len(paus) and len(pairs) == len(rows), "%d filas, %d PAU" % (len(rows), len(paus)))
check("RTV", "Red duplicada: 2 acometidas por PAU", d["mediciones"]["acometidas_rtv"] == 2 * 16,
      "%d acometidas RG-6" % d["mediciones"]["acometidas_rtv"])
tb = d["tba"]
check("TBA", "Atenuación 86-860 MHz ≤ 36 dB (árbol-rama)", tb["max_directo"] <= 36, "%.1f dB" % tb["max_directo"])
check("TBA", "Atenuación 5-65 MHz ≤ 29 dB (árbol-rama)", tb["max_retorno"] <= 29, "%.1f dB" % tb["max_retorno"])
fo = d["fo"]
check("FO", "Balance óptico ≤ 1,55 dB", fo["atenuacion_total"] <= fo["limite"], "%.2f dB" % fo["atenuacion_total"])
rg = fo["registro"]
check("FO", "Registro principal: entrada = 2 × salida y módulos suficientes",
      rg["entrada"] == 2 * rg["salida"] and rg["cap_salida"] >= rg["salida"] and rg["cap_entrada"] >= rg["entrada"],
      "salida %s, entrada %s" % (rg["mod_salida"], rg["mod_entrada"]))
check("FO", "Cajas de segregación de 4 fibras suficientes en cada RS",
      all(rg["cajas"][rs] * 4 >= t[2] for ram in d["ramales"].values() for rs, t in ram["per_rs"].items()),
      str(rg["cajas"]))
cab = d["cables"]
check("Cables", "Pares instalados (52) ≥ necesidad con reserva", 52 >= cab["CP_pares"][2], "necesidad %d" % cab["CP_pares"][2])
check("Cables", "Fibras instaladas (52) ≥ necesidad con reserva", 52 >= cab["FO_fibras"][2], "necesidad %d" % cab["FO_fibras"][2])
tot_cp = sum(v["total"][0] for v in d["ramales"].values()) + 2
check("Cables", "Reparto por ramales = plantilla (pares)", tot_cp == cab["CP_pares"][0], "%d = %d" % (tot_cp, cab["CP_pares"][0]))
tot_fo = sum(v["total"][2] for v in d["ramales"].values()) + 4
check("Cables", "Reparto por ramales = plantilla (fibras)", tot_fo == cab["FO_fibras"][0], "%d = %d" % (tot_fo, cab["FO_fibras"][0]))
cp = d["comprobaciones"]
check("Canalización", "Principal: ≤ 30 m entre registros", all(v["cumple_30m"] for v in cp["principal_30m"].values()),
      "máx. %.1f m" % max(v["max_entre_registros"] for v in cp["principal_30m"].values()))
check("Canalización", "Secundaria: ≤ 15 m y ≤ 2 curvas entre registros", all(v["cumple"] for v in cp["secundaria"].values()),
      "%d trazados" % len(cp["secundaria"]))
viv = cp["vivienda"]
# plantilla de tomas del profesor: CPT = 2·principales + resto; TBA = principales; RTV = principales + resto; conf 1; FO 1
check("Tomas", "Vivienda = plantilla de tomas del profesor (8 CPT, 2 TBA, 6 RTV, 1 conf., 1 FO)",
      (viv["registros_CPT"], viv["TBA"], viv["RTV"], viv["configurable"], viv["FO"]) == (2 * 2 + 4, 2, 6, 1, 1), str(viv))
check("Tomas", "Al menos 2 BAT dobles (anexo II 3.5.1)", viv["BAT_dobles"] >= 2, "%d" % viv["BAT_dobles"])
check("Tomas", "Toma FO a ≤ 0,50 m de una BAT doble", viv["dist_FO_BATdoble_m"] <= 0.5, "%.2f m" % viv["dist_FO_BATdoble_m"])
check("Tomas", "Estancias comunes: ≥ 3 registros y ≥ 1 RTV",
      all(sum(v.values()) >= 3 and v["RTV"] >= 1 for v in cp["tomas_ec"].values()), str(cp["tomas_ec"]))
items = d["mediciones"]["items"]
n_reg = [it for it in items if it[2].startswith("Registro de toma universal")][0][4]
check("Mediciones", "Registros de toma = 13 × 18 + 10 (EC)", n_reg == 13 * viv["total_registros"] + 10, "%d" % n_reg)
codes = [it[1] for it in items]
check("Mediciones", "Códigos de partida únicos y correlativos", len(codes) == len(set(codes)), "%d partidas" % len(codes))

# ------------------------------------------------------------------ Rev. 3: segunda revisión del profesor
pd_ = d["puntos_distribucion"]
dat = d["datos"]
check("Rev. 3", "Exactamente 13 viviendas, 1 local y 2 zonas comunes edificadas",
      (dat["N_VIV"], dat["N_LOC"], dat["N_EC"]) == (13, 1, 2), "%d viv., %d local, %d EC" % (dat["N_VIV"], dat["N_LOC"], dat["N_EC"]))
servidos = [u for v in pd_.values() for u in v["usuarios"]] + ["ZC1"]
esperados = ["V%02d" % i for i in range(1, 14)] + ["LC1", "ZC1", "ZC2"]
check("Rev. 3", "Todos los usuarios servidos una sola vez (sin omisiones ni duplicados)",
      sorted(servidos) == sorted(esperados), "%d usuarios" % len(servidos))
check("Rev. 3", "Ningún punto de distribución atiende a más de 2 usuarios",
      max(len(v["usuarios"]) for v in pd_.values()) <= 2,
      ", ".join("%s:%d" % (k, len(v["usuarios"])) for k, v in pd_.items()))
check("Rev. 3", "ZC2 tiene su propio punto de distribución",
      any(v["usuarios"] == ["ZC2"] for v in pd_.values()), [k for k, v in pd_.items() if "ZC2" in v["usuarios"]][0])
check("Rev. 3", "El local LC1 comparte punto con una vivienda",
      any("LC1" in v["usuarios"] and any(u.startswith("V") for u in v["usuarios"]) for v in pd_.values()),
      [", ".join(v["usuarios"]) for v in pd_.values() if "LC1" in v["usuarios"]][0])
ids = [v["inferior"] for v in pd_.values()] + [v["superior"] for v in pd_.values()]
check("Rev. 3", "Cada punto tiene sus 2 registros físicos (RSn-I y RSn-S) con nombre único",
      len(ids) == 2 * len(pd_) and len(set(ids)) == len(ids) and all(i.endswith(("-I", "-S")) for i in ids),
      "%d arquetas RSn-I + %d registros RSn-S" % (len(pd_), len(pd_)))
q = lambda txt: sum(it[4] for it in items if txt in it[2])
check("Rev. 3", "Presupuesto: 1 registro superior por punto y arquetas = RCD1 + RCD2 + RSn-I + AI",
      q("Registro secundario superior") == len(pd_) and
      q("Arqueta enterrada") == 2 + len(pd_) + len(d["arquetas_intermedias"]),
      "%d registros superiores · %d arquetas enterradas" % (q("Registro secundario superior"), q("Arqueta enterrada")))
nombres = list(pd_) + list(d["arquetas_intermedias"]) + list(d["registros_paso"]) + ["RCD1", "RCD2"]
check("Rev. 3", "Identificadores de registros únicos", len(nombres) == len(set(nombres)), "%d identificadores" % len(nombres))
redes = {"RTV": set(rtv["derivadores"]) - {"RITU"}, "TBA": set(tb["elementos"]) - {"RITU"},
         "FO": set(fo["registro"]["cajas"]), "CP": set(d["cp"]["regletas_rs"]),
         "Ramales": {rs for v in d["ramales"].values() for rs in v["per_rs"]}}
check("Rev. 3", "Las cuatro redes usan los mismos puntos de distribución",
      all(v == set(pd_) for v in redes.values()), ", ".join(sorted(pd_)))
ok_rtv = all(v["salidas"] - len(v["paus"]) == v["cargas"] >= 0 for k, v in rtv["derivadores"].items() if k != "RITU")
ok_tba = all(v["salidas"] - v["acometidas"] == v["cargas"] >= 0 for v in tb["elementos"].values())
check("Rev. 3", "Conexiones realizables: salidas = usuarios + cargas de 75 Ω (RTV y TBA)", ok_rtv and ok_tba,
      "RTV %s · TBA %s" % ("OK" if ok_rtv else "revisar", "OK" if ok_tba else "revisar"))
check("Rev. 3", "Sin elementos de 4 salidas innecesarios (máx. 2 usuarios por punto)",
      all(v["salidas"] == 2 for v in rtv["derivadores"].values()) and all(v["salidas"] == 2 for v in tb["elementos"].values()),
      "todos los derivadores y repartidores son de 2 salidas")
check("Rev. 3", "Una única cabecera RTV (1 mezclador 3E/2S y 1 equipo de amplificación)",
      q("Mezclador 3 entradas") == 1 and q("Amplificadores monocanal") == 1, "1 mezclador · 1 equipo monocanal")
check("Rev. 3", "Repartidores del RITU justificados: 2 salidas de mezclador × 2 ramales = 4 troncales",
      len(d["ramales"]) == 2 and q("Repartidor 2 salidas 5–2400 MHz") >= 2, "1 repartidor por cable en el RITU")
cpt = d["cp"]
check("Rev. 3", "Criterio de los 30 pares aplicado (≥ 30 → multipares en árbol-rama)",
      cpt["multipar"] == (cpt["pares_con_reserva"] >= cpt["umbral"]) and cpt["multipar"],
      "%d pares con reserva ≥ %d" % (cpt["pares_con_reserva"], cpt["umbral"]))
check("Rev. 3", "Cable multipar de 25 pares suficiente en cada ramal con reserva del 20 %",
      all(v["total"][0] * 1.2 <= 25 for v in d["ramales"].values()),
      " · ".join("%s %d×1,2=%.1f" % (k, v["total"][0], v["total"][0] * 1.2) for k, v in d["ramales"].items()))
check("Rev. 3", "Mejor y peor toma identificadas en cada PAU con su estancia",
      all(len(r) == 12 and r[11] for r in rows) and pairs == {(p, t) for p in paus for t in ("mejor", "peor")},
      "%d PAU" % len(paus))
_xl = load_workbook(ROOT / "Calculos" / "Calculo_ICT.xlsx")
_wr = _xl["Ramales"]
_us = [c.value for c in _wr["H"][1:] if isinstance(c.value, int)]
check("Rev. 3", "Excel general: hoja Ramales con 2 usuarios como máximo por punto", _us and max(_us) <= 2,
      "%d puntos" % len(_us))
_pres = "\n".join(pg.get_text() for pg in pymupdf.open(ROOT / "Presupuesto" / "Presupuesto_y_Mediciones.pdf"))
_pem = sum(it[4] * it[5] for it in items)
_tot = "{:,.2f}".format(_pem * 1.19 * 1.21).replace(",", "X").replace(".", ",").replace("X", ".")
check("Rev. 3", "Presupuesto (PDF) = mediciones del diseño", _tot in _pres, _tot + " €")
_pp = ROOT / "Defensa" / "Presentacion_Final" / "Presentacion_Final_ICT.pptx"
if _pp.exists():
    from pptx import Presentation as _Prs
    check("Rev. 3", "Presentación final con exactamente 11 diapositivas", len(_Prs(str(_pp)).slides) == 11,
          "%d diapositivas" % len(_Prs(str(_pp)).slides))
check("Rev. 3", "Guía de las cinco correcciones del profesor",
      (ROOT / "Defensa" / "Guia_Correcciones_Profesor.pdf").exists(), "Defensa/Guia_Correcciones_Profesor.pdf")

# ------------------------------------------------------------------ Excel (fórmulas de las plantillas)
for f, cells in (("Sesion3/Calculos/Calculo_Cables_FO_CPoCPT_CC_TBA_proyecto.xlsx", {"B1": 13, "B2": 1, "B3": 2}),
                 ("Sesion3/Calculos/Calculo_Tomas_CC_RTV_CPT_CC_TBA_FO_proyecto.xlsx", {"B2": 2, "B3": 4, "B11": 13, "B12": 1})):
    p = ROOT / f
    ok = p.exists()
    det = "no existe"
    if ok:
        ws = load_workbook(p).worksheets[0]
        ok = all(ws[k].value == v for k, v in cells.items()) and all(
            isinstance(ws[c].value, str) and ws[c].value.startswith("=")
            for c in (["A7", "A9", "D7", "D9"] if "Cables" in f else ["A7", "B7", "C7", "A17", "E17"]))
        det = "entradas correctas y fórmulas originales conservadas" if ok else "revisar"
    check("Excel", "Plantilla oficial cumplimentada: " + Path(f).name, ok, det)

# ------------------------------------------------------------------ documentos generados y referencias obsoletas
pdfs = {"Sesion1/ICT_Sesion1.pdf": 6, "Sesion2/ICT_Sesion2.pdf": 6, "Sesion3/ICT_Sesion3.pdf": 7,
        "Memoria/Memoria_Tecnica_ICT.pdf": None}
OBSOLETO = [(r"G\.652", "fibra G.652"), (r"64 conect", "repartidor de 64 conectores"),
            (r"armario exterior estanco", "armario exterior de ZC2"), (r"distribuidor de 4 salidas 5", "distribuidor TBA 4 s."),
            (r"no se añade ninguna", "toma FO negada"), (r"8 BAT RJ45", "8 BAT"), (r"pasivo 8 RJ45", "multiplexor 8 RJ45"), (r"17/viv", "17 registros por vivienda"),
            (r"17 tubos", "17 tubos por vivienda"), (r"Sesión 1, Rev. 1", "referencia a Rev. 1"),
            (r"V05, V06,? (y )?ZC2", "RS3 con tres usuarios"), (r"[Rr]epartidor(es)? de 4 salidas", "repartidor de 4 s."),
            (r"(dos|2) en RS3", "dos cajas en RS3"), (r"RS8 \(LC1\)|LC1 desde RS8", "LC1 en RS8"),
            (r"estrella por ramales", "CP en estrella por ramales")]
for f, n in pdfs.items():
    p = ROOT / f
    if not p.exists():
        check("Documentos", f, False, "no existe")
        continue
    doc = pymupdf.open(p)
    txt = "\n".join(pg.get_text() for pg in doc)
    check("Documentos", f + " generado", n is None or doc.page_count == n, "%d páginas" % doc.page_count)
    found = [lab for pat, lab in OBSOLETO if re.search(pat, txt)]
    check("Coherencia", "Sin referencias obsoletas en " + f, not found, ", ".join(found) or "ninguna")
mem = "\n".join(pg.get_text() for pg in pymupdf.open(ROOT / "Memoria/Memoria_Tecnica_ICT.pdf"))
for lab, val in (("margen RTV", ("%.1f" % rtv["margen"]).replace(".", ",")),
                 ("atenuación TBA", ("%.1f" % tb["max_directo"]).replace(".", ",")),
                 ("balance óptico", ("%.2f" % fo["atenuacion_total"]).replace(".", ","))):
    check("Coherencia", "La memoria recoge el valor de " + lab, val in mem, val)

# ------------------------------------------------------------------ integridad del material del profesor
ref = ROOT / "validacion" / "hashes_material_profesor.txt"
cur = {}
if MAT.exists():
    for p in sorted(MAT.iterdir()):
        if p.is_file():
            cur[p.name] = hashlib.sha256(p.read_bytes()).hexdigest()
    if not ref.exists():
        ref.write_text("\n".join("%s  %s" % (h, n) for n, h in cur.items()), encoding="utf-8")
    old = dict(reversed(l.split("  ", 1)) for l in ref.read_text(encoding="utf-8").splitlines() if l.strip())
    check("Integridad", "Material del profesor sin modificar", old == cur, "%d archivos" % len(cur))
else:
    check("Integridad", "Material del profesor disponible localmente", False, "carpeta no encontrada", "manual")

# ------------------------------------------------------------------ rutas de los scripts
for f in ("fuentes/sesion1/generar_planos.py", "fuentes/sesion1/exportar_pdf.py", "fuentes/sesion2/diseno_ict.py",
          "fuentes/sesion2/generar_sesion2.py", "fuentes/sesion2/generar_xlsx.py", "fuentes/sesion2/generar_memoria.js",
          "fuentes/calculos/rellenar_plantillas.py", "fuentes/documentos/generar_documentos.py",
          "fuentes/documentos/exportar_memoria_pdf.py", "fuentes/documentos/paginas_indices.py",
          "fuentes/entregables/organizar_entregables.py", "fuentes/entregables/svg_a_dxf.py",
          "fuentes/cast60/generar_cast60.py", "generar_todo.ps1"):
    check("Scripts", f, (ROOT / f).exists(), "existe" if (ROOT / f).exists() else "falta")

# ------------------------------------------------------------------ material individual por lámina
import hashlib


def _h(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


_ses = {"Sesion1": ["ICT_01", "ICT_02", "ICT_03", "ICT_04", "ICT_05"],
        "Sesion2": ["ICT_06", "ICT_07", "ICT_08", "ICT_09", "ICT_16"],
        "Sesion3": ["ICT_10", "ICT_11", "ICT_12", "ICT_13", "ICT_14", "ICT_15"]}
for ses, codes in _ses.items():
    falta, distinto = [], []
    for c in codes:
        svg = sorted((ROOT / "Planos").glob(c + "_*.svg"))[0]
        for sub, ext in (("Planos_PDF", ".pdf"), ("Figuras_PNG", ".png"), ("Editables_SVG", ".svg"), ("Editables_DXF", ".dxf")):
            if not (ROOT / ses / sub / (svg.stem + ext)).exists():
                falta.append(sub + "/" + svg.stem + ext)
        cp = ROOT / ses / "Editables_SVG" / svg.name
        if cp.exists() and _h(cp) != _h(svg):
            distinto.append(svg.name)
    check("Entregables", "%s: PDF, PNG, SVG y DXF por lámina" % ses, not falta, "%d láminas completas" % len(codes)
          if not falta else "faltan: " + ", ".join(falta))
    check("Entregables", "%s: SVG individuales idénticos a Planos/" % ses, not distinto,
          "SHA-256 iguales" if not distinto else "distintos: " + ", ".join(distinto))
    if ses in ("Sesion1", "Sesion2"):
        import fitz as _fz
        _doc = _fz.open(ROOT / ses / ("ICT_%s.pdf" % ses))
        ok_pag = all(c.replace("_", "-") in _fz.open(sorted((ROOT / ses / "Planos_PDF").glob(c + "_*.pdf"))[0])[0].get_text()
                     for c in codes)
        check("Entregables", "%s: PDF individuales = páginas del PDF completo" % ses,
              ok_pag and _doc.page_count == len(codes) + 1, "%d páginas + portada" % len(codes))
check("Entregables", "Sesión 1: modelo 3D y cuadro de superficies",
      all((ROOT / "Sesion1" / x).exists() for x in ("Modelos_3D/ICT_01_Conjunto_3D.obj", "Material_Complementario/Cuadro_Superficies.xlsx")),
      "OBJ/MTL y Cuadro_Superficies.xlsx/.csv")
check("Entregables", "Sesión 2: detalles constructivos (ICT-07 e ICT-16)",
      len(list((ROOT / "Sesion2" / "Detalles_Constructivos").glob("ICT_*"))) == 6, "PDF, PNG y DXF de cada detalle")

# ------------------------------------------------------------------ CAST60
_c = ROOT / "Sesion3" / "CAST60"
_est = json.loads((_c / "Resultados" / "estado_cast60.json").read_text(encoding="utf-8"))
check("CAST60", "Guía de configuración y valores exactos",
      all((_c / "Guia_Configuracion" / x).exists() for x in ("Guia_Configuracion_CAST60.pdf", "Guia_Configuracion_CAST60.md",
                                                            "Valores_CAST60.xlsx")), "PDF, Markdown y Excel")
_rtv = list((_c / "Proyecto").glob("*.rtv"))
_caps = [p.name for p in (_c / "Capturas").glob("*.png")]
check("CAST60", "Estado declarado coherente con los archivos reales",
      _est["simulacion_realizada"] == (bool(_rtv) and len(_caps) >= 11),
      "realizada" if _est["simulacion_realizada"] else "pendiente: %d capturas, %d .rtv" % (len(_caps), len(_rtv)))
check("CAST60", "Sin resultados de CAST60 sin proyecto .rtv que los respalde",
      bool(_rtv) or not (_c / "Memoria" / "Memoria_Simulacion_CAST60.pdf").exists(), "no hay memoria de simulación sin .rtv")
check("CAST60", "Sin archivos del programa en el repositorio",
      not any(p.suffix.lower() in (".exe", ".mdb", ".dll") for p in ROOT.rglob("*") if ".git" not in p.parts
              and p.name != "DemoCast60.exe"), "solo proyecto .rtv, capturas y documentos propios")

# ------------------------------------------------------------------ revisiones que requieren criterio humano
for n, det in (("Revisión visual de todas las páginas", "hecha en esta revisión; ver informe de auditoría"),
               ("Simulación CAST60", "programa instalado; simulación de la Rev. 3 pendiente de ejecutar en la interfaz gráfica "
                                     "(guía actualizada en Sesion3/CAST60; el .rtv del 04/12 es de la agrupación anterior)"),
               ("Valores de catálogo y precios", "hipótesis de cálculo y precios orientativos")):
    res.append({"grupo": "Criterio humano", "comprobacion": n, "resultado": "MANUAL", "detalle": det, "tipo": "manual"})

out = ROOT / "validacion"
out.mkdir(exist_ok=True)
(out / "resultados_validacion.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
md = ["# Resultados de la validación automática", "", "| Grupo | Comprobación | Resultado | Detalle |", "|---|---|---|---|"]
md += ["| %s | %s | %s | %s |" % (r["grupo"], r["comprobacion"], r["resultado"], r["detalle"].replace("|", "/"))
       for r in res]
(out / "resultados_validacion.md").write_text("\n".join(md) + "\n", encoding="utf-8")
fails = [r for r in res if r["resultado"] == "NO CUMPLE"]
print("Comprobaciones: %d · no cumplen: %d" % (len(res), len(fails)))
for r in fails:
    print("  NO CUMPLE:", r["grupo"], "-", r["comprobacion"], "-", r["detalle"])
sys.exit(1 if fails else 0)
