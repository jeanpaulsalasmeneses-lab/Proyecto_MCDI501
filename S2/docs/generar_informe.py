"""
Genera el informe de la Sumativa 2 (PDF) desde informe_sumativa2.md.

Uso, desde la raíz del repositorio (mismas dependencias que el informe de S1):

    python -m pip install -r S1/docs/entregas/sumativa1/requirements-informe.txt
    python S2/docs/generar_informe.py            # borrador
    python S2/docs/generar_informe.py --final    # versión de entrega

- El texto se edita SOLO en informe_sumativa2.md.
- Para no duplicar código, se reutiliza el generador de S1
  (S1/docs/entregas/sumativa1/generar_informe.py): fuentes, estilos, conversión de Markdown,
  tablas, figuras y pie de página. Aquí solo cambian la portada, el recuadro de la evaluación,
  las rutas y el límite de páginas. No se genera página de índice, para respetar el máximo.
- Las rutas de las figuras del Markdown son relativas a la raíz del repositorio
  (S2/resultados/figuras/...), es decir, son las que genera el notebook de S2.
- Se detiene con --final si quedan marcadores [[PENDIENTE: ...]] y avisa si el cuerpo supera
  las 7 páginas. Según la sesión del 01/12, no cuentan la portada, el índice ni la bibliografía:
  el cuerpo va desde la página 2 hasta la última página con texto anterior a las referencias.

Salida: S2/docs/mcdi501_s2_grupo7.pdf
"""

import importlib.util
import re
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ_REPO = AQUI.parents[1]
GENERADOR_S1 = RAIZ_REPO / "S1" / "docs" / "entregas" / "sumativa1" / "generar_informe.py"

_spec = importlib.util.spec_from_file_location("generador_s1", GENERADOR_S1)
s1 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(s1)
s1.RAIZ = RAIZ_REPO   # figuras y git se resuelven desde la raíz del repositorio

from reportlab.lib import colors                      # noqa: E402
from reportlab.lib.enums import TA_CENTER             # noqa: E402
from reportlab.lib.pagesizes import A4                # noqa: E402
from reportlab.lib.styles import ParagraphStyle       # noqa: E402
from reportlab.lib.units import cm                    # noqa: E402
from reportlab.lib.utils import ImageReader           # noqa: E402
from reportlab.platypus.doctemplate import ActionFlowable, LCActionFlowable  # noqa: E402
from reportlab.platypus import (CondPageBreak, Frame, Image, NextPageTemplate, PageBreak,  # noqa: E402
                                PageTemplate, Paragraph, Spacer, Table, TableStyle)

FUENTE_MD = AQUI / "informe_sumativa2.md"
SALIDA = AQUI / "mcdi501_s2_grupo7.pdf"
MAX_PAGINAS = 7   # páginas de cuerpo (sin portada, índice ni bibliografía)

PORTADA = {
    "Título del proyecto": "Señales de riesgo de incumplimiento en clientes de tarjetas de crédito",
    "Integrantes": "Jairo Barraza Salazar, Javier Huamani Barrera, Jean Paul Salas Meneses "
                   "y Pavel Chávez San Martín (Grupo 7)",
    "Dataset": "Default of Credit Card Clients (UCI, Taiwán, 2005)",
    "Docente": "Dr. Jean Paul Maidana González",
    "Fecha": "09/12/2026",
    "Repositorio GitHub": s1.REPO,
}


def portada(est):
    centro = lambda txt, **kw: Paragraph(txt, ParagraphStyle(
        "c", fontName="Serif", alignment=TA_CENTER, **kw))
    ancho_px, alto_px = ImageReader(str(s1.LOGO)).getSize()
    alto_logo = 4.4 * cm
    filas = [[Paragraph(f"<b>{k}:</b>", est["p"]), Paragraph(v, ParagraphStyle(
        "v", parent=est["p"], alignment=0))] for k, v in PORTADA.items()]
    datos = Table(filas, colWidths=[4.2 * cm, s1.ANCHO_UTIL - 4.2 * cm], hAlign="LEFT")
    datos.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"),
                               ("LEFTPADDING", (0, 0), (-1, -1), 0),
                               ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
    return [
        Spacer(1, 0.6 * cm),
        Image(str(s1.LOGO), width=alto_logo * ancho_px / alto_px, height=alto_logo),
        Spacer(1, 1.1 * cm),
        centro("MAGÍSTER EN CIENCIA DE DATOS E INTELIGENCIA ARTIFICIAL", fontSize=9,
               leading=12, textColor=s1.GRIS),
        centro("MCDI501: Estadística Computacional para la Toma de Decisiones", fontSize=9,
               leading=12, textColor=s1.GRIS_CLARO),
        Spacer(1, 1.6 * cm),
        centro("<b>Evaluación Sumativa 2</b>", fontSize=17, leading=22),
        Spacer(1, 0.1 * cm),
        centro("Validación Computacional: Bootstrap, Permutación, Monte Carlo y Robustez",
               fontSize=13.5, leading=18),
        Spacer(1, 0.6 * cm),
        centro("<i>Informe técnico grupal</i>", fontSize=10, leading=13, textColor=s1.GRIS),
        Spacer(1, 1.6 * cm),
        datos,
        NextPageTemplate("normal"),
        PageBreak(),
    ]


def recuadro_evaluacion(est):
    # Solo datos que constan en el repositorio y en la rúbrica; no se declara ponderación.
    texto = ("<b>Fase del proyecto:</b> Fase 3: validación computacional de los resultados de S1<br/>"
             "<b>Entregables:</b> Informe PDF (máx. 7 págs. de cuerpo) · Notebook "
             "<font name=\"Mono\" size=\"9\">S2/Fase3_Riesgo_Crediticio_UCI_01.ipynb</font> · "
             "Resultados validados para S3 · Repositorio GitHub<br/>"
             "<b>Criterios:</b> bootstrap (18) · permutación (15) · correlaciones (6) · "
             "Monte Carlo (24) · robustez (15) · documentación para S3 (9)<br/>"
             "<b>Entrada:</b> resultados de S1 (commit 6624c15) · <b>Salida:</b> insumos validados para S3.")
    titulo = Paragraph("<b>Información de la evaluación</b>", ParagraphStyle(
        "t", parent=est["caja"], textColor=colors.white))
    caja = Table([[titulo], [Paragraph(texto, est["caja"])]], colWidths=[s1.ANCHO_UTIL])
    caja.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), s1.NEGRO),
                              ("BACKGROUND", (0, 1), (-1, 1), s1.FONDO_CAJA),
                              ("BOX", (0, 0), (-1, -1), 0.6, s1.NEGRO),
                              ("LEFTPADDING", (0, 0), (-1, -1), 8),
                              ("TOPPADDING", (0, 0), (-1, -1), 5),
                              ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    return [caja, Spacer(1, 0.3 * cm)]


class InformeS2(s1.Informe):
    """Registra la última página con contenido de cuerpo (antes de las referencias)."""
    en_referencias = False
    ultima_pagina_cuerpo = 1

    def afterFlowable(self, f):
        super().afterFlowable(f)
        if isinstance(f, Paragraph) and f.style.name == "h1" and "Referencias" in f.getPlainText():
            self.en_referencias = True
        elif not self.en_referencias and not isinstance(
                f, (Spacer, CondPageBreak, PageBreak, ActionFlowable, LCActionFlowable)):
            self.ultima_pagina_cuerpo = self.page


def main():
    final = "--final" in sys.argv
    s1.registrar_fuentes()
    est = s1.estilos()
    md = re.sub(r"<!--.*?-->", "", FUENTE_MD.read_text(encoding="utf-8"), flags=re.S)
    md = md.replace("{{REPO}}", s1.REPO).replace("{{COMMIT}}", s1.git("rev-parse", "--short", "HEAD"))
    assert "{{" not in md, "Quedó un marcador {{...}} sin reemplazar."
    pendientes = re.findall(r"\[\[PENDIENTE: (.+?)\]\]", md)
    if final:
        assert not pendientes, f"Quedan {len(pendientes)} pendientes: no se genera la versión final."
    s1.verificar_glifos(md + "".join(PORTADA.values()))

    doc = InformeS2(str(SALIDA), pagesize=A4, leftMargin=s1.MARGEN, rightMargin=s1.MARGEN,
                     topMargin=s1.MARGEN, bottomMargin=s1.MARGEN,
                     title="Sumativa 2 · Validación computacional · Grupo 7",
                     author="Grupo 7 · MCDI501", subject="MCDI501 · Evaluación Sumativa 2")
    marco = Frame(s1.MARGEN, s1.MARGEN, s1.ANCHO_UTIL, A4[1] - 2 * s1.MARGEN, id="marco",
                  leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    doc.addPageTemplates([PageTemplate("portada", [marco]),
                          PageTemplate("normal", [marco], onPage=s1.pie_de_pagina)])
    historia = portada(est) + recuadro_evaluacion(est) + s1.markdown_a_flowables(md, est)
    doc.build(historia)

    paginas = doc.page
    cuerpo = doc.ultima_pagina_cuerpo - 1   # sin la portada ni las páginas solo de referencias
    print(f"{'FINAL' if final else 'BORRADOR'} {SALIDA.relative_to(RAIZ_REPO)} · {paginas} páginas "
          f"en total · {cuerpo} de cuerpo · {len(pendientes)} pendientes")
    if cuerpo > MAX_PAGINAS:
        print(f"AVISO: el cuerpo supera las {MAX_PAGINAS} páginas del máximo.")
        sys.exit(1)


if __name__ == "__main__":
    main()
