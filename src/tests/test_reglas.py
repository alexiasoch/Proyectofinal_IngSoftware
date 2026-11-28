import io
from datetime import date, timedelta

import pytest
from pypdf import PdfWriter

from lexbelladoc import estados
from lexbelladoc.datos import (
    EstadoExpediente,
    Expediente,
    RegistroBitacora,
    RegistroInmutable,
    TipoEvento,
    VersionBorrador,
    OrigenVersion,
    db,
)
from lexbelladoc.documentos import DocumentoInvalido, procesar_carga
from lexbelladoc.exportacion import nombre_archivo
from lexbelladoc.redaccion_ia import ErrorServicioIA, generar_primer_borrador
from lexbelladoc.versiones import comparar_textos
from tests.conftest import entrar


def _crear_expediente():
    e = Expediente(nombre_cliente="A", compania="B", direccion_compania="C", asunto_clio="1",
                   descripcion="D", creado_por_id=1)
    db.session.add(e)
    db.session.commit()
    return e


# ---- CU01 / RNF004
def test_error_de_acceso_no_revela_el_dato(cliente):
    a = cliente.post("/login", data={"email": "drafter@test.test", "password": "mal"})
    b = cliente.post("/login", data={"email": "nadie@test.test", "password": "mal"})
    assert a.status_code == b.status_code == 401
    assert b"Incorrect email or password." in a.data and b"Incorrect email or password." in b.data


def test_sesion_expira_a_los_15_minutos(app):
    assert app.config["PERMANENT_SESSION_LIFETIME"] == timedelta(minutes=15)


def test_contrasenas_solo_como_hash(app):
    from lexbelladoc.datos import Usuario
    with app.app_context():
        u = Usuario.query.first()
        assert u.hash_contrasena.startswith(("scrypt:", "pbkdf2:"))


def test_pantallas_protegidas_por_rol(cliente):
    assert cliente.get("/").status_code == 302  # sin sesión
    entrar(cliente, "drafter@test.test")
    assert cliente.get("/instructions").status_code == 403
    assert cliente.get("/reviews").status_code == 403
    assert cliente.get("/activity").status_code == 403


def test_supervisor_no_crea_expedientes(cliente):
    entrar(cliente, "supervisor@test.test")
    assert cliente.get("/files/new").status_code == 403


# ---- Apéndice B
def test_transiciones_invalidas(app):
    with app.app_context():
        e = _crear_expediente()
        with pytest.raises(estados.TransicionInvalida):
            estados.aplicar(e, "aprobar")  # Drafting -> Approved no existe
        estados.aplicar(e, "enviar_a_revision")
        with pytest.raises(estados.TransicionInvalida):
            estados.aplicar(e, "enviar_a_revision")
        assert not e.admite_nuevas_versiones()


# ---- RNF005
def test_versiones_y_bitacora_son_inmutables(app):
    with app.app_context():
        e = _crear_expediente()
        v = VersionBorrador(expediente=e, numero=1, texto="x", origen=OrigenVersion.EDICION_MANUAL, autor_id=1)
        r = RegistroBitacora(tipo_evento=TipoEvento.APROBACION, detalle="x")
        db.session.add_all([v, r])
        db.session.commit()
        v.texto = "cambiado"
        with pytest.raises(RegistroInmutable):
            db.session.commit()
        db.session.rollback()
        db.session.delete(r)
        with pytest.raises(RegistroInmutable):
            db.session.commit()


# ---- CU03
def test_documentos_rechazados(app):
    with app.test_request_context():
        with pytest.raises(DocumentoInvalido, match="only PDF, DOCX or TXT"):
            procesar_carga("virus.exe", b"x", "t")
        with pytest.raises(DocumentoInvalido, match="larger than 10 MB"):
            procesar_carga("grande.txt", b"x" * (10 * 1024 * 1024 + 1), "t")
        pdf = io.BytesIO()
        escritor = PdfWriter()
        escritor.add_blank_page(width=612, height=792)
        escritor.write(pdf)
        with pytest.raises(DocumentoInvalido, match="OCR"):
            procesar_carga("escaneado.pdf", pdf.getvalue(), "t")


# ---- CU05
def test_sin_documentos_no_genera(app):
    with app.app_context():
        e = _crear_expediente()
        from lexbelladoc.datos import Usuario
        with pytest.raises(ErrorServicioIA, match="Add at least one document"):
            generar_primer_borrador(e, Usuario.query.first())


def test_limite_de_tamano_de_la_solicitud(app):
    from lexbelladoc.datos import NotaCaso, Usuario
    app.config["LIMITE_TOKENS_ENTRADA"] = 50
    with app.app_context():
        e = _crear_expediente()
        db.session.add(NotaCaso(expediente=e, texto="palabra " * 500, autor_id=1))
        db.session.commit()
        with pytest.raises(ErrorServicioIA, match="too long"):
            generar_primer_borrador(e, Usuario.query.first())


# ---- CU09 y CU12
def test_comparacion_por_palabras():
    segmentos = comparar_textos("Pay within 30 days.", "Pay within 15 days.")
    assert ("quitado", "30") in segmentos and ("agregado", "15") in segmentos


def test_nombre_de_archivo():
    assert nombre_archivo("maría josé lópez", date(2027, 1, 5)) == "MariaJoseLopez_DemandLetter_2027-01-05.docx"
