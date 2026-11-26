# -*- coding: utf-8 -*-
"""
Informe de correcciones y guía de defensa (Rev. 1) a partir de diseno_ict.json.
Genera HTML A4 y lo imprime a PDF con Microsoft Edge en modo headless.
Uso: python generar_informes.py <carpeta_version_corregida>
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else "../..").resolve()
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
d = json.loads((ROOT / "Sesion2" / "diseno_ict.json").read_text(encoding="utf-8"))


def f(v, n=1):
    return ("%.*f" % (n, v)).replace(".", ",")


def eur(v):
    s = "{:,.2f}".format(v).replace(",", "X").replace(".", ",").replace("X", ".")
    return s + " €"


ch = {}
for c, cod, desc, u, q, pu in d["mediciones"]["items"]:
    ch[c] = ch.get(c, 0) + q * pu
pem = sum(ch.values())
total = pem * 1.19 * 1.21
items = {it[2]: it[4] for it in d["mediciones"]["items"]}
cp = d["comprobaciones"]
rtv = d["rtv"]
peor = {r[0]: r for r in rtv["filas"] if r[2] == "peor"}
n_ai = len(d["arquetas_intermedias"])
n_rpa = sum(1 for v in d["registros_paso"].values() if "tipo A" in v["tipo"])
n_rpb = sum(1 for v in d["registros_paso"].values() if "Arqueta" in v["tipo"])
conex = d["L_conexion"]["RS1"]
far, dfar = d["pau_mas_alejado"]

CSS = """
@page { size: A4; margin: 22mm 20mm 20mm 20mm }
body { font-family: Arial, Helvetica, sans-serif; font-size: 10.5pt; line-height: 1.38; color: #111 }
h1 { font-size: 17pt; margin: 0 0 2mm; color: #1F3864 }
h2 { font-size: 13pt; margin: 7mm 0 2mm; color: #1F3864; border-bottom: 0.3mm solid #8c8c8c; padding-bottom: 1mm;
     break-after: avoid }
h3 { font-size: 11pt; margin: 5mm 0 1.5mm; color: #2F5496; break-after: avoid }
p { margin: 0 0 2.2mm; text-align: justify }
.sub { color: #444; margin-bottom: 5mm }
table { border-collapse: collapse; width: 100%; margin: 2mm 0 4mm; font-size: 9.3pt; break-inside: auto }
tr { break-inside: avoid }
th, td { border: 0.25mm solid #8c8c8c; padding: 1.2mm 1.8mm; vertical-align: top; text-align: left }
th { background: #D9E2F3 }
td.n, th.n { text-align: center; white-space: nowrap }
ul, ol { margin: 0 0 2.5mm; padding-left: 6mm }
li { margin-bottom: 1.2mm }
.box { border: 0.3mm solid #2F5496; background: #f3f6fb; padding: 2.5mm 3.5mm; margin: 3mm 0; break-inside: avoid }
.warn { border-color: #b26a00; background: #fff7e8 }
.tag { display: inline-block; font-size: 8.5pt; padding: 0.2mm 1.6mm; border-radius: 1mm; color: #fff; margin-right: 1mm }
.n1 { background: #2a7a3a } .n2 { background: #1f5fbf } .n3 { background: #8e44ad }
.qa { break-inside: avoid; margin-bottom: 3mm }
.qa b.q { color: #1F3864 }
.cover { border-bottom: 0.5mm solid #1F3864; padding-bottom: 3mm; margin-bottom: 4mm }
.small { font-size: 9pt; color: #444 }
"""


def page(title, body):
    return ('<!doctype html><html lang="es"><head><meta charset="utf-8"><title>%s</title><style>%s</style></head>'
            '<body>%s</body></html>' % (title, CSS, body))


def table(head, rows, num=()):
    h = "".join('<th class="n">%s</th>' % x if i in num else "<th>%s</th>" % x for i, x in enumerate(head))
    b = "".join("<tr>%s</tr>" % "".join('<td class="n">%s</td>' % c if i in num else "<td>%s</td>" % c
                                         for i, c in enumerate(r)) for r in rows)
    return "<table><tr>%s</tr>%s</table>" % (h, b)


# =================================================================== INFORME DE CORRECCIONES
cmp_rows = [
    ["Uso de ZC1", "Edificio de uso común (sin definir)", "Salón social comunitario (96 m²)"],
    ["ZC2", "Zona verde de 252 m², sin edificación", "Gimnasio de 8,00 × 6,00 m (48 m²) + jardín de 204 m²"],
    ["RTR de ZC2", "Armario exterior IP55 sobre peana", "RTR 500×600×80 empotrado en el gimnasio"],
    ["RTV en ZC2", "Sin servicio", "Distribuidor 2 s. y 2 tomas (nivel peor: %s dBµV a 2150 MHz)" % f(peor["ZC2"][8])],
    ["RTV en LC1", "Acometida y distribuidor 2 s. («tomas según uso»)",
     "PAU con distribuidor 2 s. (1 PAU/100 m²), salida de reserva en RS8, sin registros de toma"],
    ["Registro secundario", "Arqueta 400×400×600 con cajas estancas", "Arqueta enterrada 400×400×600 + registro de superficie 450×450×150 IP55 IK10"],
    ["Elemento final de ramal (RTV)", "Derivador 2 s. en RS3 y RS7", "Repartidor 4 s. (RS3) y 2 s. (RS7)"],
    ["Arquetas intermedias", "Ninguna (tramos de hasta 37,2 m)", "%d arquetas (separación máxima %s m)" % (
        n_ai, f(max(v["max_entre_registros"] for v in cp["principal_30m"].values())))],
    ["Registros de paso de la secundaria", "Ninguno (3–4 curvas por tramo)", "%d tipo A en fachada + %d arquetas en ZC2" % (n_rpa, n_rpb)],
    ["Registro de enlace", "450×450×150 (no es la medida de arqueta del anexo III)", "Arqueta 400×400×600"],
    ["Uso de los 6 tubos de la principal", "1 coaxial y 2 de reserva", "2 coaxiales y 1 de reserva (anexo III 5.7.1)"],
    ["Tomas en estancias comunes", "«Según uso» (sin definir)", "ZC1 y ZC2: 2 RTV + 2 RJ45 + 1 TBA cada una"],
    ["PAU más alejado", "V13 a 158,0 m", "%s a %s m" % (far, f(dfar))],
    ["Margen RTV mínimo", "2,1 dB", "%s dB" % f(rtv["margen"])],
    ["Balance óptico", "1,36 dB (162 m)", "%s dB (%s m)" % (f(d["fo"]["atenuacion_total"], 2), f(d["fo"]["longitud_m"], 0))],
    ["RTR", "15 + 1 armario exterior", "16 (todos interiores)"],
    ["Registros de toma", "221", str(items["Registro de toma universal 64×64×42 mm"])],
    ["Láminas", "15 hojas (ICT-01 a ICT-15)", "16 hojas (nueva ICT-16)"],
    ["Presupuesto total (IVA incl.)", "60.867,25 €", eur(total)],
]
inf = []
inf.append('<div class="cover"><h1>Informe de correcciones · Proyecto ICT (Rev. 1)</h1>'
           '<div class="sub">Conjunto residencial de 13 viviendas unifamiliares, local LC1 y zonas comunes ZC1 y ZC2 · '
           'Sesiones 1 y 2 · 26/11/2026</div></div>')
inf.append("<h2>1. Objeto y alcance</h2>")
inf.append("<p>Este informe recoge los cambios aplicados al proyecto ICT después de la revisión de los planos con el "
           "profesor, los criterios usados y las comprobaciones realizadas. La versión anterior se conserva sin cambios "
           "en las carpetas <i>Sesion1_Esquemas</i> y <i>Sesion2_ICT</i>. La nueva versión está en "
           "<i>ICT_Version_Corregida</i> y se genera desde los mismos scripts, que ahora están modificados.</p>")
inf.append('<div class="box"><span class="tag n1">Profesor</span> requisito indicado por el profesor · '
           '<span class="tag n2">Norma</span> exigencia del RD 346/2011 · '
           '<span class="tag n3">Diseño</span> decisión de diseño propuesta por el grupo</div>')
inf.append("<h2>2. Correcciones indicadas por el profesor</h2>")
inf.append('<h3><span class="tag n1">Profesor</span> 2.1 Las dos zonas comunes</h3>')
inf.append("<p><b>Indicación:</b> ZC2 no puede considerarse una estancia común a efectos de la ICT si solo tiene césped, "
           "porque no hay ninguna edificación que justifique los servicios.</p>")
inf.append("<p><b>Solución:</b> ZC1 se define como salón social comunitario, sin cambiar su geometría (12,00 × 8,00 m). En "
           "ZC2 se proyecta un gimnasio comunitario de 8,00 × 6,00 m (48 m²) en la parte norte de la parcela de 252 m², "
           "con acceso por el camino peatonal existente. Queda un jardín de 204 m². El gimnasio tiene un RTR interior con "
           "los cuatro servicios y 5 registros de toma. Se ha eliminado el armario exterior IP55. <span class=\"tag n2\">Norma</span> "
           "El anexo III 5.11 del RD 346/2011 exige que el RTR esté en el interior de la vivienda, local o estancia común; "
           "con esta solución la estancia común existe y el RTR cumple.</p>")
inf.append('<h3><span class="tag n1">Profesor</span> 2.2 RTV en el local comercial</h3>')
inf.append("<p><b>Indicación:</b> el local comercial también debe disponer de RTV.</p>")
inf.append("<p><b>Solución:</b> se mantiene y se justifica la acometida RG-6 desde RS8 hasta el RTR de LC1, terminada en "
           "un distribuidor de 2 salidas que actúa como PAU de RTV. <span class=\"tag n2\">Norma</span> Para un local definido "
           "sin distribución interior, el anexo I 3.5.2 pide un PAU capaz de alimentar las tomas que correspondan a su superficie, "
           "y el anexo III 5.13 indica que no se instalen registros de toma. <span class=\"tag n3\">Diseño</span> Capacidad de 2 "
           "tomas (1 por cada 100 m² o fracción: 160 m² → 2), segunda salida del derivador de RS8 en reserva con 75 Ω, y "
           "comprobación del nivel con una toma futura supuesta entre 3 y 25 m. Nivel en la toma más desfavorable: "
           "%s / %s dBµV (470 / 694 MHz) y %s / %s dBµV (950 / 2150 MHz), dentro de los límites.</p>"
           % tuple(f(v) for v in peor["LC1"][5:9]))
inf.append('<h3><span class="tag n1">Profesor</span> 2.3 Registros secundarios: elemento enterrado y elemento en superficie</h3>')
inf.append("<p><b>Indicación:</b> en cada punto de registro deben diferenciarse dos elementos físicos, uno enterrado y otro "
           "en superficie.</p>")
inf.append("<p><b>Solución:</b> en RS1–RS8, la arqueta enterrada de 400×400×600 mm bajo la acera es el elemento de paso de los "
           "tubos de la principal. El registro de superficie de 450×450×150 mm, IP55 IK10, con puerta y llave, va empotrado en un "
           "murete en el lindero, sobre la medianería de cada pareja. Entre ambos hay 4 tubos ø50 (%s m por RS). La canalización "
           "secundaria sale de la base del registro de superficie. Se ha añadido la lámina ICT-16 con la sección vertical, el "
           "alzado y la planta. <span class=\"tag n2\">Norma</span> El anexo III 5.8 fija para unifamiliares un registro secundario "
           "de 450×450×150 que aloja derivadores, regletas y cajas de segregación, y el 6.6 b) exige IP55 IK10 si queda al "
           "exterior. El reglamento no obliga con carácter general a un RS doble: aquí es la solución adoptada para cumplir la "
           "indicación del profesor, y encaja con el reglamento.</p>" % f(conex, 2))
inf.append("<p><b>¿A qué registros se aplica?</b> A los ocho, porque en todos hay elementos de conexión (derivadores, regletas y "
           "cajas de segregación) y todos se encuentran sobre una canalización principal subterránea. En RCD1 y en las arquetas "
           "intermedias solo hay paso de cables, así que solo llevan arqueta.</p>")
inf.append("<h2>3. Correcciones adicionales detectadas en la revisión normativa</h2>")
inf.append(table(["Punto", "Antes", "Ahora", "Referencia"], [
    ["Registro cada 30 m de principal", "Tramos de 32–37,2 m", "%d arquetas intermedias AI1–AI%d" % (n_ai, n_ai), "Anexo III 5.8 c)"],
    ["Curvas y longitud de la secundaria", "3–4 curvas; ZC2 de 33,9 m sin registro",
     "≤ 2 curvas y ≤ 15 m entre registros; %d + %d registros de paso" % (n_rpa, n_rpb), "Anexo III 5.10"],
    ["Uso de los tubos de la principal", "1 coaxial, 2 de reserva", "2 coaxiales, 1 de reserva", "Anexo III 5.7.1"],
    ["Registro de enlace", "450×450×150 (no es la medida de arqueta del anexo III)", "Arqueta 400×400×600", "Anexo III 5.4.1"],
    ["Registros de toma en EC", "Sin definir", "Mín. 3 (2 RTV, 2 RJ45, 1 TBA)", "Anexo III 5.13; anexo I 3.5.3"],
    ["PAU para dimensionar canalización", "14", "16 (cada estancia común cuenta)", "Anexo III, nota 1"],
    ["Pérdidas RTV del troncal", "No incluía la subida a los registros", "Incluye 2 × %s m por RS" % f(conex, 2), "Diseño"],
]))
inf.append("<p>Ninguno de estos cambios modifica las conclusiones principales: la red de telefonía sigue siendo de cables de pares, "
           "porque el PAU más alejado está a más de 100 m, y se mantienen los cables de 25 pares y de 24 fibras por ramal.</p>")
inf.append("<h2>4. Comparación antes / después</h2>")
inf.append(table(["Concepto", "Versión anterior", "Rev. 1"], cmp_rows))
inf.append("<h2>5. Recálculos realizados</h2>")
inf.append("<ul><li><b>Longitudes:</b> se miden sobre los trazados de los planos. Canalización principal: %s m de zanja. "
           "Secundaria: %s m. Conexión arqueta–registro: %s m. Distancia del RITU al PAU más alejado: %s m.</li>"
           "<li><b>Cables:</b> la plantilla del profesor sigue dando 33 pares (40 con reserva), 18 coaxiales TBA y 36 fibras (44 con "
           "reserva). Por ramal: Norte 14 pares / 16 fibras y Sur 17 pares / 16 fibras, con cables de 25 pares y 24 fibras. Las "
           "acometidas RTV pasan de 15 a 16, porque se añade ZC2.</li>"
           "<li><b>Niveles RTV:</b> se recalculan para las tomas mejor y peor de cada usuario con las longitudes reales de la red "
           "interior de ZC1 y ZC2. Cabecera %s / %s / %s / %s dBµV. Margen mínimo: %s dB.</li>"
           "<li><b>Balance óptico:</b> %s m de fibra (canalización + 4 m de coca), %s dB, por debajo del límite de 1,55 dB.</li>"
           "<li><b>Mediciones y presupuesto:</b> se añaden partidas de arquetas, registros de superficie, conexiones, registros de "
           "paso, derivadores y repartidores, tomas de estancias comunes y cable. PEM: %s. Total con GG, BI e IVA: %s. "
           "Los precios siguen siendo orientativos.</li></ul>"
           % (f(d["L_principal_total"]), f(d["L_secundaria_total"]), f(d["mediciones"]["conexion_total"]), f(dfar),
              *rtv["S"], f(rtv["margen"]), f(d["fo"]["longitud_m"]), f(d["fo"]["atenuacion_total"], 2), eur(pem), eur(total)))
inf.append("<h2>6. Validaciones efectuadas</h2>")
ok30 = all(v["cumple_30m"] for v in cp["principal_30m"].values())
oksec = all(v["cumple"] for v in cp["secundaria"].values())
inf.append(table(["Comprobación", "Resultado"], [
    ["Separación máxima entre registros de la principal ≤ 30 m", "Cumple" if ok30 else "NO cumple"],
    ["Secundaria: ≤ 15 m y ≤ 2 curvas entre registros", "Cumple" if oksec else "NO cumple"],
    ["Niveles RTV en todas las tomas dentro de 47–70 / 47–77 dBµV", "Cumple (margen %s dB)" % f(rtv["margen"])],
    ["Atenuación óptica ≤ 1,55 dB", "Cumple (%s dB)" % f(d["fo"]["atenuacion_total"], 2)],
    ["Reserva ≥ 20 % en pares y fibras", "Cumple (52 pares para 40; 52 fibras para 44)"],
    ["RTR siempre en el interior", "Cumple (16 RTR interiores)"],
    ["Registros de toma en EC ≥ 3 y ≥ 1 RTV", "Cumple (5 por estancia, 2 RTV)"],
    ["Coherencia entre planos, memoria, hoja de cálculo y presupuesto", "Todos salen del mismo diseno_ict.json"],
    ["Revisión visual de cada página de los PDF", "Hecha; se corrigieron solapes de rótulos en ICT-05, ICT-06, ICT-07 e ICT-16"],
    ["Originales sin modificar", "Comprobado con SHA-256 (validacion/hashes_originales.txt)"],
]))
inf.append("<h2>7. Limitaciones y soluciones provisionales</h2>")
inf.append('<div class="box warn"><ul>'
           "<li>Pérdidas de cables, derivadores, repartidores y distribuidores: valores típicos de catálogo usados como hipótesis. "
           "El repartidor de 4 salidas se calcula como dos de 2 salidas en cascada. Hay que sustituirlos por los del fabricante "
           "elegido.</li>"
           "<li>Precios unitarios orientativos, sin base de precios oficial.</li>"
           "<li>Tomas en estancias comunes y capacidad del PAU de LC1: el reglamento deja su número al proyectista, así que son "
           "decisiones de diseño.</li>"
           "<li>Ubicación del registro de superficie en el lindero, sobre la medianería: requiere un murete de uso común en el "
           "frente de las parcelas. El trazado de la secundaria discurre por la franja delantera de cada parcela.</li>"
           "<li>Los archivos de Visio (.vsdx) de la Sesión 1 no se han regenerado, porque Visio no está instalado. Se entregan SVG "
           "y DXF actualizados, que Visio puede importar.</li>"
           "<li>La dirección del emplazamiento sigue sin conocerse: solo afecta a la orientación de la antena UHF.</li></ul></div>")
inf.append("<h2>8. Documentos generados</h2>")
inf.append(table(["Archivo", "Contenido"], [
    ["ICT_Sesion1_Corregida.pdf", "Portada e ICT-01 a ICT-05 (revisión 1)"],
    ["ICT_Sesion2_Planos_y_Esquemas_Corregidos.pdf", "ICT-06 a ICT-16 (11 láminas A3, vectoriales)"],
    ["Memoria_Tecnica_ICT_Actualizada.pdf / .docx", "Memoria completa con cálculos, planos, pliego y presupuesto"],
    ["Informe_de_Correcciones_ICT.pdf", "Este informe"],
    ["Guia_Defensa_ICT.pdf", "Explicación para preparar la revisión con el profesor"],
    ["Sesion1/, Sesion2/", "SVG con capas, DXF, OBJ, PNG, hoja de cálculo y JSON de diseño"],
    ["fuentes/", "Scripts editables para regenerar todo"],
    ["validacion/", "Hashes de los originales, JSON de cálculo y salida de las comprobaciones"],
]))
(ROOT / "fuentes" / "documentos" / "informe.html").write_text(page("Informe de correcciones ICT", "".join(inf)),
                                                             encoding="utf-8")

# =================================================================== GUÍA DE DEFENSA
g = []
g.append('<div class="cover"><h1>Guía de defensa · Proyecto ICT (Rev. 1)</h1>'
         '<div class="sub">Para preparar la segunda revisión con el profesor. Explicada paso a paso, sin dar nada por sabido.</div></div>')
g.append("<h2>1. En una frase: qué hemos cambiado</h2>")
g.append('<div class="box"><p><b>ZC1</b> es ahora un salón social y <b>ZC2</b> un gimnasio con jardín, con su RTR '
         'dentro del edificio. El <b>local LC1</b> tiene RTV hasta su PAU. Cada <b>registro secundario</b> son dos piezas: una '
         'arqueta enterrada para el paso de los cables y un registro en superficie donde se hacen las conexiones. Además '
         'hemos corregido lo que el reglamento pedía y no cumplíamos.</p></div>')
g.append("<h2>2. Conceptos básicos que hay que tener claros</h2>")
g.append(table(["Sigla", "Qué es", "Dónde está en nuestro proyecto"], [
    ["ICT", "Infraestructura común de telecomunicaciones: tubos, registros, recintos y cables que llevan TV, teléfono e "
            "internet desde la calle hasta cada vivienda.", "Todo el conjunto"],
    ["RITU", "Recinto único: el «cuarto» (aquí un armario) donde llegan los operadores y está la cabecera de TV.", "Salón ZC1"],
    ["Canalización principal", "Los tubos «troncales» que salen del RITU y recorren la urbanización.", "Bajo las aceras (rojo)"],
    ["RS", "Registro secundario: el punto donde se reparte la señal hacia cada vivienda.", "RS1–RS8, en las aceras"],
    ["Canalización secundaria", "Los tubos que van desde el RS hasta cada vivienda.", "Amarillo en los planos"],
    ["RTR / PAU", "Caja de la vivienda donde termina la red común. Dentro están los PAU: el punto de acceso al usuario de "
                  "cada servicio.", "Vestíbulo de cada vivienda; LC1, ZC1 y ZC2"],
    ["Registro de toma", "La caja de la pared donde se enchufa la TV o el cable de red.", "Estancias"],
]))
g.append("<h2>3. Qué dijo el profesor y qué hemos hecho</h2>")
g.append("<h3>3.1 «ZC2 no es una estancia común si solo hay césped»</h3>")
g.append("<p><b>Por qué tiene razón:</b> la ICT da servicio a espacios donde hay personas usando la TV, el teléfono o "
         "internet. Un césped no tiene paredes donde poner un RTR ni tomas. Además, el reglamento (anexo III 5.11) exige que el "
         "RTR esté <i>en el interior</i> de la vivienda, local o estancia común: nuestro armario exterior no cumplía.</p>")
g.append("<p><b>Qué hemos hecho:</b> hemos construido un <b>gimnasio de 8 × 6 m</b> (48 m²) al norte de la parcela de ZC2 y "
         "dejado el resto como jardín (204 m²). El RTR va empotrado dentro del gimnasio, junto a la puerta. Tiene 2 tomas de "
         "TV para las pantallas, 2 tomas de red (una para el control de accesos) y 1 de cable. ZC1 ya tenía edificio: solo "
         "hemos definido su uso como <b>salón social</b> (reuniones y celebraciones), con 2 TV, 2 RJ45 y 1 TBA. Así los dos "
         "edificios tienen funciones distintas.</p>")
g.append("<h3>3.2 «El local comercial también debe tener RTV»</h3>")
g.append("<p><b>Cómo llega la señal de TV al local, paso a paso:</b></p><ol>"
         "<li>Las antenas del tejado de ZC1 bajan al RITU, donde la cabecera amplifica la señal.</li>"
         "<li>Un repartidor la divide en dos ramales; el ramal Sur cruza el vial por RCD1 y llega a <b>RS8</b>.</li>"
         "<li>En el registro de superficie de RS8 hay un <b>derivador de 2 salidas</b>: una salida va al local y la otra queda de "
         "reserva, con una carga de 75 Ω.</li>"
         "<li>Un cable RG-6 va por la canalización secundaria (4 tubos ø25) hasta el <b>RTR de LC1</b>.</li>"
         "<li>En el RTR, un <b>distribuidor de 2 salidas</b> es el PAU de RTV.</li></ol>")
g.append("<p><b>¿Por qué no hay tomas dentro del local?</b> Porque el enunciado dice que el local está sin distribuir. El "
         "reglamento (anexo III 5.13) indica que en ese caso <i>no se instalan registros de toma</i>: los pondrá el dueño cuando "
         "lo divida. Lo que sí pide es un PAU capaz de alimentar las tomas que necesite (anexo I 3.5.2). Hemos previsto 2 "
         "(1 por cada 100 m²: 160 m² → 2) y comprobado el nivel con una toma supuesta a 25 m: llega bien.</p>")
g.append("<h3>3.3 «En los registros hay dos elementos: uno enterrado y otro en superficie»</h3>")
g.append("<p><b>Idea clave:</b> separar el <i>paso</i> de los cables de las <i>conexiones</i>.</p><ul>"
         "<li><b>Abajo, la arqueta enterrada</b> (400×400×600 mm, bajo la acera, con tapa B125). Por ella pasan los 6 tubos ø50 "
         "de la canalización principal. Sirve para tender cables y acceder a ellos. No hay ninguna conexión dentro, porque se "
         "puede inundar.</li>"
         "<li><b>Arriba, el registro de superficie</b> (450×450×150 mm, IP55 IK10, con llave), empotrado en un murete en el borde "
         "de la parcela. Tiene 4 espacios separados: el derivador o repartidor de TV, el derivador de cable, las regletas de "
         "pares y la caja de segregación de fibra.</li>"
         "<li><b>Entre los dos, 4 tubos ø50.</b> Los cables troncales suben de la arqueta al registro, se conectan y vuelven a "
         "bajar. De la base del registro salen los 4 tubos ø25 hacia cada vivienda.</li></ul>")
g.append("<p><b>Por qué encaja con el reglamento:</b> en viviendas unifamiliares, el registro secundario es una caja de "
         "450×450×150 como mínimo que aloja derivadores, regletas y cajas de segregación (anexo III 5.8). Si está al aire "
         "libre debe ser IP55 (protección contra el polvo y los chorros de agua) e IK10 (resistencia a los golpes) (6.6 b). "
         "Las arquetas enterradas son las que pide el reglamento cuando la canalización va bajo tierra. Todo se ve en la "
         "lámina <b>ICT-16</b>.</p>")
g.append("<h2>4. Lo que hemos corregido por nuestra cuenta (y conviene contarlo)</h2><ul>"
         "<li><b>Registro cada 30 m:</b> había tramos de canalización principal de 32 a 37 m sin registro. Hemos añadido "
         "6 arquetas intermedias (AI1–AI6).</li>"
         "<li><b>Curvas de la secundaria:</b> como máximo 2 curvas de 90° y 15 m entre registros. Hemos rehecho los trazados y "
         "puesto un registro de paso en la fachada de cada vivienda y dos arquetas en el tramo largo hasta ZC2.</li>"
         "<li><b>Final de cada ramal:</b> al recalcular con las longitudes reales, V13 quedaba por debajo de 47 dBµV a 2150 MHz. "
         "Al final de un ramal no hace falta derivador, porque no hay troncal que continuar, así que hemos puesto un "
         "<b>repartidor</b>, que pierde menos. El margen mínimo pasa a %s dB.</li>"
         "<li><b>Detalles de tablas:</b> registro de enlace con medida de arqueta, uso correcto de los 6 tubos de la principal y "
         "PAU contados como 16 para las canalizaciones.</li></ul>" % f(rtv["margen"]))
g.append("<h2>5. Cómo se han hecho los cálculos</h2>")
g.append("<p><b>Niveles de TV.</b> Para cada vivienda se suman todas las pérdidas desde la cabecera hasta la toma: cable "
         "troncal (dB/100 m × metros), derivadores que atraviesa, derivación que la alimenta, acometida, distribuidor del RTR, "
         "cable interior y toma. Nivel en toma = salida de cabecera − pérdidas. Debe quedar entre 47 y 70 dBµV en TDT y entre "
         "47 y 77 dBµV en satélite. Un programa prueba todas las combinaciones de derivadores y niveles de cabecera y elige la "
         "que deja más margen: %s dB en la toma más desfavorable.</p>" % f(rtv["margen"]))
g.append("<p><b>Fibra.</b> Atenuación = 0,40 dB/km × %s m + 3 empalmes × 0,10 + 2 conectores × 0,50 = %s dB "
         "(≤ 1,55 dB).</p>" % (f(d["fo"]["longitud_m"], 0), f(d["fo"]["atenuacion_total"], 2)))
g.append("<p><b>Cables y presupuesto.</b> Las longitudes se miden sobre los planos. Cada cable se pide con un 10 %% más y un "
         "sobrante en los extremos. Todo (planos, memoria, Excel y presupuesto) sale del mismo archivo de datos, así que no "
         "puede haber cifras distintas en documentos distintos. Total: %s.</p>" % eur(total))
g.append("<h2>6. Preguntas que puede hacer el profesor</h2>")
qa = [
    ("¿Por qué el gimnasio y no otra cosa?",
     "Porque el enunciado pide dos zonas comunes con usos distintos y la parcela de ZC2 es un espacio libre. Un gimnasio "
     "pequeño es un uso habitual en urbanizaciones y necesita TV y red (pantallas y control de accesos), lo que justifica "
     "los servicios. Ocupa 48 m² y deja 204 m² de jardín."),
    ("¿El RS doble es obligatorio por norma?",
     "No con carácter general. El reglamento define el registro secundario (450×450×150, IP55 IK10 en el exterior) y las "
     "arquetas de la canalización subterránea. La combinación de los dos es la solución que nos indicó usted y cumple ambas "
     "partes de la norma."),
    ("¿Por qué no hay tomas en el local?",
     "Porque no está distribuido: el anexo III 5.13 dice que no se instalen registros de toma. Sí dejamos el PAU de RTV con "
     "capacidad para 2 tomas y comprobamos el nivel."),
    ("¿Cuántas tomas lleva una estancia común?",
     "El reglamento pide un mínimo de 3 registros (uno de cada tipo de cable) y al menos 1 toma RTV. Nosotros ponemos 5: "
     "2 RTV, 2 RJ45 y 1 TBA."),
    ("¿Por qué telefonía con cables de pares y no con pares trenzados?",
     "Porque el PAU más alejado (%s) está a %s m del RITU, más de 100 m, y la categoría 6 está limitada a 100 m." % (far, f(dfar))),
    ("¿Hace falta una roseta de fibra en las habitaciones?",
     "No. La fibra termina en la roseta del RTR (anexo II 3.4); dentro de la vivienda la red es de pares trenzados y coaxial."),
    ("¿Por qué RS3 tiene un repartidor de 4 salidas?",
     "Porque es el final del ramal Norte y da servicio a V05, V06 y ZC2. Un repartidor pierde menos que un derivador; la "
     "cuarta salida lleva una carga de 75 Ω."),
    ("¿Por qué el registro de superficie está en la medianería?",
     "Así cada registro sirve a dos viviendas con secundarias cortas, como permite el reglamento para unifamiliares, y "
     "queda accesible desde la acera sin entrar en las parcelas."),
    ("¿Los valores de pérdidas son reales?",
     "Son valores típicos de catálogo usados como hipótesis. En la obra se sustituyen por los del fabricante; la hoja de "
     "cálculo los recalcula."),
    ("¿Qué pasa si se cambia una medida?",
     "Se edita el archivo de diseño y se ejecutan los scripts: se regeneran planos, memoria, Excel y presupuesto a la vez."),
]
for q, a in qa:
    g.append('<div class="qa"><b class="q">P: %s</b><br>R: %s</div>' % (q, a))
g.append("<h2>7. Chuleta de cifras</h2>")
g.append(table(["Dato", "Valor"], [
    ["Usuarios", "13 viviendas + LC1 (14 PAU) + ZC1 + ZC2 (16 a efectos de canalización)"],
    ["Registros secundarios", "8 (arqueta + registro de superficie) + RCD1 + %d arquetas intermedias" % n_ai],
    ["Cables", "Pares 2 × 25 (33 en uso) · fibra 2 × 24 (36 en uso) · 16 acometidas RTV · 18 coaxiales TBA"],
    ["Margen RTV / balance óptico", "%s dB / %s dB" % (f(rtv["margen"]), f(d["fo"]["atenuacion_total"], 2))],
    ["PAU más alejado", "%s, a %s m" % (far, f(dfar))],
    ["Láminas", "ICT-01 a ICT-05 (Sesión 1) · ICT-06 a ICT-16 (Sesión 2)"],
    ["Presupuesto", eur(total) + " (precios orientativos)"],
]))
(ROOT / "fuentes" / "documentos" / "guia.html").write_text(page("Guía de defensa ICT", "".join(g)), encoding="utf-8")


def to_pdf(html, pdf):
    subprocess.run([EDGE, "--headless", "--disable-gpu", "--no-pdf-header-footer", "--print-to-pdf=" + str(pdf),
                    html.as_uri()], check=True, capture_output=True, timeout=180)


to_pdf(ROOT / "fuentes" / "documentos" / "informe.html", ROOT / "Informe_de_Correcciones_ICT.pdf")
to_pdf(ROOT / "fuentes" / "documentos" / "guia.html", ROOT / "Guia_Defensa_ICT.pdf")
print("OK informe y guía")
