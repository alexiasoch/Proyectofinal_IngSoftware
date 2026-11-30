"""Módulo de exportación DOCX (CU10, RNF006).

La carta se escribe sobre una plantilla con el membrete de la firma. El formato
reproduce el de las cartas reales de Lex Bellator: Gotham 11, cuerpo justificado,
encabezados en negritas, citas con sangría y listas con sangría francesa.
"""
import copy
import io
import re
import unicodedata
from datetime import date
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt
from flask import Blueprint, current_app, flash, redirect, send_file, url_for
from flask_login import login_required

from .bitacora import registrar
from .datos import TipoEvento, db
from .expedientes import obtener_expediente
from .formato_carta import bloques, fragmentos, separar_notas

bp = Blueprint("exportacion", __name__)

MARCADOR = "{{LETTER_BODY}}"
FUENTE = "Gotham"  # tipografía de las cartas de la firma
TAMANO = Pt(11)
PLANTILLA_INCLUIDA = Path(__file__).parent / "plantillas" / "membrete_lex_bellator.docx"


def nombre_archivo(nombre_cliente: str, fecha: date) -> str:
    """NombreCliente_DemandLetter_AAAA-MM-DD.docx (RF012)."""
    ascii_ = unicodedata.normalize("NFKD", nombre_cliente).encode("ascii", "ignore").decode()
    limpio = re.sub(r"[^A-Za-z0-9]+", "", ascii_.title()) or "Client"
    return f"{limpio}_DemandLetter_{fecha:%Y-%m-%d}.docx"


def ruta_plantilla() -> Path | None:
    configurada = current_app.config.get("PLANTILLA_CARTA")
    if configurada and Path(configurada).is_file():
        return Path(configurada)
    return PLANTILLA_INCLUIDA if PLANTILLA_INCLUIDA.is_file() else None


def _documento_base() -> Document:
    ruta = ruta_plantilla()
    if ruta:
        return Document(str(ruta))
    documento = Document()
    encabezado = documento.sections[0].header.paragraphs[0]
    encabezado.text = "[Firm letterhead — no template found]"
    return documento


# ------------------------------------------------------------------ Escritura


def _formato(p, alineacion=None, antes=0, despues=8, interlineado=1.15, sangria=None, francesa=None):
    f = p.paragraph_format
    if alineacion is not None:
        p.alignment = alineacion
    f.space_before = Pt(antes)
    f.space_after = Pt(despues)
    f.line_spacing = interlineado
    if sangria is not None:
        f.left_indent = Inches(sangria)
    if francesa is not None:
        f.first_line_indent = Inches(-francesa)


def _escribir(p, texto, negrita=False, cursiva=False):
    for t, n, c in fragmentos(texto):
        corrida = p.add_run(t)
        corrida.font.name = FUENTE
        corrida.font.size = TAMANO
        corrida.bold = True if (negrita or n) else None
        corrida.italic = True if (cursiva or c) else None


def _escribir_lineas(p, lineas, **kwargs):
    for i, linea in enumerate(lineas):
        _escribir(p, linea, **kwargs)
        if i < len(lineas) - 1:
            p.add_run().add_break()


def _agregar_bloques(documento, texto):
    """Crea los párrafos al final del documento y los devuelve en orden."""
    J, L, C = WD_ALIGN_PARAGRAPH.JUSTIFY, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER
    nuevos = []
    for b in bloques(texto):
        if b.tipo in ("vinetas", "numerada"):
            for marca, linea in zip(b.marcas, b.lineas):
                p = documento.add_paragraph()
                _formato(p, J, despues=5, sangria=0.35, francesa=0.2)
                _escribir(p, f"{marca}\t")
                _escribir(p, linea)
                nuevos.append(p)
            continue
        p = documento.add_paragraph()
        if b.tipo == "seccion":
            _formato(p, L, antes=12, despues=6, interlineado=None)
            p.paragraph_format.keep_with_next = True
            _escribir(p, b.lineas[0], negrita=True)
        elif b.tipo == "subseccion":
            _formato(p, L, antes=10, despues=5, interlineado=None)
            p.paragraph_format.keep_with_next = True
            _escribir(p, b.lineas[0], negrita=True)
        elif b.tipo == "centrado":
            _formato(p, C, antes=4, despues=1, interlineado=None)
            _escribir(p, b.lineas[0])
        elif b.tipo == "cita":
            _formato(p, J, antes=6, despues=6, sangria=0.5)
            _escribir_lineas(p, b.lineas, cursiva=True)
        elif b.tipo == "lineas":
            _formato(p, L, despues=8, interlineado=1.1)
            _escribir_lineas(p, b.lineas)
        else:
            _formato(p, J, despues=8)
            _escribir(p, b.lineas[0])
        nuevos.append(p)
    return nuevos


def construir_docx(texto: str) -> bytes:
    carta, _notas = separar_notas(texto)  # las notas para la redactora nunca se exportan
    documento = _documento_base()
    marcador = next((p for p in documento.paragraphs if p.text.strip() == MARCADOR), None)
    for p in _agregar_bloques(documento, carta):
        if marcador is not None:
            marcador._p.addprevious(p._p)  # coloca el cuerpo donde indica la plantilla
    if marcador is not None:
        marcador._p.getparent().remove(marcador._p)
    salida = io.BytesIO()
    documento.save(salida)
    return salida.getvalue()


# --------------------------------------------------- Plantilla a partir de una carta


def crear_plantilla(carta_docx: str, destino: str) -> list[str]:
    """Conserva el membrete (encabezado, pie, márgenes, estilos) de una carta real y
    elimina todo el cuerpo, incluidas imágenes como la firma. Devuelve las partes
    que quedaron en el paquete para revisarlas."""
    documento = Document(carta_docx)
    cuerpo = documento.element.body
    for elemento in list(cuerpo):
        if not elemento.tag.endswith("}sectPr"):
            cuerpo.remove(elemento)
    marcador = documento.add_paragraph(MARCADOR)
    marcador.runs[0].font.name = FUENTE
    marcador.runs[0].font.size = TAMANO
    # Quita relaciones del cuerpo que ya no se usan (imagen de firma, enlaces).
    xml = documento.element.xml
    for rid, rel in list(documento.part.rels.items()):
        if (rel.reltype.endswith("/image") or rel.reltype.endswith("/hyperlink")) and f'"{rid}"' not in xml:
            del documento.part.rels[rid]
    propiedades = documento.core_properties
    propiedades.author = ""
    propiedades.last_modified_by = ""
    propiedades.title = "Letterhead template"
    propiedades.comments = ""
    Path(destino).parent.mkdir(parents=True, exist_ok=True)
    documento.save(destino)
    return sorted(p.partname for p in Document(destino).part.package.iter_parts())


# ---------------------------------------------------------------------- Ruta


@bp.route("/files/<int:expediente_id>/export")
@login_required
def exportar(expediente_id):
    """CU10: solo una versión aprobada puede descargarse."""
    expediente = obtener_expediente(expediente_id)
    version = expediente.version_aprobada()
    if version is None:
        flash("Only an approved letter can be exported.", "error")
        return redirect(url_for("expedientes.detalle", expediente_id=expediente.id))
    contenido = construir_docx(version.texto)
    nombre = nombre_archivo(expediente.nombre_cliente, date.today())
    registrar(TipoEvento.EXPORTACION, f"Version {version.numero} exported as {nombre}.", expediente)
    db.session.commit()
    return send_file(
        io.BytesIO(contenido),
        as_attachment=True,
        download_name=nombre,
        mimetype="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    )
