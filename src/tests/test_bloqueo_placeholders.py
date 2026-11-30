"""B-023 (CU09): no se aprueba una carta con placeholders [VERIFY ON LEXIS] o [MISSING] sin resolver."""
from lexbelladoc import estados
from lexbelladoc.datos import (
    EstadoExpediente,
    Expediente,
    OrigenVersion,
    RegistroBitacora,
    Revision,
    TipoEvento,
    VersionBorrador,
    db,
)
from lexbelladoc.formato_carta import SEPARADOR_NOTAS, contar_placeholders
from tests.conftest import entrar

CARTA_LIMPIA = "Dear Sir or Madam:\n\nThe contract must be rescinded.\n\nRespectfully submitted,"
CARTA_CON_PLACEHOLDERS = (
    "Dear Sir or Madam:\n\n"
    "**[VERIFY ON LEXIS — not verified in LexBellaDoc: Example Code § 1]**\n\n"
    "The system was installed on [MISSING: installation date].\n\n"
    "Client paid [missing: amount paid]."
)
NOTAS = f"\n\n{SEPARADOR_NOTAS}\n[MISSING: installation date] — ask the client.\n[VERIFY ON LEXIS] Example Code § 1."


# ------------------------------------------------------------------ Función de conteo


def test_cuenta_placeholders_del_cuerpo():
    assert contar_placeholders(CARTA_CON_PLACEHOLDERS) == {"VERIFY ON LEXIS": 1, "MISSING": 2}


def test_no_distingue_mayusculas_y_tolera_espacios():
    assert contar_placeholders("[ verify on lexis: X] and [  Missing: Y]") == {"VERIFY ON LEXIS": 1, "MISSING": 1}


def test_ignora_las_notas_para_el_redactor():
    assert contar_placeholders(CARTA_LIMPIA + NOTAS) == {"VERIFY ON LEXIS": 0, "MISSING": 0}
    assert contar_placeholders(CARTA_CON_PLACEHOLDERS + NOTAS) == {"VERIFY ON LEXIS": 1, "MISSING": 2}


def test_otros_corchetes_no_cuentan():
    assert sum(contar_placeholders("[State] [MAILING DATE + 14 calendar days] [Issue one.]").values()) == 0


# ------------------------------------------------------------------ Pantalla y servidor


def _revision_pendiente(app, texto):
    """Prepara un expediente ficticio en In review con una versión del texto dado."""
    with app.app_context():
        expediente = Expediente(nombre_cliente="Test Client", compania="Example Solar Inc.",
                                direccion_compania="1 Example St", asunto_clio="00001", creado_por_id=1,
                                estado=EstadoExpediente.DRAFTING)
        version = VersionBorrador(expediente=expediente, numero=1, texto=texto,
                                  origen=OrigenVersion.EDICION_MANUAL, autor_id=1)
        db.session.add_all([expediente, version])
        estados.aplicar(expediente, "enviar_a_revision")
        db.session.add(Revision(expediente=expediente, version=version, enviado_por_id=1))
        db.session.commit()


def test_pantalla_muestra_cuantos_faltan_y_deshabilita_approve(cliente, app):
    _revision_pendiente(app, CARTA_CON_PLACEHOLDERS + NOTAS)
    entrar(cliente, "supervisor@test.test")
    html = cliente.get("/reviews/1").get_data(as_text=True)
    assert "3 unresolved placeholders" in html
    assert 'value="approve" disabled' in html


def test_servidor_rechaza_aprobar_con_placeholders(cliente, app):
    _revision_pendiente(app, CARTA_CON_PLACEHOLDERS + NOTAS)
    entrar(cliente, "supervisor@test.test")
    r = cliente.post("/reviews/1/decide", data={"decision": "approve", "comments": ""})
    assert r.status_code == 400
    html = r.get_data(as_text=True)
    assert "still has 3 unresolved placeholders" in html and "send a new version" in html
    with app.app_context():
        assert db.session.get(Expediente, 1).estado == EstadoExpediente.IN_REVIEW
        revision = db.session.get(Revision, 1)
        assert revision.decision is None and revision.supervisor_id is None
        assert RegistroBitacora.query.filter_by(tipo_evento=TipoEvento.APROBACION).count() == 0


def test_devolver_sigue_permitido_con_placeholders(cliente, app):
    _revision_pendiente(app, CARTA_CON_PLACEHOLDERS)
    entrar(cliente, "supervisor@test.test")
    r = cliente.post("/reviews/1/decide", data={"decision": "return", "comments": "Resolve the placeholders."})
    assert r.status_code == 302
    with app.app_context():
        assert db.session.get(Expediente, 1).estado == EstadoExpediente.RETURNED


def test_carta_limpia_se_aprueba(cliente, app):
    _revision_pendiente(app, CARTA_LIMPIA + NOTAS)
    entrar(cliente, "supervisor@test.test")
    html = cliente.get("/reviews/1").get_data(as_text=True)
    assert 'value="approve" disabled' not in html
    r = cliente.post("/reviews/1/decide", data={"decision": "approve", "comments": ""})
    assert r.status_code == 302
    with app.app_context():
        assert db.session.get(Expediente, 1).estado == EstadoExpediente.APPROVED
