"""Recorre el proceso propuesto completo (Apéndice A del SRS) con la IA simulada."""
import io

from docx import Document

from lexbelladoc.datos import (
    EstadoExpediente,
    Expediente,
    OrigenRetro,
    OrigenVersion,
    RegistroBitacora,
    TipoEvento,
    db,
)
from tests.conftest import entrar, salir


def _expediente():
    return db.session.get(Expediente, 1)


def test_ciclo_completo(cliente, app):
    assert entrar(cliente, "drafter@test.test").status_code == 302

    # CU02: crear el expediente
    r = cliente.post("/files/new", data={
        "nombre_cliente": "María López", "compania": "Example Solar Inc.",
        "direccion_compania": "1 Example St\nSample City, CA 90000",
        "asunto_clio": "00123", "descripcion": "Misrepresented savings on a solar contract.",
    })
    assert r.status_code == 302

    # CU03: documento y nota
    r = cliente.post("/files/1/documents", data={
        "documents": (io.BytesIO(b"Loan agreement text. APR 9.99%."), "loan.txt"),
    }, content_type="multipart/form-data")
    assert r.status_code == 302
    cliente.post("/files/1/notes", data={"text": "Client was promised a $0 bill."})
    with app.app_context():
        assert len(_expediente().documentos) == 1 and len(_expediente().notas) == 1

    # CU05: primer borrador
    r = cliente.post("/files/1/generate")
    assert r.status_code == 302 and r.location.endswith("/files/1/versions/1")
    with app.app_context():
        v1 = _expediente().version_actual()
        assert v1.numero == 1 and v1.origen == OrigenVersion.GENERACION_IA
        assert "María López" in v1.texto and v1.modelo_ia == "simulated"

    # CU06 + CU07: retroalimentación de Lexis+ AI y borrador revisado en dos acciones (RNF002)
    r = cliente.post("/files/1/versions/1/feedback", data={
        "source": "LEXIS_AI", "text": "State the deadline explicitly.", "action": "generate",
    })
    assert r.location.endswith("/files/1/versions/2")
    with app.app_context():
        v2 = _expediente().version_actual()
        assert v2.origen == OrigenVersion.REVISION_RETRO
        assert v2.retroalimentacion_origen.origen == OrigenRetro.LEXIS_AI
        assert "State the deadline explicitly." in v2.instrucciones_revision
        assert all(r.aplicada for r in _expediente().versiones[0].retroalimentaciones)

    # CU08: edición manual crea la versión 3 sin tocar la 2
    texto_v2 = v2.texto
    cliente.post("/files/1/edit", data={"text": "Edited letter.\n\nSecond paragraph."})
    with app.app_context():
        assert _expediente().version_actual().numero == 3
        assert _expediente().versiones[1].texto == texto_v2

    # CU09: comparación
    r = cliente.get("/files/1/history?a=1&b=3")
    assert r.status_code == 200 and b"<ins>" in r.data

    # CU10: enviar a revisión bloquea nuevas versiones
    cliente.post("/files/1/submit", data={"note": "Please check the deadline."})
    with app.app_context():
        assert _expediente().estado == EstadoExpediente.IN_REVIEW
    cliente.post("/files/1/edit", data={"text": "Should not be saved."})
    with app.app_context():
        assert _expediente().version_actual().numero == 3

    # CU12 antes de aprobar: no exporta
    r = cliente.get("/files/1/export")
    assert r.status_code == 302
    salir(cliente)

    # CU11: devolver exige comentarios; los comentarios se guardan como retroalimentación
    entrar(cliente, "supervisor@test.test")
    assert cliente.post("/reviews/1/decide", data={"decision": "return", "comments": ""}).status_code == 400
    cliente.post("/reviews/1/decide", data={"decision": "return", "comments": "Soften the second paragraph."})
    with app.app_context():
        assert _expediente().estado == EstadoExpediente.RETURNED
        retro = _expediente().version_actual().retroalimentaciones[-1]
        assert retro.origen == OrigenRetro.SUPERVISOR and not retro.aplicada
    salir(cliente)

    # El redactor aplica los comentarios (CU07) y vuelve a enviar
    entrar(cliente, "drafter@test.test")
    cliente.post("/files/1/revise")
    with app.app_context():
        assert _expediente().version_actual().numero == 4
    cliente.post("/files/1/submit", data={"note": ""})
    salir(cliente)

    entrar(cliente, "supervisor@test.test")
    cliente.post("/reviews/2/decide", data={"decision": "approve", "comments": ""})
    with app.app_context():
        assert _expediente().estado == EstadoExpediente.APPROVED
        assert _expediente().version_aprobada().numero == 4

    # CU12: exportar en DOCX con el nombre estándar
    r = cliente.get("/files/1/export")
    assert r.status_code == 200
    disposicion = r.headers["Content-Disposition"]
    assert "MariaLopez_DemandLetter_" in disposicion and disposicion.endswith('.docx')
    documento = Document(io.BytesIO(r.data))
    assert any("Soften the second paragraph." in p.text for p in documento.paragraphs)

    # RNF005: eventos obligatorios en la bitácora, con el modelo de IA en las generaciones
    with app.app_context():
        tipos = {r.tipo_evento for r in RegistroBitacora.query.all()}
        assert {TipoEvento.GENERACION_IA, TipoEvento.APROBACION, TipoEvento.DEVOLUCION,
                TipoEvento.EXPORTACION} <= tipos
        generaciones = RegistroBitacora.query.filter_by(tipo_evento=TipoEvento.GENERACION_IA).all()
        assert len(generaciones) == 3 and all(g.modelo_ia == "simulated" for g in generaciones)
