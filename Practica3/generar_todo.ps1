# Regenera todo el proyecto ICT desde las fuentes (ejecutar desde la carpeta Practica3 con PowerShell).
# Requisitos: Python 3 (ezdxf, shapely, pymupdf, openpyxl), Microsoft Edge, LibreOffice y Node.js con el paquete npm "docx"
# (si no está instalado globalmente, indicar su carpeta node_modules en la variable NODE_PATH).
# Las plantillas oficiales del profesor deben estar en ..\MaterialEpiProyecto (no se publican en el repositorio).
$ErrorActionPreference = "Continue"
$env:PYTHONIOENCODING = "utf-8"
$LO = "C:\Program Files\LibreOffice\program\python.exe"
$raiz = Get-Location

function Paso([string]$carpeta, [string]$exe, [string[]]$argumentos) {
    Push-Location (Join-Path $raiz $carpeta)
    & $exe @argumentos 2>&1 | ForEach-Object { "$_" }
    $codigo = $LASTEXITCODE
    Pop-Location
    if ($codigo -ne 0) { throw "Falló: $exe $($argumentos -join ' ') (código $codigo)" }
}

Paso "fuentes\sesion1" "python" @("generar_planos.py", "..\..\Planos")
Paso "fuentes\sesion1" "python" @("exportar_pdf.py", "..\..\Planos", "..\..\Sesion1\ICT_Sesion1.pdf")
Paso "fuentes\sesion2" "python" @("generar_sesion2.py", "..\..\Planos", "..\..\Planos", "..\..\Sesion2\ICT_Sesion2.pdf",
                                  "..\..\Sesion3\ICT_Sesion3.pdf", "..\..\Calculos\diseno_ict.json")
Paso "fuentes\sesion2" "python" @("generar_xlsx.py", "..\..\Calculos\Calculo_ICT.xlsx")
Paso "fuentes\calculos" "python" @("rellenar_plantillas.py", "..\..\..\MaterialEpiProyecto", "..\..\Sesion3\Calculos")
# material individual por lámina (PDF, PNG 300 ppp, SVG, DXF, 3D, superficies, detalles) a partir de los PDF completos
Paso "." "python" @("fuentes\entregables\organizar_entregables.py")
# CAST60: guía de configuración, equivalencias, referencia teórica y estado de la simulación (no simula nada)
Paso "." "python" @("fuentes\cast60\generar_cast60.py")
# memoria en dos pasadas: la segunda escribe las páginas de los índices de figuras y tablas
foreach ($pasada in 1, 2) {
    Paso "fuentes\sesion2" "node" @("generar_memoria.js", "..\..\Calculos\diseno_ict.json", "..\..\Memoria\Memoria_Tecnica_ICT.docx",
                                    "..\..\Planos\previsualizacion_png", "..\..\validacion\paginas_pies.json")
    Paso "." $LO @("fuentes\documentos\exportar_memoria_pdf.py", "Memoria\Memoria_Tecnica_ICT.docx", "Memoria\Memoria_Tecnica_ICT.pdf")
    Paso "." "python" @("fuentes\documentos\paginas_indices.py", "Memoria\Memoria_Tecnica_ICT.pdf", "validacion\paginas_pies.json")
}
# presentación de la defensa (11 diapositivas, PDF, guion y preguntas) y guía de las correcciones del profesor
Paso "." "python" @("Defensa\Presentacion_Final\fuentes\generar_presentacion.py")
Paso "." "python" @("fuentes\documentos\generar_guia_correcciones.py")
# validación y documentos de apoyo: dos pasadas, porque cada uno lee la salida del otro (presupuesto en PDF y
# tabla de resultados de la validación)
foreach ($pasada in 1, 2) {
    & python "fuentes\validacion\validar.py" 2>&1 | ForEach-Object { "$_" }
    Paso "." "python" @("fuentes\documentos\generar_documentos.py")
}
Paso "." "python" @("fuentes\validacion\validar.py")
Write-Output "Proyecto regenerado y validado."
