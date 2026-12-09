# Guía de configuración de la simulación RTV con CAST60

Proyecto ICT · Rev. 3 · 09/12/2026. Versión editable de `Guia_Configuracion_CAST60.pdf` (mismo contenido técnico).

> **Estado:** CAST60 v3.4.1.0 instalado; la simulación todavía no se ha ejecutado. Ningún valor de este documento es un resultado de CAST60.

## Equivalencias CAST60 ↔ urbanización

| Portal CAST60 | Planta equivalente | Usuario CAST60 | Usuario real | Registro | Distancia real RITU–PAU (m) | Acometida RS–PAU (m) | Observaciones |
|---|---|---|---|---|---|---|---|
| Portal 1 (Norte) | Planta 5 | Vivienda 1 | ZC1 | RITU (ZC1) | 6,9 | 8,90 | Derivador en el RITU, en cabeza del ramal Norte (conexión directa desde la cabecera); 2 tomas |
| Portal 1 (Norte) | Planta 4 | Vivienda 1 | V01 | RS1 | 68,6 | 16,21 | Vivienda unifamiliar (PB + P1), 6 tomas RTV |
| Portal 1 (Norte) | Planta 4 | Vivienda 2 | V02 | RS1 | 68,2 | 15,75 | Vivienda unifamiliar (PB + P1), 6 tomas RTV |
| Portal 1 (Norte) | Planta 3 | Vivienda 1 | V03 | RS2 | 100,6 | 16,21 | Vivienda unifamiliar (PB + P1), 6 tomas RTV |
| Portal 1 (Norte) | Planta 3 | Vivienda 2 | V04 | RS2 | 100,2 | 15,75 | Vivienda unifamiliar (PB + P1), 6 tomas RTV |
| Portal 1 (Norte) | Planta 2 | Vivienda 1 | V05 | RS3 | 132,6 | 16,21 | Vivienda unifamiliar (PB + P1), 6 tomas RTV |
| Portal 1 (Norte) | Planta 2 | Vivienda 2 | V06 | RS3 | 132,2 | 15,75 | Vivienda unifamiliar (PB + P1), 6 tomas RTV |
| Portal 1 (Norte) | Planta 1 | Vivienda 1 | ZC2 | RS4 | 151,5 | 13,21 | Único usuario del RS4, punto propio al final del ramal Norte (repartidor); 2 tomas |
| Portal 2 (Sur) | Planta 4 | Vivienda 1 | LC1 | RS5 | 72,5 | 27,59 | Comparte RS5 con V07. Local sin red interior: tras generar, borrar repartidor y toma y dejar el PAU con cargas 75 Ω |
| Portal 2 (Sur) | Planta 4 | Vivienda 2 | V07 | RS5 | 63,1 | 18,21 | Vivienda unifamiliar (PB + P1), 6 tomas RTV |
| Portal 2 (Sur) | Planta 3 | Vivienda 1 | V08 | RS6 | 94,7 | 17,75 | Vivienda unifamiliar (PB + P1), 6 tomas RTV |
| Portal 2 (Sur) | Planta 3 | Vivienda 2 | V09 | RS6 | 95,1 | 18,21 | Vivienda unifamiliar (PB + P1), 6 tomas RTV |
| Portal 2 (Sur) | Planta 2 | Vivienda 1 | V10 | RS7 | 126,7 | 17,75 | Vivienda unifamiliar (PB + P1), 6 tomas RTV |
| Portal 2 (Sur) | Planta 2 | Vivienda 2 | V11 | RS7 | 127,1 | 18,21 | Vivienda unifamiliar (PB + P1), 6 tomas RTV |
| Portal 2 (Sur) | Planta 1 | Vivienda 1 | V12 | RS8 | 158,7 | 17,75 | Vivienda unifamiliar (PB + P1), 6 tomas RTV |
| Portal 2 (Sur) | Planta 1 | Vivienda 2 | V13 | RS8 | 159,1 | 18,21 | Vivienda unifamiliar (PB + P1), 6 tomas RTV |

## Asistente ICT

- Pantalla 1: Nº de portales = 2; portal con la cabecera = 1; reamplificación sin marcar.
- Pantalla 2: portal 1 → 5 plantas, 1,0 m hasta el primer elemento; portal 2 → 4 plantas, 50,4 m.

### Portal 1 (Norte)

| Planta | Registro | Nº viviendas | Metros entre plantas | Vivienda: metros RS–PAU · tomas |
|---|---|---|---|---|
| Planta 5 | RITU (ZC1) | 1 | 57,9 | ZC1: 8,90 m · 2 tomas (4,15 · 13,75) |
| Planta 4 | RS1 | 2 | 37,5 | V01: 16,21 m · 6 tomas (5,04 · 3,74 · 5,76 · 5,04 · 3,74 · 5,76); V02: 15,75 m · 6 tomas (5,04 · 3,74 · 5,76 · 5,04 · 3,74 · 5,76) |
| Planta 3 | RS2 | 2 | 37,5 | V03: 16,21 m · 6 tomas (5,04 · 3,74 · 5,76 · 5,04 · 3,74 · 5,76); V04: 15,75 m · 6 tomas (5,04 · 3,74 · 5,76 · 5,04 · 3,74 · 5,76) |
| Planta 2 | RS3 | 2 | 27,4 | V05: 16,21 m · 6 tomas (5,04 · 3,74 · 5,76 · 5,04 · 3,74 · 5,76); V06: 15,75 m · 6 tomas (5,04 · 3,74 · 5,76 · 5,04 · 3,74 · 5,76) |
| Planta 1 | RS4 | 1 | — | ZC2: 13,21 m · 2 tomas (8,73 · 12,35) |

### Portal 2 (Sur)

| Planta | Registro | Nº viviendas | Metros entre plantas | Vivienda: metros RS–PAU · tomas |
|---|---|---|---|---|
| Planta 4 | RS5 | 2 | 37,5 | LC1: 27,59 m · PAU con cargas 75 Ω; V07: 18,21 m · 6 tomas (5,04 · 3,74 · 5,76 · 5,04 · 3,74 · 5,76) |
| Planta 3 | RS6 | 2 | 37,5 | V08: 17,75 m · 6 tomas (5,04 · 3,74 · 5,76 · 5,04 · 3,74 · 5,76); V09: 18,21 m · 6 tomas (5,04 · 3,74 · 5,76 · 5,04 · 3,74 · 5,76) |
| Planta 2 | RS7 | 2 | 37,5 | V10: 17,75 m · 6 tomas (5,04 · 3,74 · 5,76 · 5,04 · 3,74 · 5,76); V11: 18,21 m · 6 tomas (5,04 · 3,74 · 5,76 · 5,04 · 3,74 · 5,76) |
| Planta 1 | RS8 | 2 | — | V12: 17,75 m · 6 tomas (5,04 · 3,74 · 5,76 · 5,04 · 3,74 · 5,76); V13: 18,21 m · 6 tomas (5,04 · 3,74 · 5,76 · 5,04 · 3,74 · 5,76) |

## Capturas

- `01_Configuracion_General.png`: Configuración › Configuración personalizada (tipo de red ICT, Niveles, «Visualizar número de toma» activado)
- `02_Portales.png`: Asistente ICT, pantalla 2, con los dos portales rellenos
- `03_Plantas_Equivalentes.png`: Editar Portal (Bajante) del portal 2 (o del 1) con viviendas y metros entre plantas
- `04_Cabecera.png`: Doble clic en la cabecera: canales asignados y niveles calculados por CAST60
- `05_Esquema_General.png`: Esquema generado completo (zoom para que quepa todo)
- `06_Portal_Norte.png`: Esquema del portal 1 con niveles visibles
- `07_Portal_Sur.png`: Esquema del portal 2 con niveles visibles
- `08_Mejor_Toma.png`: Cálculos en la red › Atenuaciones en toma… › Buscar la Mejor Toma
- `09_Peor_Toma.png`: Cálculos en la red › Atenuaciones en toma… › Buscar la Peor Toma
- `10_Niveles_Senal.png`: Clic derecho en la peor toma (y en la mejor) con «Niveles»: niveles en todas las bandas
- `11_Comprobacion_Normativa_ICT.png`: Cálculos en la red › Comprobar el Nivel de Calidad › Comprobar según normas ICT

## Referencia del cálculo teórico (no es CAST60)

| Banda | Criterio | Usuario | Registro | Toma | Nivel (dBµV) | Atenuación (dB) | Margen (dB) |
|---|---|---|---|---|---|---|---|
| TDT 470 MHz | Mejor nivel / menor atenuación | ZC2 | RS4 | Sala · pared de pantallas (norte) | 63,4 | 32,6 | 6,6 |
| TDT 470 MHz | Peor nivel / mayor atenuación | V05 | RS3 | Dormitorio 3 (P1) | 54,3 | 41,7 | 7,3 |
| TDT 470 MHz | Menor margen frente a los límites | ZC2 | RS4 | Sala · pared de pantallas (norte) | 63,4 | 32,6 | 6,6 |
| TDT 694 MHz | Mejor nivel / menor atenuación | ZC2 | RS4 | Sala · pared de pantallas (norte) | 62,4 | 35,6 | 7,6 |
| TDT 694 MHz | Peor nivel / mayor atenuación | V05 | RS3 | Dormitorio 3 (P1) | 53,7 | 44,3 | 6,7 |
| TDT 694 MHz | Menor margen frente a los límites | V05 | RS3 | Dormitorio 3 (P1) | 53,7 | 44,3 | 6,7 |
| SAT FI 950 MHz | Mejor nivel / menor atenuación | V08 | RS6 | Dormitorio 2 (P1) | 60,8 | 42,2 | 13,8 |
| SAT FI 950 MHz | Peor nivel / mayor atenuación | V05 | RS3 | Dormitorio 3 (P1) | 52,2 | 50,8 | 5,2 |
| SAT FI 950 MHz | Menor margen frente a los límites | V05 | RS3 | Dormitorio 3 (P1) | 52,2 | 50,8 | 5,2 |
| SAT FI 2150 MHz | Mejor nivel / menor atenuación | ZC1 | RITU | Salón · zona de reuniones | 71,2 | 44,8 | 5,8 |
| SAT FI 2150 MHz | Peor nivel / mayor atenuación | V13 | RS8 | Dormitorio 3 (P1) | 51,9 | 64,1 | 4,9 |
| SAT FI 2150 MHz | Menor margen frente a los límites | V13 | RS8 | Dormitorio 3 (P1) | 51,9 | 64,1 | 4,9 |
| FM 100 MHz | Mejor nivel / menor atenuación | ZC2 | RS4 | Sala · pared de pantallas (norte) | 63,1 | 24,9 | 6,9 |
| FM 100 MHz | Peor nivel / mayor atenuación | ZC1 | RITU | Salón · zona de celebraciones | 47,9 | 40,1 | 7,9 |
| FM 100 MHz | Menor margen frente a los límites | ZC2 | RS4 | Sala · pared de pantallas (norte) | 63,1 | 24,9 | 6,9 |
| DAB 200 MHz | Mejor nivel / menor atenuación | ZC2 | RS4 | Sala · pared de pantallas (norte) | 50,3 | 27,7 | 19,7 |
| DAB 200 MHz | Peor nivel / mayor atenuación | ZC1 | RITU | Salón · zona de celebraciones | 37,4 | 40,6 | 7,4 |
| DAB 200 MHz | Menor margen frente a los límites | ZC1 | RITU | Salón · zona de celebraciones | 37,4 | 40,6 | 7,4 |
