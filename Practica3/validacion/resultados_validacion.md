# Resultados de la validación automática

| Grupo | Comprobación | Resultado | Detalle |
|---|---|---|---|
| RTV | Niveles TDT 47-70 dBµV | CUMPLE | 53.7 – 63.4 |
| RTV | Niveles SAT 47-77 dBµV | CUMPLE | 51.9 – 71.2 |
| RTV | Niveles FM 40-70 dBµV | CUMPLE | 47.9 – 63.1 |
| RTV | Niveles DAB 30-70 dBµV | CUMPLE | 37.4 – 50.3 |
| RTV | Cada PAU tiene exactamente una fila 'mejor' y una 'peor' (sin duplicados) | CUMPLE | 32 filas, 16 PAU |
| RTV | Red duplicada: 2 acometidas por PAU | CUMPLE | 32 acometidas RG-6 |
| TBA | Atenuación 86-860 MHz ≤ 36 dB (árbol-rama) | CUMPLE | 33.6 dB |
| TBA | Atenuación 5-65 MHz ≤ 29 dB (árbol-rama) | CUMPLE | 26.8 dB |
| FO | Balance óptico ≤ 1,55 dB | CUMPLE | 1.37 dB |
| FO | Registro principal: entrada = 2 × salida y módulos suficientes | CUMPLE | salida [48, 8], entrada [48, 48, 8] |
| FO | Cajas de segregación de 4 fibras suficientes en cada RS | CUMPLE | {'RS1': 1, 'RS2': 1, 'RS3': 1, 'RS4': 1, 'RS5': 1, 'RS6': 1, 'RS7': 1, 'RS8': 1} |
| Cables | Pares instalados (52) ≥ necesidad con reserva | CUMPLE | necesidad 40 |
| Cables | Fibras instaladas (52) ≥ necesidad con reserva | CUMPLE | necesidad 44 |
| Cables | Reparto por ramales = plantilla (pares) | CUMPLE | 33 = 33 |
| Cables | Reparto por ramales = plantilla (fibras) | CUMPLE | 36 = 36 |
| Canalización | Principal: ≤ 30 m entre registros | CUMPLE | máx. 21.9 m |
| Canalización | Secundaria: ≤ 15 m y ≤ 2 curvas entre registros | CUMPLE | 15 trazados |
| Tomas | Vivienda = plantilla de tomas del profesor (8 CPT, 2 TBA, 6 RTV, 1 conf., 1 FO) | CUMPLE | {'registros_CPT': 8, 'BAT_dobles': 2, 'conectores_RJ45': 10, 'TBA': 2, 'RTV': 6, 'configurable': 1, 'FO': 1, 'total_registros': 18, 'dist_FO_BATdoble_m': 0.4} |
| Tomas | Al menos 2 BAT dobles (anexo II 3.5.1) | CUMPLE | 2 |
| Tomas | Toma FO a ≤ 0,50 m de una BAT doble | CUMPLE | 0.40 m |
| Tomas | Estancias comunes: ≥ 3 registros y ≥ 1 RTV | CUMPLE | {'ZC1': {'RTV': 2, 'CPT': 2, 'TBA': 1}, 'ZC2': {'RTV': 2, 'CPT': 2, 'TBA': 1}} |
| Mediciones | Registros de toma = 13 × 18 + 10 (EC) | CUMPLE | 244 |
| Mediciones | Códigos de partida únicos y correlativos | CUMPLE | 62 partidas |
| Rev. 3 | Exactamente 13 viviendas, 1 local y 2 zonas comunes edificadas | CUMPLE | 13 viv., 1 local, 2 EC |
| Rev. 3 | Todos los usuarios servidos una sola vez (sin omisiones ni duplicados) | CUMPLE | 16 usuarios |
| Rev. 3 | Ningún punto de distribución atiende a más de 2 usuarios | CUMPLE | RS1:2, RS2:2, RS3:2, RS4:1, RS5:2, RS6:2, RS7:2, RS8:2 |
| Rev. 3 | ZC2 tiene su propio punto de distribución | CUMPLE | RS4 |
| Rev. 3 | El local LC1 comparte punto con una vivienda | CUMPLE | LC1, V07 |
| Rev. 3 | Cada punto tiene sus 2 registros físicos (RSn-I y RSn-S) con nombre único | CUMPLE | 8 arquetas RSn-I + 8 registros RSn-S |
| Rev. 3 | Presupuesto: 1 registro superior por punto y arquetas = RCD1 + RCD2 + RSn-I + AI | CUMPLE | 8 registros superiores · 16 arquetas enterradas |
| Rev. 3 | Identificadores de registros únicos | CUMPLE | 30 identificadores |
| Rev. 3 | Las cuatro redes usan los mismos puntos de distribución | CUMPLE | RS1, RS2, RS3, RS4, RS5, RS6, RS7, RS8 |
| Rev. 3 | Conexiones realizables: salidas = usuarios + cargas de 75 Ω (RTV y TBA) | CUMPLE | RTV OK · TBA OK |
| Rev. 3 | Sin elementos de 4 salidas innecesarios (máx. 2 usuarios por punto) | CUMPLE | todos los derivadores y repartidores son de 2 salidas |
| Rev. 3 | Una única cabecera RTV (1 mezclador 3E/2S y 1 equipo de amplificación) | CUMPLE | 1 mezclador · 1 equipo monocanal |
| Rev. 3 | Repartidores del RITU justificados: 2 salidas de mezclador × 2 ramales = 4 troncales | CUMPLE | 1 repartidor por cable en el RITU |
| Rev. 3 | Criterio de los 30 pares aplicado (≥ 30 → multipares en árbol-rama) | CUMPLE | 40 pares con reserva ≥ 30 |
| Rev. 3 | Cable multipar de 25 pares suficiente en cada ramal con reserva del 20 % | CUMPLE | Norte 14×1,2=16.8 · Sur 17×1,2=20.4 |
| Rev. 3 | Mejor y peor toma identificadas en cada PAU con su estancia | CUMPLE | 16 PAU |
| Rev. 3 | Excel general: hoja Ramales con 2 usuarios como máximo por punto | CUMPLE | 8 puntos |
| Rev. 3 | Presupuesto (PDF) = mediciones del diseño | CUMPLE | 71.509,88 € |
| Rev. 3 | Presentación final con exactamente 11 diapositivas | CUMPLE | 11 diapositivas |
| Rev. 3 | Guía de las cinco correcciones del profesor | CUMPLE | Defensa/Guia_Correcciones_Profesor.pdf |
| Excel | Plantilla oficial cumplimentada: Calculo_Cables_FO_CPoCPT_CC_TBA_proyecto.xlsx | CUMPLE | entradas correctas y fórmulas originales conservadas |
| Excel | Plantilla oficial cumplimentada: Calculo_Tomas_CC_RTV_CPT_CC_TBA_FO_proyecto.xlsx | CUMPLE | entradas correctas y fórmulas originales conservadas |
| Documentos | Sesion1/ICT_Sesion1.pdf generado | CUMPLE | 6 páginas |
| Coherencia | Sin referencias obsoletas en Sesion1/ICT_Sesion1.pdf | CUMPLE | ninguna |
| Documentos | Sesion2/ICT_Sesion2.pdf generado | CUMPLE | 6 páginas |
| Coherencia | Sin referencias obsoletas en Sesion2/ICT_Sesion2.pdf | CUMPLE | ninguna |
| Documentos | Sesion3/ICT_Sesion3.pdf generado | CUMPLE | 7 páginas |
| Coherencia | Sin referencias obsoletas en Sesion3/ICT_Sesion3.pdf | CUMPLE | ninguna |
| Documentos | Memoria/Memoria_Tecnica_ICT.pdf generado | CUMPLE | 41 páginas |
| Coherencia | Sin referencias obsoletas en Memoria/Memoria_Tecnica_ICT.pdf | CUMPLE | ninguna |
| Coherencia | La memoria recoge el valor de margen RTV | CUMPLE | 4,9 |
| Coherencia | La memoria recoge el valor de atenuación TBA | CUMPLE | 33,6 |
| Coherencia | La memoria recoge el valor de balance óptico | CUMPLE | 1,37 |
| Integridad | Material del profesor sin modificar | CUMPLE | 15 archivos |
| Scripts | fuentes/sesion1/generar_planos.py | CUMPLE | existe |
| Scripts | fuentes/sesion1/exportar_pdf.py | CUMPLE | existe |
| Scripts | fuentes/sesion2/diseno_ict.py | CUMPLE | existe |
| Scripts | fuentes/sesion2/generar_sesion2.py | CUMPLE | existe |
| Scripts | fuentes/sesion2/generar_xlsx.py | CUMPLE | existe |
| Scripts | fuentes/sesion2/generar_memoria.js | CUMPLE | existe |
| Scripts | fuentes/calculos/rellenar_plantillas.py | CUMPLE | existe |
| Scripts | fuentes/documentos/generar_documentos.py | CUMPLE | existe |
| Scripts | fuentes/documentos/exportar_memoria_pdf.py | CUMPLE | existe |
| Scripts | fuentes/documentos/paginas_indices.py | CUMPLE | existe |
| Scripts | fuentes/entregables/organizar_entregables.py | CUMPLE | existe |
| Scripts | fuentes/entregables/svg_a_dxf.py | CUMPLE | existe |
| Scripts | fuentes/cast60/generar_cast60.py | CUMPLE | existe |
| Scripts | generar_todo.ps1 | CUMPLE | existe |
| Entregables | Sesion1: PDF, PNG, SVG y DXF por lámina | CUMPLE | 5 láminas completas |
| Entregables | Sesion1: SVG individuales idénticos a Planos/ | CUMPLE | SHA-256 iguales |
| Entregables | Sesion1: PDF individuales = páginas del PDF completo | CUMPLE | 5 páginas + portada |
| Entregables | Sesion2: PDF, PNG, SVG y DXF por lámina | CUMPLE | 5 láminas completas |
| Entregables | Sesion2: SVG individuales idénticos a Planos/ | CUMPLE | SHA-256 iguales |
| Entregables | Sesion2: PDF individuales = páginas del PDF completo | CUMPLE | 5 páginas + portada |
| Entregables | Sesion3: PDF, PNG, SVG y DXF por lámina | CUMPLE | 6 láminas completas |
| Entregables | Sesion3: SVG individuales idénticos a Planos/ | CUMPLE | SHA-256 iguales |
| Entregables | Sesión 1: modelo 3D y cuadro de superficies | CUMPLE | OBJ/MTL y Cuadro_Superficies.xlsx/.csv |
| Entregables | Sesión 2: detalles constructivos (ICT-07 e ICT-16) | CUMPLE | PDF, PNG y DXF de cada detalle |
| CAST60 | Guía de configuración y valores exactos | CUMPLE | PDF, Markdown y Excel |
| CAST60 | Estado declarado coherente con los archivos reales | CUMPLE | pendiente: 0 capturas, 0 .rtv |
| CAST60 | Sin resultados de CAST60 sin proyecto .rtv que los respalde | CUMPLE | no hay memoria de simulación sin .rtv |
| CAST60 | Sin archivos del programa en el repositorio | CUMPLE | solo proyecto .rtv, capturas y documentos propios |
| Criterio humano | Revisión visual de todas las páginas | MANUAL | hecha en esta revisión; ver informe de auditoría |
| Criterio humano | Simulación CAST60 | MANUAL | programa instalado; simulación de la Rev. 3 pendiente de ejecutar en la interfaz gráfica (guía actualizada en Sesion3/CAST60; el .rtv del 04/12 es de la agrupación anterior) |
| Criterio humano | Valores de catálogo y precios | MANUAL | hipótesis de cálculo y precios orientativos |
