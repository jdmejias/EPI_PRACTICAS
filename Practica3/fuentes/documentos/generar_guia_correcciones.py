# -*- coding: utf-8 -*-
"""
Guía personal de las cinco correcciones de la segunda revisión del profesor (Rev. 3).
  Defensa/Guia_Correcciones_Profesor.pdf
  Defensa/Guia_Correcciones_Material/   imágenes de antes (versión 753f4f8, recuperada de git) y después

Las imágenes «antes» se extraen del historial de Git (etiqueta backup/ict-pre-correcciones-profesor-2026-12-09);
las de «después» son las láminas vigentes. Las cifras salen de Calculos/diseno_ict.json.
Uso (desde Practica3): python fuentes/documentos/generar_guia_correcciones.py
"""
import io
import json
import subprocess
import tempfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
REPO = ROOT.parent
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
ANTES_REF = "backup/ict-pre-correcciones-profesor-2026-12-09"
OUT = ROOT / "Defensa" / "Guia_Correcciones_Profesor.pdf"
MATV = ROOT / "Defensa" / "Guia_Correcciones_Material"
d = json.loads((ROOT / "Calculos" / "diseno_ict.json").read_text(encoding="utf-8"))


def f(v, n=1):
    return ("%.*f" % (n, v)).replace(".", ",")


def eur(v):
    return "{:,.2f}".format(v).replace(",", "X").replace(".", ",").replace("X", ".") + " €"


def git_png(rel):
    """Lámina PNG de la versión anterior (desde el historial de Git, sin tocar el árbol de trabajo)."""
    data = subprocess.run(["git", "show", "%s:Practica3/%s" % (ANTES_REF, rel)], cwd=REPO, capture_output=True,
                          check=True).stdout
    return Image.open(io.BytesIO(data))


def crop(im, box, name):
    k = im.width / 2000
    x0, y0, x1, y1 = box
    c = im.crop((round(x0 * k), round(y0 * k), round(x1 * k), round(y1 * k)))
    c.thumbnail((1800, 1800))
    p = MATV / (name + ".png")
    c.save(p, optimize=True)
    return p


def imagenes():
    MATV.mkdir(parents=True, exist_ok=True)
    nuevo = lambda rel: Image.open(ROOT / rel)
    s06, s10, s11, s14, s16 = ("Sesion2/Figuras_PNG/ICT_06_Canalizacion_Recintos_General.png",
                               "Sesion3/Figuras_PNG/ICT_10_Esquema_RTV.png", "Sesion3/Figuras_PNG/ICT_11_Esquema_CP.png",
                               "Sesion3/Figuras_PNG/ICT_14_Esquema_RITU.png",
                               "Sesion2/Figuras_PNG/ICT_16_Detalle_Registro_Secundario.png")
    out = {}
    out["norte_antes"] = crop(git_png(s06), (1280, 150, 1880, 530), "1_ICT06_norte_antes")
    out["norte_despues"] = crop(nuevo(s06), (1280, 150, 1880, 530), "1_ICT06_norte_despues")
    out["sur_antes"] = crop(git_png(s06), (230, 470, 1000, 730), "2_ICT06_sur_antes")
    out["sur_despues"] = crop(nuevo(s06), (230, 470, 1000, 730), "2_ICT06_sur_despues")
    out["rtv_antes"] = crop(git_png(s10), (88, 140, 1418, 1000), "3_ICT10_rtv_antes")
    out["rtv_despues"] = crop(nuevo(s10), (88, 140, 1418, 1000), "3_ICT10_rtv_despues")
    out["ritu"] = crop(nuevo(s14), (1010, 715, 1540, 910), "3_ICT14_conexionado_ritu")
    out["rs_antes"] = crop(git_png(s10), (540, 330, 1000, 500), "4_ICT10_rs_antes")
    out["rs_despues"] = crop(nuevo(s10), (540, 330, 1000, 500), "4_ICT10_rs_despues")
    out["ict16"] = crop(nuevo(s16), (95, 215, 1020, 945), "4_ICT16_seccion")
    out["cp_antes"] = crop(git_png(s11), (88, 60, 1418, 1000), "5_ICT11_cp_antes")
    out["cp_despues"] = crop(nuevo(s11), (88, 60, 1418, 1000), "5_ICT11_cp_despues")
    return out


CSS = """
@page { size: A4; margin: 16mm 15mm 16mm 15mm }
body { font-family: Calibri, 'Segoe UI', Arial, sans-serif; font-size: 10.8pt; line-height: 1.4; color: #222 }
h1 { color: #1F3864; font-size: 21pt; margin: 0 0 3px } .sub { color: #555; margin: 0 0 12px }
h2 { color: #1F3864; font-size: 15pt; border-bottom: 2px solid #1F3864; padding-bottom: 3px; margin: 20px 0 8px;
     break-after: avoid } h2.nueva { break-before: page }
h3 { color: #2F5496; font-size: 11.6pt; margin: 10px 0 3px; break-after: avoid }
p { margin: 0 0 6px; text-align: justify } ul { margin: 2px 0 6px 18px; padding: 0 } li { margin: 2px 0 }
table { border-collapse: collapse; width: 100%; margin: 6px 0 10px; font-size: 9.8pt } tr { break-inside: avoid }
th { background: #1F3864; color: #fff; text-align: left; padding: 4px 6px } td { border: 1px solid #c8c8c8; padding: 3px 6px }
.box { background: #F3F5F9; border-left: 4px solid #1F3864; padding: 7px 11px; margin: 7px 0; break-inside: avoid }
.warn { border-left-color: #b26a00; background: #fff7e8 } .resp { border-left-color: #2a7a3a; background: #eef7ee }
.fig { display: flex; gap: 8px; margin: 6px 0 4px; break-inside: avoid } .fig div { flex: 1 }
.fig img { width: 100%; border: 1px solid #ccc } .cap { font-size: 9pt; color: #555; text-align: center }
.one img { width: 100%; border: 1px solid #ccc } .one { break-inside: avoid; margin: 6px 0 }
"""


def fig2(a, b, ta, tb):
    return ('<div class="fig"><div><img src="%s"><div class="cap">%s</div></div><div><img src="%s">'
            '<div class="cap">%s</div></div></div>' % (a.as_uri(), ta, b.as_uri(), tb))


def fig1(a, t):
    return '<div class="one"><img src="%s"><div class="cap">%s</div></div>' % (a.as_uri(), t)


def tabla(head, rows):
    return "<table><tr>%s</tr>%s</table>" % ("".join("<th>%s</th>" % h for h in head),
                                              "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % c for c in r) for r in rows))


def bloque(dijo, antes, mal, cambio, porque, funciona, calculos, norma, responder):
    return ("<h3>Qué dijo el profesor</h3><p>%s</p><h3>Qué teníamos antes</h3><p>%s</p>"
            "<h3>Qué estaba mal o había que revisar</h3><p>%s</p><h3>Qué hemos cambiado</h3>%s"
            "<h3>Por qué</h3><p>%s</p><h3>Cómo funciona ahora</h3><p>%s</p><h3>Qué cálculos han cambiado</h3>%s"
            "<h3>En qué se apoya</h3><p>%s</p><div class=\"box resp\"><b>Si el profesor te pregunta:</b> %s</div>"
            % (dijo, antes, mal, cambio, porque, funciona, calculos, norma, responder))


def main():
    im = imagenes()
    pd_ = d["puntos_distribucion"]
    rtv, tb, fo, cp = d["rtv"], d["tba"], d["fo"], d["cp"]
    items = d["mediciones"]["items"]
    q = lambda txt: sum(it[4] for it in items if txt in it[2])
    pem = sum(it[4] * it[5] for it in items)
    sec = d["comprobaciones"]["secundaria"]
    h = ["<h1>Guía de las cinco correcciones del profesor</h1>",
         "<p class='sub'>Proyecto ICT · 13 viviendas unifamiliares · Revisión 3 (09/12/2026). Escrita para entender cada "
         "cambio y poder explicarlo en la defensa.</p>",
         '<div class="box warn"><b>Nota:</b> las cinco imágenes con las anotaciones del profesor no llegaron junto al '
         "encargo; esta guía se basa en la descripción escrita de cada observación. Si alguna anotación dice algo "
         "distinto, revisad el punto correspondiente.</div>",
         "<h2>Resumen en una página</h2>",
         tabla(["#", "Observación", "Antes", "Ahora"], [
             ["1", "Máximo 2 usuarios por punto de distribución", "RS3 atendía a V05, V06 y ZC2",
              "8 puntos con 1 o 2 usuarios; ZC2 tiene RS4 propio"],
             ["2", "El local puede compartir punto con una vivienda", "LC1 solo en RS8 y V13 sola en RS7",
              "RS5 = LC1 + V07; el sur queda en parejas"],
             ["3", "Repartidores del RITU", "2 repartidores N/S sin explicar",
              "Se mantienen y se justifican: 2 salidas × 2 ramales = 4 troncales"],
             ["4", "Dos registros físicos por punto", "Esquemas con una sola caja por RS",
              "RSn-I (arqueta) + RSn-S (registro superior) en planos y esquemas"],
             ["5", "Límite de 30 y topología CP", "Explicada como «estrella por ramales»",
              "40 pares ≥ 30 → multipares en árbol-rama, pares dedicados"]]),
         tabla(["Punto", "Usuarios", "Registro inferior", "Registro superior", "Elementos en el registro superior"],
               [[k, ", ".join(v["usuarios"]), v["inferior"], v["superior"],
                 "RTV: %s · TBA: %s · %s · FO: %s" % (v["rtv"], v["tba"], v["pares"], v["fo"])] for k, v in pd_.items()]
               + [["RITU", "ZC1", "—", "—", "ZC1 se conecta directamente desde el RITU"]]),
         "<p><b>Recuento final:</b> 15 usuarios con punto de distribución (13 viviendas, LC1 y ZC2) en 8 puntos; 8 arquetas "
         "enterradas RSn-I y 8 registros superiores RSn-S (16 elementos). Además: arquetas RCD1 y RCD2 (RCD2 es nueva), %d "
         "arquetas intermedias, %d registros de paso en fachada y 1 arqueta de paso para LC1 (RP-LC1, nueva). Desaparecen "
         "las 2 arquetas de paso que necesitaba la secundaria de ZC2.</p>" % (len(d["arquetas_intermedias"]),
                                                                             q("Registro de paso tipo A")),
         tabla(["Resultado", "Antes (Rev. 2)", "Ahora (Rev. 3)"], [
             ["Margen RTV TDT/SAT · FM/DAB", "3,8 · 7,7 dB", "%s · %s dB" % (f(rtv["margen"]), f(rtv["margen_lo"]))],
             ["Peor toma RTV", "V12 a 950 MHz (50,8 dBµV)", "V13, dormitorio 3, a 2150 MHz (51,9 dBµV)"],
             ["Atenuación TBA directo / retorno", "34,9 / 27,1 dB", "%s / %s dB" % (f(tb["max_directo"]), f(tb["max_retorno"]))],
             ["Balance óptico", "1,37 dB", "%s dB" % f(fo["atenuacion_total"], 2)],
             ["Canalización principal / secundaria", "248,1 / 224,7 m", "%s / %s m" % (f(d["L_principal_total"]),
                                                                                    f(d["L_secundaria_total"]))],
             ["Cajas de segregación FO", "9", str(fo["registro"]["n_cajas"])],
             ["Presupuesto total (IVA incl.)", "69.463,93 €", eur(pem * 1.19 * 1.21)]]),
         ]

    # ---------------------------------------------------------------- 1
    h.append('<h2 class="nueva">1. Como máximo dos usuarios por punto de distribución</h2>')
    h.append(bloque(
        "En nuestro conjunto de viviendas unifamiliares, cada punto de distribución debe atender como máximo a dos usuarios.",
        "RS3 daba servicio a tres usuarios: V05, V06 y el gimnasio ZC2. Para eso necesitaba repartidores de 4 salidas en "
        "RTV y TBA, dos cajas de fibra y una canalización secundaria de 33,9 m hasta el gimnasio con dos arquetas de paso.",
        "Un punto de distribución en unifamiliares se piensa para una pareja de viviendas (así lo dibuja el ejemplo del "
        "profesor de 10 PAU: un R.S por cada dos casas). Con tres usuarios el registro se sobrecarga y el diseño deja de "
        "ser regular.",
        "<ul><li>RS3 atiende solo a V05 y V06.</li><li>ZC2 tiene un punto propio, <b>RS4</b>, al final del ramal norte, "
        "en el frente de su parcela y enfrente de su RTR (secundaria recta de %s m).</li><li>Se ha comprobado toda la "
        "urbanización: ningún punto atiende a más de dos usuarios (validación automática).</li></ul>" % f(sec["RS4-ZC2"]["L"]),
        "Es la indicación expresa del profesor y simplifica cada registro: todos llevan elementos de 2 salidas.",
        "El troncal del ramal norte sigue de RS3 a RS4 (%s m de canalización principal). En RS4-S se coloca un repartidor "
        "de 2 salidas por cable de RTV (una salida para ZC2 y otra libre con carga de 75 Ω), un repartidor TBA (las dos "
        "acometidas de ZC2), una regleta de 5 pares y una caja de 4 fibras." % f(d["L_principal"]["RS3-RS4"], 2),
        "<ul><li>Desaparecen los repartidores de 4 salidas y la segunda caja de fibra de RS3.</li><li>Se elimina la "
        "secundaria larga de ZC2 y sus 2 arquetas de paso.</li><li>Niveles RTV y atenuación TBA recalculados en todos los "
        "PAU (ver resumen).</li></ul>",
        "Indicación del profesor; ejemplo «plano 2D unifamiliares 10 PAU» (un registro secundario por pareja); Tema 3: "
        "cajas de exterior de 4 fibras en unifamiliares y derivadores «con dos salidas si se trata de viviendas unifamiliares».",
        "«Cada RS atiende a una pareja de casas. ZC2 estaba como tercer usuario de RS3; ahora tiene su propio RS4 delante "
        "del gimnasio, con un repartidor final, y así ningún punto supera los dos usuarios.»"))
    h.append(fig2(im["norte_antes"], im["norte_despues"], "Antes: RS3 alimenta V05, V06 y ZC2 (ICT-06)",
                  "Ahora: RS3 para V05-V06 y RS4 propio de ZC2 (ICT-06)"))

    # ---------------------------------------------------------------- 2
    h.append('<h2 class="nueva">2. El local comercial comparte punto con una vivienda</h2>')
    h.append(bloque(
        "El local no necesita un punto de distribución exclusivo: puede compartirlo con una vivienda próxima.",
        "LC1 tenía su propio RS8 en la esquina de acceso y V13, la última casa, iba sola en RS7.",
        "Dos puntos con un solo usuario cada uno, cuando podían agruparse. El ramal sur tenía 5 registros para 8 usuarios.",
        "<ul><li>Ramal sur reagrupado en parejas: <b>RS5 LC1 + V07</b>, RS6 V08 + V09, RS7 V10 + V11 y RS8 V12 + V13.</li>"
        "<li>Los RS del sur se colocan en las franjas verdes de 4 m entre parcelas (x = 24, 56, 88 y 120 m), de modo que "
        "cada pareja queda a ambos lados de su registro.</li><li>Como RS8 ya no está en la esquina, se añade la arqueta "
        "de cambio de dirección <b>RCD2</b> donde el ramal sur termina de cruzar el vial.</li><li>La secundaria del local "
        "mide %s m desde RS5-S y lleva la arqueta de paso <b>RP-LC1</b> a mitad de camino (tramos de %s m, ≤ 15 m).</li></ul>"
        % (f(sec["RS5-LC1"]["L"]), " y ".join(f(t[0]) for t in sec["RS5-LC1"]["tramos"])),
        "Aprovecha mejor los registros (8 puntos para 15 usuarios) y deja todo el conjunto en parejas.",
        "Compartir punto <b>no</b> es compartir servicio: en RS5-S, cada derivador RTV tiene una salida para LC1 y otra "
        "para V07; la regleta tiene 3 pares para el local y 2 para la vivienda; la caja de fibra, 2 fibras para cada uno. "
        "Cada uno conserva su acometida y su RTR.",
        "<ul><li>Longitudes de principal: %s m de zanja en total (antes 248,1 m).</li><li>Arquetas intermedias "
        "reubicadas en el sur (AI4–AI6 entre RS5 y RS8).</li><li>Usuario más alejado: %s a %s m (sigue por encima de "
        "100 m).</li></ul>" % (f(d["L_principal_total"]), d["pau_mas_alejado"][0], f(d["pau_mas_alejado"][1])),
        "Indicación del profesor; anexo III 5.8 c) (registro cada 30 m) y 5.10 (2 curvas y 15 m en la secundaria).",
        "«El local comparte el RS5 con la vivienda V07, pero cada uno tiene sus propias acometidas, sus pares, sus fibras "
        "y su RTR. Solo comparten la caja donde están los derivadores y las regletas.»"))
    h.append(fig2(im["sur_antes"], im["sur_despues"], "Antes: RS8 solo para LC1 (ICT-06)",
                  "Ahora: RCD2 y RS5 entre LC1 y V07, con RP-LC1 (ICT-06)"))

    # ---------------------------------------------------------------- 3
    h.append('<h2 class="nueva">3. Los repartidores del RITU</h2>')
    h.append(bloque(
        "En principio no considera necesarios los «2 × repartidor de 2 salidas (N/S)» del RITU.",
        "Mezclador de 3 entradas y 2 salidas; en cada salida (cable A y cable B), un derivador para ZC1 y un repartidor "
        "que separa los ramales norte y sur.",
        "Había que comprobar si sobraban. La clave está en contar salidas: la red RTV es doble (2 cables a cada PAU) y "
        "tenemos 2 ramales, así que salen <b>4 troncales</b> del RITU (N-A, N-B, S-A y S-B). El mezclador solo tiene "
        "<b>2 salidas</b>.",
        "<ul><li><b>Se mantienen</b> los dos repartidores (uno por cable) y ahora están justificados en ICT-10, ICT-14 "
        "(con un esquema de conexionado) y en la memoria.</li><li>Se revisó la alternativa de encadenar los dos ramales "
        "con un solo troncal: el cable rodearía el vial (unos 270 m) y a 2150 MHz se perderían más de 40 dB solo en RG-11; "
        "no es viable.</li><li>Pendiente de confirmar con el profesor si prefiere otra cabecera equivalente (por ejemplo, con "
        "4 salidas), que haría lo mismo dentro del propio equipo.</li></ul>",
        "Si se quitan, cada cable llegaría solo a un ramal: las casas del norte recibirían un cable y las del sur el otro, "
        "y la red dejaría de ser doble (anexo I 3.3 y 4.1.3).",
        "Cable A: mezclador → derivador 2 s. (%d dB, sale ZC1) → repartidor 2 s. → troncal N-A y troncal S-A. Igual para "
        "el cable B. La pérdida del repartidor (%s dB a 2150 MHz) está incluida en todos los niveles." % (
            rtv["derivadores"]["RITU"]["tap"], f(rtv["tablas"]["REP2"][3])),
        "<p>No cambia la cabecera; los niveles cambian por la nueva agrupación: salida %d/%d dBµV en TDT y %d/%d dBµV en "
        "FI; margen mínimo %s dB.</p>" % (rtv["S"][0], rtv["S"][1], rtv["S"][2], rtv["S"][3], f(rtv["margen"])),
        "Tema 3 (equipamiento de cabecera: mezclador con salidas «TER+SAT A» y «TER+SAT B» hacia la red de distribución); "
        "anexo I del RD 346/2011 (dos cables a cada PAU).",
        "«Lo estudiamos. El mezclador da dos salidas, una por cable, y hay dos ramales: necesitamos cuatro troncales. El "
        "repartidor reparte cada cable entre norte y sur. Si lo quitamos, cada ramal se queda con un solo cable.»"))
    h.append(fig1(im["ritu"], "Conexionado de la distribución RTV en el RITU (ICT-14)"))
    h.append(fig2(im["rtv_antes"], im["rtv_despues"], "Antes: esquema RTV (ICT-10)",
                  "Ahora: esquema RTV con RSn-I y RSn-S (ICT-10)"))

    # ---------------------------------------------------------------- 4
    h.append('<h2 class="nueva">4. Dos registros físicos en cada punto de distribución</h2>')
    h.append(bloque(
        "Deben verse explícitamente los dos registros de cada agrupación: uno inferior enterrado y otro superior en la "
        "superficie.",
        "La lámina de detalle ICT-16 ya los describía, pero los esquemas de red dibujaban una sola caja por RS.",
        "La representación no coincidía con la instalación: en los esquemas parecía que todo estaba en una caja.",
        "<ul><li>Nomenclatura nueva: <b>RSn-I</b> (inferior, arqueta enterrada) y <b>RSn-S</b> (superior, registro en "
        "murete).</li><li>Plano general ICT-06: cada punto muestra las dos cajas con su nombre.</li><li>Esquemas ICT-10 a "
        "ICT-13: la arqueta RSn-I está sobre la línea de la canalización principal; el cable sube al RSn-S, pasa por el "
        "derivador, la regleta o la caja de fibra, y vuelve a bajar para seguir; de RSn-S salen las acometidas.</li>"
        "<li>ICT-16 renombrada y con la situación de cada punto.</li></ul>",
        "Separar el paso de cables (arqueta, que puede inundarse) de las conexiones (registro estanco IP55 IK10).",
        "<b>RSn-I</b>: arqueta 400 × 400 × 600 mm con tapa B125 bajo la acera; por ella pasan los 6 tubos ø50 de la "
        "principal; solo hay cables, nunca conexiones. <b>RSn-S</b>: registro 450 × 450 × 150 mm, IP55 IK10, con llave, en "
        "un murete del lindero; aloja derivadores RTV, derivador TBA, regleta y caja de segregación en espacios separados. "
        "Se unen con 4 tubos ø50 (%s m por punto). De RSn-S salen los 4 tubos ø25 de la secundaria hacia cada RTR." % f(
            d["L_conexion"]["RS1"], 2),
        "<p>Cada troncal sube y baja en cada punto: 2 × %s m por registro, incluidos en niveles, atenuaciones y longitudes "
        "de cable.</p>" % f(d["L_conexion"]["RS1"], 2),
        "Plano «unifamiliares 10 PAU» del profesor (R.S enterrado sobre la canalización y R.S junto a las casas, unidos); "
        "RD 346/2011 anexo III 5.8 (registro secundario en unifamiliares, mínimo 450 × 450 × 150) y 6.6 b) (IP55 IK10 en "
        "el exterior); 5.8 b) y c) (arquetas en canalización subterránea).",
        "«Cada punto tiene dos registros: la arqueta enterrada RS-I, por donde pasa la canalización principal y no hay "
        "conexiones, y el registro superior RS-S, estanco y con llave, donde están los derivadores, la regleta y la caja de "
        "fibra. En total 8 + 8.»"))
    h.append(fig2(im["rs_antes"], im["rs_despues"], "Antes: una caja por RS (ICT-10)",
                  "Ahora: RSn-S arriba y RSn-I sobre la principal (ICT-10)"))
    h.append(fig1(im["ict16"], "Sección tipo: RS1-I arqueta enterrada y RS1-S registro superior (ICT-16)"))

    # ---------------------------------------------------------------- 5
    h.append('<h2 class="nueva">5. El límite de 30 y la topología de la red de pares</h2>')
    h.append(bloque(
        "Al superar un límite de 30 hay que tener presente una configuración en árbol-rama o un criterio particular de "
        "distribución de los cables de pares.",
        "Red de cables de pares (por superar 100 m) con un multipar de 25 pares por ramal, pero el esquema decía "
        "«topología en estrella por ramales» y los RS ponían «caja segreg.».",
        "La justificación y el nombre de la topología no eran correctos, aunque los cables ya eran los adecuados.",
        "<ul><li>Se ha identificado el criterio en el Tema 3 (red CP): <i>si el número de pares es menor de 30, la "
        "instalación se puede hacer en estrella con cables de 1 o 2 pares desde el registro principal; si no, se utilizan "
        "cables normalizados de 25, 50, 75 o 100 pares</i>.</li><li>ICT-11 rehecho: árbol-rama con multipares, regleta en "
        "cada RSn-S (5 pares; 10 en RS5-S, que reparte 5) y asignación de pares por usuario.</li><li>Excel general: celda "
        "con la fórmula del criterio (pares con reserva frente a 30).</li></ul>",
        "Corregir la explicación, que es lo que señaló el profesor; la red física ya era la que pide el criterio.",
        "1) El límite se aplica al <b>número de pares</b> de la red (no a PAU ni viviendas). 2) Se calcula con la plantilla: "
        "2 por vivienda, 3 por local, 2 por estancia común = %d, × 1,2 = %d. 3) Como %d ≥ 30, se usan multipares: un cable "
        "de 25 pares por ramal (norte %d pares en uso, sur %d). 4) El cable pasa por cada RSn-S; en la regleta se sacan los "
        "pares de ese punto. 5) Eléctricamente cada usuario tiene sus pares desde el RITU hasta su PTR: árbol-rama físico, "
        "pero <b>ningún par compartido</b>. 6) Con menos de 30 pares, en cambio, se tendería un cable de 1 o 2 pares por "
        "usuario desde el RITU (estrella)." % (cp["pares_demandados"], cp["pares_con_reserva"], cp["pares_con_reserva"],
                                               d["ramales"]["Norte"]["total"][0], d["ramales"]["Sur"]["total"][0]),
        "<p>Las cantidades no cambian: 33 pares, 40 con reserva, 52 instalados (2 × 25 + 2 de ZC1). Cambian la "
        "regleta de RS5 (10 pares) y la justificación.</p>",
        "Tema 3, diapositiva de la red CP (criterio de los 30 pares y cables de 25/50/75/100); criterio de 100 m para CP "
        "frente a CPT (Tema 3: CPT cuando la distancia es menor de 100 m; aquí %s m)." % f(d["pau_mas_alejado"][1]),
        "«El 30 es el número de pares. Con menos de 30 se cablea en estrella con cables de uno o dos pares; con más, con "
        "multipares de 25. Tenemos 40 con reserva, así que es árbol-rama: el multipar pasa por cada registro y en la regleta "
        "salen los pares de cada casa. Cada usuario tiene sus pares; no hay líneas compartidas.»"))
    h.append(fig2(im["cp_antes"], im["cp_despues"], "Antes: CP «en estrella por ramales» (ICT-11)",
                  "Ahora: CP en árbol-rama con regletas en RSn-S (ICT-11)"))
    h.append("<h2>CP y CPT: la diferencia en dos frases</h2><p><b>CP</b> (cables de pares) es la red de distribución con "
             "multipares de pares telefónicos, para distancias de más de 100 m; se reparte en regletas. <b>CPT</b> (cables "
             "de pares trenzados categoría 6) es un cable de 4 pares trenzados por usuario, en estrella y sin conexiones en "
             "los RS, hasta 100 m. Dentro de la vivienda siempre hay pares trenzados categoría 6, en estrella desde el "
             "multiplexor del RTR.</p>")
    h.append("<h2>Qué queda por confirmar</h2><ul><li>Con el profesor: si acepta la justificación de los repartidores del "
             "RITU o prefiere otra cabecera equivalente.</li><li>CAST60: repetir la simulación con la nueva agrupación "
             "(guía actualizada en Sesion3/CAST60); el proyecto guardado el 04/12 corresponde a la agrupación anterior.</li>"
             "<li>Las cinco imágenes con las anotaciones del profesor, para contrastarlas con esta interpretación.</li></ul>")
    html = ("<!doctype html><html lang='es'><head><meta charset='utf-8'><title>Guía de correcciones del profesor</title>"
            "<style>%s</style></head><body>%s</body></html>" % (CSS, "".join(h)))
    src = Path(tempfile.mkdtemp(prefix="guia_corr_")) / "guia.html"
    src.write_text(html, encoding="utf-8")
    subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--allow-file-access-from-files",
                    "--print-to-pdf=" + str(OUT), src.as_uri()], check=True, capture_output=True, timeout=240)
    print("OK", OUT.name)


if __name__ == "__main__":
    main()
