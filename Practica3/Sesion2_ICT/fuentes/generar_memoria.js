// Memoria de la Sesión 2 (Proyecto ICT) en Word, a partir de diseno_ict.json y de las láminas PNG.
// Uso: node generar_memoria.js <carpeta_out> <salida.docx>
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, ImageRun, Header, Footer,
  AlignmentType, PageOrientation, LevelFormat, HeadingLevel, BorderStyle, WidthType, ShadingType,
  PageNumber, TableOfContents, PageBreak,
} = require("docx");

const OUT = process.argv[2] || "../out";
const DOCX = process.argv[3] || path.join(OUT, "Memoria_Sesion2_ICT.docx");
const d = JSON.parse(fs.readFileSync(path.join(OUT, "diseno_ict.json"), "utf8"));
const PNG = path.join(OUT, "previsualizacion_png");

const FONT = "Arial";
const f = (v, n = 1) => Number(v).toFixed(n).replace(".", ",");
const eur = (v) => Number(v).toLocaleString("es-ES", { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + " €";
const SP = { line: 276, before: 340, after: 0 };          // 1,15 y 0,6 cm antes del párrafo

// ------------------------------------------------------------- utilidades de texto
function runs(text) {
  // **negrita** sencilla
  const parts = String(text).split(/(\*\*[^*]+\*\*)/g).filter(Boolean);
  return parts.map((p) => p.startsWith("**") ? new TextRun({ text: p.slice(2, -2), bold: true })
    : new TextRun(p));
}
const P = (text, opts = {}) => new Paragraph({ children: runs(text), spacing: SP,
  alignment: AlignmentType.JUSTIFIED, ...opts });
const B = (text, level = 0) => new Paragraph({ children: runs(text), numbering: { reference: "vinetas", level },
  spacing: { line: 276, before: 80, after: 0 }, alignment: AlignmentType.JUSTIFIED });
const H1 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun(t)] });
const H2 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun(t)] });
const H3 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_3, children: [new TextRun(t)] });

let nTab = 0, nFig = 0;
const caption = (kind, text) => new Paragraph({
  alignment: AlignmentType.CENTER, spacing: { before: kind === "Tabla" ? 340 : 80, after: 80 }, keepNext: kind === "Tabla",
  children: [new TextRun({ text: `${kind} ${kind === "Tabla" ? ++nTab : ++nFig}. `, bold: true, size: 20 }),
    new TextRun({ text, italics: true, size: 20 })],
});

// ------------------------------------------------------------- tablas
const border = { style: BorderStyle.SINGLE, size: 4, color: "8C8C8C" };
const borders = { top: border, bottom: border, left: border, right: border };
function table(headers, rows, widths, opts = {}) {
  const total = widths.reduce((a, b) => a + b, 0);
  const cell = (txt, w, head, bold, align) => new TableCell({
    borders, width: { size: w, type: WidthType.DXA },
    shading: head ? { fill: "D9E2F3", type: ShadingType.CLEAR, color: "auto" } :
      (bold ? { fill: "F2F2F2", type: ShadingType.CLEAR, color: "auto" } : undefined),
    margins: { top: 50, bottom: 50, left: 90, right: 90 },
    children: [new Paragraph({ alignment: align, children: [new TextRun({ text: String(txt), bold: head || bold, size: 18 })] })],
  });
  const aligns = opts.aligns || widths.map(() => AlignmentType.LEFT);
  const trs = [new TableRow({ tableHeader: true, children: headers.map((h, i) => cell(h, widths[i], true, false, AlignmentType.CENTER)) })];
  rows.forEach((r, ri) => {
    const bold = opts.boldLast && ri === rows.length - 1 || (opts.boldRows || []).includes(ri);
    trs.push(new TableRow({ cantSplit: true, children: r.map((c, i) => cell(c, widths[i], false, bold, aligns[i])) }));
  });
  return new Table({ width: { size: total, type: WidthType.DXA }, columnWidths: widths, rows: trs });
}
const C = AlignmentType.CENTER, R = AlignmentType.RIGHT, L = AlignmentType.LEFT;

// ------------------------------------------------------------- figuras (planos A3 apaisados)
function figure(file, text, w = 690) {
  const img = fs.readFileSync(path.join(PNG, file));
  return [new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 0, after: 0 }, keepNext: true,
    children: [new ImageRun({ type: "png", data: img, transformation: { width: w, height: Math.round(w * 1754 / 2481) },
      altText: { title: text, description: text, name: file } })] }), caption("Figura", text)];
}

// ============================================================= CONTENIDO
const cab = d.cables, ram = d.ramales, rtv = d.rtv, fo = d.fo, med = d.mediciones;
const far = d.pau_mas_alejado;
const S = rtv.S;
const peor = rtv.filas.filter((r) => r[2] === "peor");
const minT = Math.min(...peor.map((r) => Math.min(r[5], r[6]))), maxT = Math.max(...peor.map((r) => Math.max(r[5], r[6])));
const allRows = rtv.filas;
const minS = Math.min(...allRows.map((r) => Math.min(r[7], r[8]))), maxS = Math.max(...allRows.map((r) => Math.max(r[7], r[8])));
const minT2 = Math.min(...allRows.map((r) => Math.min(r[5], r[6]))), maxT2 = Math.max(...allRows.map((r) => Math.max(r[5], r[6])));
const tp = d.tomas_por_servicio;

const s1 = [];   // sección 1 (vertical): memoria técnica
s1.push(new Paragraph({ alignment: AlignmentType.LEFT, spacing: { before: 0, after: 120 },
  children: [new TextRun({ text: "Proyecto ICT · Conjunto residencial de 13 viviendas unifamiliares", bold: true, size: 32 })] }));
s1.push(new Paragraph({ spacing: { before: 0, after: 240 },
  children: [new TextRun({ text: "Sesión 2: elementos de la ICT, planos y esquemas, pliego de condiciones y presupuesto", size: 24, color: "404040" })] }));
s1.push(P("Este documento desarrolla los apartados de la Sesión 2 y se integra en la memoria del proyecto final a continuación de lo elaborado en la Sesión 1 (datos de la edificación, esquema 3D y esquemas 2D). Todas las longitudes proceden del trazado dibujado sobre los planos de la Sesión 1, que mantienen la misma geometría (cotas en metros, hipótesis de diseño)."));
s1.push(new TableOfContents("Índice de contenidos", { hyperlink: true, headingStyleRange: "1-3" }));
s1.push(new Paragraph({ children: [new PageBreak()] }));

s1.push(H1("1. Memoria técnica"));
s1.push(H2("1.1 Datos de la vivienda (completado)"));
s1.push(P("Se mantienen los datos de la Sesión 1 y se completan los campos que quedaron pendientes, necesarios para el dimensionado de la ICT. La dirección del emplazamiento sigue pendiente; afecta únicamente a la orientación de las antenas de captación."));
s1.push(caption("Tabla", "Datos de partida para el dimensionado de la ICT."));
s1.push(table(["Concepto", "Valor"], [
  ["Tipo de edificación", "Conjunto de 13 viviendas unifamiliares aisladas (V01–V13)"],
  ["Plantas por vivienda", "2 (planta baja + planta primera), 176 m² construidos"],
  ["Estancias computables por vivienda", "6: salón-comedor, cocina, dormitorios 1 a 4 (excluidos baños, distribuidores y escalera)"],
  ["Estancias principales", "Salón-comedor y dormitorio 1"],
  ["Locales comerciales", "1 (LC1, 160 m², sin distribuir)"],
  ["Estancias comunes", "2: ZC1 (edificio de uso común, aloja el RITU) y ZC2 (zona verde)"],
  ["Número de PAU", `${d.datos.N_PAU} (13 viviendas + 1 local)`],
  ["Recinto de telecomunicaciones", "RITU (recinto único), al tratarse de un conjunto de viviendas unifamiliares"],
], [3400, 5600]));

s1.push(H2("1.2 Elementos que constituyen la ICT"));
s1.push(P("La ICT se proyecta conforme al Real Decreto 346/2011 y a la Orden ITC/1644/2011 (con sus modificaciones posteriores). Al ser un conjunto de viviendas unifamiliares se dispone un único recinto (RITU) en el edificio común ZC1, junto al acceso desde el vial público. Desde él parten dos ramales subterráneos de canalización principal (Norte y Sur) que discurren bajo las aceras del vial interior y en los que se intercalan ocho registros secundarios (RS1–RS8). Cada registro secundario da servicio a una pareja de viviendas de la agrupación de la Sesión 1; el grupo 7 (V13) queda servido por RS7 y el local LC1 por RS8, situado en la esquina del acceso. ZC2 se sirve desde RS3 y ZC1 directamente desde el RITU."));
s1.push(caption("Tabla", "Dimensionado de cables según la plantilla de la asignatura (13 viviendas, 1 local, 2 estancias comunes)."));
s1.push(table(["Red", "Criterio", "Necesidad", "Con 20 % de reserva", "Instalado"], [
  ["Pares (CP)", "2 pares/vivienda, 3/local, 2/estancia común", `${cab.CP_pares[0]} pares`, `${cab.CP_pares[2]} pares`, "52 pares (2 × 25 + 2)"],
  ["Pares trenzados (CPT)", "1 acometida/viv. y local, 2/est. común", `${cab.CPT_cables[0]} cables`, `${cab.CPT_cables[2]} cables`, "No se usa (ver 1.2.2)"],
  ["Coaxial (TBA)", "1 acometida/viv. y local, 2/est. común", `${cab.TBA_coax[0]} cables`, "No aplicable", "18 acometidas"],
  ["Fibra óptica (FO)", "2 fibras/acometida; 1 acom./viv. y local, 2/est. común", `${cab.FO_fibras[0]} fibras`, `${cab.FO_fibras[2]} fibras`, "52 fibras (2 × 24 + 4)"],
], [1700, 2900, 1300, 1600, 1900], { aligns: [L, L, C, C, C] }));
s1.push(P(`**Elección entre CP y CPT.** La distancia medida sobre el trazado entre el RITU y el PAU más alejado (${far[0]}) es de ${f(far[1])} m. Como supera los 100 m, la red de telefonía se realiza con **cables de pares (CP)**, ya que la red de pares trenzados está limitada a 100 m por el canal de categoría 6. Los criterios de revisión de proyectos de la SETSI admiten pares trenzados por encima de 100 m como mejora técnica justificada; aquí se opta por la solución literal del reglamento. La red interior de usuario es, en cualquier caso, de pares trenzados categoría 6.`));
s1.push(caption("Tabla", "Reparto de necesidades por registro secundario y ramal."));
const rr = [];
for (const [ramal, dd] of Object.entries(ram)) {
  for (const [rs, t] of Object.entries(dd.per_rs)) rr.push([ramal, rs, rs === "RS3" ? "V05, V06, ZC2" : rs === "RS8" ? "LC1" : rs === "RS7" ? "V13" : rs === "RS1" ? "V01, V02" : rs === "RS2" ? "V03, V04" : rs === "RS4" ? "V07, V08" : rs === "RS5" ? "V09, V10" : "V11, V12", t[0], t[1], t[2], t[3]]);
  rr.push([`Total ${ramal}`, "", "", dd.total[0], dd.total[1], dd.total[2], dd.total[3]]);
}
rr.push(["RITU", "—", "ZC1", 2, 2, 4, 1]);
rr.push(["Total conjunto", "", "", 33, 18, 36, 15]);
s1.push(table(["Ramal", "Registro", "Sirve a", "Pares CP", "Acom. TBA", "Fibras FO", "Acom. RTV"], rr,
  [1500, 1100, 1900, 1100, 1100, 1100, 1200], { aligns: [L, C, L, C, C, C, C], boldRows: [3, 9, 11] }));

// ---------------------------------------------------------------- 1.2.1 RTV
s1.push(H3("1.2.1 Red de radiodifusión y televisión (RTV)"));
s1.push(P("**Captación.** En la cubierta de ZC1 se instala un mástil de 3 m con antena UHF (canales 21 a 48, tras el segundo dividendo digital, con filtro de rechazo LTE/5G), antena FM omnidireccional y antena DAB+. Se dejan los soportes y la canalización para dos antenas parabólicas (Hispasat 30° O y Astra 19,2° E): su montaje no es obligatorio, pero la red se dimensiona para distribuir la FI de satélite (950–2150 MHz). La orientación de la antena UHF se fijará hacia el centro emisor que dé servicio al emplazamiento cuando se conozca la dirección. El mástil se conecta a la toma de tierra del edificio y baja al RITU por la canalización de enlace superior (2 tubos ø40)."));
s1.push(P(`**Equipo de cabecera (zona superior del RITU).** Amplificador programable con filtros por canal para UHF, FM y DAB+, amplificador de FI de satélite con pendiente ajustable, mezclador UHF/FI y fuente de alimentación. A la salida, un derivador de 2 salidas (${rtv.derivadores.RITU.tap} dB) alimenta la estancia común ZC1 y un repartidor de 2 salidas separa los ramales Norte y Sur. Niveles de salida de diseño: ${S[0]} dBµV a 470 MHz y ${S[1]} dBµV a 694 MHz (ecualización de 2 dB), ${S[2]} dBµV a 950 MHz y ${S[3]} dBµV a 2150 MHz (pendiente de ${S[3] - S[2]} dB para compensar la mayor atenuación del cable en la parte alta de la FI).`));
s1.push(P("**Red de distribución.** Topología en árbol-rama con dos troncales de cable coaxial RG-11 de exterior por la canalización principal. En cada registro secundario se intercala un derivador de 2 salidas alojado en caja estanca IP55; las salidas libres y el final de cada troncal se cargan con 75 Ω."));
s1.push(P("**Red de dispersión e interior.** De cada derivador sale una acometida coaxial RG-6 por la canalización secundaria hasta el RTR, donde un distribuidor de 6 salidas actúa como PAU de RTV. De él parten, en estrella y por tubos ø20 independientes, 6 tomas RTV (una por estancia computable). LC1 y ZC1 reciben un distribuidor de 2 salidas; ZC2 (zona verde) no lleva servicio de RTV."));
s1.push(caption("Tabla", "Derivadores de la red RTV elegidos por cálculo."));
s1.push(table(["Ubicación", "Tipo", "Derivación (dB)", "Sirve a"],
  Object.entries(rtv.derivadores).map(([k, v]) => [k, v.tipo, v.tap, v.paus.join(", ")]),
  [1600, 3400, 1800, 2200], { aligns: [C, L, C, L] }));
s1.push(P(`**Cálculo de niveles.** Para cada PAU se calcula la pérdida entre la salida de cabecera y la toma más cercana y la más lejana de la vivienda: repartidor/derivador del RITU, troncal RG-11, inserción de los derivadores anteriores, derivación, acometida RG-6, distribuidor del PAU, cable interior y toma. Con los valores de la Tabla ${nTab + 2}, los niveles en toma quedan entre ${f(minT2)} y ${f(maxT2)} dBµV en TDT (límites 47–70 dBµV) y entre ${f(minS)} y ${f(maxS)} dBµV en FI de satélite (límites 47–77 dBµV). El margen mínimo frente a los límites es de ${f(rtv.margen)} dB y corresponde a V13 en la parte alta de la FI, el punto más alejado del ramal Sur.`));
s1.push(caption("Tabla", "Niveles en la toma más desfavorable de cada PAU (dBµV)."));
s1.push(table(["PAU", "Registro", "Acometida (m)", "470 MHz", "694 MHz", "950 MHz", "2150 MHz"],
  peor.map((r) => [r[0], r[1], f(r[3]), f(r[5]), f(r[6]), f(r[7]), f(r[8])]),
  [1100, 1200, 1500, 1300, 1300, 1300, 1300], { aligns: [C, C, C, C, C, C, C] }));
const t = rtv.tablas;
s1.push(caption("Tabla", "Hipótesis de cálculo: valores típicos de catálogo (dB) a 470 / 694 / 950 / 2150 MHz."));
const hypN = nTab;
s1.push(table(["Elemento", "470", "694", "950", "2150"], [
  ["Cable RG-11 (dB/100 m)", ...t.RG11.map((v) => f(v))],
  ["Cable RG-6 (dB/100 m)", ...t.RG6.map((v) => f(v))],
  ["Repartidor 2 salidas", ...t.REP2.map((v) => f(v))],
  ["Derivador 2 s. (inserción)", ...t.D2.map((v) => f(v))],
  ["Distribuidor 6 salidas (PAU)", ...t.DIST6.map((v) => f(v))],
  ["Distribuidor 2 salidas (PAU)", ...t.DIST2.map((v) => f(v))],
  ["Toma BAT", ...t.TOMA.map((v) => f(v))],
], [3800, 1300, 1300, 1300, 1300], { aligns: [L, C, C, C, C] }));
s1.push(P("Estos valores deben sustituirse por los de las hojas de características del fabricante elegido; la hoja de cálculo adjunta (pestaña «Niveles RTV») recalcula los niveles al cambiar la salida de cabecera."));

// ---------------------------------------------------------------- 1.2.2 CP
s1.push(H3("1.2.2 Red de cables de pares (CP)"));
s1.push(P("**Punto de interconexión (RITU).** En la zona inferior del RITU se reserva espacio para las regletas de entrada de los operadores y se instalan las regletas de salida: 6 regletas de 10 pares (60 posiciones) para los 52 pares instalados."));
s1.push(P(`**Red de distribución.** Un cable multipar de 25 pares de uso exterior por cada ramal: Norte, ${ram.Norte.total[0]} pares en uso (reserva del ${Math.round((25 - ram.Norte.total[0]) / ram.Norte.total[0] * 100)} %); Sur, ${ram.Sur.total[0]} pares en uso (reserva del ${Math.round((25 - ram.Sur.total[0]) / ram.Sur.total[0] * 100)} %). En total, 52 pares para 33 necesarios: se cumple la reserva mínima del 20 % (40 pares). ZC1 se conecta desde el RITU con una acometida de 2 pares.`));
s1.push(P("**Puntos de distribución y red de dispersión.** En cada registro secundario se instala una caja de segregación estanca IP55 con regletas de conexión por desplazamiento de aislante. Desde ella parten las acometidas de 2 pares de uso exterior hasta el punto de terminación de red (PTR) de cada RTR: 2 pares por vivienda, 3 para LC1 (dos cables de acometida) y 2 para cada estancia común. La asignación de pares por registro figura en el esquema 2.7."));
s1.push(P(`**Red interior de usuario.** En el RTR, el PTR se conecta a un multiplexor pasivo del que parten cables U/UTP categoría 6 en estrella hasta 8 bases de acceso terminal RJ45 por vivienda: una en cada estancia computable y una adicional en cada estancia principal (${tp.CPT[0]} BAT por vivienda).`));

// ---------------------------------------------------------------- 1.2.3 CC
s1.push(H3("1.2.3 Red de cables coaxiales (CC) para servicios TBA"));
s1.push(P("**Punto de interconexión (RITU).** Espacio y conectores tipo F para el operador de cable; un distribuidor de 4 salidas (5–1000 MHz, con camino de retorno) alimenta los dos troncales y las dos acometidas de ZC1."));
s1.push(P("**Red de distribución.** Árbol-rama con dos troncales coaxiales RG-11 de exterior (Norte y Sur) por la canalización principal, y derivadores estancos en los registros secundarios: de 2 salidas en RS1, RS2 y RS4–RS8, y de 4 salidas en RS3 (V05, V06 y dos acometidas de ZC2). Las salidas libres y los finales de troncal se cargan con 75 Ω."));
s1.push(P(`**Red de dispersión e interior.** Una acometida RG-6 por PAU (dos por estancia común): 18 acometidas en total, como resulta de la plantilla (sin reserva). En el RTR, el PAU coaxial alimenta un distribuidor de 2 salidas del que parten las ${tp.TBA[0]} tomas TBA de la vivienda, situadas en el salón-comedor y el dormitorio 1.`));

// ---------------------------------------------------------------- 1.2.4 FO
s1.push(H3("1.2.4 Red de fibra óptica (FO)"));
s1.push(P("**Punto de interconexión (RITU).** Repartidor óptico con panel de entrada para los operadores y panel de salida de 64 conectores SC/APC, de los que se equipan 52."));
s1.push(P(`**Red de distribución.** Un cable de 24 fibras monomodo G.652.D de uso exterior por ramal: Norte, ${ram.Norte.total[2]} fibras en uso; Sur, ${ram.Sur.total[2]} fibras en uso. ZC1 se conecta desde el RITU con un cable de 4 fibras. En total, 52 fibras instaladas para 36 necesarias: se cumplen las 44 fibras que exige la reserva del 20 %.`));
s1.push(P("**Red de dispersión.** En cada registro secundario, una caja de segregación óptica estanca IP55 con empalmes por fusión. De ella parte una acometida de 2 fibras G.657.A2 (resistente a curvaturas) por PAU hasta la roseta óptica del RTR, con dos conectores SC/APC; las estancias comunes reciben dos acometidas. La fibra termina en el RTR: la red interior de la vivienda se resuelve con pares trenzados y coaxial."));
s1.push(P(`**Balance óptico.** Para el PAU más alejado (${far[0]}, ${f(fo.longitud_m, 0)} m de fibra): atenuación de la fibra a 0,40 dB/km, 3 empalmes por fusión de 0,10 dB y 2 conectores SC/APC de 0,50 dB, que suman unos ${f(fo.atenuacion_total, 2)} dB, por debajo del límite de ${f(fo.limite, 2)} dB que se toma como referencia para la red de la ICT.`));

// ---------------------------------------------------------------- 1.2.5 Canalización
s1.push(H3("1.2.5 Canalización y recintos"));
s1.push(P("La canalización de la ICT es subterránea en todo su recorrido exterior y empotrada en el interior de las edificaciones. Los tubos son de PVC o polietileno, con hilo guía de acero galvanizado de 2 mm o cuerda plástica de 5 mm que sobresale 200 mm de cada extremo. A continuación se describe cada elemento, en el orden en que lo recorren las señales."));
const elems = [
  ["Arqueta de entrada (AE)", `Arqueta de 400 × 400 × 600 mm (hasta 20 PAU) con tapa, en la acera del vial público frente a ZC1. Es el punto de unión con las redes de los operadores.`],
  ["Canalización externa", `4 tubos ø63 mm (de 5 a 20 PAU): 1 para pares, 1 para coaxial TBA, 1 para fibra y 1 de reserva. Une la AE con el punto de entrada general en el límite del conjunto (${f(d.L_externa)} m).`],
  ["Punto de entrada general y registro de enlace (RE)", `Pasamuros en el límite de la parcela de ZC1 y registro de enlace (arqueta de 450 × 450 × 150 mm) desde el que continúa la canalización hacia el RITU.`],
  ["Canalización de enlace inferior", `Mismos 4 tubos ø63 mm, desde el límite hasta el RITU pasando por el RE (${f(d.L_enlace)} m).`],
  ["Canalización de enlace superior", `2 tubos ø40 mm desde el mástil de la cubierta de ZC1 hasta la parte superior del RITU (${f(d.L_enlace_sup)} m).`],
  ["RITU", `Armario de 2000 × 1500 × 500 mm (alto × ancho × fondo) en el interior de ZC1, contra el muro norte. Zona superior para la cabecera de RTV y zona inferior para los operadores. Dispone de cuadro de protección, alumbrado normal y de emergencia, 2 bases de enchufe, ventilación y anillo de tierra (detalle en el esquema 2.10).`],
  ["Canalización principal", `6 tubos ø50 mm (de 11 a 20 PAU): RTV, pares, coaxial TBA, fibra y 2 de reserva. Va en zanja bajo las aceras, en prisma de hormigón, con dos ramales desde el registro de cambio de dirección RCD1 (${f(d.L_principal_total)} m de zanja). Cruza el vial interior entre RCD1 y RS8.`],
  ["Registro de cambio de dirección (RCD1) y registros secundarios (RS1–RS8)", "Arquetas de 400 × 400 × 600 mm con tapa, en la acera (zona común), a menos de 50 m entre sí. Alojan los derivadores RTV y TBA y las cajas de segregación de pares y fibra, todos en caja estanca."],
  ["Canalización secundaria", `4 tubos ø25 mm por PAU (RTV, pares, coaxial TBA y fibra), desde el RS hasta el RTR, enterrada en la franja delantera de la parcela y empotrada desde la fachada (${f(d.L_secundaria_total)} m en total).`],
  ["Registro de terminación de red (RTR)", "Caja de 500 × 600 × 80 mm empotrada en el vestíbulo de planta baja, con su centro a 1,80 m del suelo. Aloja los PAU de todos los servicios y dos bases de enchufe (esquema 2.11). LC1 y ZC1 llevan un RTR equivalente; ZC2, un armario exterior estanco IP55."],
  ["Canalización interior de usuario", `Tubos ø20 mm empotrados, en estrella desde el RTR, uno por registro de toma e independientes por servicio: 17 tubos y ${f(d.tubo20_vivienda)} m por vivienda. Los 8 tubos de planta primera suben por el forjado junto al RTR.`],
  ["Registros de toma", `Cajas universales de 64 × 64 × 42 mm empotradas a 0,30 m del suelo: ${tp.RTV[0]} RTV, ${tp.CPT[0]} RJ45, ${tp.TBA[0]} TBA y 1 registro configurable junto al RTR (17 por vivienda).`],
];
s1.push(caption("Tabla", "Elementos de la canalización y recintos de la ICT."));
s1.push(table(["Elemento", "Descripción y dimensionado"], elems, [2600, 6400]));

// ============================================================= Sección 2 (apaisada): planos
const s2 = [];
s1.push(new Paragraph({ children: [new PageBreak()] }));
s1.push(H1("2. Planos y esquemas"));
s1.push(P("Los planos 2.1, 2.2 y 2.3 se elaboraron en la Sesión 1. Los siguientes se dibujan sobre ellos, siguiendo la simbología y la gama de colores de clase: rojo para la canalización principal o red de distribución, amarillo para la canalización secundaria o red de dispersión, rosa para los RTR y blanco para las tomas. En las redes interiores se usa además un color por servicio (azul RTV, verde pares, naranja TBA, violeta fibra)."));
const planos = [
  ["2.4", "ICT_06_Canalizacion_Recintos_General.png", "Plano 2.4 a): canalización y recintos de la ICT sobre el plano general 2.2 (ICT-06)."],
  ["2.4", "ICT_07_Canalizacion_Recintos_Detalle.png", "Plano 2.4 b): detalle de canalización y recintos en LC1, ZC1 y ZC2 (ICT-07)."],
  ["2.5", "ICT_08_Red_Interior_PB.png", "Plano 2.5 a): red interior de usuario, vivienda tipo, planta baja, sobre el plano 2.3 (ICT-08)."],
  ["2.5", "ICT_09_Red_Interior_P1.png", "Plano 2.5 b): red interior de usuario, vivienda tipo, planta primera, sobre el plano 2.3 (ICT-09)."],
  ["2.6", "ICT_10_Esquema_RTV.png", "Esquema 2.6: red de radiodifusión y televisión (ICT-10)."],
  ["2.7", "ICT_11_Esquema_CP.png", "Esquema 2.7: red de cables de pares (ICT-11)."],
  ["2.8", "ICT_12_Esquema_CC_TBA.png", "Esquema 2.8: red de cables coaxiales para TBA (ICT-12)."],
  ["2.9", "ICT_13_Esquema_FO.png", "Esquema 2.9: red de fibra óptica (ICT-13)."],
  ["2.10", "ICT_14_Esquema_RITU.png", "Esquema 2.10: recinto de instalaciones de telecomunicación único, RITU (ICT-14)."],
  ["2.11", "ICT_15_Esquema_RTR.png", "Esquema 2.11: registro de terminación de red, RTR (ICT-15)."],
];
const titulos = { "2.4": "2.4 Esquema de canalización y recintos en el plano 2.2", "2.5": "2.5 Esquema de la red interior de usuario en el plano 2.3",
  "2.6": "2.6 Esquema de la red RTV", "2.7": "2.7 Esquema de la red de pares (CP)", "2.8": "2.8 Esquema de la red CC",
  "2.9": "2.9 Esquema de la red FO", "2.10": "2.10 Esquema del RITU", "2.11": "2.11 Esquema del RTR" };
let last = "";
planos.forEach(([k, file, txt], i) => {
  if (i > 0) s2.push(new Paragraph({ children: [new PageBreak()] }));
  s2.push(k !== last ? H2(titulos[k]) : new Paragraph({ heading: HeadingLevel.HEADING_2,
    children: [new TextRun(titulos[k] + " (continuación)")] }));
  last = k;
  s2.push(...figure(file, txt));
});

// ============================================================= Sección 3: pliego de condiciones
const s3 = [];
s3.push(H1("3. Pliego de condiciones"));
s3.push(P(`Especificaciones técnicas mínimas que deben cumplir los materiales. Al elegir cada producto, se comprobará en su hoja de catálogo que alcanza estos valores y se adjuntará la hoja a este pliego. Los valores de atenuación y pérdidas usados en el cálculo (Tabla ${hypN}) son también requisitos máximos para los productos elegidos.`));
s3.push(H2("3.1 Canalizaciones, recintos y registros"));
s3.push(caption("Tabla", "Especificaciones de canalizaciones, recintos y registros."));
s3.push(table(["Elemento", "Especificación mínima", "Norma de referencia"], [
  ["Tubos enterrados ø63, ø50, ø40 y ø25", "PVC o PE de pared interior lisa, resistencia a la compresión ≥ 450 N y al impacto normal, en prisma de hormigón; hilo guía", "UNE-EN 61386-24"],
  ["Tubo interior ø20", "Corrugado curvable para empotrar, no propagador de la llama, compresión ≥ 320 N; hilo guía", "UNE-EN 61386-22"],
  ["Arquetas AE, RCD y RS", "Hormigón o polímero, 400 × 400 × 600 mm, con tapa clase B125 en acera, cierre de seguridad y drenaje", "UNE 133100-2; UNE-EN 124"],
  ["Registro de enlace", "Arqueta de 450 × 450 × 150 mm con tapa", "Orden ITC/1644/2011"],
  ["RITU", "Armario metálico de 2000 × 1500 × 500 mm con puerta y cerradura, ventilación, bandejas, alumbrado ≥ 300 lx y de emergencia, cuadro de protección (IGA 25 A, ID 25 A/30 mA, 3 PIA 16 A), 2 bases 16 A y anillo de tierra de Cu de 25 mm²", "Orden ITC/1644/2011; REBT"],
  ["RTR", "Caja de 500 × 600 × 80 mm empotrable con tapa, separadores entre servicios y 2 bases de enchufe 2P+T de 16 A", "Orden ITC/1644/2011"],
  ["Armario exterior ZC2", "Envolvente estanca IP55 / IK10 con peana y cerradura", "UNE-EN 60529; UNE-EN 62262"],
  ["Registros de toma", "Caja universal de 64 × 64 × 42 mm empotrable", "UNE-EN 60670-1"],
], [2300, 4900, 1800]));
s3.push(H2("3.2 Red de radiodifusión y televisión"));
s3.push(caption("Tabla", "Especificaciones de la red RTV."));
s3.push(table(["Elemento", "Especificación mínima", "Norma de referencia"], [
  ["Mástil", "Acero galvanizado de 3 m con garras y anclajes; conexión a tierra; soporta las cargas de viento del conjunto de antenas", "UNE-EN 50083-1"],
  ["Antena UHF", "Canales 21–48, ganancia ≥ 12 dBi, filtro LTE/5G integrado", "UNE-EN 50083"],
  ["Antenas FM y DAB+", "FM 87,5–108 MHz omnidireccional; DAB+ banda III", "UNE-EN 50083"],
  ["Amplificador programable", "Filtros por canal UHF + entradas FM/DAB, salida ajustable ≥ 110 dBµV, figura de ruido ≤ 9 dB, fuente incluida", "UNE-EN 50083-2"],
  ["Amplificador FI-SAT", "950–2150 MHz, salida ≥ 118 dBµV, pendiente ajustable ≥ 15 dB", "UNE-EN 50083-2"],
  ["Repartidores y derivadores", "5–2400 MHz, blindados (clase A), conectores F; derivaciones de 10/15/30 dB; pérdidas ≤ las de la Tabla " + hypN, "UNE-EN 50083-4"],
  ["Cable RG-11 (troncal)", "75 Ω, conductor de Cu, doble apantallamiento, cubierta de PE para exterior; atenuación ≤ 16 dB/100 m a 2150 MHz", "UNE-EN 50117"],
  ["Cable RG-6", "75 Ω, conductor de Cu, lámina + malla; atenuación ≤ 25 dB/100 m a 2150 MHz", "UNE-EN 50117"],
  ["Distribuidores PAU y tomas", "5–2400 MHz, 75 Ω; toma con salidas R-TV-SAT", "UNE-EN 50083-4"],
], [2300, 4900, 1800]));
s3.push(H2("3.3 Redes de pares, coaxial TBA y fibra óptica"));
s3.push(caption("Tabla", "Especificaciones de las redes de telecomunicaciones de acceso fijo."));
s3.push(table(["Elemento", "Especificación mínima", "Norma de referencia"], [
  ["Cable multipar 25 pares", "Conductores de Cu de 0,51 mm, cubierta de PE con barrera contra la humedad, apto para canalización subterránea", "Orden ITC/1644/2011"],
  ["Acometida de 2 pares", "Cable de 2 pares de Cu de 0,51 mm para exterior", "Orden ITC/1644/2011"],
  ["Regletas y cajas de segregación", "Regletas de 10 pares con conexión por desplazamiento de aislante; cajas de segregación estancas IP55 para arqueta", "UNE-EN 60529"],
  ["PTR y multiplexor pasivo", "PTR con conector de prueba; multiplexor de 8 salidas RJ45 cat. 6", "Orden ITC/1644/2011"],
  ["Cable U/UTP cat. 6 y BAT RJ45", "4 pares, 100 Ω, categoría 6; BAT RJ45 cat. 6 cableada según T568B; reacción al fuego según la Orden actualizada (CPR)", "UNE-EN 50288-6-1; Reglamento (UE) 305/2011"],
  ["Coaxial TBA y derivadores", "RG-11/RG-6 de 75 Ω; derivadores 5–1000 MHz con camino de retorno 5–65 MHz, estancos en arqueta", "UNE-EN 50117; UNE-EN 50083-4"],
  ["Cable de 24 fibras", "Monomodo G.652.D, dieléctrico, protección antihumedad, para exterior; atenuación ≤ 0,40 dB/km a 1310 nm", "ITU-T G.652"],
  ["Acometida de 2 fibras", "Monomodo G.657.A2 (radio de curvatura reducido), para exterior", "ITU-T G.657"],
  ["Repartidor, rosetas y conectores", "Conectores SC/APC con pérdida de inserción ≤ 0,50 dB; empalmes por fusión ≤ 0,10 dB; cajas de segregación IP55", "UNE-EN 61753; UNE-EN 61755"],
], [2300, 4900, 1800]));
s3.push(H2("3.4 Condiciones de ejecución"));
s3.push(B("Zanjas a 0,45 m de profundidad mínima bajo acera y prisma de hormigón en el cruce del vial interior; cinta de señalización sobre los tubos."));
s3.push(B("Los tubos de reserva quedan con hilo guía y tapones en ambos extremos. No se comparte ningún tubo con otras instalaciones."));
s3.push(B("Las cajas estancas de las arquetas se fijan por encima del fondo para evitar la inmersión, y los cables dejan coca de reserva en cada registro."));
s3.push(B("Al terminar se miden los niveles RTV en tomas, la continuidad y el aislamiento de los pares, la certificación de categoría 6 de la red interior y la atenuación óptica, y se emite el protocolo de pruebas y el boletín de instalación."));

// ============================================================= Sección 4: presupuesto
const s4 = [];
s4.push(H1("4. Presupuesto"));
s4.push(P("Las mediciones se obtienen del trazado de los planos (longitud de cable = recorrido × 1,10 + coca en los extremos). Los precios unitarios son **orientativos** (material e instalación, sin IVA), estimados para este ejercicio académico; deben sustituirse por los de la base de precios o los catálogos que indique el profesor. La hoja de cálculo adjunta (pestaña «Presupuesto») recalcula los importes al cambiar cualquier precio o medición."));
const chapters = {};
med.items.forEach((it) => { (chapters[it[0]] = chapters[it[0]] || []).push(it); });
let pem = 0;
const resumen = [];
for (const [cap, items] of Object.entries(chapters)) {
  s4.push(caption("Tabla", `Presupuesto parcial: ${cap.replace(/^\d+\. /, "")}.`));
  let sub = 0;
  const rows = items.map((it) => { const imp = it[4] * it[5]; sub += imp;
    return [it[1], it[2], it[3], f(it[4], it[3] === "m" ? 1 : 0), eur(it[5]), eur(imp)]; });
  rows.push(["", `Subtotal ${cap}`, "", "", "", eur(sub)]);
  s4.push(table(["Cód.", "Descripción", "Ud.", "Medición", "Precio", "Importe"], rows,
    [650, 4550, 500, 1000, 1100, 1200], { aligns: [C, L, C, R, R, R], boldLast: true }));
  pem += sub;
  resumen.push([cap, eur(sub)]);
}
const gg = pem * 0.13, bi = pem * 0.06, pec = pem + gg + bi, iva = pec * 0.21;
resumen.push(["Presupuesto de ejecución material (PEM)", eur(pem)]);
resumen.push(["Gastos generales (13 % del PEM)", eur(gg)]);
resumen.push(["Beneficio industrial (6 % del PEM)", eur(bi)]);
resumen.push(["Presupuesto de ejecución por contrata (PEC)", eur(pec)]);
resumen.push(["IVA (21 % del PEC)", eur(iva)]);
resumen.push(["PRESUPUESTO TOTAL", eur(pec + iva)]);
s4.push(caption("Tabla", "Resumen del presupuesto."));
s4.push(table(["Capítulo / concepto", "Importe"], resumen, [6800, 2200],
  { aligns: [L, R], boldRows: [6, 9, 11] }));
s4.push(P(`El presupuesto total asciende a **${eur(pec + iva)}** (IVA incluido). La partida de mayor peso es la canalización principal (obra civil bajo acera), que representa en torno a un tercio del PEM.`));

s4.push(H1("Bibliografía"));
const bib = [
  "ESPAÑA. Real Decreto 346/2011, de 11 de marzo, por el que se aprueba el Reglamento regulador de las infraestructuras comunes de telecomunicaciones para el acceso a los servicios de telecomunicación en el interior de las edificaciones. Boletín Oficial del Estado, 1 de abril de 2011, núm. 78. Disponible en: https://www.boe.es/buscar/act.php?id=BOE-A-2011-5834",
  "ESPAÑA. Orden ITC/1644/2011, de 10 de junio, por la que se desarrolla el Reglamento regulador de las infraestructuras comunes de telecomunicaciones. Boletín Oficial del Estado, 16 de junio de 2011, núm. 143 (texto consolidado).",
  "COLEGIO OFICIAL DE INGENIEROS DE TELECOMUNICACIÓN. Proyecto-guía de ICT según RD 346/2011 y Orden ITC/1644/2011. Madrid: COIT, 2019. Disponible en: https://www.coit.es/system/files/link_group/20191024_documento_proyectoguiaict_dtcoit_v10.pdf",
  "MINISTERIO DE ASUNTOS ECONÓMICOS Y TRANSFORMACIÓN DIGITAL. Lista de parámetros técnicos para verificación de proyectos ICT (Anexo II, Orden ITC/1644/2011). Disponible en: https://avance.digital.gob.es/Infraestructuras/Documents/anexo-2-lista-parametros-tecnicos-verificacion-proyectos-infraestructuras-comunes-telecomunicaciones.pdf",
  "SETSI. Criterios de revisión de proyectos de ICT de la normativa 2011. Disponible en: https://www.telecos.zone/media/attachments/circulares/CRITERIOS%20SETSI%20DE%20REVISION%20DE%20PROY.%20ICT%20NORMATIVA%202011.pdf",
  "UNIVERSIDAD DE HUELVA. Diseño de Infraestructura Común de Telecomunicaciones: apuntes de clase y plantilla «Cálculo de cables FO, CP o CPT, CC, TBA». Huelva: E.T.S. de Ingeniería, curso 2026-2027.",
];
bib.forEach((b, i) => s4.push(new Paragraph({ spacing: { line: 276, before: 160 }, indent: { left: 567, hanging: 567 },
  children: [new TextRun(`[${i + 1}] `), new TextRun(b)] })));

// ============================================================= documento
const margin = 1417;   // 2,5 cm
const header = new Header({ children: [new Paragraph({ alignment: AlignmentType.RIGHT,
  border: { bottom: { style: BorderStyle.SINGLE, size: 4, color: "8C8C8C", space: 4 } },
  children: [new TextRun({ text: "Proyecto ICT · Conjunto de 13 viviendas unifamiliares · Sesión 2", size: 16, color: "595959" })] })] });
const footer = new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER,
  children: [new TextRun({ children: ["Página ", PageNumber.CURRENT, " de ", PageNumber.TOTAL_PAGES], size: 18 })] })] });
const portrait = { page: { size: { width: 11906, height: 16838 }, margin: { top: margin, right: margin, bottom: margin, left: margin, header: 708, footer: 708 } } };
const landscape = { page: { size: { width: 11906, height: 16838, orientation: PageOrientation.LANDSCAPE }, margin: { top: margin, right: margin, bottom: margin, left: margin, header: 708, footer: 708 } } };

const doc = new Document({
  creator: "Santiago", title: "Proyecto ICT - Sesión 2", features: { updateFields: true },
  styles: {
    default: { document: { run: { font: FONT, size: 22 } } },
    paragraphStyles: [
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: FONT, size: 32, bold: true, color: "1F3864" }, paragraph: { spacing: { before: 360, after: 120 }, keepNext: true, outlineLevel: 0 } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: FONT, size: 28, bold: true, color: "1F3864" }, paragraph: { spacing: { before: 300, after: 100 }, keepNext: true, outlineLevel: 1 } },
      { id: "Heading3", name: "Heading 3", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: FONT, size: 24, bold: true, color: "2F5496" }, paragraph: { spacing: { before: 280, after: 80 }, keepNext: true, outlineLevel: 2 } },
    ],
  },
  numbering: { config: [{ reference: "vinetas", levels: [
    { level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 567, hanging: 283 } } } },
    { level: 1, format: LevelFormat.BULLET, text: "–", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 1134, hanging: 283 } } } }] }] },
  sections: [
    { properties: portrait, headers: { default: header }, footers: { default: footer }, children: s1 },
    { properties: landscape, headers: { default: header }, footers: { default: footer }, children: s2 },
    { properties: portrait, headers: { default: header }, footers: { default: footer }, children: [...s3, new Paragraph({ children: [new PageBreak()] }), ...s4] },
  ],
});
Packer.toBuffer(doc).then((buf) => { fs.writeFileSync(DOCX, buf); console.log("OK", DOCX, "tablas", nTab, "figuras", nFig); });
