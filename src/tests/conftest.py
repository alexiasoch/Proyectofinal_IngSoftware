import pytest

from lexbelladoc import create_app
from lexbelladoc.datos import CartaEjemplo, InstruccionesRedaccion, Rol, Usuario, db

CONTRASENA = "contrasena-de-prueba-123"


@pytest.fixture
def app(tmp_path):
    app = create_app({
        "TESTING": True,
        "SECRET_KEY": "pruebas",
        "SQLALCHEMY_DATABASE_URI": "sqlite://",
        "WTF_CSRF_ENABLED": False,
        "IA_PROVEEDOR": "simulado",
        "CARPETA_ARCHIVOS": str(tmp_path / "archivos"),
        "PLANTILLA_CARTA": "",
    })
    with app.app_context():
        db.create_all()
        redactor = Usuario(nombre="Drafter", correo="drafter@test.test", rol=Rol.REDACTOR)
        supervisor = Usuario(nombre="Supervisor", correo="supervisor@test.test", rol=Rol.SUPERVISOR)
        for u in (redactor, supervisor):
            u.establecer_contrasena(CONTRASENA)
            db.session.add(u)
        db.session.flush()
        db.session.add(InstruccionesRedaccion(numero_version=1, texto="Be concise.", autor_id=supervisor.id, vigente=True))
        db.session.add(CartaEjemplo(nombre_archivo="Example", texto="Dear Sir or Madam, ..."))
        db.session.commit()
        yield app
        db.session.remove()


@pytest.fixture
def cliente(app):
    return app.test_client()


def entrar(cliente, correo):
    return cliente.post("/login", data={"email": correo, "password": CONTRASENA})


def salir(cliente):
    return cliente.post("/logout")
