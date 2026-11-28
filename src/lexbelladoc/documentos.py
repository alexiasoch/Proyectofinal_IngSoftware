"""Módulo de documentos (CU03): carga, validación y extracción de texto."""
import io
import os
import uuid
from pathlib import Path

from docx import Document
from flask import current_app
from pypdf import PdfReader
from pypdf.errors import PdfReadError
from werkzeug.utils import secure_filename

from .datos import TipoArchivo

EXTENSIONES = {".pdf": TipoArchivo.PDF, ".docx": TipoArchivo.DOCX, ".txt": TipoArchivo.TXT}


class DocumentoInvalido(Exception):
    pass


def tipo_por_nombre(nombre: str) -> TipoArchivo:
    extension = Path(nombre).suffix.lower()
    if extension not in EXTENSIONES:
        raise DocumentoInvalido(f"{nombre}: only PDF, DOCX or TXT files are accepted.")
    return EXTENSIONES[extension]


def extraer_texto(contenido: bytes, tipo: TipoArchivo, nombre: str = "") -> str:
    try:
        if tipo == TipoArchivo.PDF:
            lector = PdfReader(io.BytesIO(contenido))
            texto = "\n\n".join((pagina.extract_text() or "") for pagina in lector.pages)
        elif tipo == TipoArchivo.DOCX:
            documento = Document(io.BytesIO(contenido))
            partes = [p.text for p in documento.paragraphs]
            for tabla in documento.tables:
                for fila in tabla.rows:
                    partes.append(" | ".join(celda.text for celda in fila.cells))
            texto = "\n".join(partes)
        else:
            try:
                texto = contenido.decode("utf-8")
            except UnicodeDecodeError:
                texto = contenido.decode("latin-1")
    except (PdfReadError, ValueError, KeyError, OSError) as error:
        raise DocumentoInvalido(f"{nombre}: the file is damaged or can't be read.") from error

    texto = texto.replace("\x00", "").strip()
    if not texto:
        # El sistema no hace OCR (sección 2.4 del SRS).
        raise DocumentoInvalido(
            f"{nombre}: no text was found. Scanned documents need OCR, which isn't supported."
        )
    return texto


def carpeta_archivos() -> Path:
    carpeta = current_app.config.get("CARPETA_ARCHIVOS") or os.path.join(
        current_app.instance_path, "archivos"
    )
    ruta = Path(carpeta)
    ruta.mkdir(parents=True, exist_ok=True)
    return ruta


def procesar_carga(nombre: str, contenido: bytes, subcarpeta: str):
    """Valida, extrae el texto y guarda el archivo. Devuelve (tipo, texto, ruta, nombre_seguro)."""
    nombre_seguro = secure_filename(nombre) or "document"
    tipo = tipo_por_nombre(nombre_seguro)
    limite = current_app.config["TAMANO_MAXIMO_DOCUMENTO"]
    if len(contenido) > limite:
        raise DocumentoInvalido(f"{nombre}: the file is larger than {limite // (1024 * 1024)} MB.")
    if not contenido:
        raise DocumentoInvalido(f"{nombre}: the file is empty.")
    texto = extraer_texto(contenido, tipo, nombre)

    destino = carpeta_archivos() / subcarpeta
    destino.mkdir(parents=True, exist_ok=True)
    ruta = destino / f"{uuid.uuid4().hex}_{nombre_seguro}"
    ruta.write_bytes(contenido)
    return tipo, texto, str(ruta), nombre_seguro


def borrar_archivo(ruta: str) -> None:
    try:
        Path(ruta).unlink(missing_ok=True)
    except OSError:
        current_app.logger.warning("Could not delete stored file %s", ruta)
