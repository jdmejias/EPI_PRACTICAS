# Sesión 2 · Proyecto ICT (elementos, planos, pliego y presupuesto)

Conjunto de 13 viviendas unifamiliares + LC1 + ZC1/ZC2. Todo se dibuja sobre la base de la Sesión 1 (misma geometría).

## Entregables
* `Memoria_Sesion2_ICT.docx` — apartados 1.1 (completado), 1.2.1–1.2.5, 2.4–2.11 (figuras), 3 (pliego) y 4 (presupuesto). Formato de la guía: Arial 11, interlineado 1,15, márgenes 2,5 cm. Al abrir en Word, aceptar la actualización de campos para generar el índice.
* `ICT_Sesion2_Planos_y_Esquemas.pdf` — 10 láminas A3 (ICT-06 a ICT-15).
* `Calculo_ICT_Sesion2.xlsx` — plantilla de cables del profesor con nuestros datos, reparto por ramales, niveles RTV y presupuesto (todo con fórmulas; celdas azules/amarillas = entradas).
* `ICT_06 … ICT_15 *.svg` — láminas vectoriales con capas (Inkscape; Visio las importa como SVG). `previsualizacion_png/` — PNG a 150 ppp.

| Lámina | Apartado | Contenido |
|---|---|---|
| ICT-06 | 2.4 a | Canalización y recintos sobre el plano general 2.2 |
| ICT-07 | 2.4 b | Detalle LC1 / ZC1 (AE, RE, RITU, RCD1) / ZC2 |
| ICT-08 / 09 | 2.5 | Red interior de usuario PB / P1 sobre el plano 2.3 |
| ICT-10 … 13 | 2.6–2.9 | Esquemas RTV, CP, CC-TBA, FO |
| ICT-14 / 15 | 2.10 / 2.11 | Esquemas del RITU y del RTR |

## Decisiones principales
* RITU (2000×1500×500) en ZC1; AE 400×400×600 y 4×ø63 hasta RE y RITU.
* Canalización principal 6×ø50 en dos ramales (Norte RS1–RS3, Sur RS8, RS4–RS7) desde RCD1; RS = arquetas 400×400×600 en acera.
* Canalización secundaria 4×ø25 por PAU; RTR 500×600×80 en el vestíbulo de PB; red interior en estrella con tubos ø20 (17 registros de toma por vivienda).
* PAU más alejado (V13) a 158 m del RITU (> 100 m) → telefonía con **cables de pares (CP)**.
* Cables: 33 pares (40 con reserva; 52 instalados), 18 coaxiales TBA, 36 fibras (44 con reserva; 52 instaladas).

## Regenerar
```
cd fuentes
python generar_sesion2.py ../../Sesion1_Esquemas ..        # láminas SVG/PNG/PDF (necesita rsvg-convert)
python generar_xlsx.py ../Calculo_ICT_Sesion2.xlsx
node generar_memoria.js .. ../Memoria_Sesion2_ICT.docx     # necesita el paquete npm "docx"
```
`diseno_ict.py` es la fuente única de datos (posiciones, trazados, cálculos y mediciones).
Pendiente: no se han generado DXF ni VSDX en esta sesión (no había ezdxf disponible); los precios del presupuesto son orientativos.
