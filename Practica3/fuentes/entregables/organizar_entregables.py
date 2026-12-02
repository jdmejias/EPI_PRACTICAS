# -*- coding: utf-8 -*-
"""
Genera el material individual de cada lámina a partir de los documentos completos de cada sesión.
  * Planos_PDF     : una página del PDF completo por archivo (mismo contenido, sin volver a dibujar).
  * Figuras_PNG    : la misma página renderizada a 300 ppp.
  * Editables_SVG  : copia exacta de la lámina SVG (con capas) de la carpeta maestra Planos/.
  * Editables_DXF  : sesión 1, DXF nativo del generador; sesiones 2 y 3, conversión del SVG (svg_a_dxf.py).
  * Modelos_3D, Material_Complementario y Detalles_Constructivos según la sesión.
Todo sale de Planos/ y de los PDF completos, de modo que no puede haber copias contradictorias:
la validación compara las huellas SHA-256 de cada copia con su original.
Uso (desde Practica3): python fuentes/entregables/organizar_entregables.py
"""
import csv
import json
import shutil
import sys
from pathlib import Path

import fitz  # PyMuPDF
import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill

sys.path.insert(0, str(Path(__file__).resolve().parent))
from svg_a_dxf import convert  # noqa: E402

RAIZ = Path(__file__).resolve().parents[2]
PLANOS = RAIZ / "Planos"
DPI = 300

SESIONES = {
    "Sesion1": ("ICT_Sesion1.pdf", ["ICT_01_Conjunto_3D", "ICT_02_Plano_General_2D", "ICT_03_Vivienda_Planta_Baja",
                                    "ICT_04_Vivienda_Planta_Primera", "ICT_05_Local_y_Zonas_Comunes"]),
    "Sesion2": ("ICT_Sesion2.pdf", ["ICT_06_Canalizacion_Recintos_General", "ICT_07_Canalizacion_Recintos_Detalle",
                                    "ICT_08_Red_Interior_PB", "ICT_09_Red_Interior_P1",
                                    "ICT_16_Detalle_Registro_Secundario"]),
    "Sesion3": ("ICT_Sesion3.pdf", ["ICT_10_Esquema_RTV", "ICT_11_Esquema_CP", "ICT_12_Esquema_CC_TBA",
                                    "ICT_13_Esquema_FO", "ICT_14_Esquema_RITU", "ICT_15_Esquema_RTR"]),
}
DETALLES_S2 = ["ICT_07_Canalizacion_Recintos_Detalle", "ICT_16_Detalle_Registro_Secundario"]


def limpiar(carpeta):
    if carpeta.exists():
        shutil.rmtree(carpeta)
    carpeta.mkdir(parents=True)


def titulo_svg(svg):
    import re
    m = re.search(r"<title>(.*?)</title>", svg.read_text(encoding="utf-8"))
    return m.group(1) if m else svg.stem


def cuadro_superficies(destino):
    datos = json.loads((PLANOS / "cuadro_superficies.json").read_text(encoding="utf-8"))
    with open(destino / "Cuadro_Superficies.csv", "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(["Ámbito", "Elemento", "Superficie construida (m²)", "Superficie útil (m²)"])
        for r in datos:
            w.writerow([r["ambito"], r["elemento"], r["construida_m2"], r["util_m2"]])
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Superficies"
    ws.append(["Cuadro de superficies · Sesión 1 (datos de las láminas ICT-03, ICT-04 e ICT-05)"])
    ws["A1"].font = Font(bold=True, size=12)
    ws.append([])
    ws.append(["Ámbito", "Elemento", "Superficie construida (m²)", "Superficie útil (m²)"])
    for c in ws[3]:
        c.font = Font(bold=True)
        c.fill = PatternFill("solid", fgColor="DDDDDD")
    for r in datos:
        num = [float(v.replace(",", ".")) if v not in ("", "—") else v for v in (r["construida_m2"], r["util_m2"])]
        ws.append([r["ambito"], r["elemento"], *num])
        bold = r["elemento"].startswith(("Total", "ZC2 · parcela"))
        for c in ws[ws.max_row]:
            c.font = Font(bold=bold)
    for col, w in zip("ABCD", (34, 44, 26, 22)):
        ws.column_dimensions[col].width = w
    for row in ws.iter_rows(min_row=4):
        for c in row[2:]:
            c.number_format = "0.00"
            c.alignment = Alignment(horizontal="right")
    wb.save(destino / "Cuadro_Superficies.xlsx")
    return datos


def leeme(carpeta, texto):
    (carpeta / "LEEME.md").write_text(texto.strip() + "\n", encoding="utf-8")


def main():
    indice = []
    for ses, (pdf_name, laminas) in SESIONES.items():
        base = RAIZ / ses
        pdf = fitz.open(base / pdf_name)
        assert pdf.page_count == len(laminas) + 1, (ses, pdf.page_count)
        sub = {k: base / k for k in ("Planos_PDF", "Figuras_PNG", "Editables_SVG", "Editables_DXF")}
        for c in sub.values():
            limpiar(c)
        for i, lam in enumerate(laminas, start=1):
            # PDF individual: copia exacta de la página i del documento completo
            uno = fitz.open()
            uno.insert_pdf(pdf, from_page=i, to_page=i)
            uno.set_metadata({"title": titulo_svg(PLANOS / (lam + ".svg")), "author": "Proyecto ICT · Práctica 3",
                              "subject": ses})
            uno.save(sub["Planos_PDF"] / (lam + ".pdf"), garbage=4, deflate=True)
            # PNG de alta resolución
            pix = pdf[i].get_pixmap(dpi=DPI)
            pix.save(sub["Figuras_PNG"] / (lam + ".png"))
            # SVG editable
            shutil.copy2(PLANOS / (lam + ".svg"), sub["Editables_SVG"] / (lam + ".svg"))
            # DXF
            dxf_nativo = PLANOS / "DXF" / (lam + ".dxf")
            if dxf_nativo.exists():
                shutil.copy2(dxf_nativo, sub["Editables_DXF"] / (lam + ".dxf"))
            else:
                convert(str(PLANOS / (lam + ".svg")), str(sub["Editables_DXF"] / (lam + ".dxf")))
            indice.append((ses, lam, titulo_svg(PLANOS / (lam + ".svg"))))
        pdf.close()

        if ses == "Sesion1":
            m3d = base / "Modelos_3D"
            limpiar(m3d)
            for f in (PLANOS / "3D").glob("*"):
                shutil.copy2(f, m3d / f.name)
            leeme(m3d, """
# Modelo 3D del conjunto (Sesión 1)
`ICT_01_Conjunto_3D.obj` + `.mtl`: modelo poligonal del conjunto (13 viviendas, LC1, ZC1 y ZC2 con su jardín),
en metros, eje Y vertical. Se abre con Blender, Windows 3D Viewer, MeshLab o cualquier visor OBJ.
La lámina ICT-01 es la vista axonométrica de este mismo modelo.
""")
            comp = base / "Material_Complementario"
            limpiar(comp)
            datos = cuadro_superficies(comp)
            leeme(comp, """
# Material complementario (Sesión 1)
- `Cuadro_Superficies.xlsx` / `.csv`: superficies útiles de la vivienda tipo (PB y P1), del local LC1 y de las zonas
  comunes ZC1 (salón social) y ZC2 (gimnasio con jardín). Son los mismos valores que figuran en las láminas ICT-03,
  ICT-04 e ICT-05: el generador de planos los exporta al dibujarlas (`Planos/cuadro_superficies.json`).
- Láminas individuales: `../Planos_PDF`, `../Figuras_PNG` (300 ppp), `../Editables_SVG` (capas) y `../Editables_DXF`.
""")
            assert len(datos) > 10
        if ses == "Sesion2":
            det = base / "Detalles_Constructivos"
            limpiar(det)
            for lam in DETALLES_S2:
                for k, ext in (("Planos_PDF", ".pdf"), ("Figuras_PNG", ".png"), ("Editables_DXF", ".dxf")):
                    shutil.copy2(sub[k] / (lam + ext), det / (lam + ext))
            leeme(det, """
# Detalles constructivos (Sesión 2)
- `ICT_07_Canalizacion_Recintos_Detalle`: secciones de zanja, arquetas, canalización principal y secundaria y recintos.
- `ICT_16_Detalle_Registro_Secundario`: registro secundario doble (arqueta enterrada 400×400×600 + registro de
  superficie 450×450×150 IP55 IK10), con sección, alzado y planta.
Son copias exactas de las láminas de `../Planos_PDF`, `../Figuras_PNG` y `../Editables_DXF`.
""")
        leeme(base / "Editables_DXF", """
# DXF editables
Unidades: milímetros de la lámina A3 (420 × 297); la escala de cada vista es la del cajetín.
Las capas DXF tienen el mismo nombre que las capas del SVG (A-*, ICT-*, P-MARCO, P-LEYENDA).
""" + ("Los DXF de la sesión 1 los escribe directamente el generador de planos."
       if ses == "Sesion1" else
       "Estos DXF se obtienen del SVG con `fuentes/entregables/svg_a_dxf.py` (líneas, círculos y textos; los "
       "rellenos de color del SVG no se trasladan)."))

    lineas = ["# Índice de láminas individuales", "",
              "| Sesión | Lámina | Título | PDF | PNG 300 ppp | SVG | DXF |", "|---|---|---|---|---|---|---|"]
    for ses, lam, tit in indice:
        lineas.append(f"| {ses} | {lam[:6].replace('_', '-')} | {tit} | `{ses}/Planos_PDF/{lam}.pdf` | "
                      f"`{ses}/Figuras_PNG/{lam}.png` | `{ses}/Editables_SVG/{lam}.svg` | "
                      f"`{ses}/Editables_DXF/{lam}.dxf` |")
    (RAIZ / "Planos" / "INDICE_LAMINAS.md").write_text("\n".join(lineas) + "\n", encoding="utf-8")
    print("Entregables individuales:", len(indice), "láminas")


if __name__ == "__main__":
    main()
