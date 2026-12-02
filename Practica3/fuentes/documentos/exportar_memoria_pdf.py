# Ejecutar con el python de LibreOffice: actualiza el índice de la memoria y la exporta a PDF.
# Uso: "C:/Program Files/LibreOffice/program/python.exe" exportar_memoria_pdf.py <memoria.docx> <memoria.pdf>
import os
import subprocess
import sys
import time

import uno
from com.sun.star.beans import PropertyValue

SOFFICE = r"C:\Program Files\LibreOffice\program\soffice.exe"
src, dst = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])


def pv(n, v):
    p = PropertyValue()
    p.Name, p.Value = n, v
    return p


proc = subprocess.Popen([SOFFICE, "--headless", "--invisible", "--norestore",
                         "--accept=socket,host=localhost,port=2002;urp;"])
ctx = None
local = uno.getComponentContext()
resolver = local.ServiceManager.createInstanceWithContext("com.sun.star.bridge.UnoUrlResolver", local)
for _ in range(60):
    try:
        ctx = resolver.resolve("uno:socket,host=localhost,port=2002;urp;StarOffice.ComponentContext")
        break
    except Exception:
        time.sleep(1)
desktop = ctx.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)
doc = desktop.loadComponentFromURL(uno.systemPathToFileUrl(src), "_blank", 0, (pv("Hidden", True),))
for _ in range(2):
    idx = doc.getDocumentIndexes()
    for i in range(idx.getCount()):
        idx.getByIndex(i).update()
    doc.refresh()
print("indices:", doc.getDocumentIndexes().getCount(),
      "paginas:", doc.getCurrentController().getPropertyValue("PageCount"))
doc.storeToURL(uno.systemPathToFileUrl(dst), (pv("FilterName", "writer_pdf_Export"),))
if len(sys.argv) > 3:
    doc.storeToURL(uno.systemPathToFileUrl(os.path.abspath(sys.argv[3])), (pv("FilterName", "MS Word 2007 XML"),))
doc.close(True)
try:
    desktop.terminate()
except Exception:
    pass
proc.wait(timeout=60)
print("OK", dst)
