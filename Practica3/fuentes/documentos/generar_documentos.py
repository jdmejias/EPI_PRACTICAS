# -*- coding: utf-8 -*-
"""
Documentos de apoyo del proyecto ICT (Rev. 3), generados a partir de Calculos/diseno_ict.json y de
validacion/resultados_validacion.json. HTML A4 impreso a PDF con Microsoft Edge (headless).

  Auditoria/Informe_Auditoria_Tecnica.pdf
  Auditoria/Resolucion_Tareas_Pendientes.pdf
  Auditoria/Matriz_Cumplimiento_Rubricas.pdf
  Defensa/Guia_Defensa_ICT.pdf
  Presupuesto/Presupuesto_y_Mediciones.pdf

Uso (desde Practica3): python fuentes/documentos/generar_documentos.py
"""
import json
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
d = json.loads((ROOT / "Calculos" / "diseno_ict.json").read_text(encoding="utf-8"))
val = json.loads((ROOT / "validacion" / "resultados_validacion.json").read_text(encoding="utf-8"))
FECHA = "09/12/2026"


def f(v, n=1):
    return ("%.*f" % (n, v)).replace(".", ",")


def eur(v):
    return "{:,.2f}".format(v).replace(",", "X").replace(".", ",").replace("X", ".") + " €"


items = d["mediciones"]["items"]
ch = {}
for c, cod, desc, u, q, pu in items:
    ch[c] = ch.get(c, 0) + q * pu
PEM = sum(ch.values())
TOTAL = PEM * 1.19 * 1.21
rtv, tb, fo, cp = d["rtv"], d["tba"], d["fo"], d["comprobaciones"]
viv = cp["vivienda"]
rg = fo["registro"]
far, dfar = d["pau_mas_alejado"]
n_reg = [it for it in items if it[2].startswith("Registro de toma universal")][0][4]
ok_auto = sum(1 for r in val if r["resultado"] == "CUMPLE")
ko_auto = [r for r in val if r["resultado"] == "NO CUMPLE"]

CSS = """
@page { size: A4; margin: 20mm 18mm 18mm 18mm }
body { font-family: Arial, Helvetica, sans-serif; font-size: 10.2pt; line-height: 1.38; color: #111 }
h1 { font-size: 16.5pt; margin: 0 0 1.5mm; color: #1F3864 }
h2 { font-size: 12.5pt; margin: 6mm 0 2mm; color: #1F3864; border-bottom: .3mm solid #8c8c8c; padding-bottom: 1mm;
     break-after: avoid }
h3 { font-size: 10.8pt; margin: 4mm 0 1.5mm; color: #2F5496; break-after: avoid }
p { margin: 0 0 2mm; text-align: justify }
.sub { color: #444; margin-bottom: 4mm }
table { border-collapse: collapse; width: 100%; margin: 1.5mm 0 3.5mm; font-size: 8.9pt }
tr { break-inside: avoid }
th, td { border: .25mm solid #8c8c8c; padding: 1.1mm 1.6mm; vertical-align: top; text-align: left }
th { background: #D9E2F3 }
td.n { text-align: right; white-space: nowrap }
ul, ol { margin: 0 0 2.2mm; padding-left: 6mm }
li { margin-bottom: 1mm }
.box { border: .3mm solid #2F5496; background: #f3f6fb; padding: 2.2mm 3.2mm; margin: 2.5mm 0; break-inside: avoid }
.warn { border-color: #b26a00; background: #fff7e8 }
.ok { color: #1d6b2f; font-weight: bold } .ko { color: #b00020; font-weight: bold } .man { color: #8a5a00; font-weight: bold }
.cover { border-bottom: .5mm solid #1F3864; padding-bottom: 2.5mm; margin-bottom: 3.5mm }
.qa { break-inside: avoid; margin-bottom: 2.6mm } .qa b.q { color: #1F3864 }
code { font-family: Consolas, monospace; font-size: 9pt }
"""


def page(title, sub, body, extra=""):
    return ('<!doctype html><html lang="es"><head><meta charset="utf-8"><title>%s</title><style>%s%s</style></head><body>'
            '<div class="cover"><h1>%s</h1><div class="sub">%s</div></div>%s</body></html>'
            % (title, CSS, extra, title, sub, body))


def table(head, rows, num=()):
    h = "".join("<th>%s</th>" % x for x in head)
    b = "".join("<tr>%s</tr>" % "".join('<td class="n">%s</td>' % c if i in num else "<td>%s</td>" % c
                                         for i, c in enumerate(r)) for r in rows)
    return "<table><tr>%s</tr>%s</table>" % (h, b)


def state(s):
    cls = {"CUMPLE": "ok", "NO CUMPLE": "ko", "MANUAL": "man"}.get(s, "man")
    return '<span class="%s">%s</span>' % (cls, s)


SUB = "Proyecto ICT · 13 viviendas unifamiliares, local LC1, ZC1 salón social y ZC2 gimnasio · Rev. 3 · " + FECHA
TMP = Path(tempfile.mkdtemp(prefix="ict_docs_"))


def to_pdf(name, html, target):
    src = TMP / (name + ".html")
    src.write_text(html, encoding="utf-8")
    target.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([EDGE, "--headless", "--disable-gpu", "--no-pdf-header-footer", "--print-to-pdf=" + str(target),
                    src.as_uri()], check=True, capture_output=True, timeout=180)


ANTES = [  # (concepto, Rev. 1, Rev. 2, motivo)
    ("PAU más alejado", "V13 · 159,1 m", "%s · %s m" % (far, f(dfar)), "Sin cambio de trazado"),
    ("Margen RTV TDT/SAT", "3,8 dB", "3,8 dB", "Cada cable de la red doble sigue el mismo camino"),
    ("Niveles FM y DAB", "No calculados", "Margen 7,7 dB", "Exigidos por el anexo I 4.5 y el ejemplo del profesor"),
    ("Red RTV", "1 cable por ramal y PAU", "2 cables (32 acometidas RG-6)", "Anexo I 3.3 y 4.1.3"),
    ("Atenuación TBA", "No calculada", "34,9 / 27,1 dB (≤ 36 / 29)", "Anexo II 6.4.2"),
    ("Balance óptico", "1,37 dB", "%s dB" % f(fo["atenuacion_total"], 2), "Sin cambio de longitud"),
    ("Pares / fibras instalados", "52 / 52", "52 / 52", "La plantilla da 40 pares y 44 fibras con reserva"),
    ("Registros de toma", "231", str(n_reg), "Toma FO en el salón de cada vivienda (+13)"),
    ("Conectores RJ45 por vivienda", "8", str(viv["conectores_RJ45"]), "2 BAT dobles (anexo II 3.5.1)"),
    ("Fibra de distribución", "G.652.D", "G.657.A2", "Material del profesor: G.657 A2 o B3"),
    ("Registro principal óptico", "Panel de 64 conectores", "Salida %s; entrada %s" % ("+".join(map(str, rg["mod_salida"])),
                                                                                    "+".join(map(str, rg["mod_entrada"]))),
     "Módulos de 8/16/32/48; entrada = 2 × salida"),
    ("Cajas de segregación", "8", "9", "Cajas de exterior de 4 fibras (2 en RS3; en la Rev. 3, %d, una por punto)" % rg["n_cajas"]),
    ("Presupuesto total (IVA incl.)", "65.783,46 €", "69.463,93 €", "Red RTV doble, tomas FO, BAT dobles y equipos nuevos"),
]

# =================================================================== 1. INFORME DE AUDITORÍA TÉCNICA
b = []
n_ai = len(d["arquetas_intermedias"])
it_q = lambda txt: sum(x[4] for x in items if txt in x[2])
b.append("<h2>0. Revisión 3 (09/12/2026): segunda revisión del profesor</h2>")
b.append("<p>El profesor revisó de nuevo el proyecto e hizo cinco observaciones. Se han corregido en los datos de diseño "
         "(<code>fuentes/sesion2/diseno_ict.py</code>) y se han regenerado planos, cálculos, plantillas, memoria, presupuesto, "
         "guía de CAST60 y presentación. La explicación detallada está en <code>Defensa/Guia_Correcciones_Profesor.pdf</code>.</p>")
b.append(table(["Observación", "Antes (Rev. 2)", "Después (Rev. 3)"], [
    ["1. Máximo 2 usuarios por punto de distribución", "RS3 con V05, V06 y ZC2", "8 puntos de 1 o 2 usuarios; ZC2 con RS4 propio"],
    ["2. Local agrupado con una vivienda", "LC1 solo en RS8 y V13 solo en RS7", "RS5 = LC1 + V07; ramal sur en parejas (RS5–RS8)"],
    ["3. Repartidores del RITU", "2 repartidores N/S sin justificar", "Se mantienen y se justifican: 2 salidas del mezclador, 2 ramales, 4 troncales"],
    ["4. Dos registros físicos por punto", "Esquemas con una caja por RS", "RSn-I (arqueta) + RSn-S (registro superior) en planos y esquemas"],
    ["5. Límite de 30 y topología CP", "Descrita como estrella por ramales", "40 pares ≥ 30 → multipares en árbol-rama con pares dedicados"],
]))
b.append(table(["Resultado", "Rev. 2", "Rev. 3"], [
    ["Margen RTV TDT/SAT · FM/DAB", "3,8 · 7,7 dB", "%s · %s dB" % (f(rtv["margen"]), f(rtv["margen_lo"]))],
    ["Atenuación TBA directo / retorno", "34,9 / 27,1 dB", "%s / %s dB" % (f(tb["max_directo"]), f(tb["max_retorno"]))],
    ["Balance óptico (PAU más alejado)", "1,37 dB (V13)", "%s dB (%s)" % (f(fo["atenuacion_total"], 2), far)],
    ["Canalización principal / secundaria", "248,1 / 224,7 m", "%s / %s m" % (f(d["L_principal_total"]), f(d["L_secundaria_total"]))],
    ["Arquetas enterradas (RCD, RS-I, AI)", "15", str(int(it_q("Arqueta enterrada")))],
    ["Registros superiores RSn-S", "8", str(int(it_q("Registro secundario superior")))],
    ["Arquetas de paso de la secundaria", "2 (ZC2)", str(int(it_q("Arqueta de paso")))],
    ["Cajas de segregación de 4 fibras", "9", str(rg["n_cajas"])],
    ["Presupuesto total (IVA incl.)", "69.463,93 €", eur(TOTAL)],
]))
b.append("<p>Las secciones siguientes recogen la auditoría de la Rev. 2 con el material oficial; las cifras que cambian en la "
         "Rev. 3 se indican en la tabla anterior.</p>")
b.append("<h2>1. Material estudiado</h2>")
b.append(table(["Material oficial (carpeta MaterialEpiProyecto)", "Uso en la auditoría"], [
    ["Sesión 1, Sesión 2 y Sesión 3 (sesiones 3 y 4) · Proyecto ICT", "Requisitos de cada entrega y numeración de planos 2.1–2.11"],
    ["4 EPI Tema 3 · Resumen (49 diapositivas, incluidas las imágenes)", "Cálculo de cables y tomas, red RTV, CP/CPT, TBA, FO, RTR y dimensiones de los RIT"],
    ["Cálculo Cables FO CPoCPT CC_TBA · Cálculo Tomas CC_RTV CPT CC_TBA FO", "Fórmulas oficiales: copias cumplimentadas en Sesion3/Calculos"],
    ["Símbolos para tomas · plano 2D unifamiliares 10 PAUs · plano 2D bloque 16 PAUs", "Simbología de tomas y doble registro por pareja de viviendas"],
    ["Proyecto de Instalaciones de Telecomunicaciones para Edificio de Viviendas", "Estructura de memoria y métodos de cálculo (TBA, RTV con FM/DAB)"],
    ["GuiaReferenciaMemoriaICT · RubricaTrabajo · RubricaDefensa", "Formato de la memoria y matriz de cumplimiento"],
    ["Instrucciones de uso CAST60", "Guía de configuración en Sesion3/CAST60 (programa instalado; simulación pendiente de ejecutar)"],
    ["Pendiente_por_revisar.txt", "8 puntos verificados uno a uno (documento aparte)"],
    ["RD 346/2011 (texto del BOE)", "Comprobación de cada criterio normativo citado"],
]))
b.append("<h2>2. Estado inicial (versión del commit 924d331)</h2>")
b.append("<p><b>Correcto:</b> geometría y planos de la Sesión 1 con ZC1 salón social y ZC2 gimnasio; registros secundarios "
         "con arqueta enterrada y registro de superficie; RTV en LC1; red de cables de pares por superar los 100 m; plantilla "
         "de cables bien aplicada (33/40 pares, 18 coaxiales, 36/44 fibras); canalización principal con registro cada 30 m; "
         "secundarias con 2 curvas y 15 m como máximo; niveles TDT y SAT dentro de los límites.</p>")
b.append("<p><b>Incorrecto o incompleto:</b> red RTV de un solo cable, cuando el anexo I exige dos cables hasta cada PAU; "
         "falta de la toma de fibra del salón y de las BAT dobles; atenuación TBA sin calcular, y con el distribuidor de 4 "
         "salidas del RITU superaba los 36 dB; sin niveles FM y DAB; fibra G.652.D en la distribución; registro óptico de 64 "
         "conectores sin entradas dobles; una caja de segregación de 8 fibras en RS3; símbolos de tomas distintos de los del "
         "profesor; mástil sin datos de viento ni de tierra.</p>")
b.append("<p><b>Faltaba:</b> la división de entregables por sesión, el desarrollo de la Sesión 3 (descripción de "
         "elementos y esquemas con registros principales y PAU), las plantillas oficiales cumplimentadas, la preparación de CAST60, "
         "la matriz de rúbricas y una única versión vigente en el repositorio.</p>")
b.append("<h2>3. Correcciones realizadas</h2>")
b.append(table(["Red / sesión", "Corrección", "Referencia"], [
    ["RTV (S3)", "Red duplicada: mezclador 3E/2S, 2 troncales RG-11 por ramal, 2 derivadores o repartidores por RS, 2 acometidas "
                 "RG-6 por PAU y distribuidor de 2 entradas en el PAU", "Anexo I 3.3 y 4.1.3; Tema 3 (cabecera TER+SAT A / B)"],
    ["RTV (S3)", "Niveles FM (40–70) y DAB (30–70) en la mejor y la peor toma, con su estancia identificada", "Anexo I 4.5"],
    ["Red interior (S2)", "Toma FO en el salón a 0,40 m de una BAT doble; BAT doble también en el dormitorio 1 (18 registros, "
                          "10 RJ45)", "Tema 3 (registros de toma); plantilla de tomas; anexo II 3.5.1"],
    ["TBA (S3)", "Repartidor 2 s. + derivador (ZC1) en el RITU; repartidor al final de cada ramal; tabla de atenuación",
     "Anexo II 4.3.1 y 6.4.2"],
    ["FO (S3)", "G.657.A2 en toda la red; registro principal por módulos (entrada = 2 × salida); cajas de exterior de 4 fibras",
     "Tema 3 (fibra, registro principal y cajas)"],
    ["Simbología (S2)", "Tomas CPT, CC TBA, CC RTV, FO y configurable con los símbolos del profesor", "Símbolos para tomas"],
    ["Pliego y presupuesto", "Mástil (130 km/h, tierra 25 mm²), mezclador, distribuidores de 2 entradas, BAT dobles, tomas y "
                             "cable de fibra interior, registro óptico", "Tema 3 RTV y FO"],
    ["Organización", "Entregables por sesión, memoria única, Excel oficiales y general, validación automática y una sola "
                     "versión en el repositorio", "Enunciados y rúbricas"],
]))
b.append("<h2>4. Resultados técnicos: antes y después</h2>")
b.append(table(["Concepto", "Rev. 1", "Rev. 2", "Motivo del cambio"], ANTES))
b.append("<h2>5. Correcciones anteriores auditadas de nuevo</h2>")
b.append("<ul><li><b>Arquetas intermedias AI1–AI6:</b> el anexo III 5.8 c) exige un registro cada 30 m de canalización "
         "principal. Los tramos de 32 y 37,2 m necesitan uno; los de 21,85 m (RS3–RS4), 21,2 m (RCD2–RS5), 15,2 m (RITU–RCD1) "
         "y 8,5 m (RCD1–RCD2) no. Separación máxima resultante: 22 m. Son necesarias las 6 (Rev. 3).</li>"
         "<li><b>Registros de paso de la secundaria:</b> con la salida desde el registro de superficie, cada tramo enterrado "
         "tiene 2 curvas, y el interior hasta el RTR 1 curva y 3,13 m. En la Rev. 3, ZC2 tiene su propio punto (RS4) a 11,2 m "
         "y ya no necesita arquetas de paso; el local LC1 (25,6 m desde RS5) lleva una (RP-LC1).</li>"
         "<li><b>Repartidores al final de ramal (RTV):</b> son correctos. El último elemento no tiene que dar continuidad al "
         "troncal, la impedancia queda adaptada y las salidas libres se cargan con 75 Ω. La misma solución se aplica ahora a "
         "la red TBA.</li>"
         "<li><b>PAU contabilizados:</b> 14 PAU de usuario para el enunciado y las plantillas, 16 para dimensionar "
         "canalizaciones y registros (anexo III, nota 1) y más de 10 para elegir árbol-rama en TBA. El RITU de 2000 × 1500 × "
         "500 supera el mínimo de la tabla del Tema 3 para 6 a 16 PAU (2000 × 1000 × 500).</li>"
         "<li><b>Registro secundario doble:</b> coincide con el ejemplo del profesor (plano unifamiliares 10 PAU), que dibuja "
         "un R.S sobre la canalización principal y otro junto a las viviendas, unidos por la canalización.</li></ul>")
b.append("<h2>6. Contradicciones entre referencias y criterio adoptado</h2>")
b.append(table(["Tema", "Diferencia", "Criterio adoptado"], [
    ["Topología TBA", "El Tema 3 usa estrella si hay 20 PAU o menos; el RD fija 10 PAU para unifamiliares (anexo II 4.3.1)",
     "Árbol-rama por la norma específica de unifamiliares, con los límites de 36/29 dB"],
    ["Límite de atenuación TBA", "La tabla de medidas del anexo IV muestra «Estrella ≤ 36 / Árbol-rama ≤ 29»; el texto del 6.4.2 "
                                 "da 36 dB (86–860) y 29 dB (5–65) para árbol-rama", "Texto del 6.4.2, que es el que define el criterio de diseño"],
    ["Toma FO interior", "No figura en el texto original del anexo III 5.13 consultado; sí en el material del profesor y en su plantilla",
     "Se instala (prioridad del material docente y no contradice la norma)"],
    ["Colores de la canalización", "El plano de ejemplo usa azul (principal) y naranja (secundaria); la versión anterior seguía la "
                                   "gama roja/amarilla indicada en clase", "Se mantienen rojo/amarillo, documentados en cada leyenda"],
    ["Punto de medida TBA", "El proyecto de ejemplo suma el distribuidor del PAU; el anexo II 6.4 mide las redes de distribución y dispersión",
     "Hasta la entrada del PAU; el distribuidor (4 dB) se indica aparte"],
]))
b.append("<h2>7. Validación</h2>")
b.append("<p>Se han ejecutado %d comprobaciones automáticas (<code>fuentes/validacion/validar.py</code>): %d cumplen y %d no "
         "cumplen. Hay además 3 revisiones que requieren criterio humano. El detalle está en "
         "<code>validacion/resultados_validacion.md</code>.</p>" % (len(val) - 3, ok_auto, len(ko_auto)))
b.append(table(["Grupo", "Comprobación", "Resultado", "Detalle"],
               [[r["grupo"], r["comprobacion"], state(r["resultado"]), r["detalle"]] for r in val]))
b.append("<p><b>Revisión visual:</b> se han renderizado e inspeccionado todas las páginas de los PDF de las sesiones, de la "
         "memoria y de estos documentos. Se corrigieron solapes en ICT-05, ICT-06, ICT-07, ICT-10 e ICT-16.</p>")
b.append("<h2>8. Limitaciones</h2>")
b.append('<div class="box warn"><ul>'
         "<li><b>CAST60:</b> la demo v3.4.1.0 está instalada, pero la simulación de la Rev. 3 todavía no se ha ejecutado (el "
         "programa es gráfico y se maneja a mano). El proyecto guardado el 04/12 corresponde a la agrupación anterior y se "
         "conserva como histórico. No se presenta ningún resultado de CAST60; la guía actualizada está en "
         "<code>Sesion3/CAST60/Guia_Configuracion</code>.</li>"
         "<li><b>Catálogo:</b> las pérdidas de cables y elementos pasivos son hipótesis de cálculo coherentes con el material de "
         "la asignatura, no datos de un fabricante concreto.</li>"
         "<li><b>Precios:</b> son orientativos.</li>"
         "<li><b>Visio:</b> no se han regenerado archivos Visio (programa no disponible). Los planos editables son SVG con capas y DXF.</li>"
         "<li><b>Ortografía:</b> el texto se ha revisado, pero conviene una lectura final (criterio C16, 25 %).</li>"
         "<li><b>Presentación oral:</b> la presentación de 11 diapositivas, el guion y las preguntas están en "
         "<code>Defensa/Presentacion_Final</code>; el ensayo queda para el grupo.</li>"
         "<li><b>Emplazamiento:</b> sin dirección, la orientación de la antena UHF queda pendiente.</li></ul></div>")
to_pdf("auditoria", page("Informe de auditoría técnica · Proyecto ICT", SUB, "".join(b)),
       ROOT / "Auditoria" / "Informe_Auditoria_Tecnica.pdf")

# =================================================================== 2. RESOLUCIÓN DE TAREAS PENDIENTES
PEND = [
    ("1. Red RTV duplicada", "S3 (2.6, 2.10, 1.2.1)", "Pendiente",
     "RD 346/2011 anexo I 3.3 y 4.1.3; Tema 3 (cabecera con salidas TER+SAT A y B)",
     "Mezclador 3E/2S; 2 troncales RG-11 por ramal; 2 derivadores por RS (repartidores de 2 s. al final de ramal, Rev. 3); "
     "32 acometidas RG-6; distribuidor 2 entradas / 6 salidas", "Corregido",
     "ICT-10, ICT-14, ICT-15; memoria 1.2.1; presupuesto cap. 2"),
    ("2. Toma FO en el salón y BAT doble a su lado", "S2 (2.5)", "Pendiente",
     "Tema 3 (registros de toma: FO en el salón); plantilla de tomas (E7 = 1); anexo II 3.5.1 (2 BAT dobles)",
     "Toma FO a 0,40 m de una BAT doble en el salón; BAT doble en el dormitorio 1; 18 registros y 10 RJ45 por vivienda; "
     "frase que negaba la toma eliminada", "Corregido", "ICT-08, ICT-15; memoria 1.2.2 y 1.2.4; validación"),
    ("3. Atenuación de la red TBA", "S3 (2.8, 1.2.3)", "Pendiente",
     "Anexo II 6.4.2: ≤ 36 dB (86–860 MHz) y ≤ 29 dB (5–65 MHz) en árbol-rama",
     "Cálculo por PAU y banda; repartidor 2 s. + derivador en el RITU y repartidor al final de ramal. Resultado: %s / %s dB"
     % (f(tb["max_directo"]), f(tb["max_retorno"])), "Corregido", "ICT-12; memoria 1.2.3; Excel «Atenuación TBA»"),
    ("4. Tipo de fibra", "S3 (2.9, pliego)", "Pendiente", "Tema 3: fibras G.657 categoría A2 o B3",
     "Cables de 24 fibras y fibra interior G.657.A2", "Corregido", "ICT-13; pliego; presupuesto cap. 5"),
    ("5. Registro principal óptico", "S3 (2.10)", "Pendiente",
     "Tema 3: módulos de 8/16/32/48 SC/APC; entrada = 2 × salida; dos zonas",
     "Salida %s (52 usados) y entrada %s" % (" + ".join(map(str, rg["mod_salida"])), " + ".join(map(str, rg["mod_entrada"]))),
     "Corregido", "ICT-13, ICT-14; memoria 1.2.4"),
    ("6. Caja de segregación de RS3", "S3 (2.9)", "Pendiente",
     "Tema 3: cajas de exterior de 4 fibras en unifamiliares", "Rev. 2: 2 cajas en RS3. Rev. 3: con 2 usuarios como máximo por punto basta 1 caja por RS (%d en total)" % rg["n_cajas"],
     "Corregido", "ICT-13; memoria 1.2.4; Excel «Tomas y FO»"),
    ("7. Niveles de FM y DAB", "S3 (2.6, 1.2.1)", "Pendiente", "Anexo I 4.5: FM 40–70 dBµV, DAB 30–70 dBµV",
     "Columnas FM y DAB en mejor y peor toma; margen %s dB" % f(rtv["margen_lo"]), "Corregido",
     "ICT-10; memoria tabla de niveles; Excel «Niveles RTV»"),
    ("8. Detalles del mástil", "S3 (pliego)", "Pendiente", "Tema 3 RTV: viento 130 km/h (< 20 m) y tierra de 25 mm²",
     "Añadidos al pliego, a la memoria y al presupuesto; sin vientos por ser de 3 m", "Corregido", "Memoria 1.2.1 y pliego 3.2"),
    ("«Lo que ya cumple» (12 puntos)", "S2-S3", "Afirmado", "Tema 3 y RD 346/2011",
     "Verificados en el proyecto actual: CP por más de 100 m, regletas de 10 y 5/10 pares, ×1,2 sin reserva TBA, árbol-rama, "
     "cargas 75 Ω, 2 tomas TBA, RG-11/RG-6, derivación decreciente, roseta 2 SC/APC, RS en medianería, niveles TDT/SAT",
     "Completado", "Validación automática y láminas ICT-10 a ICT-13"),
    ("Presentación y guion citados en el TXT", "Defensa", "Afirmado",
     "El TXT menciona diapositivas y un guion que no están en el repositorio ni en la carpeta del material",
     "No se pueden revisar; la guía de defensa ya recoge los conceptos corregidos", "Requiere comprobación externa",
     "Defensa/Guia_Defensa_ICT.pdf"),
]
b = ["<p>Cada punto de <code>Pendiente_por_revisar.txt</code> se ha contrastado con el material oficial y con el RD 346/2011 "
     "antes de aplicarlo. Las páginas citadas en el TXT corresponden a temas completos que no están en la carpeta. Por eso "
     "la comprobación se ha hecho con el resumen del Tema 3 y con el texto del reglamento. Los 8 puntos son exigencias reales "
     "y se han resuelto.</p>"]
b.append(table(["Tarea", "Sesión", "Estado inicial", "Referencia docente o normativa", "Acción realizada", "Estado final",
                "Evidencia"], PEND))
to_pdf("pendientes", page("Resolución de las tareas pendientes", SUB, "".join(b),
                          "@page{size:A4 landscape;margin:14mm 14mm}td:nth-child(1){width:13%}td:nth-child(2){width:8%}"
                          "td:nth-child(3){width:7%}td:nth-child(4){width:20%}td:nth-child(5){width:28%}"
                          "td:nth-child(6){width:9%}"),
       ROOT / "Auditoria" / "Resolucion_Tareas_Pendientes.pdf")

# =================================================================== 3. MATRIZ DE RÚBRICAS
TR = [
    ("C1 Canalizaciones (apartado técnico)", "4 %", "Memoria 1.2.5 (tabla de elementos con dimensiones y normativa), 1.2.6 (30 m, 15 m, curvas)", "Cubierto", "—"),
    ("C2 Red RTV (apartado técnico)", "4 %", "Memoria 1.2.1: red doble, cabecera, niveles TDT/SAT/FM/DAB en mejor y peor toma", "Cubierto", "Sustituir hipótesis por catálogo si el profesor lo pide"),
    ("C3 Red CP/CPT", "4 %", "Memoria 1.2.2: elección CP (> 100 m), 52 pares, regletas, PTR, red interior con 2 BAT dobles", "Cubierto", "—"),
    ("C4 Red TBA (coaxial)", "4 %", "Memoria 1.2.3: árbol-rama, atenuación por PAU ≤ 36/29 dB", "Cubierto", "—"),
    ("C5 Red FO", "4 %", "Memoria 1.2.4: G.657.A2, registro por módulos, cajas de 4 fibras, balance %s dB" % f(fo["atenuacion_total"], 2), "Cubierto", "—"),
    ("C6 Red interior de usuario", "4 %", "Memoria 1.2.2/1.2.4 y tablas de tomas; plantilla de tomas oficial", "Cubierto", "—"),
    ("C7 Esquema de canalizaciones", "4 %", "ICT-06, ICT-07 (cuadros con dimensiones) e ICT-16 (detalle RS)", "Cubierto", "—"),
    ("C8 Esquema RTV", "4 %", "ICT-10 (red doble, elementos, longitudes, niveles)", "Cubierto", "—"),
    ("C9 Esquema CP", "4 %", "ICT-11 (cables, regletas, asignación de pares)", "Cubierto", "—"),
    ("C10 Esquema TBA", "4 %", "ICT-12 (elementos, derivaciones, atenuación)", "Cubierto", "—"),
    ("C11 Esquema FO", "4 %", "ICT-13 (cables, cajas, asignación de fibras, balance)", "Cubierto", "—"),
    ("C12 Esquema red interior", "3 %", "ICT-08 e ICT-09 con símbolos del profesor y cuadro de tomas", "Cubierto", "—"),
    ("C13 Esquema RITU", "4 %", "ICT-14 (dimensiones, cabecera, registros principales y PI)", "Cubierto", "—"),
    ("C14 Esquema RTR", "4 %", "ICT-15 (dimensiones, PAU de cada servicio, salidas)", "Cubierto", "—"),
    ("C15 Formato técnico y presentación", "15 %", "Índice, índices de figuras y tablas, tablas numeradas, bibliografía UNE-ISO 690, Arial 11, márgenes 2,5 cm", "Cubierto", "Revisar en Word la paginación final"),
    ("C16 Claridad y expresión escrita", "25 %", "Redacción técnica revisada", "Revisión humana", "Lectura final ortográfica por el grupo"),
    ("C17 Entrega en tiempo y forma", "5 %", "Entregables por sesión preparados", "Depende del grupo", "Subir en plazo"),
]
DF = [
    ("C1 Diseño conforme a la normativa", "25 %", "Validación automática y referencias del RD en memoria y láminas", "Preparado", "Estudiar la guía, apartados 3 a 7"),
    ("C2 Medidas de seguridad", "10 %", "RITU (cuadro de protección, tierra, alumbrado de emergencia), IP55 IK10, tapas B125, mástil a tierra, partida de seguridad y salud", "Preparado", "Explicar por qué es necesaria cada medida (guía, apartado 9)"),
    ("C3 Dominio técnico", "25 %", "Guía de defensa: siglas, redes y cálculos con ejemplos", "Preparado", "Practicar los ejemplos numéricos"),
    ("C4 Claridad oral", "30 %", "Guion de exposición en la guía", "Depende del grupo", "Ensayar"),
    ("C5 Recursos visuales", "5 %", "Láminas A3 y esquemas", "Parcial", "Preparar diapositivas con las láminas"),
    ("C6 Interacción con el público", "5 %", "Preguntas probables con respuesta en la guía", "Preparado", "Ensayar respuestas"),
]
b = ["<p>Pesos y criterios copiados de <i>RubricaTrabajo</i> (trabajo/memoria, 3 puntos) y <i>RubricaDefensa</i> (defensa, "
     "2 puntos). El estado indica si existe evidencia en el proyecto; la nota la pone el profesor.</p>",
     "<h2>Trabajo / memoria (3 puntos)</h2>", table(["Criterio", "Peso", "Evidencia", "Estado", "Mejora necesaria"], TR),
     "<h2>Defensa (2 puntos)</h2>", table(["Criterio", "Peso", "Evidencia", "Estado", "Mejora necesaria"], DF),
     '<div class="box"><b>Lo que más puede penalizar:</b> C16 (25 %) y C4 (30 %) dependen de la redacción y de la exposición, '
     "no del diseño. La parte técnica (C1–C14, 55 % del trabajo) tiene evidencia completa. El riesgo técnico más alto ya está "
     "resuelto: la red RTV de un solo cable incumplía el anexo I.</div>"]
to_pdf("rubricas", page("Matriz de cumplimiento de las rúbricas", SUB, "".join(b)),
       ROOT / "Auditoria" / "Matriz_Cumplimiento_Rubricas.pdf")

# =================================================================== 4. PRESUPUESTO Y MEDICIONES
b = ["<p>Mediciones obtenidas de los trazados de los planos. Cables: recorrido × 1,10 más la coca de los extremos. Los "
     "precios unitarios son <b>orientativos</b> (material e instalación, sin IVA) y deben sustituirse por los de la base "
     "de precios que indique el profesor. Recalculable en <code>Calculos/Calculo_ICT.xlsx</code>, pestaña «Presupuesto».</p>"]
for cap in ch:
    rows = [[it[1], it[2], it[3], f(it[4], 1 if it[3] == "m" else 0), eur(it[5]), eur(it[4] * it[5])]
            for it in items if it[0] == cap]
    rows.append(["", "<b>Subtotal</b>", "", "", "", "<b>%s</b>" % eur(ch[cap])])
    b.append("<h3>%s</h3>" % cap)
    b.append(table(["Cód.", "Descripción", "Ud.", "Medición", "Precio", "Importe"], rows, num=(3, 4, 5)))
b.append("<h2>Resumen</h2>")
b.append(table(["Concepto", "Importe"], [[k, eur(v)] for k, v in ch.items()] + [
    ["<b>Presupuesto de ejecución material (PEM)</b>", "<b>%s</b>" % eur(PEM)],
    ["Gastos generales (13 % PEM)", eur(PEM * 0.13)], ["Beneficio industrial (6 % PEM)", eur(PEM * 0.06)],
    ["<b>Presupuesto de ejecución por contrata (PEC)</b>", "<b>%s</b>" % eur(PEM * 1.19)],
    ["IVA (21 % PEC)", eur(PEM * 1.19 * 0.21)], ["<b>PRESUPUESTO TOTAL</b>", "<b>%s</b>" % eur(TOTAL)]], num=(1,)))
to_pdf("presupuesto", page("Presupuesto y mediciones · Proyecto ICT", SUB, "".join(b)),
       ROOT / "Presupuesto" / "Presupuesto_y_Mediciones.pdf")

# =================================================================== 6. GUÍA DE DEFENSA
w = rtv["filas"]
v13 = [r for r in w if r[0] == "V13" and r[2] == "peor"][0]
g = []
g.append('<div class="box"><b>Cómo usar esta guía:</b> léela en orden. Cada apartado explica una idea con un ejemplo real del '
         "proyecto. Al final hay preguntas probables, ordenadas según la rúbrica de defensa: diseño conforme a la norma (25 %), "
         "seguridad (10 %), dominio técnico (25 %) y claridad (30 %).</div>")
g.append("<h2>1. Qué es una ICT y qué resuelve este proyecto</h2>")
g.append("<p>Una <b>ICT</b> (infraestructura común de telecomunicaciones) es el conjunto de tubos, arquetas, armarios, cables y "
         "cajas que lleva la televisión, el teléfono e internet desde la calle hasta cada vivienda. La propiedad la construye "
         "una vez y la usan todos los operadores. El RD 346/2011 la hace obligatoria y fija cómo debe ser.</p>"
         "<p>Nuestro proyecto es una urbanización de <b>13 viviendas unifamiliares</b>, un <b>local comercial</b> (LC1) y "
         "<b>dos zonas comunes</b>: ZC1, salón social, y ZC2, gimnasio con jardín. Como son casas separadas, todo el equipo "
         "común va en un único recinto, el <b>RITU</b>, dentro del salón ZC1. Desde allí salen tubos enterrados bajo las "
         "aceras hasta cada casa.</p>")
g.append("<h2>2. Qué se hace en cada sesión</h2>")
g.append(table(["Sesión", "Qué pide el enunciado", "Dónde está"], [
    ["1", "Datos de la edificación, esquema 3D y planos 2D (conjunto, vivienda, local y zonas comunes)", "Sesion1/ICT_Sesion1.pdf · ICT-01 a ICT-05"],
    ["2", "Memoria 1.2 (elementos de la ICT), canalización y recintos (2.4), red interior (2.5), pliego y presupuesto", "Sesion2/ICT_Sesion2.pdf · ICT-06 a ICT-09 e ICT-16"],
    ["3 y 4", "Descripción de cada red y esquemas 2.6 a 2.11 (RTV, CP, CC, FO, RITU con registros principales, RTR con PAU)", "Sesion3/ICT_Sesion3.pdf · ICT-10 a ICT-15 · Excel oficiales"],
    ["Final", "Memoria completa", "Memoria/Memoria_Tecnica_ICT.pdf"],
]))
g.append("<h2>3. Siglas que hay que dominar</h2>")
g.append(table(["Sigla", "Significado", "En nuestro proyecto"], [
    ["AE", "Arqueta de entrada: donde llegan los operadores", "Acera del vial público, 400×400×600"],
    ["RE", "Registro de enlace: entrada de la canalización a la parcela", "Arqueta 400×400×600 en la parcela de ZC1"],
    ["RITU", "Recinto de instalaciones de telecomunicación único", "Armario 2000×1500×500 en el salón ZC1"],
    ["RS (RSn-I / RSn-S)", "Registro secundario o punto de distribución: reparto hacia 2 usuarios como máximo", "8 puntos: arqueta enterrada RSn-I + registro superior RSn-S"],
    ["RCD / AI / RP", "Cambio de dirección / arqueta intermedia / registro de paso", "RCD1, RCD2; AI1–AI6 (cada ≤ 30 m); RP en fachadas y RP-LC1"],
    ["RTR", "Registro de terminación de red: caja de la vivienda", "500×600×80 en el vestíbulo (16 en total)"],
    ["PAU", "Punto de acceso al usuario: donde acaba la red común", "Dentro del RTR, uno por servicio"],
    ["BAT", "Base de acceso terminal: el enchufe RJ45 de la pared", "8 registros, 10 conectores por vivienda"],
    ["RTV / CP / CPT / TBA / FO", "Radio y TV / cables de pares / pares trenzados / banda ancha por cable / fibra", "Las 4 redes"],
    ["PI / PD", "Punto de interconexión (RITU) / punto de distribución (RS)", "Regletas, derivadores y cajas"],
]))
g.append("<h2>4. Por qué dos zonas comunes, un salón y un gimnasio</h2>")
g.append("<p>El enunciado fija 2 estancias comunes. El profesor indicó que un césped no es una estancia común, porque no hay "
         "paredes donde poner el RTR ni las tomas; además, el RTR tiene que estar <i>dentro</i> de un edificio (anexo III 5.11). "
         "Por eso ZC1 es un <b>salón social</b> (reuniones y celebraciones, aloja el RITU) y en ZC2 hay un <b>gimnasio</b> de "
         "8 × 6 m con su RTR interior. Los dos usos son distintos y justifican TV (pantallas), red (control de accesos) y cable.</p>")
g.append("<h2>5. Los puntos de distribución: 2 usuarios como máximo y dos registros físicos</h2>")
g.append("<p>Cada punto de distribución (RS1 a RS8) atiende como máximo a <b>dos usuarios</b>: RS1 V01-V02, RS2 V03-V04, RS3 V05-V06, RS4 solo ZC2, RS5 LC1-V07, RS6 V08-V09, RS7 V10-V11 y RS8 V12-V13. ZC1 sale directamente del RITU. Compartir punto no es compartir servicio: cada usuario tiene su acometida, sus pares, sus fibras y su RTR.</p>")
g.append("<p>Bajo la acera va una <b>arqueta enterrada</b> por la que pasan los 6 tubos de la canalización principal; sirve "
         "para tender los cables y llegar a ellos. Junto a la parcela, en un murete, va el <b>registro de superficie</b> "
         "(450×450×150, IP55 contra polvo y agua, IK10 contra golpes, con llave). Dentro están las conexiones: derivadores de "
         "TV y de cable, regletas de pares y cajas de fibra. Las conexiones no deben estar en la arqueta porque puede "
         "inundarse. Los une un paquete de 4 tubos ø50. El ejemplo del profesor (unifamiliares, 10 PAU) dibuja justo esto: un "
         "R.S sobre la canalización y otro junto a las casas. Los llamamos <b>RSn-I</b> (inferior, enterrado) y <b>RSn-S</b> "
         "(superior): 8 + 8 registros. Detalle en ICT-16.</p>")
g.append("<h2>6. Cómo funciona cada red</h2>")
g.append("<h3>RTV (radio y televisión)</h3><p>Las antenas del tejado de ZC1 (UHF, FM, DAB y la previsión de dos parabólicas) "
         "bajan al RITU. Allí los <b>amplificadores monocanal</b> ajustan cada señal y un <b>mezclador de 3 entradas y 2 "
         "salidas</b> crea dos cables, porque la norma exige que lleguen <b>dos cables a cada PAU</b>: los dos llevan la TDT y "
         "cada uno puede llevar un satélite distinto. En el RITU, un repartidor por cable divide cada cable entre los dos ramales "
         "(el mezclador solo tiene 2 salidas y hacen falta 4 troncales). Cada cable recorre su ramal (RG-11). En cada RS, un derivador saca la "
         "señal hacia las dos casas (RG-6). En casa, un <b>distribuidor de 2 entradas y 6 salidas</b> reparte a las 6 tomas. "
         "Al final de cada ramal hay un repartidor, que pierde menos.</p>")
g.append("<h3>Telefonía: cables de pares (CP)</h3><p>Los pares trenzados (CPT) solo valen hasta 100 m entre el RITU y el PAU. "
         "Nuestra casa más lejana, %s, está a %s m, así que usamos <b>cables de pares</b>. Como son 40 pares (≥ 30), se usan "
         "cables multipares de 25 pares en <b>árbol-rama</b>: un cable por ramal, una regleta en cada RSn-S y 2 pares propios por vivienda hasta el PTR. Dentro de la casa siempre hay pares trenzados categoría 6, "
         "desde un multiplexor hasta 10 conectores RJ45.</p>" % (far, f(dfar)))
g.append("<h3>Cable coaxial para TBA</h3><p>Es la red del operador de cable. Como hay más de 10 PAU en unifamiliares, se "
         "monta en <b>árbol-rama</b>, con un troncal por ramal y derivadores en los RS. La norma limita la atenuación hasta el "
         "PAU más lejano a 36 dB (86–860 MHz) y a 29 dB en el retorno (5–65 MHz). Nuestro máximo es %s y %s dB.</p>"
         % (f(tb["max_directo"]), f(tb["max_retorno"])))
g.append("<h3>Fibra óptica</h3><p>En el RITU, el <b>registro principal óptico</b> tiene una zona del operador (entrada) y otra "
         "de la propiedad (salida); se montan módulos de 8/16/32/48 conectores y las entradas son el doble que las salidas "
         "(%s salida, %s entrada). Un cable de 24 fibras G.657.A2 por ramal llega a <b>cajas de segregación de 4 fibras</b> en "
         "cada RSn-S (una por punto). De ahí salen 2 fibras por casa hasta la <b>roseta</b> del RTR y, desde ella, a la <b>toma de "
         "fibra del salón</b>.</p>" % ("+".join(map(str, rg["mod_salida"])), "+".join(map(str, rg["mod_entrada"]))))
g.append("<h3>Cómo recibe RTV el local comercial</h3><p>LC1 comparte el punto RS5 con V07. Una salida de cada derivador de RS5-S (uno por cable) da "
         "una acometida al RTR de LC1 (dos en total), donde un distribuidor de 2 entradas y 2 salidas es el PAU. No hay tomas porque el local está "
         "sin distribuir: las pondrá el propietario. Hemos previsto 2 tomas (1 por cada 100 m²) y comprobado el nivel con una toma "
         "a 25 m: %s dBµV a 470 MHz.</p>" % f([r for r in w if r[0] == "LC1" and r[2] == "peor"][0][5]))
g.append("<h2>7. Cálculos explicados con números reales</h2>")
g.append("<h3>Cables (plantilla oficial de cables)</h3><p>Pares = 2 × 13 viviendas + 3 × 1 local + 2 × 2 estancias comunes = "
         "<b>33</b>; × 1,2 = 39,6 → <b>40</b>. Fibras = 2 × 13 + 2 × 1 + 4 × 2 = <b>36</b>; × 1,2 → <b>44</b>. Coaxial = 13 + 1 + "
         "2 × 2 = <b>18</b> (sin reserva). Instalamos 2 × 25 + 2 = 52 pares y 2 × 24 + 4 = 52 fibras: cumple.</p>")
g.append("<h3>Tomas (plantilla oficial de tomas)</h3><p>Principales 2 (salón y dormitorio 1) y resto 4 (cocina y dormitorios "
         "2, 3 y 4). CPT = 2 × 2 + 4 = <b>8</b> registros; TBA = 2; RTV = 2 + 4 = <b>6</b>; configurable 1; FO 1. Por 13 viviendas: "
         "104 CPT, 26 TBA, 78 RTV, 13 configurables y 13 FO. Las zonas comunes no están en la plantilla y se suman aparte: 5 "
         "tomas en cada una.</p>")
g.append("<h3>Atenuación y nivel en la toma (RTV)</h3><p>Nivel en toma = salida de cabecera − pérdidas. Ejemplo, la peor toma "
         "de V13 a 2150 MHz: la cabecera da %d dBµV, y en la toma llegan %s dBµV (límite 47–77). Las pérdidas suman el "
         "repartidor del RITU, el troncal RG-11 (zanja más las subidas a cada registro superior y las cocas), los derivadores de paso, el repartidor final, "
         "la acometida, el distribuidor de 6 salidas, el cable interior y la toma. Con el margen mínimo de %s dB la red cumple en "
         "todas las tomas.</p>" % (rtv["S"][3], f(v13[8]), f(rtv["margen"])))
g.append("<h3>Balance óptico</h3><p>Fibra: 0,40 dB/km × %s m = %s dB. Empalmes: 3 × 0,10 = 0,30 dB. Conectores: 2 × 0,50 = "
         "1,00 dB. Total ≈ <b>%s dB</b>, por debajo de 1,55 dB.</p>"
         % (f(fo["longitud_m"], 0), f(0.4 * fo["longitud_m"] / 1000, 3), f(fo["atenuacion_total"], 2)))
g.append("<h3>Presupuesto</h3><p>Medición × precio unitario = importe. La suma de capítulos da el PEM (%s). Se añaden gastos "
         "generales (13 %%) y beneficio (6 %%) para el PEC, y el IVA del 21 %%: <b>%s</b>. Los precios son orientativos.</p>"
         % (eur(PEM), eur(TOTAL)))
g.append("<h3>Canalizaciones</h3><p>Con 16 PAU (cada estancia común cuenta como uno), la norma pide 4 tubos ø63 en la "
         "externa y 6 tubos ø50 en la principal (1 RTV, 1 pares, 2 coaxiales, 1 fibra, 1 reserva), 4 tubos ø25 por usuario en la "
         "secundaria y un tubo ø20 por toma dentro de casa. Hay un registro cada 30 m de principal y como máximo 2 curvas y 15 m "
         "entre registros de la secundaria.</p>")
g.append("<h2>8. Qué estaba mal y cómo se corrigió</h2>")
g.append(table(["Error", "Corrección"], [
    ["ZC2 era un césped con armario exterior", "Gimnasio con RTR interior (indicación del profesor)"],
    ["RS dibujado como una sola arqueta", "Arqueta enterrada + registro de superficie (indicación del profesor)"],
    ["RS3 con tres usuarios (V05, V06 y ZC2); LC1 y V13 solos (Rev. 2)", "Máximo 2 usuarios por punto: ZC2 en RS4 y LC1 con V07 (Rev. 3)"],
    ["Esquemas de red con una sola caja por RS", "Dos cajas: RSn-I enterrada y RSn-S superior (Rev. 3)"],
    ["Red CP explicada como estrella", "Árbol-rama con multipares: 40 pares ≥ 30 (Tema 3), pares dedicados (Rev. 3)"],
    ["Tramos de principal de 37 m sin registro", "6 arquetas intermedias"],
    ["Red RTV de un solo cable", "Red duplicada: dos cables hasta cada PAU"],
    ["Sin toma de fibra en el salón ni BAT dobles", "Toma FO junto a una BAT doble; 2 BAT dobles por casa"],
    ["TBA sin calcular (con el distribuidor de 4 s. superaba 36 dB)", "Repartidor + derivador en el RITU, repartidor final y tabla de atenuación"],
    ["Sin FM ni DAB; fibra G.652.D; registro óptico mal dimensionado", "Niveles FM/DAB; G.657.A2; módulos con entradas dobles"],
]))
g.append("<h2>9. Seguridad (10 % de la defensa)</h2><ul>"
         "<li>RITU con cuadro de protección (interruptor general, diferencial de 30 mA y magnetotérmicos), anillo de tierra de "
         "25 mm², alumbrado de emergencia y ventilación: protege a personas y equipos.</li>"
         "<li>Mástil unido a tierra con 25 mm² y calculado para 130 km/h: evita descargas y caídas.</li>"
         "<li>Registros de superficie IP55 IK10 con llave y arquetas con tapa B125: estanqueidad, resistencia al paso de "
         "personas y que nadie ajeno manipule la red.</li>"
         "<li>Tubos con cinta de señalización y separación de otras instalaciones; partida de seguridad y salud en el "
         "presupuesto.</li></ul>")
g.append("<h2>10. Preguntas probables</h2>")
QA = [
    ("¿Por qué dos cables de TV por vivienda?", "Porque el anexo I del RD 346/2011 exige que lleguen dos cables a cada PAU. "
     "Los dos llevan la TDT y cada uno puede llevar un satélite distinto; el distribuidor de 2 entradas deja elegir."),
    ("¿Por qué cables de pares y no pares trenzados?", "Porque el PAU más alejado está a %s m y el par trenzado está limitado a "
     "100 m." % f(dfar)),
    ("¿Cuántas tomas tiene una vivienda y por qué?", "18 registros: 6 RTV (una por estancia), 8 de pares (2 en salón y "
     "dormitorio 1, 1 en el resto; dos de ellos dobles), 2 TBA, 1 de fibra en el salón y 1 configurable. Es lo que da la "
     "plantilla de tomas del profesor."),
    ("¿Por qué el local no tiene tomas?", "Porque no está distribuido: la norma dice que no se instalen registros de toma. Sí "
     "tiene PAU para todos los servicios, incluida la RTV."),
    ("¿Cómo sabes que la red de cable cumple?", "Sumando las pérdidas hasta cada PAU: el máximo es %s dB, por debajo de 36, y %s "
     "dB en retorno, por debajo de 29." % (f(tb["max_directo"]), f(tb["max_retorno"]))),
    ("¿Qué es la mejor y la peor toma?", "La de cable interior más corto y la de más largo dentro de cada PAU. En la peor "
     "comprobamos el mínimo y en la mejor el máximo. No son filas repetidas."),
    ("¿Por qué como máximo dos usuarios por punto de distribución?", "Es la indicación del profesor para unifamiliares: cada RS da servicio a una pareja. Por eso ZC2 tiene su RS4 y el local comparte RS5 con V07."),
    ("¿Por qué hay repartidores en el RITU?", "Porque el mezclador da 2 salidas (una por cable) y hay 2 ramales: hacen falta 4 troncales. Un repartidor por cable reparte cada cable entre los dos ramales."),
    ("¿Qué significa el límite de 30 pares?", "Con menos de 30 pares se cablearía en estrella con cables de 1 o 2 pares; con 30 o más (aquí 40) se usan multipares de 25 pares con regletas en los RS: árbol-rama."),
    ("¿Por qué arquetas cada 30 m?", "Lo exige el anexo III 5.8 c) para la canalización principal; teníamos tramos de 32 y 37 m."),
    ("¿Por qué un repartidor al final del ramal?", "Porque ya no hay troncal que continuar; pierde menos que un derivador y deja "
     "más margen a las casas más lejanas."),
    ("¿Has usado CAST60?", "Está instalado y la configuración está preparada según las instrucciones del profesor (un portal por "
     "ramal, un RS por planta equivalente). Los niveles de la memoria son cálculo propio con hipótesis de catálogo; la "
     "simulación de la Rev. 3 se hará con la guía actualizada de Sesion3/CAST60."),
    ("¿Los valores de pérdidas son reales?", "Son hipótesis típicas de catálogo y, a 2150 MHz, iguales o peores que las del Tema "
     "3. En obra se sustituyen por las del fabricante y el Excel recalcula."),
    ("¿Qué medidas de seguridad tiene la ICT?", "Protecciones eléctricas y tierra en el RITU, mástil a tierra, registros IP55 "
     "IK10 con llave y tapas B125."),
]
for q, a in QA:
    g.append('<div class="qa"><b class="q">P: %s</b><br>R: %s</div>' % (q, a))
g.append("<h2>11. Qué estudiar primero</h2><ol><li>La red RTV duplicada y el cálculo de niveles (mejor y peor toma).</li>"
         "<li>Las plantillas de cables y tomas con los números del proyecto.</li><li>CP frente a CPT y el criterio de 100 m.</li>"
         "<li>El registro secundario doble (ICT-16) y las reglas de 30 m, 15 m y 2 curvas.</li><li>La atenuación TBA y el balance "
         "óptico.</li><li>Las medidas de seguridad.</li></ol>")
to_pdf("guia", page("Guía de defensa del proyecto ICT", SUB, "".join(g)), ROOT / "Defensa" / "Guia_Defensa_ICT.pdf")
print("OK documentos")
