# Resultados de la validación automática

| Grupo | Comprobación | Resultado | Detalle |
|---|---|---|---|
| RTV | Niveles TDT 47-70 dBµV | CUMPLE | 51.3 – 60.3 |
| RTV | Niveles SAT 47-77 dBµV | CUMPLE | 50.8 – 73.2 |
| RTV | Niveles FM 40-70 dBµV | CUMPLE | 48.5 – 62.3 |
| RTV | Niveles DAB 30-70 dBµV | CUMPLE | 38.4 – 50.4 |
| RTV | Cada PAU tiene exactamente una fila 'mejor' y una 'peor' (sin duplicados) | CUMPLE | 32 filas, 16 PAU |
| RTV | Red duplicada: 2 acometidas por PAU | CUMPLE | 32 acometidas RG-6 |
| TBA | Atenuación 86-860 MHz ≤ 36 dB (árbol-rama) | CUMPLE | 34.9 dB |
| TBA | Atenuación 5-65 MHz ≤ 29 dB (árbol-rama) | CUMPLE | 27.1 dB |
| FO | Balance óptico ≤ 1,55 dB | CUMPLE | 1.37 dB |
| FO | Registro principal: entrada = 2 × salida y módulos suficientes | CUMPLE | salida [48, 8], entrada [48, 48, 8] |
| FO | Cajas de segregación de 4 fibras suficientes en cada RS | CUMPLE | {'RS1': 1, 'RS2': 1, 'RS3': 2, 'RS4': 1, 'RS5': 1, 'RS6': 1, 'RS7': 1, 'RS8': 1} |
| Cables | Pares instalados (52) ≥ necesidad con reserva | CUMPLE | necesidad 40 |
| Cables | Fibras instaladas (52) ≥ necesidad con reserva | CUMPLE | necesidad 44 |
| Cables | Reparto por ramales = plantilla (pares) | CUMPLE | 33 = 33 |
| Cables | Reparto por ramales = plantilla (fibras) | CUMPLE | 36 = 36 |
| Canalización | Principal: ≤ 30 m entre registros | CUMPLE | máx. 22.0 m |
| Canalización | Secundaria: ≤ 15 m y ≤ 2 curvas entre registros | CUMPLE | 15 trazados |
| Tomas | Vivienda = plantilla de tomas del profesor (8 CPT, 2 TBA, 6 RTV, 1 conf., 1 FO) | CUMPLE | {'registros_CPT': 8, 'BAT_dobles': 2, 'conectores_RJ45': 10, 'TBA': 2, 'RTV': 6, 'configurable': 1, 'FO': 1, 'total_registros': 18, 'dist_FO_BATdoble_m': 0.4} |
| Tomas | Al menos 2 BAT dobles (anexo II 3.5.1) | CUMPLE | 2 |
| Tomas | Toma FO a ≤ 0,50 m de una BAT doble | CUMPLE | 0.40 m |
| Tomas | Estancias comunes: ≥ 3 registros y ≥ 1 RTV | CUMPLE | {'ZC1': {'RTV': 2, 'CPT': 2, 'TBA': 1}, 'ZC2': {'RTV': 2, 'CPT': 2, 'TBA': 1}} |
| Mediciones | Registros de toma = 13 × 18 + 10 (EC) | CUMPLE | 244 |
| Mediciones | Códigos de partida únicos y correlativos | CUMPLE | 63 partidas |
| Excel | Plantilla oficial cumplimentada: Calculo_Cables_FO_CPoCPT_CC_TBA_proyecto.xlsx | CUMPLE | entradas correctas y fórmulas originales conservadas |
| Excel | Plantilla oficial cumplimentada: Calculo_Tomas_CC_RTV_CPT_CC_TBA_FO_proyecto.xlsx | CUMPLE | entradas correctas y fórmulas originales conservadas |
| Documentos | Sesion1/ICT_Sesion1.pdf generado | CUMPLE | 6 páginas |
| Coherencia | Sin referencias obsoletas en Sesion1/ICT_Sesion1.pdf | CUMPLE | ninguna |
| Documentos | Sesion2/ICT_Sesion2.pdf generado | CUMPLE | 6 páginas |
| Coherencia | Sin referencias obsoletas en Sesion2/ICT_Sesion2.pdf | CUMPLE | ninguna |
| Documentos | Sesion3/ICT_Sesion3.pdf generado | CUMPLE | 7 páginas |
| Coherencia | Sin referencias obsoletas en Sesion3/ICT_Sesion3.pdf | CUMPLE | ninguna |
| Documentos | Memoria/Memoria_Tecnica_ICT.pdf generado | CUMPLE | 39 páginas |
| Coherencia | Sin referencias obsoletas en Memoria/Memoria_Tecnica_ICT.pdf | CUMPLE | ninguna |
| Coherencia | La memoria recoge el valor de margen RTV | CUMPLE | 3,8 |
| Coherencia | La memoria recoge el valor de atenuación TBA | CUMPLE | 34,9 |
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
| Criterio humano | Simulación CAST60 | MANUAL | programa instalado; simulación pendiente de ejecutar en la interfaz gráfica; guía en Sesion3/CAST60 |
| Criterio humano | Valores de catálogo y precios | MANUAL | hipótesis de cálculo y precios orientativos |
