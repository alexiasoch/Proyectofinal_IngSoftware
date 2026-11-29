"""Cada pantalla de la sección 2.6 se muestra sin errores para el rol que la usa."""
import io

from tests.conftest import entrar, salir


def _preparar(cliente):
    entrar(cliente, "drafter@test.test")
    cliente.post("/files/new", data={"nombre_cliente": "Client", "compania": "Co", "direccion_compania": "Addr",
                                     "asunto_clio": "9", "descripcion": "Desc"})
    cliente.post("/files/1/documents", data={"documents": (io.BytesIO(b"facts"), "a.txt")},
                 content_type="multipart/form-data")
    cliente.post("/files/1/generate")
    cliente.post("/files/1/versions/1/feedback", data={"source": "REVISION_PROPIA", "text": "Shorter.", "action": "save"})


def test_pantallas_del_redactor(cliente):
    _preparar(cliente)
    for url in ["/", "/?status=DRAFTING", "/files/new", "/files/1", "/files/1/versions/1",
                "/files/1/edit", "/files/1/history"]:
        r = cliente.get(url)
        assert r.status_code == 200, url
    # B-036: el borrador ya no ofrece el ciclo de retroalimentación con IA; la retroalimentación se ve en solo lectura.
    html = cliente.get("/files/1/versions/1").get_data(as_text=True)
    for quitado in ("Add feedback", "Pending feedback", "Apply pending feedback", "Generate revised draft",
                    'name="source"', "/versions/1/feedback", "/files/1/revise"):
        assert quitado not in html, quitado
    assert "Feedback on this version" in html and "Shorter." in html
    assert "/files/1/edit" in html  # el botón Edit se conserva


def test_pantallas_del_supervisor(cliente):
    _preparar(cliente)
    cliente.post("/files/1/revise")
    cliente.post("/files/1/submit", data={"note": "Ready."})
    salir(cliente)
    entrar(cliente, "supervisor@test.test")
    for url in ["/", "/files/1", "/files/1/versions/2", "/files/1/history?a=1&b=2", "/reviews", "/reviews/1",
                "/instructions", "/activity", "/activity?type=GENERACION_IA"]:
        r = cliente.get(url)
        assert r.status_code == 200, url
    # B-036: la versión revisada por la IA ya no muestra las instrucciones enviadas a la IA.
    html = cliente.get("/files/1/versions/2").get_data(as_text=True)
    assert "Revision instructions sent to the AI" not in html and "Feedback on this version" in html
    assert "Previous" in html and "Compare" in html
    r = cliente.post("/instructions", data={"text": "New instructions."})
    assert r.status_code == 302
    cliente.post("/instructions/1/restore")
    assert b"In use: version 3" in cliente.get("/instructions").data
    cliente.post("/instructions/examples", data={"name": "Pasted", "text": "Example text"})
    assert b"Pasted" in cliente.get("/instructions").data


def test_pagina_inexistente(cliente):
    entrar(cliente, "drafter@test.test")
    assert cliente.get("/files/999").status_code == 404
