# Guía de configuración de la simulación RTV con CAST60

Proyecto ICT · Rev. 2 · 02/12/2026. Versión editable de `Guia_Configuracion_CAST60.pdf` (mismo contenido técnico).

> **Estado:** CAST60 v3.4.1.0 instalado; la simulación todavía no se ha ejecutado. Ningún valor de este documento es un resultado de CAST60.

## Equivalencias CAST60 ↔ urbanización

| Portal CAST60 | Planta equivalente | Usuario CAST60 | Usuario real | Registro | Distancia real RITU–PAU (m) | Acometida RS–PAU (m) | Observaciones |
|---|---|---|---|---|---|---|---|
| Portal 1 (Norte) | Planta 4 | Vivienda 1 | ZC1 | RITU (ZC1) | 6,9 | 8,90 | Derivador en el RITU, en cabeza del ramal Norte (conexión directa desde la cabecera); 2 tomas |
| Portal 1 (Norte) | Planta 3 | Vivienda 1 | V01 | RS1 | 68,6 | 16,21 | Vivienda unifamiliar (PB + P1), 6 tomas RTV |
| Portal 1 (Norte) | Planta 3 | Vivienda 2 | V02 | RS1 | 68,2 | 15,75 | Vivienda unifamiliar (PB + P1), 6 tomas RTV |
| Portal 1 (Norte) | Planta 2 | Vivienda 1 | V03 | RS2 | 100,6 | 16,21 | Vivienda unifamiliar (PB + P1), 6 tomas RTV |
| Portal 1 (Norte) | Planta 2 | Vivienda 2 | V04 | RS2 | 100,2 | 15,75 | Vivienda unifamiliar (PB + P1), 6 tomas RTV |
| Portal 1 (Norte) | Planta 1 | Vivienda 1 | V05 | RS3 | 132,6 | 16,21 | Vivienda unifamiliar (PB + P1), 6 tomas RTV |
| Portal 1 (Norte) | Planta 1 | Vivienda 2 | V06 | RS3 | 132,2 | 15,75 | Vivienda unifamiliar (PB + P1), 6 tomas RTV |
| Portal 1 (Norte) | Planta 1 | Vivienda 3 | ZC2 | RS3 | 152,3 | 35,86 | Tercer usuario del RS3 (repartidor final del ramal Norte); 2 tomas; acometida más larga |
| Portal 2 (Sur) | Planta 5 | Vivienda 1 | LC1 | RS8 | 31,7 | 7,99 | Local sin red interior: tras generar, borrar repartidor y toma y dejar el PAU con cargas 75 Ω |
| Portal 2 (Sur) | Planta 4 | Vivienda 1 | V07 | RS4 | 76,7 | 15,75 | Vivienda unifamiliar (PB + P1), 6 tomas RTV |
| Portal 2 (Sur) | Planta 4 | Vivienda 2 | V08 | RS4 | 77,1 | 16,21 | Vivienda unifamiliar (PB + P1), 6 tomas RTV |
| Portal 2 (Sur) | Planta 3 | Vivienda 1 | V09 | RS5 | 108,7 | 15,75 | Vivienda unifamiliar (PB + P1), 6 tomas RTV |
| Portal 2 (Sur) | Planta 3 | Vivienda 2 | V10 | RS5 | 109,1 | 16,21 | Vivienda unifamiliar (PB + P1), 6 tomas RTV |
| Portal 2 (Sur) | Planta 2 | Vivienda 1 | V11 | RS6 | 140,7 | 15,75 | Vivienda unifamiliar (PB + P1), 6 tomas RTV |
| Portal 2 (Sur) | Planta 2 | Vivienda 2 | V12 | RS6 | 141,1 | 16,21 | Vivienda unifamiliar (PB + P1), 6 tomas RTV |
| Portal 2 (Sur) | Planta 1 | Vivienda 1 | V13 | RS7 | 159,1 | 12,21 | Vivienda impar: planta equivalente con un solo usuario (no se inventa otra vivienda) |

## Asistente ICT

- Pantalla 1: Nº de portales = 2; portal con la cabecera = 1; reamplificación sin marcar.
- Pantalla 2: portal 1 → 4 plantas, 1,0 m hasta el primer elemento; portal 2 → 5 plantas, 29,2 m.

### Portal 1 (Norte)

| Planta | Registro | Nº viviendas | Metros entre plantas | Vivienda: metros RS–PAU · tomas |
|---|---|---|---|---|
| Planta 4 | RITU (ZC1) | 1 | 57,9 | ZC1: 8,90 m · 2 tomas (4,15 · 13,75) |
| Planta 3 | RS1 | 2 | 37,5 | V01: 16,21 m · 6 tomas (5,04 · 3,74 · 5,76 · 5,04 · 3,74 · 5,76); V02: 15,75 m · 6 tomas (5,04 · 3,74 · 5,76 · 5,04 · 3,74 · 5,76) |
| Planta 2 | RS2 | 2 | 37,5 | V03: 16,21 m · 6 tomas (5,04 · 3,74 · 5,76 · 5,04 · 3,74 · 5,76); V04: 15,75 m · 6 tomas (5,04 · 3,74 · 5,76 · 5,04 · 3,74 · 5,76) |
| Planta 1 | RS3 | 3 | — | V05: 16,21 m · 6 tomas (5,04 · 3,74 · 5,76 · 5,04 · 3,74 · 5,76); V06: 15,75 m · 6 tomas (5,04 · 3,74 · 5,76 · 5,04 · 3,74 · 5,76); ZC2: 35,86 m · 2 tomas (8,73 · 12,35) |

### Portal 2 (Sur)

| Planta | Registro | Nº viviendas | Metros entre plantas | Vivienda: metros RS–PAU · tomas |
|---|---|---|---|---|
| Planta 5 | RS8 | 1 | 42,7 | LC1: 7,99 m · PAU con cargas 75 Ω |
| Planta 4 | RS4 | 2 | 37,5 | V07: 15,75 m · 6 tomas (5,04 · 3,74 · 5,76 · 5,04 · 3,74 · 5,76); V08: 16,21 m · 6 tomas (5,04 · 3,74 · 5,76 · 5,04 · 3,74 · 5,76) |
| Planta 3 | RS5 | 2 | 37,5 | V09: 15,75 m · 6 tomas (5,04 · 3,74 · 5,76 · 5,04 · 3,74 · 5,76); V10: 16,21 m · 6 tomas (5,04 · 3,74 · 5,76 · 5,04 · 3,74 · 5,76) |
| Planta 2 | RS6 | 2 | 27,5 | V11: 15,75 m · 6 tomas (5,04 · 3,74 · 5,76 · 5,04 · 3,74 · 5,76); V12: 16,21 m · 6 tomas (5,04 · 3,74 · 5,76 · 5,04 · 3,74 · 5,76) |
| Planta 1 | RS7 | 1 | — | V13: 12,21 m · 6 tomas (5,04 · 3,74 · 5,76 · 5,04 · 3,74 · 5,76) |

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
| TDT 470 MHz | Mejor nivel / menor atenuación | ZC2 | RS3 | Sala · pared de pantallas (norte) | 60,3 | 35,7 | 9,7 |
| TDT 470 MHz | Peor nivel / mayor atenuación | V12 | RS6 | Dormitorio 3 (P1) | 53,3 | 42,7 | 6,3 |
| TDT 470 MHz | Menor margen frente a los límites | V12 | RS6 | Dormitorio 3 (P1) | 53,3 | 42,7 | 6,3 |
| TDT 694 MHz | Mejor nivel / menor atenuación | ZC2 | RS3 | Sala · pared de pantallas (norte) | 59,2 | 38,8 | 10,8 |
| TDT 694 MHz | Peor nivel / mayor atenuación | V12 | RS6 | Dormitorio 3 (P1) | 52,5 | 45,5 | 5,5 |
| TDT 694 MHz | Menor margen frente a los límites | V12 | RS6 | Dormitorio 3 (P1) | 52,5 | 45,5 | 5,5 |
| SAT FI 950 MHz | Mejor nivel / menor atenuación | ZC1 | RITU | Salón · zona de reuniones | 60,4 | 42,6 | 13,4 |
| SAT FI 950 MHz | Peor nivel / mayor atenuación | V12 | RS6 | Dormitorio 3 (P1) | 50,8 | 52,2 | 3,8 |
| SAT FI 950 MHz | Menor margen frente a los límites | V12 | RS6 | Dormitorio 3 (P1) | 50,8 | 52,2 | 3,8 |
| SAT FI 2150 MHz | Mejor nivel / menor atenuación | ZC1 | RITU | Salón · zona de reuniones | 73,2 | 44,8 | 3,8 |
| SAT FI 2150 MHz | Peor nivel / mayor atenuación | V13 | RS7 | Dormitorio 3 (P1) | 51,1 | 66,9 | 4,1 |
| SAT FI 2150 MHz | Menor margen frente a los límites | ZC1 | RITU | Salón · zona de reuniones | 73,2 | 44,8 | 3,8 |
| FM 100 MHz | Mejor nivel / menor atenuación | ZC2 | RS3 | Sala · pared de pantallas (norte) | 62,3 | 27,7 | 7,7 |
| FM 100 MHz | Peor nivel / mayor atenuación | ZC1 | RITU | Salón · zona de celebraciones | 49,9 | 40,1 | 9,9 |
| FM 100 MHz | Menor margen frente a los límites | ZC2 | RS3 | Sala · pared de pantallas (norte) | 62,3 | 27,7 | 7,7 |
| DAB 200 MHz | Mejor nivel / menor atenuación | ZC2 | RS3 | Sala · pared de pantallas (norte) | 50,4 | 30,6 | 19,6 |
| DAB 200 MHz | Peor nivel / mayor atenuación | ZC1 | RITU | Salón · zona de celebraciones | 40,4 | 40,6 | 10,4 |
| DAB 200 MHz | Menor margen frente a los límites | ZC1 | RITU | Salón · zona de celebraciones | 40,4 | 40,6 | 10,4 |
