"""LexBellaDoc: sistema de redacción y revisión de Demand Letters.

Ejecutar en desarrollo:
    flask --app lexbelladoc init-db
    flask --app lexbelladoc seed
    flask --app lexbelladoc run --debug
"""
import getpass
import os

import click
from dotenv import load_dotenv

load_dotenv()  # antes de importar Config, que lee las variables de entorno

from flask import Flask, render_template  # noqa: E402
from flask_wtf.csrf import CSRFProtect  # noqa: E402

from .config import Config  # noqa: E402
from .datos import (  # noqa: E402
    CartaEjemplo,
    EstadoExpediente,
    InstruccionesRedaccion,
    Rol,
    Usuario,
    db,
)

csrf = CSRFProtect()


def create_app(config_extra: dict | None = None) -> Flask:
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(Config)
    if config_extra:
        app.config.update(config_extra)
    os.makedirs(app.instance_path, exist_ok=True)

    if not app.config.get("SECRET_KEY") or app.config["SECRET_KEY"] == "cambia-esta-clave":
        if not (app.config.get("TESTING") or app.debug or os.environ.get("FLASK_DEBUG")):
            raise RuntimeError("Set a unique SECRET_KEY in .env before running LexBellaDoc.")
        app.config["SECRET_KEY"] = app.config.get("SECRET_KEY") or "solo-desarrollo"

    db.init_app(app)
    csrf.init_app(app)

    from . import armado, autenticacion, bitacora, expedientes, exportacion, instrucciones, revision, versiones

    autenticacion.login_manager.init_app(app)
    for modulo in (autenticacion, expedientes, armado, versiones, revision, exportacion, instrucciones, bitacora):
        app.register_blueprint(modulo.bp)

    @app.context_processor
    def globales():
        return {"Rol": Rol, "EstadoExpediente": EstadoExpediente, "ia_proveedor": app.config["IA_PROVEEDOR"]}

    from .formato_carta import a_html, separar_notas
    from markupsafe import Markup

    @app.template_filter("carta_html")
    def carta_html(texto):
        return Markup(a_html(separar_notas(texto)[0]))

    @app.template_filter("notas")
    def notas(texto):
        return separar_notas(texto)[1]

    @app.template_filter("fecha")
    def formato_fecha(valor):
        return valor.strftime("%b %d, %Y %H:%M UTC") if valor else ""

    @app.errorhandler(403)
    def prohibido(_):
        return render_template("errores/error.html", titulo="You don't have access to this page",
                               mensaje="Your role doesn't include this action."), 403

    @app.errorhandler(404)
    def no_encontrado(_):
        return render_template("errores/error.html", titulo="Page not found",
                               mensaje="The file or version you're looking for doesn't exist."), 404

    @app.errorhandler(413)
    def demasiado_grande(_):
        return render_template("errores/error.html", titulo="Upload too large",
                               mensaje="Each document can be up to 10 MB. Upload fewer files at a time."), 413

    _registrar_comandos(app)
    return app


def _registrar_comandos(app: Flask) -> None:
    @app.cli.command("init-db")
    def init_db():
        """Crea las tablas de la base de datos."""
        db.create_all()
        click.echo("Database ready.")

    @app.cli.command("create-template")
    @click.argument("carta", type=click.Path(exists=True, dir_okay=False))
    @click.argument("destino", type=click.Path(dir_okay=False))
    def crear_plantilla_cmd(carta, destino):
        """Crea una plantilla de membrete a partir de una carta real de la firma.
        Conserva encabezado, pie y márgenes; elimina el cuerpo y la firma."""
        from .exportacion import crear_plantilla

        partes = crear_plantilla(carta, destino)
        click.echo(f"Template saved to {destino}. Parts kept:")
        for parte in partes:
            click.echo(f"  {parte}")
        click.echo("Open it in Word to confirm no client information remains, then set PLANTILLA_CARTA.")

    @app.cli.command("create-user")
    @click.option("--name", prompt=True)
    @click.option("--email", prompt=True)
    @click.option("--role", type=click.Choice(["drafter", "supervisor"]), prompt=True)
    def crear_usuario(name, email, role):
        """Crea una cuenta (las cuentas las crea la desarrolladora, sección 2.4 del SRS)."""
        contrasena = getpass.getpass("Password: ")
        if len(contrasena) < 12:
            raise click.ClickException("Use at least 12 characters.")
        if Usuario.query.filter_by(correo=email.lower()).first():
            raise click.ClickException("That email already has an account.")
        usuario = Usuario(nombre=name, correo=email.lower(),
                          rol=Rol.SUPERVISOR if role == "supervisor" else Rol.REDACTOR)
        usuario.establecer_contrasena(contrasena)
        db.session.add(usuario)
        db.session.commit()
        click.echo(f"Account created for {email}.")

    @app.cli.command("seed")
    def seed():
        """Datos de prueba ficticios: dos cuentas, instrucciones iniciales y una carta de ejemplo."""
        contrasena = app.config.get("SEED_PASSWORD")
        if not contrasena or contrasena == "cambia-esta-contrasena":
            raise click.ClickException("Set SEED_PASSWORD in .env first.")
        db.create_all()
        cuentas = [
            ("Test Drafter", "drafter@lexbelladoc.test", Rol.REDACTOR),
            ("Test Supervisor", "supervisor@lexbelladoc.test", Rol.SUPERVISOR),
        ]
        for nombre, correo, rol in cuentas:
            if not Usuario.query.filter_by(correo=correo).first():
                usuario = Usuario(nombre=nombre, correo=correo, rol=rol)
                usuario.establecer_contrasena(contrasena)
                db.session.add(usuario)
        db.session.flush()
        supervisor = Usuario.query.filter_by(rol=Rol.SUPERVISOR).first()
        if InstruccionesRedaccion.query.count() == 0:
            from .datos_prueba import CARTA_EJEMPLO, INSTRUCCIONES_INICIALES

            db.session.add(InstruccionesRedaccion(numero_version=1, texto=INSTRUCCIONES_INICIALES,
                                                  autor_id=supervisor.id, vigente=True))
            db.session.add(CartaEjemplo(nombre_archivo="Fictitious example letter", texto=CARTA_EJEMPLO))
        db.session.commit()
        click.echo("Test data ready: drafter@lexbelladoc.test and supervisor@lexbelladoc.test "
                   "(password = SEED_PASSWORD).")
