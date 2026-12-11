# Contexto de la conversación · Proyecto ICT (Práctica 3)

Resumen de lo trabajado con Claude. Actualizado el 11/12/2026, después de traer la **Rev. 3** (commit `e51ef81`, segunda revisión del profesor).

---

## 1. El proyecto en dos líneas (Rev. 3)

ICT de un conjunto residencial de **13 viviendas unifamiliares (V01–V13)**, **1 local (LC1)** y **2 estancias comunes**: ZC1, salón social con el RITU, y ZC2, gimnasio. Sigue el RD 346/2011 y la Orden ITC/1644/2011. La red RTV es **duplicada** (2 cables por ramal y 2 acometidas por PAU), con troncal RG-11 y acometidas e interior en RG-6.

**Regla del profesor:** como máximo **2 usuarios por punto de distribución**. Cada punto son dos registros físicos: **RSn-I** (arqueta enterrada, por donde pasan los cables) y **RSn-S** (registro de superficie, con derivadores y regletas).

- **RITU (ZC1)** → 2 repartidores de 2 salidas → ramal Norte y ramal Sur.
  - Se mantienen porque el mezclador tiene 2 salidas y hay 2 ramales, lo que da 4 troncales.
  - En cabeza del ramal Norte, un derivador de 30 dB alimenta ZC1.
- **Ramal Norte**, desde RCD1:
  - RS1 (V01, V02) → RS2 (V03, V04) → RS3 (V05, V06) → **RS4 (ZC2)**, con repartidor final.
- **Ramal Sur**, desde la nueva **RCD2**:
  - **RS5 (LC1, V07)** → RS6 (V08, V09) → RS7 (V10, V11) → **RS8 (V12, V13)**, con repartidor final.
- **Derivaciones RTV:** RITU 30 dB, RS1 15 dB, RS2 10 dB, RS3 10 dB, RS4 repartidor de 2 salidas (1 salida con carga de 75 Ω), RS5 20 dB, RS6 10 dB, RS7 10 dB y RS8 repartidor de 2 salidas.
- **Salida de cabecera:** 96 / 98 dBµV en TDT (470 / 694 MHz), 103 / **116** dBµV en FI (950 / 2150 MHz), FM **88** y DAB **78**.

La pregunta antigua "¿por qué RS3 tiene 3 usuarios y RS7 uno?" **ya no existe** en la Rev. 3.

---

## 2. Cambios en la memoria

- **Hechos por el usuario y Claude (commit 069c28c):**
  - C16: sin menciones al profesor ni a versiones anteriores, y ortografía revisada.
  - C15: índices y encabezados limpios.
  - C2: Tabla 7 de la cabecera, con ganancia, C/N (Friis) y C/I.
- **Rev. 3, de Jhon:** se rehízo la memoria con la nueva topología y se añadieron `Defensa/Guia_Correcciones_Profesor.pdf` y la presentación final en `Defensa/Presentacion_Final/`.

---

## 3. CAST60

- El CAST60 (`cast30.exe`) se ejecuta como administrador, así que Claude no puede manejarlo; solo revisa por capturas.
- El proyecto anterior está en `Sesion3/CAST60/Proyecto/Anterior_Rev2/PRACTICACAST.rtv`. Es el de la Rev. 2 y **ya no sirve**.
- **Hay que rehacer la simulación para la Rev. 3** y guardarla como `Sesion3/CAST60/Proyecto/ICT_Urbanizacion_Rev3.rtv`.
- Los valores están en `Sesion3/CAST60/Guia_Configuracion/Guia_Configuracion_CAST60.md` y en `Valores_CAST60.xlsx`.

### Configuración para la Rev. 3

- **Pantalla 1:** 2 portales, con la cabecera en el portal 1 y sin reamplificación.
- **Pantalla 2:** el portal 1 tiene **5 plantas** y 1,0 m hasta el primer elemento. El portal 2 tiene **4 plantas** y **50,4 m** hasta el primer elemento.

**Portal 1 (Norte)**

| Planta | Registro | Viviendas | m entre plantas | Acometidas RS–PAU |
|---|---|---|---|---|
| 5 | RITU (ZC1) | 1 | 57,9 | ZC1 8,90 m · 2 tomas (4,15 · 13,75) |
| 4 | RS1 | 2 | 37,5 | V01 16,21 · V02 15,75 |
| 3 | RS2 | 2 | 37,5 | V03 16,21 · V04 15,75 |
| 2 | RS3 | 2 | 27,4 | V05 16,21 · V06 15,75 |
| 1 | RS4 | 1 | — | ZC2 13,21 m · 2 tomas (8,73 · 12,35) |

**Portal 2 (Sur)**

| Planta | Registro | Viviendas | m entre plantas | Acometidas RS–PAU |
|---|---|---|---|---|
| 4 | RS5 | 2 | 37,5 | LC1 27,59 (PAU con cargas de 75 Ω) · V07 18,21 |
| 3 | RS6 | 2 | 37,5 | V08 17,75 · V09 18,21 |
| 2 | RS7 | 2 | 37,5 | V10 17,75 · V11 18,21 |
| 1 | RS8 | 2 | — | V12 17,75 · V13 18,21 |

- **Tomas de cada vivienda:** 6, a 5,04 · 3,74 · 5,76 · 5,04 · 3,74 · 5,76 m.
- **Material:** troncal **RG-11** (no T100), PAU de 6 salidas (no 5449 + 5436) y derivador de 30 dB para ZC1. Así se evitan los fallos de la Rev. 2.

### Por qué falló la simulación de la Rev. 2 (para explicarlo si preguntan)

- **Troncal en T100 en vez de RG-11:** perdía más por metro, sobre todo a 2150 MHz, y por eso FI_4 fallaba en las tomas lejanas.
- **Repartidores 5435 en cabecera:** perdían más que el repartidor del cálculo, y V13 fallaba en TDT.
- **PAU 5449 + 5436 en cascada:** dos elementos en lugar de un distribuidor de 6 salidas, con unos dB más de pérdida en cada vivienda.
- **ZC1 sin el derivador de 30 dB:** le llegaba demasiada señal y superaba el máximo.

### Distancias del plano frente a las del CAST

El plano acota la **canalización**. El CAST usa la **longitud del cable**, que suma en cada RS 1,5 m de coca y 2 × 2,0 m de subida y bajada al RSn-S: **+5,5 m por tramo**. Por ejemplo, el portal 2 empieza en 15,2 + 8,5 + 21,2 + 5,5 = 50,4 m. Las acometidas llevan 2 m más que la canalización secundaria.

### Referencia teórica para comparar con el CAST

| Caso | Toma | Nivel teórico |
|---|---|---|
| Peor TDT | V05 a 470 MHz | 54,3 dBµV |
| Peor SAT | V13 a 2150 MHz | 51,9 dBµV |
| Mejor SAT | ZC1 a 2150 MHz | 71,2 dBµV |
| Mejor TDT | ZC2 a 470 MHz | 63,4 dBµV |

Margen mínimo: 4,9 dB en TDT/SAT y 6,9 dB en FM/DAB.

---

## 4. Respuestas preparadas para la defensa

- **Registros de toma por vivienda:** 8 registros CPT y 10 RJ45 (2 BAT dobles), 6 RTV, 2 TBA, 1 configurable y 1 FO.
- **T100 frente a RG-11:** el RG-11 es más grueso y atenúa menos por metro. Por eso es el del pliego para el troncal.
- **Peor y mejor toma de cada PAU:** la de cable interior RG-6 más largo y la de cable más corto. Viviendas: 3,74 a 5,76 m. ZC1: 4,15 a 13,75 m. ZC2: 8,73 a 12,35 m. LC1: hipótesis de 3 a 25 m.
- **Columnas de frecuencia:**
  - 470 y 694 MHz son los extremos de la TDT (canales 21 y 48);
  - 950 y 2150 MHz son los extremos de la FI de satélite;
  - FM a 100 MHz y DAB a 200 MHz.
- **Cálculo en dB:** nivel en toma = salida de cabecera − pérdidas. Las pérdidas son:
  - repartidor del RITU;
  - paso por el derivador de ZC1 (solo en el ramal Norte);
  - RG-11 × m / 100;
  - derivadores atravesados × pérdida de inserción;
  - derivación o repartidor del RS;
  - RG-6 × (acometida + interior) / 100;
  - PAU y toma.
- **Límites:**
  - en toma: TDT 47–70, SAT 47–77, FM 40–70 y DAB 30–70 dBµV;
  - en TBA: 36 dB en 86–860 MHz y 29 dB en 5–65 MHz.
- **Red de pares (Rev. 3):** 33 × 1,2 = 40 pares, que superan los 30. Por eso es árbol-rama con multipares de 25 pares y regletas en cada RSn-S, con pares dedicados a cada usuario.
- **Dónde están los cálculos:**
  - motor: `fuentes/sesion2/diseno_ict.py`, que genera `Calculos/diseno_ict.json`;
  - libros: `Calculos/Calculo_ICT.xlsx` y `Calculos/Calculos_Tablas_Memoria.xlsx`.

---

## 5. Archivos creados o arreglados

- **`Calculos/Calculos_Tablas_Memoria.xlsx`:** todos los cálculos de las tablas de la memoria con fórmulas. **Regenerado para la Rev. 3** el 11/12.
  - Hojas: Índice, T1-T3, T6 Hipótesis, Troncal, T4-T5 Niveles RTV, Desglose toma, T7 Cabecera, T8 TBA, T10-T11 Canalización, T15-T21 Presupuesto y Balance FO.
  - Comprobado contra la Rev. 3:
    - los 32 niveles RTV coinciden con `diseno_ict.json`;
    - TBA máximo de 33,6 dB en directo y 26,8 dB en retorno;
    - presupuesto: PEM 49.663,09 €, PEC 59.099,08 € y total 71.509,88 €, igual que la memoria.
  - Diferencias de 0,1 dB en la C/N de la Tabla 7 (694 MHz y FM): la memoria parte de niveles redondeados a 0,1 dB.
  - Lo genera `fuentes/calculos/generar_calculos_tablas.py`. Ahora lee la agrupación de los ramales del JSON, así que no hay que tocarlo si cambia la topología.
- **`Sesion3/Calculos/Calculo_Cables_FO_CPoCPT_CC_TBA_proyecto.xlsx`:** se volvió a quitar la fuente Wingdings de las notas tras el pull, porque la versión de la Rev. 3 volvía a tenerla. `fuentes/calculos/rellenar_plantillas.py` usa `rich_text=True` para que no vuelva a pasar.

---

## 6. Datos clave (Rev. 3)

- **Cables (Tabla 2):**
  - CP: 33 pares → 40 con reserva. Instalados 52.
  - FO: 36 fibras → 44 con reserva. Instaladas 52.
  - TBA: 18 acometidas.
- **Fibra:** PAU más alejado = V13, con 163,1 m y 1,37 dB, por debajo del límite de 1,55 dB.
- **Canalización principal:** 6 arquetas intermedias. Todos los tramos tienen ≤ 30 m entre registros.

---

## 7. Normas de trabajo

- No hacer commit salvo que el usuario lo pida. Se trabaja en `main`.
- El CAST60 lo maneja el usuario; Claude revisa por capturas.
- **Pendiente:**
  - simulación Rev. 3 en CAST60 y guardado como `ICT_Urbanizacion_Rev3.rtv`;
  - capturas 01–11;
  - `Registro_Resultados_CAST60.xlsx`;
  - texto de comparación teórico/CAST.
