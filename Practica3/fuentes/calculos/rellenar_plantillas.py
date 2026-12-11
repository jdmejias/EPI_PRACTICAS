# -*- coding: utf-8 -*-
"""
Cumplimenta copias de las dos plantillas Excel oficiales del profesor con los datos del proyecto, sin tocar sus
fórmulas ni su formato: solo se escriben las celdas de entrada. Las plantillas originales no se modifican.

  Cálculo Cables FO CPoCPT CC_TBA.xlsx   -> B1 viviendas, B2 locales, B3 estancias comunes
  Cálculo Tomas CC_RTV CPT CC_TBA FO.xlsx -> B1 estancias, B2 principales, B3 resto, B11 viviendas, B12 locales

Uso: python rellenar_plantillas.py <carpeta_plantillas> <carpeta_salida>
"""
import os
import sys

from openpyxl import load_workbook
from openpyxl.styles import Font

SRC = sys.argv[1] if len(sys.argv) > 1 else "../../../MaterialEpiProyecto"
OUT = sys.argv[2] if len(sys.argv) > 2 else "../../Calculos"
os.makedirs(OUT, exist_ok=True)
NOTE = Font(name="Arial", italic=True, color="1F3864")

# ------------------------------------------------------------------ plantilla de cables
# rich_text=True conserva las notas de la plantilla (viñeta en Wingdings 3 + texto en Gill Sans MT); sin él,
# openpyxl aplica la fuente de la viñeta a toda la celda y el texto se ve como símbolos (openpyxl >= 3.1).
wb = load_workbook(os.path.join(SRC, "Cálculo Cables FO CPoCPT CC_TBA.xlsx"), rich_text=True)
ws = wb["Cables"]
ws["B1"], ws["B2"], ws["B3"] = 13, 1, 2
ws["C1"] = "V01–V13 (viviendas unifamiliares)"
ws["C2"] = "LC1 (local comercial, 160 m²)"
ws["C3"] = "ZC1 salón social y ZC2 gimnasio comunitario"
for c in ("C1", "C2", "C3"):
    ws[c].font = NOTE
ws["A12"] = "Proyecto ICT · 13 viviendas unifamiliares + LC1 + ZC1 + ZC2 · solo se han cambiado B1, B2 y B3."
ws["A13"] = "PAU más alejado a más de 100 m del RITU → red de cables de pares (CP): se usa la columna A."
ws["A14"] = "Instalado: 2 cables de 25 pares + 2 pares (ZC1) = 52 pares ≥ A9 · 2 × 24 fibras + 4 = 52 fibras ≥ D9."
for c in ("A12", "A13", "A14"):
    ws[c].font = NOTE
wb.save(os.path.join(OUT, "Calculo_Cables_FO_CPoCPT_CC_TBA_proyecto.xlsx"))

# ------------------------------------------------------------------ plantilla de tomas
wb = load_workbook(os.path.join(SRC, "Cálculo Tomas CC_RTV CPT CC_TBA FO.xlsx"), rich_text=True)
ws = wb["Tomas"]
# B1 está combinada con A1 en la plantilla (rótulo): el número de estancias (6) se indica en G1
ws["B2"] = 2          # principales: salón-comedor y dormitorio 1
ws["B3"] = 4          # resto, excluidos baños y trasteros: cocina y dormitorios 2, 3 y 4
ws["B11"] = 13
ws["B12"] = 1
notes = {"G1": "6 estancias computables: salón-comedor, cocina y dormitorios 1 a 4 (baños, distribuidores y escalera no computan).",
         "G2": "Principales: salón-comedor y dormitorio 1.",
         "G3": "Resto: cocina y dormitorios 2, 3 y 4.",
         "G6": "CPT = registros con BAT; 2 de ellos son BAT dobles (anexo II 3.5.1) → 10 conectores RJ45.",
         "G7": "La toma FO va en el salón, a ≤ 0,50 m de una BAT doble.",
         "G11": "V01–V13.",
         "G12": "LC1 sin distribución interior: PAU en el RTR y sin registros de toma.",
         "G14": "Estancias comunes (no incluidas en la plantilla; criterio del proyectista, anexo III 5.13):",
         "G15": "ZC1 salón social: 2 RTV + 2 CPT + 1 TBA · ZC2 gimnasio: 2 RTV + 2 CPT + 1 TBA.",
         "G16": "Total ICT con estancias comunes: CPT 108 registros · TBA 28 · RTV 82 · configurables 13 · FO 13."}
for k, v in notes.items():
    ws[k] = v
    ws[k].font = NOTE
wb.save(os.path.join(OUT, "Calculo_Tomas_CC_RTV_CPT_CC_TBA_FO_proyecto.xlsx"))
print("OK plantillas en", os.path.abspath(OUT))
