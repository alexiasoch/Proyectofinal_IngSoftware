"""B-033: flujo completo de la entrega con un caso ficticio de California (DEMO-001-Sandoval).

Importar los casos de demostración → Build first draft (instalador) → reemplazar los marcadores
[MISSING] con la edición manual (CU08) → enviar a revisión (CU10) → el Supervisor no puede aprobar
mientras quede un marcador (B-023) → devolver, completar y reenviar → aprobar (CU11) → exportar a
Word (CU12) sin marcadores ni notas para la redactora. Usa la base de datos en memoria de conftest.
"""
import io
import re

from docx import Document

from datos_demo.importar_casos import importar
from lexbelladoc.datos import EstadoExpediente, Expediente, OrigenVersion, RegistroBitacora, TipoEvento, db
from lexbelladoc.formato_carta import SEPARADOR_NOTAS, contar_placeholders, separar_notas
from tests.conftest import entrar, salir

ASUNTO = "DEMO-001-Sandoval"
MARCADOR = re.compile(r"\[\s*MISSING[^\]]*\]", re.IGNORECASE)
CUALQUIER_MARCADOR = re.compile(r"\[\s*(MISSING|VERIFY ON LEXIS)", re.IGNORECASE)
# Datos ficticios para los marcadores cortos; los largos reciben un párrafo ficticio genérico.
VALORES = {
    "contract date": "March 3, 2025",
    "contract price or monthly payment": "$38,400",
    "property address": "1450 Ficticia Lane, Riverside, CA 92501",
    "recipient email address": "legal@example.test",
    "system size": "7.2 kW",
}
GENERICO = "Fictional demo text written for the test case."


def _reemplazo(coincidencia):
    contenido = coincidencia.group(0)[1:-1].split(":", 1)[-1].strip()
    if contenido.lower().startswith("type of contract"):
        return "solar loan"
    return VALORES.get(contenido.lower(), GENERICO)


def _completar(texto, dejar=0):
    """Reemplaza los [MISSING] del cuerpo de la carta; deja los últimos `dejar` sin tocar."""
    carta, _ = separar_notas(texto)
    total = len(MARCADOR.findall(carta))
    cuerpo, notas = texto.split(SEPARADOR_NOTAS, 1)
    cuerpo = MARCADOR.sub(_reemplazo, cuerpo, count=total - dejar)
    return cuerpo + SEPARADOR_NOTAS + notas


def _expediente(eid):
    return db.session.get(Expediente, eid)


def test_flujo_completo_con_caso_ficticio_de_california(cliente, app):
    # Importar los 50 casos ficticios en la base de pruebas.
    with app.app_context():
        assert importar() == (50, 0)
        expediente = Expediente.query.filter_by(asunto_clio=ASUNTO).one()
        eid, cliente_nombre, compania = expediente.id, expediente.nombre_cliente, expediente.compania
        assert "CA" in expediente.direccion_compania and expediente.notas

    # CU05: el Redactor arma el primer borrador contra el instalador con los reclamos premarcados.
    entrar(cliente, "drafter@test.test")
    r = cliente.post(f"/files/{eid}/build-draft", data={
        "tipo": "instalador", "confirma_ca": "on",
        "reclamos": ["enganos", "divulgacion", "domicilio", "registros"], "fecha_envio": "2026-11-30",
    })
    assert r.status_code == 302 and r.location.endswith(f"/files/{eid}/versions/1")
    with app.app_context():
        v1 = _expediente(eid).version_actual()
        assert v1.origen == OrigenVersion.ARMADO_PLANTILLA and compania in v1.texto
        texto_v1 = v1.texto
    faltan = contar_placeholders(texto_v1)["MISSING"]
    assert faltan > 1

    # CU08: reemplazar todos los [MISSING] menos uno; queda como versión 2.
    r = cliente.post(f"/files/{eid}/edit", data={"text": _completar(texto_v1, dejar=1)})
    assert r.status_code == 302
    with app.app_context():
        v2 = _expediente(eid).version_actual()
        assert v2.numero == 2 and v2.origen == OrigenVersion.EDICION_MANUAL
        assert contar_placeholders(v2.texto) == {"VERIFY ON LEXIS": 0, "MISSING": 1}
        assert _expediente(eid).versiones[0].texto == texto_v1  # la versión 1 no cambia (RNF005)
        texto_v2 = v2.texto

    # CU10: enviar a revisión.
    cliente.post(f"/files/{eid}/submit", data={"note": "One marker left on purpose."})
    with app.app_context():
        assert _expediente(eid).estado == EstadoExpediente.IN_REVIEW
    salir(cliente)

    # B-023: el Supervisor no puede aprobar mientras quede un marcador; devuelve con comentarios.
    entrar(cliente, "supervisor@test.test")
    html = cliente.get("/reviews/1").get_data(as_text=True)
    assert "1 unresolved placeholder" in html and 'value="approve" disabled' in html
    r = cliente.post("/reviews/1/decide", data={"decision": "approve", "comments": ""})
    assert r.status_code == 400 and "still has 1 unresolved placeholder" in r.get_data(as_text=True)
    with app.app_context():
        assert _expediente(eid).estado == EstadoExpediente.IN_REVIEW
        assert _expediente(eid).version_aprobada() is None
    assert cliente.get(f"/files/{eid}/export").status_code == 302  # sin aprobar no se exporta
    r = cliente.post("/reviews/1/decide", data={"decision": "return", "comments": "Complete the last [MISSING] marker."})
    assert r.status_code == 302
    salir(cliente)

    # El Redactor completa el último marcador (versión 3) y vuelve a enviar.
    entrar(cliente, "drafter@test.test")
    cliente.post(f"/files/{eid}/edit", data={"text": _completar(texto_v2)})
    with app.app_context():
        v3 = _expediente(eid).version_actual()
        assert v3.numero == 3 and sum(contar_placeholders(v3.texto).values()) == 0
        assert SEPARADOR_NOTAS in v3.texto  # las notas para la redactora siguen en el borrador
    cliente.post(f"/files/{eid}/submit", data={"note": ""})
    salir(cliente)

    # CU11: sin marcadores, el Supervisor aprueba.
    entrar(cliente, "supervisor@test.test")
    assert 'value="approve" disabled' not in cliente.get("/reviews/2").get_data(as_text=True)
    assert cliente.post("/reviews/2/decide", data={"decision": "approve", "comments": ""}).status_code == 302
    with app.app_context():
        assert _expediente(eid).estado == EstadoExpediente.APPROVED
        assert _expediente(eid).version_aprobada().numero == 3

    # CU12: el .docx no contiene marcadores ni las notas para la redactora.
    r = cliente.get(f"/files/{eid}/export")
    assert r.status_code == 200 and r.headers["Content-Disposition"].endswith(".docx")
    documento = Document(io.BytesIO(r.data))
    textos = [p.text for p in documento.paragraphs]
    textos += [c.text for t in documento.tables for fila in t.rows for c in fila.cells]
    completo = "\n".join(textos)
    assert not CUALQUIER_MARCADOR.search(completo)
    assert "NOTES FOR THE DRAFTER" not in completo
    assert "Resolve before approval" not in completo and "Assembled from the Lex Bellator letter library" not in completo
    assert compania in completo and "$38,400" in completo and "7.2 kW" in completo
    assert cliente_nombre.split()[-1] in completo

    with app.app_context():
        tipos = [r.tipo_evento for r in RegistroBitacora.query.filter_by(expediente_id=eid)]
        for evento in (TipoEvento.ARMADO_BORRADOR, TipoEvento.EDICION_MANUAL, TipoEvento.ENVIO_REVISION,
                       TipoEvento.DEVOLUCION, TipoEvento.APROBACION, TipoEvento.EXPORTACION):
            assert evento in tipos
