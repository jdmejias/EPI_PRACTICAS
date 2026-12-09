# -*- coding: utf-8 -*-
"""
Texto de la defensa: notas del presentador, guion y preguntas.
Es la única fuente del texto hablado: generar_presentacion.py lo usa para las notas del PowerPoint,
el guion y el documento de preguntas, de modo que los tres dicen lo mismo.
Las cifras salen de Calculos/diseno_ict.json y de la memoria Rev. 2 (ver generar_presentacion.py).
"""

GRUPO = ["Jhon Deiby Mejias Cuevas", "Santiago Moreno González", "Juan Francisco Huertas Martínez"]
ASIGNATURA = "Elaboración de Proyectos Informáticos"
GRADO = "Grado en Ingeniería Informática"
CURSO = "Curso 2026/27"

# Duración: la rúbrica no fija tiempo. Se propone unos 12 minutos más preguntas.
TIEMPOS = ["0:30", "1:00", "1:30", "1:15", "1:30", "1:00", "1:00", "1:00", "1:00", "1:15", "0:45"]
REPARTO = ["Jhon", "Jhon", "Jhon", "Jhon", "Santiago", "Santiago", "Santiago", "Juan Francisco",
           "Juan Francisco", "Juan Francisco", "Todos"]

# Cada diapositiva: notas (lo que se dice), y para el guion: qué mostramos, qué explicar, por qué,
# qué señalar, datos que recordar y preguntas con respuesta.
DIAPOSITIVAS = [
    dict(
        titulo="Portada",
        notas=("Buenos días. Somos el grupo formado por Jhon, Santiago y Juan Francisco. Vamos a presentar el proyecto "
               "de infraestructura común de telecomunicaciones de un conjunto residencial de 13 viviendas unifamiliares, "
               "con un local comercial y dos zonas comunes. Seguiremos el orden que nos indicó el profesor: el conjunto, "
               "las canalizaciones, la red interior, las cuatro redes, el RTR, el recinto y las conclusiones."),
        muestra="La portada con el modelo 3D del conjunto y los datos del grupo.",
        explicar=["Quiénes somos y qué proyecto presentamos.",
                  "Que es una urbanización de viviendas unifamiliares, no un bloque de pisos: eso condiciona todo el diseño.",
                  "El orden de la exposición (11 diapositivas, una por apartado)."],
        porque="Dejar claro desde el principio el tipo de edificación, porque de ahí salen el RITU único y la "
               "canalización enterrada por las aceras.",
        senalar=["El modelo 3D: las dos hileras de casas a ambos lados del vial."],
        datos=["13 viviendas unifamiliares, 1 local comercial (LC1), 2 zonas comunes (ZC1 salón social, ZC2 gimnasio).",
               "Normativa: RD 346/2011 y Orden ITC/1644/2011."],
        preguntas=[],
    ),
    dict(
        titulo="Esquema 3D del conjunto residencial",
        notas=("Este es el modelo 3D del conjunto. Son 13 casas de dos plantas, 6 al norte del vial interior y 7 al sur. "
               "En la entrada están el local comercial LC1 y el salón social ZC1, que aloja el recinto de telecomunicaciones, "
               "el RITU. Al fondo está ZC2, que ya no es solo una zona verde: es un gimnasio de 48 metros cuadrados con su "
               "jardín. La red se organiza en dos ramales: el norte da servicio a V01 a V06 y al gimnasio; el sur, al local y "
               "a V07 a V13."),
        muestra="La axonometría del conjunto (lámina ICT-01) con los ramales y el RITU marcados.",
        explicar=["Distribución de las 13 viviendas: 6 en el ramal norte y 7 en el sur.",
                  "LC1 en la entrada (160 m², una planta, sin distribuir).",
                  "ZC1: salón social de 96 m², donde está el RITU y el mástil de antenas.",
                  "ZC2: gimnasio de 48 m² con 204 m² de jardín (corrección pedida por el profesor).",
                  "El vial interior separa las dos hileras; la canalización va bajo sus aceras."],
        porque="El RITU va en ZC1 porque está junto al acceso desde el vial público, donde llegan los operadores, "
               "y su cubierta sirve para el mástil: así las canalizaciones de enlace son muy cortas.",
        senalar=["ZC1 y el RITU, junto a la entrada.", "Las dos hileras (ramal norte y ramal sur).", "ZC2 al fondo, con el gimnasio."],
        datos=["Conjunto de 138 × 50 m (6.900 m²).", "Vivienda: 11 × 8 m, planta baja + primera, 176 m² construidos.",
               "Superficie construida total: 13 × 176 + 160 + 96 + 48 = 2.592 m²."],
        preguntas=[("¿Por qué ZC2 es un gimnasio y no una zona verde?",
                    "Porque el profesor nos indicó que una zona solo de césped no justifica servicios de telecomunicación. "
                    "Pusimos un gimnasio de 48 m² dentro de la parcela, con su RTR interior, y el resto sigue siendo jardín."),
                   ("¿Cuántos PAU tiene el proyecto?",
                    "14 PAU de usuario (13 viviendas y el local). Para dimensionar canalizaciones contamos 16, porque el "
                    "anexo III cuenta cada estancia común como un PAU.")],
    ),
    dict(
        titulo="Plano general y canalizaciones ICT",
        notas=("Aquí está la canalización sobre el plano general. Los operadores llegan a la arqueta de entrada, en la acera "
               "del vial público. De ahí, con cuatro tubos de 63 milímetros, pasamos al registro de enlace y al RITU. Del RITU "
               "sale la canalización principal, en rojo: seis tubos de 50 milímetros enterrados bajo las aceras, con dos ramales "
               "desde la arqueta RCD1. A lo largo de los ramales hay ocho puntos de distribución, y ninguno atiende a más de dos usuarios: ZC2 tiene el suyo propio, RS4, y el local comparte RS5 con la vivienda V07. "
               "y arquetas intermedias para que no haya más de 30 metros entre registros. De cada punto de distribución sale la "
               "canalización secundaria, en amarillo: cuatro tubos de 25 milímetros por usuario hasta el RTR. Cada punto "
               "tiene dos registros físicos: la arqueta enterrada RS-I, por la que pasan los tubos, y el registro superior RS-S, "
               "estanco, donde están los derivadores, las regletas y las cajas de fibra."),
        muestra="La lámina ICT-06 (canalización y recintos sobre el plano general) y el detalle ICT-16 de los dos registros de cada punto (RSn-I y RSn-S).",
        explicar=["Recorrido: AE → canalización externa → RE → canalización de enlace → RITU → principal → RS → secundaria → RTR.",
                  "Número y diámetro de tubos de cada tramo.",
                  "Por qué hay arquetas intermedias (AI1–AI6) y registros de paso en las fachadas.",
                  "Máximo 2 usuarios por punto: ZC2 en RS4 y LC1 con V07 en RS5.", "Los dos registros físicos de cada punto: RSn-I y RSn-S."],
        porque=("Canalización subterránea porque son casas separadas por jardines y un vial. Los 6 tubos de la principal "
                "corresponden a 11–20 PAU (anexo III 5.7.1): 1 RTV, 1 pares, 2 coaxial, 1 fibra y 1 de reserva. El RS doble "
                "separa el paso de cables (arqueta, que puede inundarse) de los elementos de conexión (registro IP55 IK10)."),
        senalar=["AE y RE en la esquina de ZC1.", "La línea roja de la principal y RCD1.", "Un RS (cuadro verde) y su secundaria amarilla.",
                 "El detalle ICT-16: arqueta abajo, registro arriba en el murete."],
        datos=["Externa y enlace: 4 × ø63 mm (enlace superior desde el mástil: 2 × ø40).",
               "Principal: 6 × ø50 mm, 248 m de zanja, 2 ramales.",
               "Secundaria: 4 × ø25 mm por usuario (máx. 2 curvas y 15 m entre registros).",
               "AE, RE, RCD1 y AI: arquetas 400 × 400 × 600 mm.",
               "8 puntos (RS1–RS8) = 8 arquetas RSn-I 400 × 400 × 600 + 8 registros RSn-S 450 × 450 × 150 IP55 IK10, unidos por 4 × ø50.",
               "Agrupación: RS1 V01-V02, RS2 V03-V04, RS3 V05-V06, RS4 ZC2, RS5 LC1-V07, RS6 V08-V09, RS7 V10-V11, RS8 V12-V13; ZC1 desde el RITU.",
               "RCD2: arqueta de cambio de dirección del ramal sur; RP-LC1: arqueta de paso de la secundaria del local.",
               "AI1–AI6 porque hay tramos de 32 a 37 m (máximo 30 m, anexo III 5.8 c).",
               "16 RTR de 500 × 600 × 80 mm."],
        preguntas=[("¿Por qué seis tubos en la canalización principal?",
                    "La tabla del anexo III 5.7.1 pide 6 tubos de 50 mm para 11 a 20 PAU. Tenemos 16 a efectos de "
                    "canalización. Se reparten: 1 RTV, 1 pares, 2 coaxial, 1 fibra y 1 de reserva."),
                   ("¿Por qué RS3 ya no atiende a ZC2?",
                    "Porque el profesor nos indicó que cada punto de distribución atienda como máximo a dos usuarios. RS3 tenía "
                    "V05, V06 y ZC2. Ahora ZC2 tiene su propio punto, RS4, delante del gimnasio, a 11 m de su RTR."),
                   ("¿El local comparte registro con una vivienda? ¿Comparten servicio?",
                    "Comparten el punto de distribución RS5, pero no el servicio: cada uno tiene su acometida, sus pares, sus "
                    "fibras y su propio RTR. Solo comparten la caja donde están los derivadores y regletas."),
                   ("¿Es obligatorio que el registro secundario sea doble?",
                    "No lo presentamos como obligatorio en general: es la solución que adoptamos por indicación del profesor. "
                    "La arqueta permite el paso de la principal y el registro de superficie, IP55 IK10 con llave, protege las "
                    "conexiones del agua y de manipulaciones."),
                   ("¿Por qué hay arquetas intermedias?",
                    "Porque la norma exige un registro como mínimo cada 30 m en la canalización principal y algunos tramos "
                    "medían entre 32 y 37 m. Con AI1 a AI6 el máximo entre registros queda en 22 m.")],
    ),
    dict(
        titulo="Red interior de usuario: vivienda tipo",
        notas=("Esta es la red interior de la vivienda tipo, con la planta baja a la izquierda y la primera a la derecha. "
               "El RTR está en el vestíbulo de la planta baja, junto a la entrada. Desde él la red es en estrella: sale un "
               "tubo de 20 milímetros para cada registro de toma. A la planta primera suben ocho tubos por el forjado, junto al "
               "RTR. Cada vivienda tiene seis estancias computables y 18 registros de toma: 6 de televisión, 8 de pares "
               "trenzados, 2 de cable coaxial, 1 de fibra y 1 configurable. Ojo con una diferencia: hay 8 registros de pares "
               "trenzados, pero 10 conectores RJ45, porque dos de los registros llevan BAT doble: una en el salón, a 40 "
               "centímetros de la toma de fibra, y otra en el dormitorio principal."),
        muestra="Las láminas ICT-08 (planta baja) e ICT-09 (planta primera) recortadas, con el cuadro de tomas y la topología en estrella.",
        explicar=["Dónde está el RTR y por qué.", "Topología en estrella con un tubo por toma.",
                  "Tomas por estancia: principales (salón y dormitorio 1) con 2 CPT + TBA; el resto 1 CPT + 1 RTV.",
                  "Diferencia entre registros CPT (8) y conectores RJ45 (10).", "Paso de tubos entre plantas."],
        porque=("El anexo III 5.13 y la plantilla de tomas de la asignatura fijan las tomas por estancia: 1 RTV por estancia, "
                "2 registros de pares en las estancias principales y 1 en el resto, toma de fibra en el salón y registro "
                "configurable junto al RTR. La estrella permite cambiar o ampliar una toma sin afectar a las demás."),
        senalar=["El RTR en el vestíbulo.", "Las tomas del salón: BAT doble junto a la toma FO.",
                 "El círculo de paso de tubos a la planta primera."],
        datos=["Vivienda: 2 plantas, 4 dormitorios, 2 baños, cocina y salón-comedor; 6 estancias computables.",
               "18 registros: 6 RTV, 8 CPT (10 RJ45), 2 TBA, 1 FO, 1 configurable.",
               "18 tubos ø20 y 87,9 m de tubo por vivienda (10 en PB y 8 en P1).",
               "Registros de toma a 0,30 m del suelo, caja 64 × 64 × 42 mm."],
        preguntas=[("¿Por qué 10 RJ45 si hay 8 registros?",
                    "Porque dos registros tienen BAT doble. El anexo II pide en el salón una BAT con dos conectores cerca de "
                    "la toma de fibra (a menos de 50 cm; aquí 40 cm) y otra BAT doble en otra estancia."),
                   ("¿Qué es el registro configurable?",
                    "Un registro junto al RTR con base de enchufe, sin cable, para que el operador o el usuario coloque "
                    "equipos como la ONT o el router y lleve el servicio que necesite."),
                   ("¿Los baños llevan tomas?", "No. Baños, distribuidores y escalera no son estancias computables.")],
    ),
    dict(
        titulo="Red de radiodifusión y televisión (RTV)",
        notas=("La red de televisión empieza en el mástil de la cubierta de ZC1, con antenas de UHF, FM y DAB y la previsión "
               "de dos parabólicas. En la zona superior del RITU está la cabecera: amplificadores monocanal, amplificador de "
               "frecuencia intermedia y un mezclador de tres entradas y dos salidas, porque la red va duplicada: a cada vivienda "
               "le llegan dos cables. La topología es árbol-rama: troncales de cable RG-11 por la canalización principal, en cada "
               "registro superior RS-S un derivador por cable y, al final de cada ramal, un repartidor. En el RITU, cada cable pasa por un repartidor que lo reparte entre los dos ramales: el mezclador solo tiene dos salidas y necesitamos cuatro troncales. De ahí, acometidas RG-6 "
               "hasta el PAU, que es un distribuidor de dos entradas. El local y las dos zonas comunes también tienen servicio. "
               "Hemos calculado los niveles en la mejor y la peor toma de cada PAU: todos están dentro de los límites, con un "
               "margen mínimo de 4,9 dB."),
        muestra="El esquema ICT-10 y el cuadro de niveles en la mejor y la peor toma.",
        explicar=["Captación y cabecera.", "Por qué la red es doble.", "Árbol-rama: derivadores con menor derivación cuanto más lejos.",
                  "Repartidor al final de cada ramal.", "Servicio a LC1, ZC1 y ZC2.", "Resultados y márgenes."],
        porque=("La red duplicada la exige el anexo I (3.3 y 4.1.3). La derivación decrece hacia el final (30, 20, 15 y 10 dB) para "
                "igualar niveles. Al final del ramal se usa repartidor porque ya no hay troncal que continuar y pierde menos."),
        senalar=["El mástil y la cabecera en el RITU.", "Los dos troncales por ramal.", "Un RS con su derivador.",
                 "El RTR de LC1 (servicio RTV en el local).", "La tabla de niveles: peor toma V13 a 2150 MHz."],
        datos=["Salida de cabecera: 96/98 dBµV (470/694 MHz), 103/118 dBµV (950/2150 MHz), FM 90, DAB 81.",
               "Límites: TDT 47–70, SAT 47–77, FM 40–70, DAB 30–70 dBµV.",
               "Peor toma: V13, dormitorio 3, 51,9 dBµV a 2150 MHz → margen 4,9 dB (TDT/SAT); FM/DAB 6,9 dB.",
               "Mejor toma: ZC2 en TDT (63,4 dBµV) y ZC1 en satélite (71,2 dBµV a 2150 MHz).",
               "Repartidor N/S en el RITU: 2 salidas del mezclador × 2 ramales = 4 troncales; uno por cable.",
               "32 acometidas RG-6 (2 por PAU); salidas libres con carga de 75 Ω.",
               "C/N y C/I de la cabecera cumplen; el margen más ajustado es el de satélite (3,0 dB)."],
        preguntas=[("¿Por qué la red RTV va duplicada?",
                    "El reglamento exige que a cada PAU lleguen dos cables coaxiales. Llevan las mismas señales terrestres y "
                    "pueden llevar satélites o polaridades distintas; el distribuidor de dos entradas del PAU permite elegir."),
                   ("¿Cuál es la peor toma y por qué?",
                    "La del dormitorio 3 de V13, al final del ramal sur, a 2150 MHz, donde el cable atenúa más: 51,9 dBµV, "
                    "4,9 dB por encima del mínimo de 47. No basta con mirar la distancia: en TDT la peor es V05."),
                   ("¿Por qué no habéis quitado los repartidores del RITU?",
                    "Lo estudiamos: el mezclador tiene dos salidas, una por cable, y hay dos ramales, así que hacen falta cuatro "
                    "troncales. El repartidor reparte cada cable entre norte y sur; sin él, cada ramal tendría un solo cable."),
                   ("¿Habéis usado CAST60?",
                    "Hemos modelado el conjunto en CAST60 con las equivalencias que indicó el profesor (cada hilera como un "
                    "portal y dos viviendas por planta). El modelo guardado era de la agrupación anterior; la guía ya está adaptada a la nueva y la simulación está pendiente. Las cifras de la "
                    "diapositiva son de nuestro cálculo en la hoja Excel. Solo mostramos resultados de CAST60 cuando están "
                    "capturados del propio programa.")],
    ),
    dict(
        titulo="Red de cables de pares (CP) y pares trenzados (CPT)",
        notas=("El apartado se llama CPT, pero en nuestro proyecto la red de distribución es de cables de pares. El motivo es "
               "la distancia: el PAU más alejado, la vivienda V13, está a 159 metros del RITU, y el cable de pares trenzados "
               "categoría 6 está limitado a 100 metros. En el RITU está el punto de interconexión con las regletas. Sale un cable "
               "de 25 pares por ramal. Como son más de 30 pares, el Tema 3 indica cables multipares: la distribución es en árbol-rama, con una regleta en cada registro superior, y cada vivienda tiene sus pares propios; de la regleta parten acometidas de dos pares hasta "
               "el PTR de cada RTR. Dentro de la vivienda sí usamos pares trenzados: desde el PTR, un multiplexor pasivo y cable "
               "categoría 6 en estrella hasta los 10 conectores RJ45. Necesitamos 33 pares; con el 20 % de reserva, 40; "
               "instalamos 52."),
        muestra="El esquema ICT-11 y el cuadro de dimensionado.",
        explicar=["Por qué CP y no CPT en la distribución.", "Punto de interconexión y regletas.",
                  "Cables multipares por ramal y acometidas.", "PTR y red interior de pares trenzados Cat. 6.",
                  "Cálculo de pares con reserva."],
        porque="La red de pares trenzados está limitada a 100 m (canal Cat. 6). Con 159,1 m aplicamos la solución literal del reglamento: cables de pares.",
        senalar=["La nota de la distancia (159,1 m > 100 m).", "El RITU con las regletas.", "Un RS con su regleta.", "Un RTR con PTR y multiplexor."],
        datos=["Demanda: 2 pares por vivienda, 3 el local, 2 por estancia común = 33 pares.",
               "Reserva 20 %: 39,6 → 40 pares. Instalados: 2 × 25 + 2 (ZC1) = 52.",
               "Reserva por cable: norte 11 pares, sur 8.",
               "RITU: regletas de salida 6 × 10 pares. RS: regletas de 5/10 pares por desplazamiento de aislante.",
               "Red interior: U/UTP Cat. 6 LSFH, 10 RJ45 por vivienda."],
        preguntas=[("¿Qué significa el límite de 30?",
                    "Es el número de pares de la red. El Tema 3 dice que, con menos de 30 pares, se cablea en estrella con "
                    "cables de 1 o 2 pares desde el registro principal; con 30 o más, con cables normalizados de 25, 50, 75 o "
                    "100 pares. Tenemos 33 pares, 40 con reserva, así que van multipares en árbol-rama."),
                   ("Si es árbol-rama, ¿las viviendas comparten línea?",
                    "No. El multipar pasa por cada registro superior y en su regleta se sacan los pares de cada usuario. Cada "
                    "vivienda tiene sus 2 pares desde el RITU hasta su PTR; ningún par se conecta a dos usuarios."),
                   ("¿Por qué no habéis usado pares trenzados si el apartado se llama CPT?",
                    "Porque el PAU más alejado está a 159,1 m y el canal de pares trenzados categoría 6 está limitado a 100 m. "
                    "Por eso la distribución es de cables de pares; la red interior sí es de pares trenzados."),
                   ("¿Cómo se calcula la reserva?",
                    "Se multiplican los pares necesarios por 1,2 y se redondea: 33 × 1,2 = 39,6 → 40. Instalamos 52 porque los "
                    "cables comerciales son de 25 pares, uno por ramal, más 2 pares para ZC1."),
                   ("¿Qué es el PTR?", "El punto de terminación de red de pares: separa la red común de la red interior del usuario.")],
    ),
    dict(
        titulo="Red de cables coaxiales de banda ancha (CC-TBA)",
        notas=("La red de cable coaxial es para los operadores de televisión por cable y banda ancha. A diferencia de la red "
               "RTV, que distribuye las señales que capta la propia antena de la comunidad, esta red la alimenta un operador "
               "y es bidireccional: tiene camino de retorno entre 5 y 65 megahercios. Como hay más de 10 PAU en viviendas "
               "unifamiliares, la topología es árbol-rama. En el RITU hay un repartidor para los dos ramales y un derivador hacia "
               "ZC1. En cada registro superior RS-S, un derivador, y al final de cada ramal, RS4 y RS8, un repartidor. Hay 18 acometidas, una "
               "por PAU y dos por zona común, y cada vivienda tiene 2 tomas. La peor atenuación es de 33,6 dB frente a un límite "
               "de 36, y en el retorno 26,8 frente a 29: cumple."),
        muestra="El esquema ICT-12 y el resumen de atenuaciones.",
        explicar=["Diferencia con la red RTV.", "Por qué árbol-rama.", "Elementos en RITU y RS.", "Acometidas y tomas.",
                  "Atenuación máxima frente a los límites."],
        porque="El anexo II 4.3.1 exige árbol-rama con más de 10 PAU en unifamiliares. Los derivadores se eligen para igualar la "
               "atenuación de todos los PAU a 860 MHz sin pasarse en el retorno.",
        senalar=["El RITU (repartidor + derivador ZC1).", "Un derivador de RS.", "El repartidor final de RS4 y RS8.", "La tabla de atenuaciones."],
        datos=["18 acometidas RG-6 (13 viviendas + LC1 + 2 × ZC1 + 2 × ZC2), sin reserva (plantilla).",
               "2 tomas TBA por vivienda (salón y dormitorio 1); 1 en ZC1 y 1 en ZC2; LC1 sin red interior.",
               "Máximo 33,6 dB en 86–860 MHz (límite 36) y 26,8 dB en 5–65 MHz (límite 29), anexo II 6.4.2.",
               "Troncales RG-11; elementos 5–1000 MHz con retorno; salidas libres con 75 Ω."],
        preguntas=[("¿En qué se diferencia de la red RTV?",
                    "RTV reparte las señales que capta la comunidad con su propia cabecera y va duplicada. La red TBA la conecta "
                    "un operador, lleva servicios bidireccionales con retorno de 5 a 65 MHz y tiene una acometida por PAU."),
                   ("¿Por qué no lleva reserva?", "Porque la plantilla de la asignatura y el reglamento dimensionan una acometida por PAU sin reserva."),
                   ("¿Qué pasa si se supera el límite de atenuación?",
                    "El operador no podría garantizar el nivel. Por eso pusimos repartidores al final de ramal y un derivador "
                    "hacia ZC1 en lugar de un distribuidor de 4 salidas en el RITU.")],
    ),
    dict(
        titulo="Red de fibra óptica (FO)",
        notas=("La red de fibra sale del registro principal óptico del RITU, que tiene dos zonas: la de los operadores, con el "
               "doble de conectores, y la de la propiedad. Por cada ramal sale un cable de 24 fibras G.657.A2. En el registro de "
               "registro superior de cada punto hay una caja de segregación de 4 fibras, con empalmes por fusión, y de ellas "
               "salen acometidas de 2 fibras hasta la roseta óptica del RTR. En la vivienda, un cable interior lleva la fibra a la "
               "toma del salón. Necesitamos 36 fibras, 44 con la reserva del 20 %, e instalamos 52. El balance óptico del PAU "
               "más lejano, V13, es de 1,37 dB, por debajo del límite de referencia de 1,55."),
        muestra="El esquema ICT-13, el dimensionado y el balance óptico.",
        explicar=["Registro principal óptico y sus dos zonas.", "Cables de 24 fibras por ramal.",
                  "Cajas de segregación: una por punto, 8 en total.", "Acometidas de 2 fibras y roseta.", "Cálculo del balance óptico."],
        porque=("La fibra es G.657.A2 en toda la red, como pide el material de la asignatura (G.657 A2 o B3), porque admite "
                "curvaturas pequeñas. Con dos usuarios como máximo por punto, cada caja de 4 fibras basta (antes RS3 necesitaba dos)."),
        senalar=["El RITU con el registro principal óptico.", "Un RS con su caja de segregación.", "La roseta en el RTR.", "La cuenta del balance."],
        datos=["Demanda: 2 fibras por acometida → 36 fibras. Reserva 20 %: 43,2 → 44. Instaladas: 2 × 24 + 4 (ZC1) = 52.",
               "Registro principal: salida 48 + 8 conectores SC/APC; entrada 48 + 48 + 8 = 104.",
               "9 cajas de segregación de 4 fibras.",
               "Balance V13: 163,1 m × 0,40 dB/km = 0,07 dB + 3 empalmes × 0,10 = 0,30 dB + 2 conectores × 0,50 = 1,00 dB → 1,37 dB ≤ 1,55 dB."],
        preguntas=[("¿Qué es lo que más pesa en el balance?",
                    "Los conectores: 1 dB de los 1,37. La longitud de fibra apenas influye en distancias de 160 m."),
                   ("¿Por qué el doble de conectores de entrada?",
                    "Para que puedan conectarse al menos dos operadores a cada fibra de la propiedad."),
                   ("¿Por qué G.657.A2?", "Porque es insensible a la curvatura y la exige el material de la asignatura para toda la red.")],
    ),
    dict(
        titulo="Registro de terminación de red (RTR)",
        notas=("El RTR es la caja donde termina la infraestructura común y empieza la red interior del usuario. En cada vivienda "
               "es una caja empotrada de 500 por 600 por 80 milímetros en el vestíbulo de la planta baja. Por abajo entran los "
               "cuatro tubos de 25 de la canalización secundaria y por arriba salen los 18 tubos de 20 hacia las tomas. Dentro, "
               "separados por servicio, están el PAU de RTV, que es un distribuidor de dos entradas y seis salidas; el PTR de "
               "pares con el multiplexor; el PAU coaxial con un distribuidor de dos salidas; y la roseta óptica de dos conectores. "
               "Queda espacio para la ONT y el router y dos bases de enchufe. El local y las dos zonas comunes tienen la misma "
               "caja, con el contenido adaptado a su uso. En total hay 16 RTR."),
        muestra="El alzado del RTR de la vivienda tipo (ICT-15) y la comparación con LC1, ZC1 y ZC2.",
        explicar=["Función del RTR: frontera entre red común y red de usuario.", "Entradas y salidas de tubos.",
                  "Contenido por servicio.", "Diferencias entre vivienda, local y zonas comunes."],
        porque=("Va siempre en el interior (anexo III 5.11), por eso en ZC2 se coloca dentro del gimnasio. En LC1 no hay red "
                "interior porque el local no está distribuido: la hará la propiedad (anexo II 3.5.1 c)."),
        senalar=["Los 4 tubos de entrada abajo.", "Los 18 tubos de salida arriba.", "Los cuatro PAU.", "El espacio para ONT/router."],
        datos=["Caja 500 × 600 × 80 mm, centro a 1,80 m, 16 RTR (13 viviendas + LC1 + ZC1 + ZC2).",
               "Vivienda: distribuidor RTV 2E/6S, PTR + multiplexor 10 RJ45, PAU TBA + distribuidor 2 s., roseta 2 SC/APC.",
               "LC1: RTV 2E/2S, PTR 3 pares, PAU TBA, roseta; sin red interior.",
               "ZC1 y ZC2: RTV 2E/2S, PTR 2 pares, 2 PAU TBA, 2 rosetas; tomas 2 RTV, 2 RJ45, 1 TBA."],
        preguntas=[("¿Qué es un PAU?", "El punto de acceso al usuario: el elemento del RTR donde termina cada red común."),
                   ("¿Por qué el local no tiene tomas?",
                    "Porque está sin distribuir. El reglamento pide dejar el PAU preparado y la propiedad hará la red interior. "
                    "En RTV se dimensiona para 2 tomas (1 por cada 100 m²)."),
                   ("¿Por qué dos bases de enchufe?", "Para alimentar los equipos activos del operador, como la ONT y el router.")],
    ),
    dict(
        titulo="Recintos de instalaciones de telecomunicaciones",
        notas=("En un edificio de viviendas habría dos recintos: el RITI, abajo, donde entran los operadores, y el RITS, arriba, "
               "junto a las antenas, con la cabecera de televisión. En un conjunto de viviendas unifamiliares el reglamento "
               "permite un recinto único, el RITU, que reúne las dos funciones. Nosotros no tenemos RITI ni RITS. El RITU es un "
               "armario de 2 metros de alto, 1,5 de ancho y 0,5 de fondo en el salón social ZC1. La zona superior es para la "
               "cabecera de RTV y su distribución; la inferior, para los operadores: regletas de pares, interconexión coaxial y "
               "registro principal óptico. Tiene cuadro de protección, tomas de tierra, ventilación, alumbrado de emergencia y "
               "las entradas de tubos: dos de 40 desde el mástil, cuatro de 63 del enlace y seis de 50 de la principal."),
        muestra="El alzado del RITU (ICT-14) con la comparación RITI / RITS / RITU.",
        explicar=["Qué es cada recinto.", "Por qué un RITU único.", "Zona superior (RTV) e inferior (operadores).",
                  "Medidas de seguridad: protección eléctrica, tierra, ventilación."],
        porque=("Son viviendas de dos plantas, separadas y sin zonas comunes en altura: un recinto único junto al acceso y bajo "
                "el mástil es más simple y acorta las canalizaciones. Las medidas superan el mínimo para 6 a 16 PAU "
                "(2000 × 1000 × 500 mm)."),
        senalar=["La línea que separa zona superior e inferior.", "La cabecera.", "Pares, coaxial y óptico abajo.",
                 "Cuadro de protección y regleta de tierra.", "Los tubos de entrada y salida."],
        datos=["RITU 2000 × 1500 × 500 mm (mínimo 2000 × 1000 × 500 para 6–16 PAU).",
               "Protección: IGA 25 A, diferencial 25 A/30 mA, 3 PIA 16 A; 2 bases 2P+T 16 A.",
               "Tierra: anillo de Cu desnudo 25 mm², R ≤ 10 Ω. Alumbrado ≥ 300 lux y emergencia.",
               "Ventilación natural; puerta con cerradura; IP55/IK10 si queda expuesto.",
               "Tubos: 2 × ø40 (mástil), 4 × ø63 (enlace), 6 × ø50 (principal)."],
        preguntas=[("¿Qué diferencia hay entre RITI, RITS y RITU?",
                    "RITI es el recinto inferior, donde entran los operadores; RITS, el superior, con la cabecera de RTV junto a "
                    "las antenas. El RITU es un recinto único que hace las dos funciones; se usa en conjuntos de viviendas "
                    "unifamiliares y en edificios pequeños."),
                   ("¿Qué medidas de seguridad tiene el recinto?",
                    "Cuadro de protección con magnetotérmico y diferencial de 30 mA, toma de tierra con anillo de 25 mm² "
                    "(R ≤ 10 Ω), ventilación, alumbrado de emergencia y puerta con llave. El mástil también va a tierra con 25 mm²."),
                   ("¿Por qué en ZC1?",
                    "Porque está junto a la entrada desde el vial público, donde llegan los operadores, y su cubierta sostiene "
                    "el mástil: el enlace inferior mide 6,4 m y el superior 4,5 m.")],
    ),
    dict(
        titulo="Conclusiones",
        notas=("Para terminar: hemos diseñado la infraestructura completa del conjunto, desde la arqueta de entrada hasta cada "
               "toma, con las cuatro redes: televisión duplicada, pares, coaxial y fibra. Todas las comprobaciones cumplen: el "
               "margen de televisión, la atenuación coaxial, el balance óptico, las distancias entre registros y las reservas. "
               "Hemos aplicado el reglamento y las indicaciones del profesor: el gimnasio en ZC2, televisión en el local y el "
               "registro secundario doble; y en la última revisión, máximo dos usuarios por punto, ZC2 con punto propio, el local junto a V07 y la red de pares en árbol-rama. El presupuesto orientativo es de unos 71.500 euros con IVA. Muchas gracias por su "
               "atención; quedamos a su disposición para cualquier pregunta."),
        muestra="Las conclusiones, los resultados principales y el presupuesto.",
        explicar=["Las cuatro ideas finales.", "Que todo está comprobado con cifras.", "Abrir el turno de preguntas."],
        porque="Cerrar con lo que pide la rúbrica: diseño conforme a la norma y con el tamaño de cada elemento.",
        senalar=["La franja de resultados."],
        datos=["Presupuesto: PEM 48.242,19 €; total 69.463,93 € con IVA (precios orientativos).",
               "La partida más cara es la canalización principal (obra civil), en torno a un tercio del PEM."],
        preguntas=[("¿Qué es lo más caro?", "La canalización principal enterrada, por la obra civil: en torno a un tercio del PEM."),
                   ("¿Los precios son reales?", "Son orientativos, para el ejercicio. Habría que sustituirlos por una base de "
                    "precios oficial o el catálogo del fabricante.")],
    ),
]

# Preguntas generales por criterio de la rúbrica de defensa (además de las de cada diapositiva).
PREGUNTAS_GENERALES = {
    "C1 · Diseño conforme a la normativa (25 %)": [
        ("¿Qué normativa habéis aplicado?",
         "El Real Decreto 346/2011 (Reglamento ICT) y la Orden ITC/1644/2011 que lo desarrolla, junto con el material de la "
         "asignatura: el resumen del Tema 3 y las plantillas de cálculo de cables y tomas."),
        ("¿Cómo habéis calculado las longitudes?",
         "Midiendo el trazado sobre el plano general a escala, en metros. La distancia al PAU más lejano, V13, es 159,1 m."),
        ("¿Cuántos registros de toma tiene una zona común?",
         "El mínimo es 3 con al menos 1 de RTV. Pusimos 5 en cada una: 2 RTV, 2 RJ45 y 1 TBA."),
        ("¿Qué comprobaciones cumple la canalización secundaria?",
         "Como máximo 2 curvas y 15 m entre registros. Por eso hay un registro de paso en cada fachada y dos arquetas de paso en el tramo de ZC2."),
    ],
    "C2 · Medidas de seguridad (10 %)": [
        ("¿Qué medidas de seguridad incluye el proyecto?",
         "Toma de tierra del RITU con anillo de cobre de 25 mm² (R ≤ 10 Ω); cuadro de protección con magnetotérmico y diferencial "
         "de 30 mA; mástil a tierra con 25 mm² y resistente a vientos de 130 km/h; registros de superficie IP55 IK10 con llave; "
         "tapas B125 en las arquetas de acera; alumbrado de emergencia; ventilación; separación respecto a otras instalaciones; "
         "y cables de interior libres de halógenos (LSFH)."),
        ("¿Por qué el diferencial de 30 mA?", "Para proteger a las personas frente a contactos indirectos."),
        ("¿Por qué el mástil no lleva vientos?", "Porque mide 3 m; el material de la asignatura los exige por encima de 3 m."),
    ],
    "C3 · Dominio técnico (25 %)": [
        ("¿Qué es un derivador y en qué se diferencia de un repartidor?",
         "El derivador deja pasar casi toda la señal hacia el troncal y saca una parte (la derivación) hacia los usuarios. El "
         "repartidor divide la señal a partes iguales; por eso lo usamos al final del ramal."),
        ("¿Por qué la derivación disminuye hacia el final del ramal?",
         "Porque al principio la señal es fuerte y conviene derivar poco; al final llega más débil y hay que derivar más para igualar niveles."),
        ("¿Para qué sirven las cargas de 75 Ω?", "Para cerrar las salidas libres y evitar reflexiones que deformarían la señal."),
        ("¿Qué es la relación C/N?",
         "La relación entre la señal útil y el ruido. Hemos comprobado que la cabecera cumple los mínimos del anexo I en todas las bandas."),
        ("¿Qué diferencia hay entre una arqueta y un registro?",
         "La arqueta está enterrada y sirve para el paso y el tendido de cables; el registro aloja elementos de conexión y debe ser accesible y protegido."),
    ],
    "C6 · Interacción con el público (5 %)": [
        ("¿Qué mejoraríais del proyecto?",
         "Sustituir las hipótesis de catálogo por un fabricante concreto, medir la señal en el emplazamiento real para orientar "
         "la antena y ajustar la cabecera, y contrastar todos los niveles con capturas de CAST60."),
        ("¿Qué cambió tras la revisión del profesor?",
         "ZC2 pasó de zona verde a gimnasio con RTR interior, el local recibió servicio RTV, los registros secundarios pasaron a "
         "ser dobles y, al contrastar con el temario, la red RTV se duplicó y se añadió la toma de fibra del salón. En la "
         "última revisión: máximo 2 usuarios por punto (ZC2 en RS4, LC1 con V07), dos registros físicos en todos los "
         "esquemas, justificación de los repartidores del RITU y red de pares en árbol-rama por superar 30 pares."),
    ],
}
