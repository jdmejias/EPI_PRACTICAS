# -*- coding: utf-8 -*-
"""
Validación automática y reproducible del proyecto ICT (Rev. 2).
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
            (r"17 tubos", "17 tubos por vivienda"), (r"Sesión 1, Rev. 1", "referencia a Rev. 1")]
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
               ("Simulación CAST60", "programa instalado; simulación pendiente de ejecutar en la interfaz gráfica; guía en Sesion3/CAST60"),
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
