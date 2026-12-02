# -*- coding: utf-8 -*-
"""Busca en el PDF de la memoria la página de cada pie de figura y de tabla (para los índices de figuras y
tablas de la segunda pasada). Uso: python paginas_indices.py <memoria.pdf> <salida.json>"""
import json
import re
import sys

import pymupdf

doc = pymupdf.open(sys.argv[1])
pages = {}
for i, pg in enumerate(doc):
    for m in re.finditer(r"^(Figura|Tabla) (\d+)\. ", pg.get_text(), re.M):
        pages["%s %s" % (m.group(1), m.group(2))] = i + 1      # la última aparición es el pie (el índice va antes)
json.dump(pages, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("pies localizados:", len(pages))
