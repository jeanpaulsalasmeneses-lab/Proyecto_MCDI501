"""
Genera el informe de la Sumativa 1 (PDF) desde informe_sumativa1.md.

Uso, desde la raíz del repositorio:

    python -m pip install -r S1/docs/entregas/sumativa1/requirements-informe.txt
    python S1/docs/entregas/sumativa1/generar_informe.py            # borrador
    python S1/docs/entregas/sumativa1/generar_informe.py --final    # versión de entrega

- El texto se edita SOLO en informe_sumativa1.md. Este script le da el formato de la
  plantilla del curso (04-plantillas/latex/sumativa-1-analisis-exploratorio-inferencial):
  A4, márgenes de 2,5 cm, 11 pt, escala de grises, portada con logo, recuadro de la
  evaluación, índice automático y pie con el nombre del programa y el número de página.
- Las figuras se toman de S1/resultados_consolidado/ (RAIZ = carpeta S1), es decir, son las mismas que genera el
  notebook, para que cada figura del informe sea rastreable a una celda.
- Los pendientes [[PENDIENTE: ...]] se ven en amarillo en el borrador; con --final el script
  se detiene si queda alguno, para no entregar un PDF con marcadores.
- Avisa si el informe supera las 8 páginas (máximo del enunciado, sin anexos).

Salida: S1/docs/entregas/sumativa1/mcdi501_s1_grupo7.pdf
"""

import re
import subprocess
import sys
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.pdfmetrics import registerFontFamily, stringWidth
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, CondPageBreak, Frame, Image, KeepTogether, NextPageTemplate,
                                PageBreak, PageTemplate, Paragraph, Spacer, Table, TableStyle)
from reportlab.platypus.tableofcontents import TableOfContents

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[2]   # carpeta S1/ tras la reorganización en S1 y S2
FUENTE_MD = AQUI / "informe_sumativa1.md"
LOGO = AQUI / "logo_unab.png"
SALIDA = AQUI / "mcdi501_s1_grupo7.pdf"
REPO = "https://github.com/jeanpaulsalasmeneses-lab/Proyecto_MCDI501"
MAX_PAGINAS = 8

PORTADA = {
    "Título del proyecto": "Señales de riesgo de incumplimiento en clientes de tarjetas de crédito",
    "Integrantes": "Jairo Barraza Salazar, Javier Huamani Barrera, Jean Paul Salas Meneses "
                   "y Pavel Chávez San Martín (Grupo 7)",
    "Dataset": "Default of Credit Card Clients (UCI, Taiwán, 2005)",
    "Docente": "Dr. Jean Paul Maidana González",
    "Fecha": "02/12/2026",
    "Repositorio GitHub": REPO,
}

LETRA = 11
MARGEN = 2.5 * cm
ANCHO_UTIL = A4[0] - 2 * MARGEN
NEGRO, GRIS, GRIS_CLARO = colors.black, colors.HexColor("#5A5A5A"), colors.HexColor("#969696")
FONDO_CAJA, AMARILLO = colors.HexColor("#F7F7F7"), colors.HexColor("#FFF3A3")


# ==========================================================
# 1. FUENTES (serif tipo Times; Liberation Serif tiene las mismas medidas)
# ==========================================================

def primera_existente(*rutas):
    for ruta in rutas:
        if Path(ruta).is_file():
            return str(ruta)
    raise FileNotFoundError(f"No se encontró ninguna de estas fuentes: {rutas}")


def registrar_fuentes():
    win, mac, lib = Path("C:/Windows/Fonts"), Path("/Library/Fonts"), Path("/usr/share/fonts")
    variantes = {"": ("times.ttf", "Times New Roman.ttf", "Regular"),
                 "-Bold": ("timesbd.ttf", "Times New Roman Bold.ttf", "Bold"),
                 "-Italic": ("timesi.ttf", "Times New Roman Italic.ttf", "Italic"),
                 "-BoldItalic": ("timesbi.ttf", "Times New Roman Bold Italic.ttf", "BoldItalic")}
    for sufijo, (w, m, l) in variantes.items():
        pdfmetrics.registerFont(TTFont("Serif" + sufijo, primera_existente(
            lib / f"liberation-serif-fonts/LiberationSerif-{l}.ttf",
            lib / f"truetype/liberation/LiberationSerif-{l}.ttf", win / w, mac / m)))
    registerFontFamily("Serif", normal="Serif", bold="Serif-Bold", italic="Serif-Italic",
                       boldItalic="Serif-BoldItalic")
    pdfmetrics.registerFont(TTFont("Mono", primera_existente(
        lib / "liberation-mono-fonts/LiberationMono-Regular.ttf",
        lib / "truetype/liberation/LiberationMono-Regular.ttf", win / "cour.ttf",
        mac / "Courier New.ttf")))


def verificar_glifos(texto):
    """Falla si el texto usa un carácter que la fuente no tiene (saldría como un cuadro)."""
    fuente = pdfmetrics.getFont("Serif").face
    faltan = sorted({c for c in texto if ord(c) > 126 and ord(c) not in fuente.charToGlyph})
    assert not faltan, f"La fuente no tiene estos caracteres: {faltan}"


# ==========================================================
# 2. ESTILOS (equivalentes a los de la plantilla LaTeX)
# ==========================================================

def estilos():
    base = dict(fontName="Serif", fontSize=LETRA, leading=13.0, textColor=NEGRO)
    return {
        "p": ParagraphStyle("p", spaceAfter=4, alignment=4, **base),   # 4 = justificado
        "li": ParagraphStyle("li", spaceAfter=2, **base),
        "guia": ParagraphStyle("guia", fontName="Serif-Italic", fontSize=9.5, leading=11.5,
                               textColor=GRIS, spaceAfter=6),
        "h1": ParagraphStyle("h1", fontName="Serif-Bold", fontSize=13.5, leading=17,
                             spaceBefore=9, spaceAfter=3),
        "h2": ParagraphStyle("h2", fontName="Serif-Bold", fontSize=LETRA, leading=14,
                             spaceBefore=5, spaceAfter=2),
        "leyenda": ParagraphStyle("leyenda", fontName="Serif", fontSize=10, leading=12,
                                  alignment=TA_CENTER, spaceBefore=3, spaceAfter=8),
        "titulo_tabla": ParagraphStyle("titulo_tabla", fontName="Serif", fontSize=10,
                                       leading=12, alignment=TA_CENTER, spaceBefore=4,
                                       spaceAfter=3, keepWithNext=1),
        "celda": ParagraphStyle("celda", fontName="Serif", fontSize=9.5, leading=11.3),
        "celda_der": ParagraphStyle("celda_der", fontName="Serif", fontSize=9.5, leading=11.3,
                                    alignment=2),
        "celda_h": ParagraphStyle("celda_h", fontName="Serif-Bold", fontSize=9.5, leading=11.3),
        "ref": ParagraphStyle("ref", fontName="Serif", fontSize=10, leading=12, leftIndent=18,
                              firstLineIndent=-18, spaceAfter=2.5),
        "caja": ParagraphStyle("caja", fontName="Serif", fontSize=10.5, leading=13.5),
        "toc1": ParagraphStyle("toc1", fontName="Serif-Bold", fontSize=LETRA, leading=16),
        "toc2": ParagraphStyle("toc2", fontName="Serif", fontSize=LETRA, leading=14,
                               leftIndent=16),
    }


# ==========================================================
# 3. MARKDOWN -> FLOWABLES (el subconjunto que usa el informe)
# ==========================================================

def en_linea(texto):
    """Negrita, cursiva, código y pendientes -> marcado de reportlab."""
    texto = texto.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    texto = re.sub(r"\[\[PENDIENTE: (.+?)\]\]",
                   lambda m: f'<font backColor="#FFF3A3"><b>PENDIENTE:</b> {m.group(1)}</font>',
                   texto)
    trozos = re.split(r"(`[^`]+`)", texto)
    salida = []
    for t in trozos:
        if t.startswith("`") and t.endswith("`"):
            salida.append(f'<font name="Mono" size="9.5">{t[1:-1]}</font>')
            continue
        t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
        t = re.sub(r"\^(\S+?)\^", r"<super>\1</super>", t)       # 10^−178^ -> exponente
        t = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<i>\1</i>", t)
        salida.append(t)
    return "".join(salida)


class Contador:
    def __init__(self):
        self.tablas = self.figuras = 0


def tabla(lineas, titulo, est, cont):
    filas = [[c.strip() for c in l.strip().strip("|").split("|")] for l in lineas]
    derecha = [c.strip().endswith(":") for c in filas[1]]
    filas = [filas[0]] + filas[2:]
    n = len(filas[0])
    limpio = lambda c: re.sub(r"[*`]", "", c)
    # Ancho mínimo: la palabra más larga; el resto se reparte según el largo del texto.
    minimo = [max(stringWidth(w, "Serif-Bold", 9.5) for f in filas for w in limpio(f[i]).split()
                  or [""]) + 8 for i in range(n)]
    largo = [max(len(limpio(f[i])) for f in filas) for i in range(n)]
    peso = [max(4, min(l, 70)) ** 0.9 for l in largo]
    anchos = [max(m, ANCHO_UTIL * p / sum(peso)) for m, p in zip(minimo, peso)]
    if sum(anchos) > ANCHO_UTIL:
        holgura = [a - m for a, m in zip(anchos, minimo)]
        exceso = sum(anchos) - ANCHO_UTIL
        anchos = [a - exceso * h / sum(holgura) for a, h in zip(anchos, holgura)]
    assert sum(anchos) <= ANCHO_UTIL + 1, f"La tabla «{titulo}» no cabe en el ancho de página."
    datos = [[Paragraph(en_linea(c), est["celda_h"] if r == 0 else
                        est["celda_der"] if derecha[i] else est["celda"])
              for i, c in enumerate(f)] for r, f in enumerate(filas)]
    t = Table(datos, colWidths=anchos, repeatRows=1, hAlign="CENTER")
    t.setStyle(TableStyle([   # estilo booktabs: tres reglas horizontales
        ("LINEABOVE", (0, 0), (-1, 0), 0.9, NEGRO), ("LINEBELOW", (0, 0), (-1, 0), 0.5, NEGRO),
        ("LINEBELOW", (0, -1), (-1, -1), 0.9, NEGRO), ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("LEFTPADDING", (0, 0), (-1, -1), 3), ("RIGHTPADDING", (0, 0), (-1, -1), 3)]))
    cont.tablas += 1
    encabezado = Paragraph(f"Tabla {cont.tablas}: {en_linea(titulo)}", est["titulo_tabla"])
    return [KeepTogether([encabezado, t]), Spacer(1, 6)]


def figura(texto, ruta, fraccion, est, cont):
    archivo = RAIZ / ruta
    assert archivo.is_file(), f"No existe la figura {ruta}; ejecutar antes el notebook."
    ancho_px, alto_px = ImageReader(str(archivo)).getSize()
    ancho = ANCHO_UTIL * fraccion
    cont.figuras += 1
    pie = Paragraph(f"Figura {cont.figuras}: {en_linea(texto)}", est["leyenda"])
    return [KeepTogether([Spacer(1, 3), Image(str(archivo), width=ancho,
                                               height=ancho * alto_px / ancho_px), pie])]


def markdown_a_flowables(md, est):
    md = re.sub(r"<!--.*?-->", "", md, flags=re.S)
    lineas = md.splitlines()
    cont, salida, parrafo = Contador(), [], []
    i, titulo_tabla, en_biblio = 0, None, False

    def cerrar_parrafo():
        if parrafo:
            salida.append(Paragraph(en_linea(" ".join(parrafo)),
                                    est["ref"] if en_biblio else est["p"]))
            parrafo.clear()

    while i < len(lineas):
        l = lineas[i]
        if l.startswith("# "):
            cerrar_parrafo()
            # Título, instrucción y primeras líneas juntos: si no caben, página nueva.
            # (keepWithNext arrastraría el párrafo completo y dejaría huecos grandes.)
            salida += [CondPageBreak(4 * cm), Paragraph(en_linea(l[2:]), est["h1"])]
            en_biblio = "Bibliografía" in l
        elif l.startswith("## "):
            cerrar_parrafo()
            salida += [CondPageBreak(2.2 * cm), Paragraph(en_linea(l[3:]), est["h2"])]
        elif l.startswith("> "):
            cerrar_parrafo()
            salida.append(Paragraph(en_linea(l[2:]), est["guia"]))
        elif l.startswith("Tabla: "):
            cerrar_parrafo()
            titulo_tabla = l[len("Tabla: "):]
        elif l.startswith("|"):
            cerrar_parrafo()
            j = i
            while j < len(lineas) and lineas[j].startswith("|"):
                j += 1
            assert titulo_tabla, f"Falta la línea «Tabla: ...» antes de la tabla de la línea {i}."
            salida += tabla(lineas[i:j], titulo_tabla, est, cont)
            titulo_tabla, i = None, j
            continue
        elif m := re.match(r"!\[(.*)\]\((.*)\)\{([\d.]+)\}", l):
            cerrar_parrafo()
            salida += figura(m.group(1), m.group(2), float(m.group(3)), est, cont)
        elif m := re.match(r"^- (.*)", l):
            cerrar_parrafo()
            salida.append(Paragraph(en_linea(m.group(1)), est["li"], bulletText="•"))
        elif not l.strip():
            cerrar_parrafo()
        else:
            parrafo.append(l.strip())
        i += 1
    cerrar_parrafo()
    return salida


# ==========================================================
# 4. DOCUMENTO: portada, recuadro, índice y páginas
# ==========================================================

class Informe(BaseDocTemplate):
    def afterFlowable(self, f):
        if isinstance(f, Paragraph) and f.style.name in ("h1", "h2"):
            nivel = 0 if f.style.name == "h1" else 1
            clave = f"h{id(f)}"
            self.canv.bookmarkPage(clave)
            self.canv.addOutlineEntry(f.getPlainText(), clave, level=nivel)
            self.notify("TOCEntry", (nivel, f.getPlainText(), self.page, clave))


def pie_de_pagina(canvas, doc):
    w, _ = A4
    canvas.saveState()
    canvas.setStrokeColor(GRIS)
    canvas.setLineWidth(0.4)
    canvas.line(MARGEN, 1.9 * cm, w - MARGEN, 1.9 * cm)
    canvas.setFont("Serif", 9)
    canvas.setFillColor(GRIS)
    canvas.drawString(MARGEN, 1.45 * cm, "Magíster en Ciencia de Datos e Inteligencia Artificial")
    canvas.drawRightString(w - MARGEN, 1.45 * cm, str(doc.page - 1))   # la portada no se numera
    canvas.restoreState()


def portada(est):
    centro = lambda txt, **kw: Paragraph(txt, ParagraphStyle(
        "c", fontName="Serif", alignment=TA_CENTER, **kw))
    ancho_px, alto_px = ImageReader(str(LOGO)).getSize()
    alto_logo = 4.4 * cm
    filas = [[Paragraph(f"<b>{k}:</b>", est["p"]), Paragraph(v, ParagraphStyle(
        "v", parent=est["p"], alignment=0))] for k, v in PORTADA.items()]
    datos = Table(filas, colWidths=[4.2 * cm, ANCHO_UTIL - 4.2 * cm], hAlign="LEFT")
    datos.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"),
                               ("LEFTPADDING", (0, 0), (-1, -1), 0),
                               ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
    return [
        Spacer(1, 0.6 * cm),
        Image(str(LOGO), width=alto_logo * ancho_px / alto_px, height=alto_logo),
        Spacer(1, 1.1 * cm),
        centro("MAGÍSTER EN CIENCIA DE DATOS E INTELIGENCIA ARTIFICIAL", fontSize=9,
               leading=12, textColor=GRIS),
        centro("MCDI501: Estadística Computacional para la Toma de Decisiones", fontSize=9,
               leading=12, textColor=GRIS_CLARO),
        Spacer(1, 1.6 * cm),
        centro("<b>Evaluación Sumativa 1</b>", fontSize=17, leading=22),
        Spacer(1, 0.1 * cm),
        centro("Análisis Exploratorio e Inferencial", fontSize=13.5, leading=18),
        Spacer(1, 0.6 * cm),
        centro("<i>Informe técnico grupal · 20 %</i>", fontSize=10, leading=13, textColor=GRIS),
        Spacer(1, 1.6 * cm),
        datos,
        NextPageTemplate("normal"),
        PageBreak(),
    ]


def recuadro_evaluacion(est):
    texto = ("<b>Fase del proyecto:</b> Fase 2: Búsqueda y recopilación de información<br/>"
             "<b>Modalidad:</b> Grupal (3–4 integrantes)&nbsp;&nbsp;&nbsp;&nbsp;"
             "<b>Ponderación:</b> 20 % de la nota final<br/>"
             "<b>Entregables:</b> Informe PDF (máx. 8 págs., sin anexos) · Notebook .ipynb · "
             "Repositorio GitHub<br/>"
             "<b>Resultado de aprendizaje (RA1):</b> aplicar probabilidad e inferencia estadística "
             "en problemas de decisión bajo incertidumbre.<br/>"
             "<b>Indicadores:</b> ID1.2, ID1.3, ID1.4.<br/>"
             "<b>Recuerden:</b> los resultados de esta sumativa serán la entrada de S2 y S3.")
    titulo = Paragraph("<b>Información de la evaluación</b>", ParagraphStyle(
        "t", parent=est["caja"], textColor=colors.white))
    caja = Table([[titulo], [Paragraph(texto, est["caja"])]], colWidths=[ANCHO_UTIL])
    caja.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), NEGRO),
                              ("BACKGROUND", (0, 1), (-1, 1), FONDO_CAJA),
                              ("BOX", (0, 0), (-1, -1), 0.6, NEGRO),
                              ("LEFTPADDING", (0, 0), (-1, -1), 8),
                              ("TOPPADDING", (0, 0), (-1, -1), 5),
                              ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    return [caja, Spacer(1, 0.5 * cm)]


def git(*args):
    return subprocess.run(["git", *args], cwd=RAIZ, capture_output=True, text=True,
                          encoding="utf-8", check=True).stdout.strip()


def main():
    final = "--final" in sys.argv
    registrar_fuentes()
    est = estilos()
    md = re.sub(r"<!--.*?-->", "", FUENTE_MD.read_text(encoding="utf-8"), flags=re.S)
    md = md.replace("{{REPO}}", REPO).replace("{{COMMIT}}", git("rev-parse", "--short", "HEAD"))
    assert "{{" not in md, "Quedó un marcador {{...}} sin reemplazar."
    pendientes = re.findall(r"\[\[PENDIENTE: (.+?)\]\]", md)
    if final:
        assert not pendientes, f"Quedan {len(pendientes)} pendientes: no se genera la versión final."
    verificar_glifos(md + "".join(PORTADA.values()))

    doc = Informe(str(SALIDA), pagesize=A4, leftMargin=MARGEN, rightMargin=MARGEN,
                  topMargin=MARGEN, bottomMargin=MARGEN,
                  title="Sumativa 1 · Análisis exploratorio e inferencial · Grupo 7",
                  author="Grupo 7 · MCDI501", subject="MCDI501 · Evaluación Sumativa 1")
    marco = Frame(MARGEN, MARGEN, ANCHO_UTIL, A4[1] - 2 * MARGEN, id="marco",
                  leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    doc.addPageTemplates([PageTemplate("portada", [marco]),
                          PageTemplate("normal", [marco], onPage=pie_de_pagina)])
    indice = TableOfContents(levelStyles=[est["toc1"], est["toc2"]], dotsMinLevel=0)
    historia = portada(est) + recuadro_evaluacion(est)
    titulo_indice = ParagraphStyle("titulo_indice", parent=est["h1"])   # no entra al índice
    historia += [Paragraph("Índice", titulo_indice), indice, PageBreak()]
    historia += markdown_a_flowables(md, est)
    doc.multiBuild(historia)

    paginas = doc.page
    print(f"{'FINAL' if final else 'BORRADOR'} {SALIDA.relative_to(RAIZ)} · {paginas} páginas "
          f"(portada incluida) · {len(pendientes)} pendientes")
    if paginas > MAX_PAGINAS:
        print(f"AVISO: supera las {MAX_PAGINAS} páginas del enunciado.")


if __name__ == "__main__":
    main()
