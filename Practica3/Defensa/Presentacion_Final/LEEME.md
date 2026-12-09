# Presentación final de la defensa

| Archivo | Contenido |
|---|---|
| `Presentacion_Final_ICT.pptx` | PowerPoint editable, 16:9, 11 diapositivas en el orden del profesor, con notas del presentador |
| `Presentacion_Final_ICT.pdf` | Misma presentación exportada por PowerPoint |
| `Guion_Exposicion_ICT.pdf` | Guion por diapositiva: qué se muestra, qué explicar, por qué, qué señalar, datos y preguntas; tiempos (unos 12 min) y reparto propuesto |
| `Preguntas_Defensa_ICT.pdf` | Preguntas probables con respuesta, por diapositiva y por criterio de la rúbrica de defensa |
| `Material_Visual/` | Recortes a 300 ppp de las láminas vigentes (ICT-01, 06, 08–16) usados en las diapositivas |
| `fuentes/` | `generar_presentacion.py` (diapositivas, PDF, guion y preguntas) y `contenido.py` (texto hablado) |

Regenerar desde `Practica3`: `python Defensa/Presentacion_Final/fuentes/generar_presentacion.py`
(requiere python-pptx, pymupdf, Pillow, Microsoft PowerPoint y Microsoft Edge).

- Las cifras salen de `Calculos/diseno_ict.json` y de la memoria Rev. 2; las láminas solo se recortan, no se modifican.
- **CAST60:** la diapositiva 5 muestra los niveles del cálculo del proyecto. Si se añaden a `Sesion3/CAST60/Capturas`
  las capturas reales `08_Mejor_Toma.png`, `09_Peor_Toma.png`, `10_Niveles_Senal.png` y
  `11_Comprobacion_Normativa_ICT.png`, al regenerar se insertan en esa diapositiva. Sin ellas no se muestra ningún
  resultado de CAST60.
