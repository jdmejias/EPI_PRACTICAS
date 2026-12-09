# Práctica 3 · Proyecto ICT (Infraestructura Común de Telecomunicaciones)

Conjunto de **13 viviendas unifamiliares**, un **local comercial (LC1)** y dos zonas comunes edificadas: **ZC1, salón social** (aloja el RITU) y **ZC2, gimnasio con jardín**. Versión vigente: **Rev. 2 (02/12/2026)**, auditada con el material oficial de la asignatura, las indicaciones del profesor y el RD 346/2011.

## Entregables

| Carpeta / archivo | Contenido |
|---|---|
| `Sesion1/ICT_Sesion1.pdf` | Sesión 1: datos de la edificación y planos 2.1–2.3 (ICT-01 a ICT-05) |
| `Sesion1/{Planos_PDF, Figuras_PNG, Editables_SVG, Editables_DXF}` | Cada lámina por separado: PDF, PNG a 300 ppp, SVG con capas y DXF |
| `Sesion1/Modelos_3D/` · `Sesion1/Material_Complementario/` | Modelo OBJ del conjunto y cuadro de superficies (Excel y CSV) |
| `Sesion2/ICT_Sesion2.pdf` | Sesión 2: canalización y recintos (2.4), red interior (2.5) y detalle del registro secundario (ICT-06 a 09, ICT-16) |
| `Sesion2/{Planos_PDF, Figuras_PNG, Editables_SVG, Editables_DXF}` · `Detalles_Constructivos/` | Láminas individuales y detalles ICT-07 e ICT-16 |
| `Sesion3/ICT_Sesion3.pdf` | Sesiones 3 y 4: esquemas RTV, CP, CC-TBA, FO, RITU y RTR (2.6–2.11, ICT-10 a 15), también por separado |
| `Sesion3/Calculos/` | Plantillas oficiales de cables y tomas cumplimentadas |
| `Sesion3/CAST60/` | Simulación RTV con CAST60: guía con valores exactos, equivalencias, referencia teórica, proyecto, capturas y memoria |
| `Memoria/Memoria_Tecnica_ICT.pdf` · `.docx` | Memoria completa: datos, elementos de la ICT, cálculos, planos, pliego, presupuesto y bibliografía |
| `Calculos/Calculo_ICT.xlsx` | Cálculo general: cables, ramales, niveles RTV (TDT/SAT/FM/DAB), atenuación TBA, tomas y FO, comprobaciones y presupuesto |
| `Calculos/diseno_ict.json` | Datos de diseño de los que salen todos los documentos |
| `Presupuesto/Presupuesto_y_Mediciones.pdf` | Mediciones y presupuesto (precios orientativos) |
| `Planos/` | Carpeta maestra de la que salen las copias por sesión (`INDICE_LAMINAS.md`) |
| `Auditoria/` | Informe de auditoría técnica, resolución de tareas pendientes y matriz de rúbricas |
| `Defensa/Guia_Defensa_ICT.pdf` | Guía didáctica para la defensa ante el profesor |
| `Defensa/Presentacion_Final/` | Presentación de la defensa (PPTX editable de 11 diapositivas con notas y PDF), guion de la exposición, preguntas probables, material visual y generador |
| `validacion/` | Resultados de la validación automática e integridad del material del profesor |
| `fuentes/` | Scripts que regeneran todo (`generar_todo.ps1`) |

## Resultados principales (Rev. 2)

| Concepto | Valor |
|---|---|
| PAU más alejado | V13 · 159,1 m (> 100 m → red de cables de pares) |
| RTV | Red duplicada (2 cables por PAU) · margen 3,8 dB (TDT/SAT) y 7,7 dB (FM/DAB) |
| CC-TBA (árbol-rama) | 34,9 dB (86–860 MHz, ≤ 36) · 27,1 dB (5–65 MHz, ≤ 29) |
| Fibra óptica | G.657.A2 · balance 1,37 dB (≤ 1,55) · 9 cajas de 4 fibras |
| Cables instalados | 52 pares (40 necesarios) · 52 fibras (44 necesarias) · 18 coaxiales TBA |
| Tomas por vivienda | 18 registros: 6 RTV, 8 CPT (2 BAT dobles, 10 RJ45), 2 TBA, 1 FO, 1 configurable |
| Presupuesto | 69.463,93 € IVA incluido (precios orientativos) |
| Validación | 65 comprobaciones automáticas, todas cumplen, y 3 revisiones manuales (`validacion/resultados_validacion.md`) |

## Regenerar

Desde esta carpeta, en PowerShell: `.\generar_todo.ps1`. Requiere Python 3 (ezdxf, shapely, pymupdf, openpyxl), Microsoft Edge, LibreOffice y Node.js con el paquete npm `docx`. Las plantillas oficiales del profesor deben estar en `..\MaterialEpiProyecto`.

## Estado y limitaciones

- **CAST60:** la demo v3.4.1.0 está instalada. La configuración (2 portales, un RS por planta equivalente, distancias medidas) está en `Sesion3/CAST60/Guia_Configuracion`, El grupo ha guardado el proyecto `Sesion3/CAST60/Proyecto/PRACTICACAST.rtv`, pero todavía **no se han incorporado las capturas ni los resultados**, por lo que no se presenta ningún resultado de CAST60 (tampoco en la presentación). Faltan las 11 capturas y la memoria de la simulación.
- **Hipótesis y precios:** las pérdidas de cables y elementos pasivos son hipótesis de cálculo coherentes con el material de la asignatura, y los precios son orientativos.
- **Visio:** no se generan archivos Visio. Los planos editables son SVG con capas y DXF.
- **Revisión humana:** la redacción (rúbrica C16) y el ensayo de la defensa quedan para el grupo. En las diapositivas 6–8 los rótulos pequeños de los esquemas se leen mal desde lejos; los datos clave están repetidos en los cuadros de la derecha.
- **Material del profesor:** se usa en local (`..\MaterialEpiProyecto`) y no se publica, porque el repositorio es público.
- **Versiones anteriores:** recuperables en el historial de Git; la etiqueta `backup/ict-pre-consolidacion-2026-12-02` apunta a la versión anterior (`924d331`).
