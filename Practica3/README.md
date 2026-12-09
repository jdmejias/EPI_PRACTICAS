# Práctica 3 · Proyecto ICT (Infraestructura Común de Telecomunicaciones)

Conjunto de **13 viviendas unifamiliares**, un **local comercial (LC1)** y dos zonas comunes edificadas: **ZC1, salón social** (aloja el RITU) y **ZC2, gimnasio con jardín**. Versión vigente: **Rev. 3 (09/12/2026)**, que incorpora la segunda revisión del profesor: como máximo **2 usuarios por punto de distribución** (8 puntos RS1–RS8; ZC2 con punto propio y el local agrupado con V07), **dos registros físicos por punto** (arqueta enterrada RSn-I + registro superior RSn-S), justificación de los repartidores del RITU y red de pares en **árbol-rama** por superar 30 pares. Explicación en `Defensa/Guia_Correcciones_Profesor.pdf`.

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
| `Defensa/Guia_Correcciones_Profesor.pdf` | Guía de las cinco correcciones de la segunda revisión del profesor, con imágenes de antes y después (`Guia_Correcciones_Material/`) |
| `Defensa/Guia_Defensa_ICT.pdf` | Guía didáctica para la defensa ante el profesor |
| `Defensa/Presentacion_Final/` | Presentación de la defensa (PPTX editable de 11 diapositivas con notas y PDF), guion de la exposición, preguntas probables, material visual y generador |
| `validacion/` | Resultados de la validación automática e integridad del material del profesor |
| `fuentes/` | Scripts que regeneran todo (`generar_todo.ps1`) |

## Resultados principales (Rev. 3)

| Concepto | Valor |
|---|---|
| Puntos de distribución | 8 (máx. 2 usuarios): RS1 V01-V02 · RS2 V03-V04 · RS3 V05-V06 · RS4 ZC2 · RS5 LC1-V07 · RS6 V08-V09 · RS7 V10-V11 · RS8 V12-V13; ZC1 desde el RITU · 8 arquetas RSn-I + 8 registros RSn-S |
| PAU más alejado | V13 · 159,1 m (> 100 m → red de cables de pares; 40 pares ≥ 30 → multipares en árbol-rama) |
| RTV | Red duplicada (2 cables por PAU) · margen 4,9 dB (TDT/SAT) y 6,9 dB (FM/DAB) · peor toma V13 a 2150 MHz |
| CC-TBA (árbol-rama) | 33,6 dB (86–860 MHz, ≤ 36) · 26,8 dB (5–65 MHz, ≤ 29) |
| Fibra óptica | G.657.A2 · balance 1,37 dB (≤ 1,55) · 8 cajas de 4 fibras (una por punto) |
| Cables instalados | 52 pares (40 necesarios) · 52 fibras (44 necesarias) · 18 coaxiales TBA |
| Tomas por vivienda | 18 registros: 6 RTV, 8 CPT (2 BAT dobles, 10 RJ45), 2 TBA, 1 FO, 1 configurable |
| Presupuesto | 71.509,88 € IVA incluido (precios orientativos; Rev. 2: 69.463,93 €) |
| Validación | 85 comprobaciones automáticas, todas cumplen, y 3 revisiones manuales (`validacion/resultados_validacion.md`) |

## Regenerar

Desde esta carpeta, en PowerShell: `.\generar_todo.ps1`. Requiere Python 3 (ezdxf, shapely, pymupdf, openpyxl, python-pptx, Pillow), Microsoft Edge, Microsoft PowerPoint (PDF de la presentación), LibreOffice y Node.js con el paquete npm `docx` (indicar su carpeta `node_modules` en `NODE_PATH`). Las plantillas oficiales del profesor deben estar en `..\MaterialEpiProyecto`.

## Estado y limitaciones

- **CAST60:** la demo v3.4.1.0 está instalada. La guía (`Sesion3/CAST60/Guia_Configuracion`) está actualizada a la Rev. 3: 2 portales, portal 1 con 5 plantas equivalentes (RITU-ZC1, RS1–RS4) y portal 2 con 4 (RS5–RS8). El proyecto que guardó el grupo el 04/12 corresponde a la agrupación anterior y se conserva en `Proyecto/Anterior_Rev2/` sin usarse. **La simulación de la Rev. 3 está pendiente** (se hace a mano en la interfaz gráfica): faltan el `.rtv`, las 11 capturas y la memoria de la simulación; no se presenta ningún resultado de CAST60.
- **Hipótesis y precios:** las pérdidas de cables y elementos pasivos son hipótesis de cálculo coherentes con el material de la asignatura, y los precios son orientativos.
- **Visio:** no se generan archivos Visio. Los planos editables son SVG con capas y DXF.
- **Revisión humana:** la redacción (rúbrica C16) y el ensayo de la defensa quedan para el grupo. En las diapositivas 6–8 los rótulos pequeños de los esquemas se leen mal desde lejos; los datos clave están repetidos en los cuadros de la derecha.
- **Material del profesor:** se usa en local (`..\MaterialEpiProyecto`) y no se publica, porque el repositorio es público.
- **Versiones anteriores:** recuperables en el historial de Git; la etiqueta `backup/ict-pre-consolidacion-2026-12-02` apunta a la versión anterior (`924d331`).
