"""Formato de carta: marcado, exportación con membrete, notas y respuesta del modelo."""
import io
from types import SimpleNamespace

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH

from lexbelladoc.exportacion import construir_docx
from lexbelladoc.formato_carta import SEPARADOR_NOTAS, a_html, bloques, fragmentos
from lexbelladoc.redaccion_ia import construir_reglas, texto_final

CARTA = f"""^ **PRE-LITIGATION SETTLEMENT COMMUNICATION**

**VIA CERTIFIED MAIL AND EMAIL**

Cross River Bank
2115 Linwood Ave

Dear Sir or Madam:

This firm represents Client. The *Loan Agreement* contains the notice.

## I. ISSUES PRESENTED

1. **Holder Rule liability.** First issue.
2. **Second.** Second issue.

### A. FTC Holder Rule

> “ANY HOLDER OF THIS CONSUMER CREDIT CONTRACT…”

- **Cease all collection.** Stop now.

Respectfully submitted,

Pankaj S. Raval, Founder
Lex Bellator, APLC

{SEPARADOR_NOTAS}
Confidential note: verify the loan number."""


def test_bloques_y_fragmentos():
    tipos = [b.tipo for b in bloques(CARTA.split(SEPARADOR_NOTAS)[0])]
    assert tipos == ["centrado", "parrafo", "lineas", "parrafo", "parrafo", "seccion", "numerada",
                     "subseccion", "cita", "vinetas", "parrafo", "lineas"]
    assert fragmentos("A **b** and *c*.") == [("A ", False, False), ("b", True, False), (" and ", False, False),
                                             ("c", False, True), (".", False, False)]


def test_html_escapa_y_formatea():
    salida = a_html("Text with <script> and **bold**")
    assert "&lt;script&gt;" in salida and "<strong>bold</strong>" in salida


def test_docx_con_membrete_y_formato(app):
    with app.app_context():
        doc = Document(io.BytesIO(construir_docx(CARTA)))
    textos = [p.text for p in doc.paragraphs]
    assert "{{LETTER_BODY}}" not in textos
    # Membrete: el logotipo vive en el encabezado de la plantilla incluida.
    assert doc.sections[0].header._element.xpath(".//pic:pic")
    # Las notas para la redactora nunca se exportan.
    assert not any("Confidential note" in t for t in textos)
    encabezado = next(p for p in doc.paragraphs if p.text == "I. ISSUES PRESENTED")
    assert encabezado.runs[0].bold and encabezado.runs[0].font.name == "Gotham"
    centrado = next(p for p in doc.paragraphs if "PRE-LITIGATION" in p.text)
    assert centrado.alignment == WD_ALIGN_PARAGRAPH.CENTER
    cuerpo = next(p for p in doc.paragraphs if p.text.startswith("This firm represents"))
    assert cuerpo.alignment == WD_ALIGN_PARAGRAPH.JUSTIFY
    cita = next(p for p in doc.paragraphs if p.text.startswith("“ANY HOLDER"))
    assert cita.paragraph_format.left_indent.inches == 0.5 and cita.runs[0].italic
    item = next(p for p in doc.paragraphs if p.text.startswith("1.\t"))
    assert item.paragraph_format.first_line_indent.inches < 0
    firma = next(p for p in doc.paragraphs if p.text.startswith("Pankaj"))
    assert "Lex Bellator, APLC" in firma.text  # bloque de varias líneas en un párrafo


def test_texto_final_descarta_preambulo_de_busqueda():
    contenido = [
        SimpleNamespace(type="text", text="I'll verify the citation first."),
        SimpleNamespace(type="server_tool_use"),
        SimpleNamespace(type="web_search_tool_result"),
        SimpleNamespace(type="text", text="Dear Sir or Madam:"),
        SimpleNamespace(type="text", text=" The letter."),
    ]
    assert texto_final(contenido) == "Dear Sir or Madam: The letter."


def test_reglas_segun_busqueda_web():
    sin = construir_reglas(False)
    con = construir_reglas(True)
    assert "not available" in sin and "VERIFY ON LEXIS" in sin and SEPARADOR_NOTAS in sin
    assert "Web search is available" in con and "verified it with web search" in con
