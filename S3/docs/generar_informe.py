"""
Genera el informe de la Sumativa 3 (PDF) desde informe_sumativa3.md.

Uso, desde la raíz del repositorio (mismas dependencias que los informes de S1 y S2):

    python -m pip install -r S1/docs/entregas/sumativa1/requirements-informe.txt
    python S3/docs/generar_informe.py            # borrador
    python S3/docs/generar_informe.py --final    # versión de entrega

- El texto se edita SOLO en informe_sumativa3.md.
- No se duplica código: se reutiliza el generador de S2 (S2/docs/generar_informe.py), que a su
  vez reutiliza el de S1 (fuentes, estilos, Markdown, tablas, figuras, pie de página y control
  de páginas). Aquí solo cambian la portada, el recuadro de la evaluación, las rutas y el límite.
- Las figuras son las que genera el notebook S3/Fase4_Riesgo_Crediticio_UCI_01.ipynb en
  S3/resultados/figuras/; ejecutar antes el notebook.
- Límite de la pauta de S3: máximo 10 páginas EN TOTAL, incluida la portada. Con --final se
  detiene si quedan marcadores [[PENDIENTE: ...]], si falta el enlace al video (VIDEO) o si el
  PDF supera las 10 páginas.
- La guía de la presentación pide incluir el enlace al video en el informe: va en la portada
  (constante VIDEO). Mientras esté vacía, la portada muestra el pendiente.

Salida: S3/docs/mcdi501_s3_grupo7.pdf
"""

import importlib.util
import re
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ_REPO = AQUI.parents[1]
GENERADOR_S2 = RAIZ_REPO / "S2" / "docs" / "generar_informe.py"

_spec = importlib.util.spec_from_file_location("generador_s2", GENERADOR_S2)
s2 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(s2)
s1 = s2.s1            # generador de S1, ya configurado por S2 con la raíz del repositorio

from reportlab.lib import colors                      # noqa: E402
from reportlab.lib.enums import TA_CENTER             # noqa: E402
from reportlab.lib.pagesizes import A4                # noqa: E402
from reportlab.lib.styles import ParagraphStyle       # noqa: E402
from reportlab.lib.units import cm                    # noqa: E402
from reportlab.lib.utils import ImageReader           # noqa: E402
from reportlab.platypus import (Frame, Image, NextPageTemplate, PageBreak,  # noqa: E402
                                PageTemplate, Paragraph, Spacer, Table, TableStyle)

FUENTE_MD = AQUI / "informe_sumativa3.md"
SALIDA = AQUI / "mcdi501_s3_grupo7.pdf"
MAX_PAGINAS_TOTAL = 10   # incluida la portada
# Enlace al video de la presentación (YouTube o Drive, con acceso por enlace). Pegar aquí antes de --final.
VIDEO = ""

PORTADA = {
    "Título del proyecto": "Señales de riesgo de incumplimiento en clientes de tarjetas de crédito",
    "Integrantes": "Jairo Barraza Salazar, Javier Huamani Barrera, Jean Paul Salas Meneses "
                   "y Pavel Chávez San Martín (Grupo 7)",
    "Dataset": "Default of Credit Card Clients (UCI, Taiwán, 2005)",
    "Docente": "Dr. Jean Paul Maidana González",
    "Fecha": "14/12/2026",
    "Repositorio GitHub": s1.REPO,
    "Video de la presentación": VIDEO or "[[PENDIENTE: enlace al video]]",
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
        centro("<b>Evaluación Sumativa 3</b>", fontSize=17, leading=22),
        Spacer(1, 0.1 * cm),
        centro("Modelamiento, Evaluación y Comunicación del Riesgo de Incumplimiento",
               fontSize=13.5, leading=18),
        Spacer(1, 0.6 * cm),
        centro("<i>Informe técnico grupal</i>", fontSize=10, leading=13, textColor=s1.GRIS),
        Spacer(1, 1.4 * cm),
        datos,
        Spacer(1, 0.8 * cm),
    ]


def recuadro_evaluacion(est):
    # Solo datos que constan en la pauta de S3 y en el repositorio.
    texto = ("<b>Fase del proyecto:</b> Fase 4: cierre y comunicación (ponderación 60 %, 108 pts)<br/>"
             "<b>Entregables:</b> Informe PDF (máx. 10 págs. en total) · Notebook "
             "<font name=\"Mono\" size=\"9\">S3/Fase4_Riesgo_Crediticio_UCI_01.ipynb</font> · "
             "Resultados en <font name=\"Mono\" size=\"9\">S3/resultados/</font> · Video (enlace en la portada)<br/>"
             "<b>Criterios:</b> imputación (21) · regresión logística (30) · bootstrap (30) · "
             "impacto de la imputación (9) · informe (9) · presentación (9)<br/>"
             "<b>Entrada:</b> resultados de S1 y S2 y modelo de la Formativa 2 · "
             "<b>Salida:</b> modelo final, evaluación y recomendación operativa.")
    titulo = Paragraph("<b>Información de la evaluación</b>", ParagraphStyle(
        "t", parent=est["caja"], textColor=colors.white))
    caja = Table([[titulo], [Paragraph(texto, est["caja"])]], colWidths=[s1.ANCHO_UTIL])
    caja.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), s1.NEGRO),
                              ("BACKGROUND", (0, 1), (-1, 1), s1.FONDO_CAJA),
                              ("BOX", (0, 0), (-1, -1), 0.6, s1.NEGRO),
                              ("LEFTPADDING", (0, 0), (-1, -1), 8),
                              ("TOPPADDING", (0, 0), (-1, -1), 5),
                              ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    return [caja, NextPageTemplate("normal"), PageBreak()]


def main():
    final = "--final" in sys.argv
    s1.registrar_fuentes()
    est = s1.estilos()
    md = re.sub(r"<!--.*?-->", "", FUENTE_MD.read_text(encoding="utf-8"), flags=re.S)
    md = md.replace("{{REPO}}", s1.REPO).replace("{{COMMIT}}", s1.git("rev-parse", "--short", "HEAD"))
    # Errores explícitos (no assert): con «python -O» los assert se omiten y el control no correría.
    if "{{" in md:
        sys.exit("ERROR: quedó un marcador {{...}} sin reemplazar en informe_sumativa3.md.")
    pendientes = re.findall(r"\[\[PENDIENTE: (.+?)\]\]", md + "".join(PORTADA.values()))
    if final and pendientes:
        sys.exit(f"ERROR: quedan {len(pendientes)} pendientes ({'; '.join(pendientes)}): "
                 "no se genera la versión final.")
    s1.verificar_glifos(md + "".join(PORTADA.values()))

    doc = s2.InformeS2(str(SALIDA), pagesize=A4, leftMargin=s1.MARGEN, rightMargin=s1.MARGEN,
                       topMargin=s1.MARGEN, bottomMargin=s1.MARGEN,
                       title="Sumativa 3 · Modelamiento y comunicación del riesgo · Grupo 7",
                       author="Grupo 7 · MCDI501", subject="MCDI501 · Evaluación Sumativa 3")
    marco = Frame(s1.MARGEN, s1.MARGEN, s1.ANCHO_UTIL, A4[1] - 2 * s1.MARGEN, id="marco",
                  leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    doc.addPageTemplates([PageTemplate("portada", [marco]),
                          PageTemplate("normal", [marco], onPage=s1.pie_de_pagina)])
    historia = portada(est) + recuadro_evaluacion(est) + s1.markdown_a_flowables(md, est)
    doc.build(historia)

    print(f"{'FINAL' if final else 'BORRADOR'} {SALIDA.relative_to(RAIZ_REPO)} · {doc.page} páginas "
          f"en total (máx. {MAX_PAGINAS_TOTAL}) · {len(pendientes)} pendientes")
    if doc.page > MAX_PAGINAS_TOTAL:
        print(f"AVISO: el PDF supera las {MAX_PAGINAS_TOTAL} páginas permitidas.")
        sys.exit(1)


if __name__ == "__main__":
    main()
