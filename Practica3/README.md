# Práctica 3 · Proyecto ICT (Infraestructura Común de Telecomunicaciones)

Conjunto de **13 viviendas unifamiliares**, un **local comercial (LC1)** y dos zonas comunes edificadas: **ZC1, salón social** (aloja el RITU) y **ZC2, gimnasio con jardín**. Versión vigente: **Rev. 2 (02/12/2026)**, auditada con el material oficial de la asignatura, las indicaciones del profesor y el RD 346/2011.

## Entregables

| Carpeta / archivo | Contenido |
|---|---|
| `Sesion1/ICT_Sesion1.pdf` | Sesión 1: datos de la edificación y planos 2.1–2.3 (ICT-01 a ICT-05) |
| `Sesion2/ICT_Sesion2.pdf` | Sesión 2: canalización y recintos (2.4), red interior (2.5) y detalle del registro secundario (ICT-06 a 09, ICT-16) |
| `Sesion3/ICT_Sesion3.pdf` | Sesiones 3 y 4: esquemas RTV, CP, CC-TBA, FO, RITU y RTR (2.6–2.11, ICT-10 a 15) |
| `Sesion3/Calculos/` | Plantillas oficiales de cables y tomas cumplimentadas, y datos para CAST60 |
| `Memoria/Memoria_Tecnica_ICT.pdf` · `.docx` | Memoria completa: datos, elementos de la ICT, cálculos, planos, pliego, presupuesto y bibliografía |
| `Calculos/Calculo_ICT.xlsx` | Cálculo general: cables, ramales, niveles RTV (TDT/SAT/FM/DAB), atenuación TBA, tomas y FO, comprobaciones y presupuesto |
| `Calculos/diseno_ict.json` | Datos de diseño de los que salen todos los documentos |
| `Presupuesto/Presupuesto_y_Mediciones.pdf` | Mediciones y presupuesto (precios orientativos) |
| `Planos/` | Láminas SVG con capas, PNG, DXF y modelo 3D (OBJ) |
| `Auditoria/` | Informe de auditoría técnica, resolución de tareas pendientes y matriz de rúbricas |
| `Defensa/Guia_Defensa_ICT.pdf` | Guía didáctica para la defensa ante el profesor |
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
| Validación | 51 comprobaciones automáticas, todas cumplen (`validacion/resultados_validacion.md`) |

## Regenerar

Desde esta carpeta, en PowerShell: `.\generar_todo.ps1`. Requiere Python 3 (ezdxf, shapely, pymupdf, openpyxl), Microsoft Edge, LibreOffice y Node.js con el paquete npm `docx`. Las plantillas oficiales del profesor deben estar en `..\MaterialEpiProyecto`.

## Estado y limitaciones

- **CAST60:** el instalador de la demo está en la carpeta local, pero el programa es gráfico e interactivo y **no se ha ejecutado**. Los datos de entrada y los resultados esperados están en `Sesion3/Calculos/Datos_CAST60.pdf`. La simulación queda pendiente.
- **Hipótesis y precios:** las pérdidas de cables y elementos pasivos son hipótesis de cálculo coherentes con el material de la asignatura, y los precios son orientativos.
- **Visio:** no se generan archivos Visio. Los planos editables son SVG con capas y DXF.
- **Revisión humana:** la redacción (rúbrica C16) y las diapositivas de la defensa (C5) quedan para el grupo.
- **Material del profesor:** se usa en local (`..\MaterialEpiProyecto`) y no se publica, porque el repositorio es público.
- **Versiones anteriores:** recuperables en el historial de Git; la etiqueta `backup/ict-pre-consolidacion-2026-12-02` apunta a la versión anterior (`924d331`).
