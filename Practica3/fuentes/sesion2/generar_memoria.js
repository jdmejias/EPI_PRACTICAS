// Memoria técnica del Proyecto ICT (Rev. 3) en Word, a partir de diseno_ict.json y de las láminas PNG.
// Uso: node generar_memoria.js <diseno_ict.json> <salida.docx> <carpeta_png_planos>
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, ImageRun, Header, Footer,
  AlignmentType, PageOrientation, LevelFormat, HeadingLevel, BorderStyle, WidthType, ShadingType,
  PageNumber, TableOfContents, PageBreak, TabStopType,
} = require("docx");

const JSONF = process.argv[2] || "../../Calculos/diseno_ict.json";
const DOCX = process.argv[3] || "../../Memoria/Memoria_Tecnica_ICT.docx";
const d = JSON.parse(fs.readFileSync(JSONF, "utf8"));
const PNG = process.argv[4] || "../../Planos/previsualizacion_png";
const PNG1 = PNG;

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
const capList = [];   // [tipo, número, texto] para los índices de figuras y tablas
const caption = (kind, text) => {
  const n = kind === "Tabla" ? ++nTab : ++nFig;
  capList.push([kind, n, text]);
  return new Paragraph({
    alignment: AlignmentType.CENTER, spacing: { before: kind === "Tabla" ? 340 : 80, after: 80 }, keepNext: kind === "Tabla",
    children: [new TextRun({ text: `${kind} ${n}. `, bold: true, size: 20 }), new TextRun({ text, italics: true, size: 20 })],
  });
};
// páginas de los pies (segunda pasada): JSON {"Figura 1": 14, ...} calculado sobre el PDF de la primera pasada
const PAGES = process.argv[5] && fs.existsSync(process.argv[5]) ? JSON.parse(fs.readFileSync(process.argv[5], "utf8")) : {};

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
  const img = fs.readFileSync(fs.existsSync(path.join(PNG, file)) ? path.join(PNG, file) : path.join(PNG1, file));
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
const minFM = Math.min(...allRows.map((r) => r[9])), maxFM = Math.max(...allRows.map((r) => r[9]));
const minDAB = Math.min(...allRows.map((r) => r[10])), maxDAB = Math.max(...allRows.map((r) => r[10]));
const minT2 = Math.min(...allRows.map((r) => Math.min(r[5], r[6]))), maxT2 = Math.max(...allRows.map((r) => Math.max(r[5], r[6])));
const tp = d.tomas_por_servicio;
const cp = d.comprobaciones;
const ai = d.arquetas_intermedias;
const nAI = Object.keys(ai).length;
const rp = d.registros_paso;
const nRPA = Object.values(rp).filter((v) => v.tipo.includes("tipo A")).length;
const nRPB = Object.values(rp).filter((v) => v.tipo.includes("Arqueta")).length;
const conex = d.L_conexion.RS1;
const worstRow = peor.reduce((a, r) => {
  const m = Math.min(r[5] - 47, r[6] - 47, 70 - r[5], 70 - r[6], r[7] - 47, r[8] - 47, 77 - r[7], 77 - r[8]);
  return (!a || m < a.m) ? { r, m } : a;
}, null);

const INTRO_1 = "Esta memoria describe la infraestructura común de telecomunicaciones (ICT) de un conjunto residencial de 13 viviendas unifamiliares, un local comercial (LC1) y dos estancias comunes: ZC1, **salón social comunitario** que aloja el RITU, y ZC2, **gimnasio comunitario con jardín**. El proyecto se ajusta al Real Decreto 346/2011 y a la Orden ITC/1644/2011, y aplica el material de la asignatura: resumen del Tema 3, plantillas de cálculo de cables y tomas, símbolos de tomas, ejemplos de planos e instrucciones de CAST60.";
const INTRO_2 = "Todas las longitudes proceden del trazado dibujado sobre los planos 2.1 a 2.3 (cotas en metros). El documento recoge los datos de partida, los elementos y los cálculos de cada red (RTV duplicada, cables de pares, cable coaxial TBA y fibra óptica), los planos y esquemas, el pliego de condiciones y el presupuesto. El apartado 1.2.6 resume las comprobaciones normativas que determinan la solución adoptada. La revisión 3 incorpora la segunda revisión del profesor: como máximo dos usuarios por punto de distribución, un punto propio para ZC2, el local agrupado con una vivienda, dos registros físicos por punto (arqueta enterrada y registro superior), la justificación de los repartidores del RITU y el criterio de los 30 pares de la red de cables de pares.";

// C2 · cabecera RTV: ganancia, relación C/N e intermodulación (hipótesis de diseño)
const L_MIX = 4, F_AMP = 9, CI_REF = 35, CN_SAT = 14;
const nth = (bw) => 10 * Math.log10(1.380649e-23 * 290 * bw * 1e6 * 75) + 120;   // ruido térmico en 75 Ω (dBµV)
const CAB = [
  ["TDT 470 MHz (canal 21)", 5, rtv.S[0], 60, 7.61, 110, 25, 30],
  ["TDT 694 MHz (canal 48)", 6, rtv.S[1], 58, 7.61, 110, 25, 30],
  ["FI-SAT 950 MHz", 7, rtv.S[2], 75, 36, 125, 11, 18],
  ["FI-SAT 2150 MHz", 8, rtv.S[3], 72, 36, 125, 11, 18],
  ["FM 100 MHz", 9, rtv.S_lo[0], 55, 0.2, 110, 38, null],
  ["DAB 200 MHz", 10, rtv.S_lo[1], 45, 1.536, 110, 18, 30],
].map(([banda, col, s, sin, bw, smax, cnMin, ciMin]) => {
  const out = s + L_MIX, G = out - sin;
  const A = s - Math.min(...rtv.filas.map((r) => r[col])) + L_MIX;      // red pasiva hasta la peor toma
  const F = 10 * Math.log10(10 ** (F_AMP / 10) + (10 ** (A / 10) - 1) / 10 ** (G / 10));
  let cn = sin - nth(bw) - F;
  if (banda.startsWith("FI-SAT")) cn = -10 * Math.log10(10 ** (-CN_SAT / 10) + 10 ** (-cn / 10));
  return { banda, sin, out, G, cn, cnMin, ci: CI_REF + 2 * (smax - out), ciMin };
});
const CAB_TXT_1 = "**Ganancia, relación C/N e intermodulación de la cabecera.** Además del nivel en toma, el anexo I 4.5 exige una relación portadora/ruido (C/N) mínima de 25 dB en TDT, 11 dB en FI de satélite (QPSK), 38 dB en FM y 18 dB en DAB, y una relación de intermodulación (C/I) mínima de 30 dB en TDT y DAB y de 18 dB en satélite. Se calculan con estas hipótesis de diseño, que se confirmarán con la medida de campo y el catálogo elegido: nivel de entrada a los amplificadores de 60 y 58 dBµV en TDT (canales 21 y 48), 55 dBµV en FM, 45 dBµV en DAB y 75 y 72 dBµV en FI de satélite (950 y 2150 MHz); figura de ruido de 9 dB; pérdida del mezclador de 4 dB, que compensa el amplificador; nivel máximo de salida de 110 dBµV en los monocanales y de 125 dBµV en FI para C/I = 35 dB; y C/N del enlace de satélite de 14 dB con parábola de 80 cm.";
const CAB_TXT_2 = () => `La ganancia es la salida del amplificador menos su entrada. La C/N parte del ruido térmico en 75 Ω (${f(nth(7.61))} dBµV en 7,61 MHz) y de la figura de ruido del conjunto amplificador y red pasiva hasta la peor toma, por la fórmula de Friis (F = F amp + (L − 1) / G); en satélite se combina además con la C/N del enlace. La C/I mejora 2 dB por cada dB que la salida queda por debajo del nivel máximo. Todas las bandas cumplen; el margen más ajustado es el de satélite (${f(Math.min(...CAB.filter((c) => c.banda.startsWith("FI")).map((c) => c.cn - c.cnMin)))} dB), que depende de la parábola y no de la red de distribución. Con la pendiente de la FI, la ganancia del amplificador de satélite pasa de ${f(CAB[2].G, 0)} a ${f(CAB[3].G, 0)} dB entre 950 y 2150 MHz.`;

const s1 = [];   // sección 1 (vertical): memoria técnica
s1.push(new Paragraph({ alignment: AlignmentType.LEFT, spacing: { before: 0, after: 120 },
  children: [new TextRun({ text: "Proyecto ICT · Conjunto residencial de 13 viviendas unifamiliares", bold: true, size: 32 })] }));
s1.push(new Paragraph({ spacing: { before: 0, after: 240 },
  children: [new TextRun({ text: "Memoria técnica (Rev. 3, 09/12/2026): datos, elementos de la ICT, cálculos, planos y esquemas, pliego de condiciones y presupuesto", size: 24, color: "404040" })] }));
s1.push(P(INTRO_1));
s1.push(P(INTRO_2));
s1.push(new TableOfContents("Índice de contenidos", { hyperlink: true, headingStyleRange: "1-3" }));
s1.push(new Paragraph({ children: [new PageBreak()] }));

s1.push(H1("1. Memoria técnica"));
s1.push(H2("1.1 Datos de la edificación"));
s1.push(P("La Tabla 1 recoge los datos de la edificación necesarios para el dimensionado de la ICT. La dirección del emplazamiento no figura en el enunciado; solo afecta a la orientación de la antena UHF."));
s1.push(caption("Tabla", "Datos de partida para el dimensionado de la ICT."));
s1.push(table(["Concepto", "Valor"], [
  ["Tipo de edificación", "Conjunto de 13 viviendas unifamiliares aisladas (V01–V13)"],
  ["Plantas por vivienda", "2 (planta baja + planta primera), 176 m² construidos"],
  ["Estancias computables por vivienda", "6: salón-comedor, cocina, dormitorios 1 a 4 (excluidos baños, distribuidores y escalera)"],
  ["Estancias principales", "Salón-comedor y dormitorio 1"],
  ["Locales comerciales", "1 (LC1, 160 m² construidos, sin distribución interior)"],
  ["Estancias comunes", "2: ZC1 salón social comunitario (96 m², aloja el RITU) y ZC2 gimnasio comunitario (48 m²) con jardín de 204 m²"],
  ["Número de PAU", `${d.datos.N_PAU} de usuario (13 viviendas + LC1), dato de la plantilla; ${d.datos.N_PAU_INFRA} a efectos de canalizaciones y registros, porque el anexo III (nota 1) cuenta cada estancia común como un PAU`],
  ["Recinto de telecomunicaciones", "RITU (recinto único), al tratarse de un conjunto de viviendas unifamiliares"],
], [3400, 5600]));

s1.push(H3("1.1.1 Zonas comunes"));
s1.push(P("Las dos estancias comunes tienen usos distintos y una edificación cada una, de modo que su registro de terminación de red y sus registros de toma quedan en el interior (anexo III 5.11):"));
s1.push(B("**ZC1 · salón social comunitario.** Edificio existente de 12,00 × 8,00 m (96 m² construidos, 84,36 m² útiles) para reuniones, celebraciones y actividades vecinales. Se mantiene diáfano y aloja el RITU, el RTR ZC1 y el mástil de captación en cubierta."));
s1.push(B("**ZC2 · gimnasio comunitario con jardín.** En la parcela de 14,00 × 18,00 m (252 m²) se proyecta un gimnasio de 8,00 × 6,00 m (48 m² construidos, 39,96 m² útiles), a 3,00 m de los linderos este y oeste y a 1,00 m del norte, con acceso por el camino peatonal. Los 204 m² restantes siguen siendo jardín. El RTR ZC2 se empotra en el interior del gimnasio, junto al acceso."));
s1.push(H2("1.2 Elementos que constituyen la ICT"));
s1.push(P("La ICT se proyecta conforme al Real Decreto 346/2011 y a la Orden ITC/1644/2011 (con sus modificaciones posteriores). Al ser un conjunto de viviendas unifamiliares se dispone un único recinto (RITU) en el edificio común ZC1, junto al acceso desde el vial público. Desde él parten dos ramales subterráneos de canalización principal (Norte y Sur) que discurren bajo las aceras del vial interior y en los que se intercalan ocho puntos de distribución o registros secundarios (RS1–RS8). **Cada punto de distribución atiende como máximo a dos usuarios**, como indicó el profesor: en el ramal Norte, RS1 (V01, V02), RS2 (V03, V04), RS3 (V05, V06) y RS4, propio del gimnasio ZC2; en el ramal Sur, RS5 (local LC1 y V07), RS6 (V08, V09), RS7 (V10, V11) y RS8 (V12, V13). Compartir punto de distribución no significa compartir servicios: cada usuario tiene su acometida, sus pares, sus fibras y su propio RTR. El salón ZC1 se sirve directamente desde el RITU. Cada punto de distribución son **dos registros físicos**: RSn-I, arqueta enterrada bajo la acera por la que pasa la canalización principal, y RSn-S, registro superior en un murete del lindero con los elementos de distribución, unidos por 4 tubos ø50 (apartado 1.2.5 y lámina ICT-16). En total, 15 usuarios en 8 puntos, con 8 arquetas RSn-I y 8 registros RSn-S."));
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
const RAMN = Object.keys(ram.Norte.per_rs), RAMS = Object.keys(ram.Sur.per_rs);
for (const [ramal, dd] of Object.entries(ram)) {
  for (const [rs, t] of Object.entries(dd.per_rs)) rr.push([ramal, rs, d.puntos_distribucion[rs].usuarios.join(", "), t[0], t[1], t[2], t[3]]);
  rr.push([`Total ${ramal}`, "", "", dd.total[0], dd.total[1], dd.total[2], dd.total[3]]);
}
rr.push(["RITU", "—", "ZC1", 2, 2, 4, 1]);
const totc = [0, 1, 2, 3].map((i) => ram.Norte.total[i] + ram.Sur.total[i] + [2, 2, 4, 1][i]);
rr.push(["Total conjunto", "", "", ...totc]);
s1.push(table(["Ramal", "Registro", "Sirve a", "Pares CP", "Acom. TBA", "Fibras FO", "PAU RTV (×2 cables)"], rr,
  [1500, 1100, 1900, 1100, 1100, 1100, 1200], { aligns: [L, C, L, C, C, C, C], boldRows: [RAMN.length, RAMN.length + 1 + RAMS.length, RAMN.length + RAMS.length + 3] }));

// ---------------------------------------------------------------- 1.2.1 RTV
s1.push(H3("1.2.1 Red de radiodifusión y televisión (RTV)"));
s1.push(P("**Captación.** En la cubierta de ZC1 se instala un mástil de 3 m con antena UHF (canales 21 a 48, tras el segundo dividendo digital, con filtro de rechazo LTE/5G), antena FM omnidireccional y antena DAB+. Se dejan los soportes y la canalización para dos antenas parabólicas (Hispasat 30° O y Astra 19,2° E): su montaje no es obligatorio, pero la red se dimensiona para distribuir la FI de satélite (950–2150 MHz). El mástil resiste vientos de 130 km/h (altura sobre el suelo inferior a 20 m) y, al no superar los 3 m, no necesita vientos; se une a la tierra del edificio con conductor de 25 mm² y baja al RITU por la canalización de enlace superior (2 tubos ø40). La orientación de la antena UHF se fijará hacia el centro emisor cuando se conozca la dirección del emplazamiento."));
s1.push(P(`**Equipo de cabecera (zona superior del RITU).** Amplificadores monocanal programables para UHF, FM y DAB, amplificador de FI de satélite con pendiente ajustable, fuente de alimentación y un **mezclador de 3 entradas y 2 salidas** (terrestre, SAT 1 y SAT 2). Cada salida lleva las mismas señales terrestres y una de las dos polaridades o satélites, porque la red es **doble**: el anexo I (3.3 y 4.1.3) exige que a cada PAU le lleguen dos cables. Tras el mezclador, en cada cable, un derivador de 2 salidas (${rtv.derivadores.RITU.tap} dB) alimenta ZC1 y un repartidor de 2 salidas separa los ramales Norte y Sur. **Revisión de los repartidores del RITU (Rev. 3).** El profesor señaló que, en principio, no los consideraba necesarios. Se ha comprobado su función: el mezclador tiene 2 salidas, una por cable de la red doble, y el conjunto tiene 2 ramales, de modo que hacen falta 4 troncales (Norte-A, Norte-B, Sur-A y Sur-B). Sin un elemento que reparta cada salida entre los dos ramales, cada cable llegaría solo a un ramal y las viviendas de ese ramal recibirían un único cable, contra el anexo I (3.3 y 4.1.3). Por eso se mantiene un repartidor de 2 salidas por cable (2 en total), cuya pérdida (${f(rtv.tablas.REP2[3])} dB a 2150 MHz) está incluida en el cálculo; queda pendiente de confirmar con el profesor si prefiere otra solución equivalente, como una cabecera con 4 salidas. Niveles de salida de diseño: ${S[0]} y ${S[1]} dBµV a 470 y 694 MHz, ${S[2]} y ${S[3]} dBµV a 950 y 2150 MHz (pendiente de ${S[3] - S[2]} dB), ${rtv.S_lo[0]} dBµV en FM y ${rtv.S_lo[1]} dBµV en DAB.`));
s1.push(P(`**Red de distribución (duplicada).** Dos troncales coaxiales RG-11 de exterior por ramal, que comparten el tubo de RTV de la canalización principal. En cada punto de distribución, los dos troncales pasan por la arqueta enterrada RSn-I, suben por los tubos de conexión hasta el registro superior RSn-S, donde se intercala un derivador de 2 salidas en cada cable, y vuelven a bajar a la arqueta para seguir por la principal (2 × ${f(conex, 2)} m por registro, incluidos en el cálculo). Al final de cada ramal se coloca un **repartidor de 2 salidas** por cable en lugar de un derivador, porque ya no hay que dar continuidad al troncal y su pérdida es menor: RS4-S (ZC2, con una salida libre por cable) y RS8-S (V12 y V13). Como ningún punto atiende a más de dos usuarios, todos los derivadores y repartidores son de 2 salidas. Las salidas libres se cargan con 75 Ω. Los dos cables siguen el mismo camino, por lo que sus niveles son idénticos.`));
s1.push(P(`**Red de dispersión e interior.** De cada pareja de derivadores salen **dos acometidas RG-6** por la canalización secundaria hasta el RTR (${d.mediciones.acometidas_rtv} acometidas en total). El PAU de RTV es un **distribuidor de 2 entradas y 6 salidas** que permite elegir en cada toma la señal de uno u otro cable; de él parten, en estrella y por tubos ø20 independientes, 6 tomas RTV (una por estancia, anexo I 3.5.1).`));
s1.push(P("**RTV en el local comercial LC1.** LC1 está definido como un único local, pero su interior no está distribuido. Comparte el punto de distribución RS5 con la vivienda V07: recibe dos acometidas RG-6 desde una de las salidas de los derivadores de RS5-S (la otra es para V07), con una arqueta de paso intermedia (RP-LC1), y en su RTR un distribuidor de 2 entradas y 2 salidas como PAU de RTV, capaz de alimentar las tomas que fije la propiedad según la superficie (anexo I 3.5.2). Se dimensiona para 2 tomas aplicando 1 PAU por cada 100 m² o fracción (160 m² → 2). No se instalan registros de toma, porque el anexo III 5.13 lo excluye en locales sin distribuir. El nivel se comprueba con una toma futura supuesta entre 3 y 25 m del PAU."));
s1.push(P("**RTV en las estancias comunes.** El anexo I 3.5.3 pide al menos una toma por estancia común de uso general. El salón ZC1 y el gimnasio ZC2 llevan un distribuidor de 2 entradas y 2 salidas y **2 tomas RTV** cada uno: en el salón, una en la zona de reuniones y otra en la de celebraciones; en el gimnasio, dos en la pared de pantallas."));
s1.push(caption("Tabla", "Derivadores y repartidores de la red RTV elegidos por cálculo (se instala uno por cada uno de los dos cables)."));
s1.push(table(["Ubicación", "Elemento (×2)", "Derivación (dB)", "Sirve a", "Salidas libres por cable"],
  Object.entries(rtv.derivadores).map(([k, v]) => [k, v.tipo + (v.final ? " (final)" : ""), v.tap === null ? "reparto" : v.tap, v.paus.join(", "), v.cargas]),
  [1100, 2700, 1500, 2100, 1600], { aligns: [C, L, C, L, C] }));
const hypRef = nTab + 2;
s1.push(P(`**Cálculo de niveles.** Para cada PAU se calcula la pérdida entre la salida de cabecera y su toma más cercana y su toma más lejana: derivador o repartidor del RITU, troncal RG-11, inserción de los derivadores anteriores, derivación, acometida RG-6, distribuidor del PAU, cable interior y toma. El nivel en toma es la salida de cabecera menos esa pérdida. Con los valores de la Tabla ${hypRef}, los niveles quedan entre ${f(minT2)} y ${f(maxT2)} dBµV en TDT (límites 47–70 dBµV), entre ${f(minS)} y ${f(maxS)} dBµV en FI de satélite (47–77 dBµV), entre ${f(minFM)} y ${f(maxFM)} dBµV en FM (40–70 dBµV) y entre ${f(minDAB)} y ${f(maxDAB)} dBµV en DAB (30–70 dBµV), como exige el anexo I 4.5. El margen mínimo es de ${f(rtv.margen)} dB en TDT/SAT, en ${worstRow.r[0]} (${worstRow.r[1]}), y de ${f(rtv.margen_lo)} dB en FM/DAB.`));
s1.push(caption("Tabla", "Niveles en la mejor y en la peor toma de cada PAU (dBµV). Cada fila identifica la toma calculada."));
s1.push(table(["PAU", "Toma", "Estancia", "470", "694", "950", "2150", "FM", "DAB"],
  allRows.map((r) => [r[0], r[2], r[11].replace(" (hipótesis)", "*"), f(r[5]), f(r[6]), f(r[7]), f(r[8]), f(r[9]), f(r[10])]),
  [800, 800, 2600, 800, 800, 800, 800, 800, 800], { aligns: [C, C, L, C, C, C, C, C, C] }));
s1.push(P("Las dos filas de cada PAU no son duplicados: son su toma mejor (cable interior más corto) y su toma peor (más largo). * LC1: tomas futuras supuestas, porque el local no está distribuido."));
const t = rtv.tablas;
s1.push(caption("Tabla", "Hipótesis de cálculo: valores típicos de catálogo (dB). FM a 100 MHz y DAB a 200 MHz."));
const hypN = nTab;
const lo = (k) => d.rtv.tablas_lo[k];
s1.push(table(["Elemento", "470", "694", "950", "2150", "FM", "DAB"], [
  ["Cable RG-11 (dB/100 m)", ...t.RG11.map((v) => f(v)), ...lo("RG11").map((v) => f(v))],
  ["Cable RG-6 (dB/100 m)", ...t.RG6.map((v) => f(v)), ...lo("RG6").map((v) => f(v))],
  ["Repartidor 2 salidas", ...t.REP2.map((v) => f(v)), ...lo("REP2").map((v) => f(v))],
  ["Derivador 2 s. (inserción)", ...t.D2.map((v) => f(v)), ...lo("D2").map((v) => f(v))],
  ["Distribuidor 6 salidas (PAU)", ...t.DIST6.map((v) => f(v)), ...lo("DIST6").map((v) => f(v))],
  ["Distribuidor 2 salidas (PAU)", ...t.DIST2.map((v) => f(v)), ...lo("DIST2").map((v) => f(v))],
  ["Toma BAT", ...t.TOMA.map((v) => f(v)), ...lo("TOMA").map((v) => f(v))],
], [3400, 930, 930, 930, 930, 930, 950], { aligns: [L, C, C, C, C, C, C] }));
s1.push(P("Son hipótesis de cálculo: deben sustituirse por las hojas de características del fabricante elegido. A 2150 MHz son iguales o más desfavorables que las pérdidas orientativas del material de la asignatura (distribuidores de 2, 4 y 6 salidas: 4, 8 y 12 dB), por lo que el cálculo es conservador. La hoja de cálculo (pestaña «Niveles RTV») recalcula los niveles al cambiar la salida de cabecera. Los datos para repetir el cálculo con el programa CAST60 (equivalencias y valores de cada pantalla) se recogen en la guía de configuración de la carpeta Sesion3/CAST60."));
s1.push(P(CAB_TXT_1));
s1.push(caption("Tabla", "Ganancia, relación portadora/ruido (C/N) e intermodulación (C/I) de la cabecera en la peor toma."));
s1.push(table(["Banda", "Entrada (dBµV)", "Salida amplif. (dBµV)", "Ganancia (dB)", "C/N (dB)", "C/N mín. (dB)", "C/I (dB)", "C/I mín. (dB)", "Cumple"],
  CAB.map((c) => [c.banda, f(c.sin, 0), f(c.out, 0), f(c.G, 0), f(c.cn), c.cnMin, f(c.ci, 0), c.ciMin === null ? "—" : c.ciMin,
    c.cn >= c.cnMin && (c.ciMin === null || c.ci >= c.ciMin) ? "Sí" : "No"]),
  [1900, 900, 1000, 900, 800, 900, 800, 900, 900], { aligns: [L, C, C, C, C, C, C, C, C] }));
s1.push(P(CAB_TXT_2()));

// ---------------------------------------------------------------- 1.2.2 CP
s1.push(H3("1.2.2 Red de cables de pares (CP)"));
s1.push(P("**Punto de interconexión (RITU).** En la zona inferior del RITU se reserva espacio para las regletas de entrada de los operadores y se instalan las regletas de salida: 6 regletas de 10 pares (60 posiciones) para los 52 pares instalados."));
s1.push(P(`**Criterio de los 30 pares y topología (Rev. 3).** El material de la asignatura (Tema 3, red CP) indica que, si el número de pares es inferior a 30, la instalación puede hacerse en estrella con cables de 1 o 2 pares desde el registro principal; si no, se utilizan cables normalizados de 25, 50, 75 o 100 pares. El umbral se aplica al número de pares de la red, calculado con la plantilla (2 por vivienda, 3 por local y 2 por estancia común) y multiplicado por 1,2: aquí ${d.cp.pares_demandados} × 1,2 = ${d.cp.pares_con_reserva} pares, que superan los 30 (también los superan los ${d.cp.pares_demandados} pares sin reserva). Por eso la distribución es en **árbol-rama**: un cable multipar recorre cada ramal y, en cada punto de distribución, sus pares se segregan en una regleta. La topología física es árbol-rama, pero eléctricamente cada usuario tiene sus pares propios desde la regleta del RITU hasta su PTR; ningún par se comparte ni se deriva a dos usuarios. La red interior es en estrella, de pares trenzados.`));
s1.push(P(`**Red de distribución.** Un cable multipar de 25 pares de uso exterior por cada ramal: Norte, ${ram.Norte.total[0]} pares en uso (reserva del ${Math.round((25 - ram.Norte.total[0]) / ram.Norte.total[0] * 100)} %); Sur, ${ram.Sur.total[0]} pares en uso (reserva del ${Math.round((25 - ram.Sur.total[0]) / ram.Sur.total[0] * 100)} %). En total, 52 pares para 33 necesarios: se cumple la reserva mínima del 20 % (40 pares). ZC1 se conecta desde el RITU con una acometida de 2 pares.`));
s1.push(P("**Puntos de distribución y red de dispersión.** El multipar pasa por la arqueta RSn-I, sube al registro superior RSn-S y vuelve a bajar. En RSn-S se instala una regleta de 5 pares con conexión por desplazamiento de aislante (de 10 pares en RS5-S, que reparte 5 pares: 3 de LC1 y 2 de V07). Desde ella parten las acometidas de 2 pares de uso exterior hasta el punto de terminación de red (PTR) de cada RTR: 2 pares por vivienda, 3 para LC1 (dos cables de acometida) y 2 para cada estancia común. La asignación de pares por registro figura en el esquema 2.7."));
const vv = cp.vivienda;
s1.push(P(`**Red interior de usuario.** En el RTR, el PTR se conecta a un multiplexor pasivo con al menos ${vv.conectores_RJ45} salidas, del que parten cables U/UTP categoría 6 LSFH en estrella, uno por conector. Cada vivienda tiene ${vv.registros_CPT} registros con BAT (2 en cada estancia principal y 1 en el resto, anexo III 5.13), de los que ${vv.BAT_dobles} son **BAT dobles** (anexo II 3.5.1): una en el salón, a ${f(vv.dist_FO_BATdoble_m, 2)} m de la toma de fibra, y otra en el dormitorio 1. En total, ${vv.conectores_RJ45} conectores RJ45 por vivienda, como resulta también de la plantilla de tomas de la asignatura (8 registros CPT). En el salón ZC1 y el gimnasio ZC2, cada par del PTR alimenta una BAT RJ45 (2 por estancia común: en el gimnasio, una para el control de accesos y otra en la pared de pantallas). En LC1 el PTR de 3 pares queda sin red interior, que realizará la propiedad cuando distribuya el local (anexo II 3.5.1 c).`));

// ---------------------------------------------------------------- 1.2.3 CC
s1.push(H3("1.2.3 Red de cables coaxiales (CC) para servicios TBA"));
const tb = d.tba;
s1.push(P(`**Topología.** Con 14 PAU de usuario más las estancias comunes, la red supera los 10 PAU que el anexo II 4.3.1 fija para conjuntos de viviendas unifamiliares: se diseña en **árbol-rama**. En ella, la atenuación entre el registro principal coaxial y el PAU más alejado no puede superar 36 dB en 86–860 MHz ni 29 dB en 5–65 MHz (anexo II 6.4.2).`));
s1.push(P(`**Punto de interconexión (RITU).** Conectores tipo F para el operador de cable, un repartidor de 2 salidas (ramales Norte y Sur) y, en cabeza del ramal Norte, un derivador de 2 salidas (${tb.elementos.RITU.tap} dB) cuyas dos salidas alimentan las dos acometidas de ZC1. Se prefiere a un distribuidor de 4 salidas, que añadiría 8 dB de pérdida a todos los usuarios.`));
s1.push(P("**Red de distribución.** Dos troncales coaxiales RG-11 de exterior (Norte y Sur) por la canalización principal y, en el registro superior RSn-S de cada punto de distribución, un derivador de 2 salidas con retorno 5–65 MHz. En RS4 y RS8, finales de ramal, se coloca un repartidor de 2 salidas, porque no hay troncal que continuar. Las salidas libres se cargan con 75 Ω. La derivación de cada RS se elige para igualar la atenuación de todos los PAU a 860 MHz sin superar el límite del camino de retorno."));
s1.push(P(`**Red de dispersión e interior.** Una acometida RG-6 por PAU (dos por estancia común): 18 acometidas en total, como resulta de la plantilla (sin reserva). En el RTR, el PAU coaxial alimenta un distribuidor de 2 salidas del que parten las ${tp.TBA[0]} tomas TBA de la vivienda, situadas en el salón-comedor y el dormitorio 1. ZC1 y ZC2 llevan una toma TBA cada una, alimentada desde uno de sus dos PAU coaxiales; el otro queda disponible para un segundo operador. LC1 no tiene red interior coaxial (anexo II 3.5.2 b).`));
s1.push(caption("Tabla", "Atenuación de las redes de distribución y dispersión TBA, del registro principal coaxial a la entrada de cada PAU (dB)."));
s1.push(table(["PAU", "5 MHz", "65 MHz", "86 MHz", "860 MHz", "Cumple"],
  tb.filas.map((r) => [r[0], f(r[1]), f(r[2]), f(r[3]), f(r[4]), (Math.max(r[1], r[2]) <= 29 && Math.max(r[3], r[4]) <= 36) ? "Sí" : "No"]),
  [1500, 1400, 1400, 1400, 1400, 1300], { aligns: [C, C, C, C, C, C] }));
s1.push(P(`Máximos: ${f(tb.max_directo)} dB en 86–860 MHz (límite 36 dB) y ${f(tb.max_retorno)} dB en 5–65 MHz (límite 29 dB). La red cumple. El cálculo suma repartidores, troncal RG-11 (incluida la subida a cada registro de superficie), pérdidas de paso, derivación o reparto y acometida RG-6; el distribuidor de 2 salidas del PAU (4 dB) pertenece a la red interior. Hipótesis: RG-11 ${tb.tablas.RG11.map((v) => f(v)).join(" / ")} dB/100 m y RG-6 ${tb.tablas.RG6.map((v) => f(v)).join(" / ")} dB/100 m a 5 / 65 / 86 / 860 MHz; paso del derivador 1,0–1,5 dB; repartidor de 2 salidas, 4 dB.`));

// ---------------------------------------------------------------- 1.2.4 FO
s1.push(H3("1.2.4 Red de fibra óptica (FO)"));
const rgo = fo.registro;
s1.push(P(`**Punto de interconexión: registro principal óptico (RITU).** Se monta con módulos de 8, 16, 32 o 48 conectores SC/APC y dos zonas independientes. Zona de la propiedad (salida): ${rgo.mod_salida.join(" + ")} conectores para las ${rgo.salida} fibras de la red de distribución. Zona de los operadores (entrada): el doble de conectores que de salida, ${rgo.entrada} = ${rgo.mod_entrada.join(" + ")}. Con 20 PAU o menos no es necesario el armario rack de 19".`));
s1.push(P(`**Red de distribución.** Toda la fibra es monomodo **G.657.A2**, como exige el material de la asignatura (G.657 categoría A2 o B3). Un cable de 24 fibras de uso exterior por ramal: Norte, ${ram.Norte.total[2]} fibras en uso; Sur, ${ram.Sur.total[2]} fibras en uso. ZC1 se conecta desde el RITU con un cable de 4 fibras. En total, 52 fibras instaladas para 36 necesarias: se cumplen las 44 fibras que exige la reserva del 20 %.`));
s1.push(P(`**Red de dispersión.** En el registro superior RSn-S de cada punto de distribución, una caja de segregación de exterior de **4 fibras** con empalmes por fusión: como cada punto atiende como máximo a dos usuarios (4 fibras, o las dos acometidas de ZC2 en RS4), basta una caja por punto; ${rgo.n_cajas} cajas en total. De ellas parte una acometida de 2 fibras G.657.A2 por PAU hasta la roseta óptica del RTR (PAU FO, 2 conectores SC/APC); las estancias comunes reciben dos acometidas.`));
s1.push(P("**Red interior: toma de fibra del salón.** El material de la asignatura (registros de toma, anexo III 5.13 a) y la plantilla de tomas de la asignatura incluyen en una estancia principal, preferiblemente el salón, un registro para toma de fibra óptica. Se instala en el salón, junto a la BAT doble, con su tubo ø20 y un cable de fibra G.657.A2 de interior desde la roseta del RTR."));
s1.push(P(`**Balance óptico.** Para el PAU más alejado (${far[0]}, ${f(fo.longitud_m, 0)} m de fibra): atenuación de la fibra a 0,40 dB/km, 3 empalmes por fusión de 0,10 dB y 2 conectores SC/APC de 0,50 dB, que suman unos ${f(fo.atenuacion_total, 2)} dB, por debajo del límite de ${f(fo.limite, 2)} dB que se toma como referencia para la red de la ICT. La longitud de fibra es la distancia sobre el trazado RITU–RTR (${f(far[1])} m, que ya incluye la subida al registro de superficie) más 4 m de coca. Las longitudes de cable del presupuesto son mayores (recorrido × 1,10 más la coca de los extremos) porque incluyen reservas de montaje, no porque cambie el trazado.`));

// ---------------------------------------------------------------- 1.2.5 Canalización
s1.push(H3("1.2.5 Canalización y recintos"));
s1.push(P("La canalización de la ICT es subterránea en todo su recorrido exterior y empotrada en el interior de las edificaciones. Los tubos son de PVC o polietileno, con hilo guía de acero galvanizado de 2 mm o cuerda plástica de 5 mm que sobresale 200 mm de cada extremo. A continuación se describe cada elemento, en el orden en que lo recorren las señales."));
const elems = [
  ["Arqueta de entrada (AE)", `Arqueta de 400 × 400 × 600 mm (hasta 20 PAU) con tapa, en la acera del vial público frente a ZC1. Es el punto de unión con las redes de los operadores.`],
  ["Canalización externa", `4 tubos ø63 mm (de 5 a 20 PAU): 2 para TBA + STDP y 2 de reserva (anexo III 5.2). Une la AE con el punto de entrada general en el límite del conjunto (${f(d.L_externa)} m).`],
  ["Punto de entrada general y registro de enlace (RE)", "Pasamuros en el límite de la parcela de ZC1 y registro de enlace en arqueta de 400 × 400 × 600 mm (el anexo III 5.4.1 fija un mínimo de 400 × 400 × 400 mm para arquetas)."],
  ["Canalización de enlace inferior", `Mismos 4 tubos ø63 mm, desde el límite hasta el RITU pasando por el RE (${f(d.L_enlace)} m).`],
  ["Canalización de enlace superior", `2 tubos ø40 mm desde el mástil de la cubierta de ZC1 hasta la parte superior del RITU (${f(d.L_enlace_sup)} m).`],
  ["RITU", "Armario de 2000 × 1500 × 500 mm (alto × ancho × fondo) en el interior del salón ZC1, contra el muro norte. Supera el mínimo de la tabla de dimensiones de los RITU para 6 a 16 PAU (2000 × 1000 × 500 mm). Zona superior para la cabecera de RTV y zona inferior para los operadores. Cuadro de protección, alumbrado normal y de emergencia, 2 bases de enchufe, ventilación y anillo de tierra (esquema 2.10)."],
  ["Canalización principal", `6 tubos ø50 mm (de 11 a 20 PAU; aquí ${d.datos.N_PAU_INFRA}): 1 RTV, 1 pares, 2 coaxiales, 1 fibra y 1 de reserva (anexo III 5.7.1). Va en zanja bajo las aceras con dos ramales desde RCD1 (${f(d.L_principal_total)} m de zanja); el ramal Sur cruza el vial interior entre RCD1 y RCD2.`],
  ["RCD1, RCD2 y arquetas intermedias (AI)", `Arquetas de 400 × 400 × 600 mm en la bifurcación (RCD1), en el cambio de dirección del ramal Sur tras cruzar el vial (RCD2) y en los tramos de más de 30 m (anexo III 5.8 b y c): ${nAI} arquetas intermedias (${Object.keys(ai).join(", ")}). La separación máxima entre registros queda en ${f(Math.max(...Object.values(cp.principal_30m).map((v) => v.max_entre_registros)))} m.`],
  ["Puntos de distribución (RS1–RS8)", `Cada uno atiende como máximo a dos usuarios y tiene dos registros físicos (lámina ICT-16), para que los elementos de conexión no queden en una arqueta inundable. RSn-I: arqueta enterrada de 400 × 400 × 600 mm bajo la acera, por la que pasan los tubos de la principal; solo hay paso de cables. RSn-S: registro superior de 450 × 450 × 150 mm, IP55 IK10, con puerta y llave, empotrado en un murete del lindero (anexo III 5.8 y 6.6 b): en la medianería de cada pareja en el ramal Norte, frente al gimnasio en RS4 y en las franjas verdes de 4 m entre parejas en el ramal Sur. Aloja, en espacios separados, los derivadores RTV y TBA, la regleta de pares y la caja de segregación de fibra. Entre ambos, 4 tubos ø50 (${f(conex, 2)} m por punto). En total, 8 arquetas RSn-I y 8 registros RSn-S.`],
  ["Canalización secundaria", `4 tubos ø25 mm por usuario (RTV, pares, coaxial TBA y fibra) desde la base del registro superior hasta el RTR (${f(d.L_secundaria_total)} m). Con un máximo de 2 curvas y 15 m entre registros (anexo III 5.10), se coloca un registro de paso tipo A de 360 × 360 × 120 mm en la fachada de cada vivienda (${nRPA}) y ${nRPB} arqueta de paso (RP-LC1) en el recorrido del local, de 25,6 m.`],
  ["Registro de terminación de red (RTR)", `Caja de 500 × 600 × 80 mm empotrada, siempre en el interior (anexo III 5.11): en el vestíbulo de PB de cada vivienda (centro a 1,80 m), en el muro norte de LC1, en el muro oeste del salón ZC1 y en el muro sur del gimnasio ZC2 (${d.datos.N_VIV + 3} en total).`],
  ["Canalización interior de usuario", `Tubos ø20 mm empotrados, en estrella desde el RTR, uno por registro de toma: ${vv.total_registros} tubos y ${f(d.tubo20_vivienda)} m por vivienda; 5 tubos en ZC1 y 5 en ZC2.`],
  ["Registros de toma", `Cajas universales de 64 × 64 × 42 mm a 0,30 m del suelo, con base de enchufe a 500 mm o menos. Viviendas: ${vv.RTV} RTV, ${vv.registros_CPT} CPT (${vv.BAT_dobles} con BAT doble, ${vv.conectores_RJ45} conectores RJ45), ${vv.TBA} TBA, ${vv.FO} FO y ${vv.configurable} configurable (${vv.total_registros}). ZC1 y ZC2: 2 RTV, 2 RJ45 y 1 TBA cada una (mínimo 3, anexo III 5.13). LC1: ninguno (local sin distribuir).`],
];
s1.push(caption("Tabla", "Elementos de la canalización y recintos de la ICT."));
s1.push(table(["Elemento", "Descripción y dimensionado"], elems, [2600, 6400]));
s1.push(H3("1.2.6 Comprobaciones normativas"));
s1.push(P("El diseño se ha comprobado punto por punto con el RD 346/2011, la Orden ITC/1644/2011 y el material de la asignatura. Estas comprobaciones determinan la solución adoptada:"));
s1.push(B("Puntos de distribución: como máximo 2 usuarios por punto (indicación del profesor); 15 usuarios en 8 puntos, con ZC2 en un punto propio (RS4) y el local LC1 agrupado con V07 (RS5)."));
s1.push(B("Canalización principal: el anexo III 5.8 c) exige un registro cada 30 m; los tramos de 32 a 37 m llevan las arquetas intermedias AI1–AI6."));
s1.push(B("Canalización secundaria: el anexo III 5.10 admite 2 curvas y 15 m entre registros; se dispone un registro de paso en cada fachada y una arqueta de paso en el recorrido de LC1."));
s1.push(B("Utilización de los 6 tubos de la principal: 2 tubos para coaxial y 1 de reserva (tabla del anexo III 5.7.1)."));
s1.push(B("Registro de enlace en arqueta: mínimo 400 × 400 × 400 mm; se proyecta de 400 × 400 × 600 mm."));
s1.push(B("Registros de toma en estancias comunes: mínimo 3 y al menos 1 RTV; se instalan 5 en cada una."));
s1.push(P("**Material de la asignatura y anexos I y II:**"));
s1.push(B("Red RTV por duplicado: dos troncales por ramal, dos derivadores por RS, dos acometidas por PAU, mezclador de 3 entradas y 2 salidas y distribuidor de 2 entradas en el PAU (anexo I 3.3 y 4.1.3; tema RTV)."));
s1.push(B("Toma de fibra óptica en el salón y dos BAT dobles por vivienda (18 registros de toma)."));
s1.push(B(`Cálculo de la atenuación TBA en árbol-rama: ${f(tb.max_directo)} dB ≤ 36 dB y ${f(tb.max_retorno)} dB ≤ 29 dB, con repartidor en el RITU y al final de cada ramal.`));
s1.push(B("Niveles de FM y DAB en la mejor y la peor toma; fibra G.657.A2 en toda la red; registro principal óptico por módulos con entradas dobles; una caja de segregación de 4 fibras por punto de distribución."));
s1.push(B(`Red de pares: ${d.cp.pares_con_reserva} pares ≥ 30 → cables multipares de 25 pares en árbol-rama con regletas en cada RSn-S (Tema 3); distancia al PAU más alejado > 100 m → cables de pares y no de pares trenzados.`));
s1.push(B("Mástil: viento de 130 km/h y conductor de tierra de 25 mm². Símbolos de tomas según la presentación «Símbolos para tomas» de la asignatura."));
s1.push(caption("Tabla", "Comprobación de la distancia entre registros de la canalización principal."));
s1.push(table(["Tramo", "Longitud (m)", "Máx. entre registros (m)", "Cumple ≤ 30 m"],
  Object.entries(cp.principal_30m).map(([k, v]) => [k, f(v.L), f(v.max_entre_registros), v.cumple_30m ? "Sí" : "No"]),
  [2600, 2000, 2600, 1800], { aligns: [L, C, C, C] }));
s1.push(caption("Tabla", "Comprobación de la canalización secundaria (longitud y curvas entre registros)."));
s1.push(table(["Tramo", "Longitud (m)", "Subtramos (m · curvas)", "Cumple"],
  Object.entries(cp.secundaria).map(([k, v]) => [k, f(v.L, 2), v.tramos.map(([l, c]) => `${f(l, 2)} · ${c}`).join(" | "), v.cumple ? "Sí" : "No"]),
  [1800, 1600, 4200, 1400], { aligns: [L, C, L, C] }));

// ============================================================= Sección 2 (apaisada): planos
const s2 = [];
s1.push(new Paragraph({ children: [new PageBreak()] }));
s1.push(H1("2. Planos y esquemas"));
s1.push(P("Los planos 2.1, 2.2 y 2.3 son los de la Sesión 1 (con el salón ZC1 y el gimnasio ZC2). Los siguientes se dibujan sobre ellos, siguiendo la simbología y la gama de colores de clase: rojo para la canalización principal o red de distribución, amarillo para la canalización secundaria o red de dispersión, rosa para los RTR y blanco para las tomas. Las tomas usan los símbolos de la presentación «Símbolos para tomas» de la asignatura (CPT azul, CC TBA verde, CC RTV rojo, FO ocre y configurable naranja), y cada red se dibuja con el color de su servicio. Los planos 2.4, 2.5 y 2.12 se entregan con la Sesión 2; los esquemas 2.6 a 2.11, con las Sesiones 3 y 4."));
const planos = [
  ["2.1", "ICT_01_Conjunto_3D.png", "Esquema 2.1: esquema 3D del conjunto (ICT-01)."],
  ["2.2", "ICT_02_Plano_General_2D.png", "Esquema 2.2: plano general del complejo en planta (ICT-02)."],
  ["2.3", "ICT_03_Vivienda_Planta_Baja.png", "Esquema 2.3 a): vivienda tipo, planta baja (ICT-03)."],
  ["2.3", "ICT_04_Vivienda_Planta_Primera.png", "Esquema 2.3 b): vivienda tipo, planta primera (ICT-04)."],
  ["2.3", "ICT_05_Local_y_Zonas_Comunes.png", "Esquema 2.3 c): local LC1, salón ZC1 y gimnasio ZC2 con cuadro de superficies (ICT-05)."],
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
  ["2.12", "ICT_16_Detalle_Registro_Secundario.png", "Plano 2.12: detalle del punto de distribución, con la arqueta enterrada RSn-I y el registro superior RSn-S (ICT-16)."],
];
const titulos = { "2.1": "2.1 Esquema 3D", "2.2": "2.2 Esquema 2D: plano general del complejo",
  "2.3": "2.3 Esquema 2D: vivienda tipo, local y zonas comunes", "2.12": "2.12 Detalle constructivo del punto de distribución (RSn-I + RSn-S)", "2.4": "2.4 Esquema de canalización y recintos en el plano 2.2", "2.5": "2.5 Esquema de la red interior de usuario en el plano 2.3",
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
  ["Arquetas AE, RE, RCD1, RCD2, RSn-I, AI y de paso", "Hormigón o polímero, 400 × 400 × 600 mm interiores, con tapa clase B125 en acera, cierre de seguridad y drenaje", "UNE 133100-2; UNE-EN 124"],
  ["Registro secundario de superficie", "Envolvente de 450 × 450 × 150 mm como mínimo, IP55 / IK10, con puerta, cerradura y llave en poder de la propiedad, placa de montaje y espacios separados por servicio; empotrada en murete de fábrica", "RD 346/2011 anexo III 5.8 y 6.6; UNE-EN 60529; UNE-EN 62262"],
  ["Registro de paso tipo A", "Caja de 360 × 360 × 120 mm empotrada en fachada, 6 entradas para tubos de hasta ø40", "RD 346/2011 anexo III 5.10"],
  ["RITU", "Armario metálico de 2000 × 1500 × 500 mm con puerta y cerradura, ventilación, bandejas, alumbrado ≥ 300 lx y de emergencia, cuadro de protección (IGA 25 A, ID 25 A/30 mA, 3 PIA 16 A), 2 bases 16 A y anillo de tierra de Cu de 25 mm²", "Orden ITC/1644/2011; REBT"],
  ["RTR", "Caja de 500 × 600 × 80 mm empotrable con tapa, separadores entre servicios y 2 bases de enchufe 2P+T de 16 A", "Orden ITC/1644/2011"],
  ["Registros de toma", "Caja universal de 64 × 64 × 42 mm empotrable", "UNE-EN 60670-1"],
], [2300, 4900, 1800]));
s3.push(H2("3.2 Red de radiodifusión y televisión"));
s3.push(caption("Tabla", "Especificaciones de la red RTV."));
s3.push(table(["Elemento", "Especificación mínima", "Norma de referencia"], [
  ["Mástil", "Acero galvanizado de 3 m con garras y anclajes; resistencia a viento de 130 km/h (altura < 20 m); conductor de tierra de Cu de 25 mm²; sin vientos (≤ 3 m)", "UNE-EN 50083-1; RD 346/2011 anexo I"],
  ["Mezclador", "3 entradas (terrestre, SAT 1, SAT 2) y 2 salidas para la red duplicada, 5–2150 MHz, pérdida de inserción ≤ 4 dB", "UNE-EN 50083-4"],
  ["Antena UHF", "Canales 21–48, ganancia ≥ 12 dBi, filtro LTE/5G integrado", "UNE-EN 50083"],
  ["Antenas FM y DAB+", "FM 87,5–108 MHz omnidireccional; DAB+ banda III", "UNE-EN 50083"],
  ["Amplificador programable", "Filtros por canal UHF + entradas FM/DAB, nivel máximo de salida ≥ 110 dBµV con C/I ≥ 35 dB, ganancia ajustable ≥ 45 dB, figura de ruido ≤ 9 dB, fuente incluida", "UNE-EN 50083-2"],
  ["Amplificador FI-SAT", "950–2150 MHz, nivel máximo de salida ≥ 125 dBµV con C/I ≥ 35 dB, ganancia ≥ 50 dB, pendiente ajustable ≥ 18 dB, figura de ruido ≤ 9 dB", "UNE-EN 50083-2"],
  ["Repartidores y derivadores", "5–2400 MHz, blindados (clase A), conectores F; derivaciones de 10/15/30 dB; pérdidas ≤ las de la Tabla " + hypN, "UNE-EN 50083-4"],
  ["Cable RG-11 (troncal)", "75 Ω, conductor de Cu, doble apantallamiento, cubierta de PE para exterior; atenuación ≤ 16 dB/100 m a 2150 MHz", "UNE-EN 50117"],
  ["Cable RG-6", "75 Ω, conductor de Cu, lámina + malla; atenuación ≤ 25 dB/100 m a 2150 MHz", "UNE-EN 50117"],
  ["Distribuidores PAU y tomas", "Distribuidor de 2 entradas (red duplicada) y 6 o 2 salidas, 5–2400 MHz, 75 Ω; toma con salidas R-TV-SAT", "UNE-EN 50083-4"],
], [2300, 4900, 1800]));
s3.push(H2("3.3 Redes de pares, coaxial TBA y fibra óptica"));
s3.push(caption("Tabla", "Especificaciones de las redes de telecomunicaciones de acceso fijo."));
s3.push(table(["Elemento", "Especificación mínima", "Norma de referencia"], [
  ["Cable multipar 25 pares", "Conductores de Cu de 0,51 mm, cubierta de PE con barrera contra la humedad, apto para canalización subterránea", "Orden ITC/1644/2011"],
  ["Acometida de 2 pares", "Cable de 2 pares de Cu de 0,51 mm para exterior", "Orden ITC/1644/2011"],
  ["Regletas", "Regletas de 5/10 pares con conexión por desplazamiento de aislante, montadas en el registro de superficie", "Orden ITC/1644/2011"],
  ["PTR y multiplexor pasivo", "PTR con conector de prueba; multiplexor de 8 salidas RJ45 cat. 6", "Orden ITC/1644/2011"],
  ["Cable U/UTP cat. 6 y BAT RJ45", "4 pares, 100 Ω, categoría 6 LSFH; BAT RJ45 cat. 6 simple o doble (2 conectores con cables independientes) cableada según T568B; reacción al fuego según la Orden actualizada (CPR)", "UNE-EN 50288-6-1; Reglamento (UE) 305/2011"],
  ["Coaxial TBA y derivadores", "RG-11/RG-6 de 75 Ω; derivadores 5–1000 MHz con camino de retorno 5–65 MHz, en el registro de superficie", "UNE-EN 50117; UNE-EN 50083-4"],
  ["Cable de 24 fibras", "Monomodo G.657.A2, dieléctrico, protección antihumedad, para exterior; atenuación ≤ 0,40 dB/km a 1310 nm", "ITU-T G.657"],
  ["Registro principal óptico", "Módulos de 8/16/32/48 conectores SC/APC; zona propiedad (salida) y zona operador (entrada = 2 × salida)", "Orden ITC/1644/2011"],
  ["Toma de fibra del salón", "Registro 64 × 64 × 42 mm con conector SC/APC y cable G.657.A2 de interior desde la roseta del RTR", "Material de la asignatura"],
  ["Acometida de 2 fibras", "Monomodo G.657.A2 (radio de curvatura reducido), para exterior", "ITU-T G.657"],
  ["Repartidor, rosetas y conectores", "Conectores SC/APC con pérdida de inserción ≤ 0,50 dB; empalmes por fusión ≤ 0,10 dB; cajas de segregación de exterior de 4 fibras en el registro de superficie", "UNE-EN 61753; UNE-EN 61755"],
], [2300, 4900, 1800]));
s3.push(H2("3.4 Condiciones de ejecución"));
s3.push(B("Zanjas a 0,45 m de profundidad mínima bajo acera y prisma de hormigón en el cruce del vial interior; cinta de señalización sobre los tubos."));
s3.push(B("Los tubos de reserva quedan con hilo guía y tapones en ambos extremos. No se comparte ningún tubo con otras instalaciones."));
s3.push(B("En las arquetas enterradas solo hay paso de cables, con coca de reserva; ningún elemento de conexión queda dentro de la arqueta. Los derivadores, regletas y cajas de segregación se montan en el registro de superficie, por encima de la rasante, protegidos frente al agua y los impactos (IP55 IK10)."));
s3.push(B("Los registros de superficie se empotran en un murete de fábrica sobre cimentación, en zona accesible desde la acera, con la base a 0,50 m del suelo."));
s3.push(B("Al terminar se miden los niveles RTV en tomas, la continuidad y el aislamiento de los pares, la certificación de categoría 6 de la red interior y la atenuación óptica, y se emite el protocolo de pruebas y el boletín de instalación."));

// ============================================================= Sección 4: presupuesto
const s4 = [];
s4.push(H1("4. Presupuesto"));
s4.push(P("Las mediciones se obtienen del trazado de los planos (longitud de cable = recorrido × 1,10 + coca en los extremos). Los precios unitarios son **orientativos** (material e instalación, sin IVA), estimados para este ejercicio académico; deben sustituirse por los de una base de precios oficial o por los del catálogo del fabricante elegido. La hoja de cálculo adjunta (pestaña «Presupuesto») recalcula los importes al cambiar cualquier precio o medición."));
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

s4.push(H1("5. Conclusiones"));
s4.push(P(`El proyecto define una ICT completa y conforme al RD 346/2011 para el conjunto residencial. ZC1 es un salón social y ZC2 un gimnasio con jardín, con RTR interior y servicios RTV, pares, coaxial y fibra. El local LC1 tiene servicio RTV hasta su PAU y conserva el criterio de local sin distribuir. Los 15 usuarios se reparten en 8 puntos de distribución de como máximo dos usuarios (ZC2 con punto propio y LC1 junto a V07), y cada punto separa el paso de cables (arqueta RSn-I) de los elementos de conexión (registro superior RSn-S). La red de pares, con más de 30 pares, se distribuye en árbol-rama con cables multipares y pares dedicados a cada usuario. La canalización principal incluye ${nAI} arquetas intermedias y la secundaria ${nRPA + nRPB} registros de paso. La red RTV es duplicada, con niveles calculados en TDT, SAT, FM y DAB; hay toma de fibra en el salón y la red TBA es de árbol-rama. El margen RTV mínimo es de ${f(rtv.margen)} dB (TDT/SAT) y ${f(rtv.margen_lo)} dB (FM/DAB), la relación C/N mínima cumple con ${f(Math.min(...CAB.map((c) => c.cn - c.cnMin)))} dB de margen, la atenuación TBA máxima de ${f(tb.max_directo)} dB, el balance óptico de ${f(fo.atenuacion_total, 2)} dB y todas las comprobaciones automáticas se cumplen. Los precios siguen siendo orientativos y los valores de catálogo, hipótesis de cálculo.`));
s4.push(H1("Bibliografía"));
const bib = [
  "ESPAÑA. Real Decreto 346/2011, de 11 de marzo, por el que se aprueba el Reglamento regulador de las infraestructuras comunes de telecomunicaciones para el acceso a los servicios de telecomunicación en el interior de las edificaciones. Boletín Oficial del Estado, 1 de abril de 2011, núm. 78. Disponible en: https://www.boe.es/buscar/act.php?id=BOE-A-2011-5834",
  "ESPAÑA. Orden ITC/1644/2011, de 10 de junio, por la que se desarrolla el Reglamento regulador de las infraestructuras comunes de telecomunicaciones. Boletín Oficial del Estado, 16 de junio de 2011, núm. 143 (texto consolidado).",
  "COLEGIO OFICIAL DE INGENIEROS DE TELECOMUNICACIÓN. Proyecto-guía de ICT según RD 346/2011 y Orden ITC/1644/2011. Madrid: COIT, 2019. Disponible en: https://www.coit.es/system/files/link_group/20191024_documento_proyectoguiaict_dtcoit_v10.pdf",
  "MINISTERIO DE ASUNTOS ECONÓMICOS Y TRANSFORMACIÓN DIGITAL. Lista de parámetros técnicos para verificación de proyectos ICT (Anexo II, Orden ITC/1644/2011). Disponible en: https://avance.digital.gob.es/Infraestructuras/Documents/anexo-2-lista-parametros-tecnicos-verificacion-proyectos-infraestructuras-comunes-telecomunicaciones.pdf",
  "SETSI. Criterios de revisión de proyectos de ICT de la normativa 2011. Disponible en: https://www.telecos.zone/media/attachments/circulares/CRITERIOS%20SETSI%20DE%20REVISION%20DE%20PROY.%20ICT%20NORMATIVA%202011.pdf",
  "UNIVERSIDAD DE HUELVA. Elaboración de Proyectos Informáticos. Tema 3: Resumen de redes de ICT; plantillas «Cálculo Cables FO CPoCPT CC_TBA» y «Cálculo Tomas CC_RTV CPT CC_TBA FO»; «Símbolos para tomas»; «Instrucciones de uso CAST60»; enunciados de las sesiones 1 a 4 del Proyecto ICT. Huelva: E.T.S. de Ingeniería, curso 2026-2027.",
  "UNIVERSIDAD DE HUELVA. Proyecto de Instalaciones de Telecomunicaciones para Edificio de Viviendas (proyecto de ejemplo de la asignatura). Huelva: E.T.S. de Ingeniería.",
];
bib.forEach((b, i) => s4.push(new Paragraph({ spacing: { line: 276, before: 160 }, indent: { left: 567, hanging: 567 },
  children: [new TextRun(`[${i + 1}] `), new TextRun(b)] })));

// ============================================================= documento
const margin = 1417;   // 2,5 cm
const header = new Header({ children: [new Paragraph({ alignment: AlignmentType.RIGHT,
  border: { bottom: { style: BorderStyle.SINGLE, size: 4, color: "8C8C8C", space: 4 } },
  children: [new TextRun({ text: "Proyecto ICT · Conjunto de 13 viviendas unifamiliares · Memoria técnica Rev. 3", size: 16, color: "595959" })] })] });
const footer = new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER,
  children: [new TextRun({ children: ["Página ", PageNumber.CURRENT, " de ", PageNumber.TOTAL_PAGES], size: 18 })] })] });
const portrait = { page: { size: { width: 11906, height: 16838 }, margin: { top: margin, right: margin, bottom: margin, left: margin, header: 708, footer: 708 } } };
const landscape = { page: { size: { width: 11906, height: 16838, orientation: PageOrientation.LANDSCAPE }, margin: { top: margin, right: margin, bottom: margin, left: margin, header: 708, footer: 708 } } };

// índices de figuras y de tablas (guía de estilo de la memoria), detrás del índice de contenidos
const idx = [];
for (const kind of ["Figura", "Tabla"]) {
  idx.push(new Paragraph({ children: [new PageBreak()] }));
  idx.push(new Paragraph({ spacing: { before: 0, after: 160 },
    children: [new TextRun({ text: kind === "Figura" ? "Índice de figuras" : "Índice de tablas", bold: true, size: 28, color: "1F3864" })] }));
  capList.filter((c) => c[0] === kind).forEach(([k, n, text]) => {
    const t = text;   // título completo: el índice no recorta los pies
    idx.push(new Paragraph({ spacing: { before: 40, after: 0 }, indent: { left: 1134, hanging: 1134, right: 567 },
      tabStops: [{ type: TabStopType.RIGHT, position: 9060, leader: "dot" }],
      children: [new TextRun({ text: `${k} ${n}. ${t}	${PAGES[`${k} ${n}`] || "–"}`, size: 20 })] }));
  });
}
const tocPos = s1.findIndex((x) => x instanceof TableOfContents);
s1.splice(tocPos + 1, 0, ...idx);
const doc = new Document({
  creator: "Santiago", title: "Proyecto ICT - Memoria técnica Rev. 3", features: { updateFields: true },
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
