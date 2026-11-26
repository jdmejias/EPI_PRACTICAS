# Proyecto ICT · Versión corregida (Rev. 1, 26/11/2026)

Correcciones tras la revisión de los planos con el profesor. Los originales (`../Sesion1_Esquemas`, `../Sesion2_ICT`) no se han modificado. Sus huellas SHA-256 están en `validacion/hashes_originales.txt` y coinciden antes y después.

## Documentos finales
| Archivo | Contenido |
|---|---|
| `ICT_Sesion1_Corregida.pdf` | Portada + ICT-01 a ICT-05 (salón social ZC1, gimnasio ZC2 con jardín, cuadro de superficies) |
| `ICT_Sesion2_Planos_y_Esquemas_Corregidos.pdf` | ICT-06 a ICT-16 (A3 vectorial; ICT-16 nueva: detalle del registro secundario) |
| `Memoria_Tecnica_ICT_Actualizada.pdf` (+ `Sesion2/…docx`) | Memoria con cálculos, comprobaciones normativas, planos 2.1–2.12, pliego y presupuesto |
| `Informe_de_Correcciones_ICT.pdf` | Cambios, criterios (profesor / norma / diseño), comparación antes-después y validaciones |
| `Guia_Defensa_ICT.pdf` | Explicación sencilla y preguntas probables del profesor |
| `Sesion2/Calculo_ICT_Rev1.xlsx` | Cables, ramales, niveles RTV, presupuesto y hoja «Comprobaciones Rev1» |

## Trazabilidad de los cambios
| Cambio | Origen | Dónde |
|---|---|---|
| ZC1 salón social; ZC2 gimnasio de 8 × 6 m + jardín de 204 m² | Profesor | `fuentes/sesion1/generar_planos.py` (GYM, textos, cuadro de superficies, 3D) |
| RTR ZC2 interior; RTV en ZC2; 5 tomas en cada estancia común | Profesor + RD 346/2011, anexo III 5.11 y 5.13 | `diseno_ict.py` (`rtr_world`, `TOMAS_EC`, `PAU_NEEDS`) |
| RTV en LC1: PAU con distribuidor de 2 salidas, reserva en RS8, sin tomas | Profesor + anexo I 3.5.2, anexo III 5.13 | `diseno_ict.py` (`LC1_TOMA_FUTURA`), ICT-07/10/15 |
| RS = arqueta 400×400×600 + registro de superficie 450×450×150 IP55 IK10 | Profesor + anexo III 5.8 y 6.6 b) | `RS_SUP`, `conexion_len`, ICT-06/07/16 |
| Arquetas intermedias AI1–AI6 (registro cada 30 m) | Anexo III 5.8 c) | `arquetas_intermedias()` |
| Registros de paso (≤ 2 curvas y ≤ 15 m) | Anexo III 5.10 | `secundaria_path()`, `registros_paso()` |
| Repartidor al final de cada ramal (RS3 de 4 salidas, RS7 de 2 salidas) | Diseño (margen RTV) | `rtv_levels()` |
| Uso de los 6 tubos de la principal; RE en arqueta; 16 PAU para dimensionar la canalización | Anexo III 5.7.1, 5.4.1 y nota 1 | memoria 1.2.5 |

## Regenerar
```
cd fuentes/sesion1 && python generar_planos.py ../../Sesion1 && python exportar_pdf.py ../../Sesion1 ../../ICT_Sesion1_Corregida.pdf
cd ../sesion2 && python generar_sesion2.py ../../Sesion1 ../../Sesion2 ../../ICT_Sesion2_Planos_y_Esquemas_Corregidos.pdf
python generar_xlsx.py ../../Sesion2/Calculo_ICT_Rev1.xlsx
node generar_memoria.js ../../Sesion2 ../../Sesion2/Memoria_Tecnica_ICT_Actualizada.docx ../../Sesion1/previsualizacion_png   # requiere el paquete npm "docx"
cd ../.. && python fuentes/documentos/generar_informes.py .
```
Los PDF se imprimen en vectorial con Microsoft Edge (headless). La memoria en PDF se exporta con LibreOffice, que además actualiza el índice.

## Limitaciones
- Las pérdidas de cables y elementos pasivos son valores típicos de catálogo (hipótesis de cálculo) y los precios son orientativos.
- Los archivos Visio (`.vsdx`) no se han regenerado porque Visio no está instalado; se entregan SVG y DXF actualizados, que Visio puede importar.
