"""Armado del primer borrador con la biblioteca de bloques (sin IA)."""
import io
import re
from datetime import date

import pytest
from docx import Document

from lexbelladoc.bloques_carta import PLAZO_DIAS, TIPOS, OpcionesInvalidas, armar_carta
from lexbelladoc.datos import (EstadoExpediente, Expediente, NotaCaso, OrigenVersion, RegistroBitacora,
                               TipoEvento, db)
from lexbelladoc.exportacion import construir_docx
from lexbelladoc.formato_carta import SEPARADOR_NOTAS, bloques
from tests.conftest import entrar


def _expediente(con_nota=True):
    e = Expediente(nombre_cliente="Ana Ejemplo", compania="Sol Ficticio, Inc.", direccion_compania="1 Calle Falsa\nCiudad, CA 90000",
                   asunto_clio="DEMO-900", descripcion="Client was promised savings that never arrived.", creado_por_id=1)
    db.session.add(e)
    db.session.flush()
    if con_nota:
        db.session.add(NotaCaso(expediente_id=e.id, texto="Client signed on March 1, 2025.\n\nThe system never produced the promised savings.", autor_id=1))
    db.session.commit()
    return e


@pytest.mark.parametrize("tipo", ["instalador", "financiera"])
def test_ambos_tipos_arman_una_carta_completa(app, tipo):
    with app.app_context():
        e = _expediente()
        claves = [r.clave for r in TIPOS[tipo]["reclamos"]]
        texto = armar_carta(e, {"tipo": tipo, "reclamos": claves, "fecha_envio": date(2026, 11, 29)})
    carta, notas = texto.split(SEPARADOR_NOTAS)
    for seccion in ("I. ISSUES PRESENTED", "II. BACKGROUND FACTS", "III. CLAIMS AND LEGAL VIOLATIONS", "IV. FORMAL DEMAND — RESCISSION",
                    "V. PRESERVATION OF EVIDENCE (LITIGATION HOLD)", "VI. DEADLINE AND CONSEQUENCES OF NON-COMPLIANCE",
                    "VII. RESERVATION OF RIGHTS", "VIII. CONCLUSION"):
        assert f"## {seccion}" in carta
    assert "Client signed on March 1, 2025." in carta and "never produced the promised savings" in carta  # hechos de las notas
    assert "December 13, 2026" in carta  # 29 de noviembre + 14 días
    assert "{" not in carta and "}" not in carta  # ninguna variable sin sustituir
    assert ".." not in carta
    assert "Pankaj S. Raval" in carta and "Sol Ficticio, Inc." in carta
    assert "[MISSING" in carta and "Resolve before approval" in notas
    assert "pre-suit notice" in notas or "§ 1782" in notas


def test_solo_aparecen_los_reclamos_elegidos(app):
    with app.app_context():
        e = _expediente()
        texto = armar_carta(e, {"tipo": "instalador", "reclamos": ["enganos"]})
    assert "### A. Deceptive Sales Practices and Misrepresentation" in texto
    assert "Home Solicitation" not in texto.split(SEPARADOR_NOTAS)[0].split("## IV.")[0]
    assert "Business and Professions Code § 17200" in texto  # va en la reserva de derechos


def test_marcas_de_verificacion_para_el_abogado(app):
    with app.app_context():
        e = _expediente()
        texto = armar_carta(e, {"tipo": "financiera", "reclamos": ["holder", "espanol"], "vendedor": "Installer Co."})
    carta, notas = texto.split(SEPARADOR_NOTAS)
    assert "[VERIFY ON LEXIS" in carta and "§ 1632" in carta
    assert "Installer Co." in carta
    assert "differs between the firm’s letters" in notas
    assert "> “NOTICE: ANY HOLDER OF THIS CONSUMER CREDIT CONTRACT" in carta


def test_opciones_invalidas(app):
    with app.app_context():
        e = _expediente()
        with pytest.raises(OpcionesInvalidas, match="Choose who"):
            armar_carta(e, {"tipo": "otro", "reclamos": ["enganos"]})
        with pytest.raises(OpcionesInvalidas, match="at least one claim"):
            armar_carta(e, {"tipo": "instalador", "reclamos": []})
        with pytest.raises(OpcionesInvalidas, match="doesn't apply"):
            armar_carta(e, {"tipo": "instalador", "reclamos": ["enganos", "holder"]})
        sin_notas = _expediente(con_nota=False)
        with pytest.raises(OpcionesInvalidas, match="at least one note"):
            armar_carta(sin_notas, {"tipo": "instalador", "reclamos": ["enganos"]})


def test_la_carta_armada_se_exporta_a_word_con_membrete(app):
    with app.app_context():
        e = _expediente()
        texto = armar_carta(e, {"tipo": "instalador", "reclamos": ["enganos", "domicilio"]})
        docx = Document(io.BytesIO(construir_docx(texto)))
    textos = [p.text for p in docx.paragraphs]
    assert any(t.startswith("I. ISSUES PRESENTED") for t in textos)
    assert not any("NOTES FOR THE DRAFTER" in t for t in textos)  # las notas no se exportan
    assert docx.sections[0].header._element.xpath(".//pic:pic")  # membrete de la firma
    assert all(b.tipo in {"parrafo", "lineas", "centrado", "seccion", "subseccion", "cita", "vinetas", "numerada"}
               for b in bloques(texto.split(SEPARADOR_NOTAS)[0]))


def test_pantalla_y_ruta_crean_la_version_1(cliente, app):
    with app.app_context():
        e = _expediente()
        eid = e.id
    entrar(cliente, "drafter@test.test")
    assert b"Build first draft" in cliente.get(f"/files/{eid}").data
    assert cliente.get(f"/files/{eid}/build-draft").status_code == 200
    # datos inválidos: sin reclamos
    r = cliente.post(f"/files/{eid}/build-draft", data={"tipo": "instalador", "confirma_ca": "on"})
    assert r.status_code == 400 and b"at least one claim" in r.data
    r = cliente.post(f"/files/{eid}/build-draft", data={"tipo": "instalador", "confirma_ca": "on", "reclamos": ["enganos", "registros"], "fecha_envio": "2026-12-01", "precio": "$410/month"})
    assert r.status_code == 302 and r.location.endswith(f"/files/{eid}/versions/1")
    with app.app_context():
        e = db.session.get(Expediente, eid)
        v = e.version_actual()
        assert v.numero == 1 and v.origen == OrigenVersion.ARMADO_PLANTILLA and "$410/month" in v.texto
        assert "December 15, 2026" in v.texto
        assert RegistroBitacora.query.filter_by(tipo_evento=TipoEvento.ARMADO_BORRADOR).count() == 1
    assert cliente.get(f"/files/{eid}/versions/1").status_code == 200
    # ya tiene borrador: no se arma otro
    assert cliente.get(f"/files/{eid}/build-draft").status_code == 302


def test_fecha_invalida_y_permisos(cliente, app):
    with app.app_context():
        eid = _expediente().id
    entrar(cliente, "drafter@test.test")
    r = cliente.post(f"/files/{eid}/build-draft", data={"tipo": "instalador", "confirma_ca": "on", "reclamos": ["enganos"], "fecha_envio": "no-es-fecha"})
    assert r.status_code == 400 and b"valid date" in r.data
    cliente.post("/logout")
    entrar(cliente, "supervisor@test.test")
    assert cliente.get(f"/files/{eid}/build-draft").status_code == 403


def test_plazo_estandar():
    assert PLAZO_DIAS == 14


def test_exige_confirmar_que_la_propiedad_esta_en_california(cliente, app):
    with app.app_context():
        eid = _expediente().id
    entrar(cliente, "drafter@test.test")
    r = cliente.post(f"/files/{eid}/build-draft", data={"tipo": "instalador", "reclamos": ["enganos"]})
    assert r.status_code == 400 and b"property is in California" in r.data
    with app.app_context():
        assert db.session.get(Expediente, eid).version_actual() is None
