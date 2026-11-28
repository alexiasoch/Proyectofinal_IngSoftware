"""Módulo de autenticación (CU01): sesiones, hash de contraseñas y roles."""
from functools import wraps

from flask import Blueprint, abort, flash, redirect, render_template, request, session, url_for
from flask_login import LoginManager, current_user, login_required, login_user, logout_user

from .datos import Usuario, db

bp = Blueprint("autenticacion", __name__)
login_manager = LoginManager()
login_manager.login_view = "autenticacion.iniciar_sesion"
login_manager.login_message = "Log in to continue."
login_manager.session_protection = "strong"

MENSAJE_ERROR = "Incorrect email or password."  # CU01 E1: no revela qué dato falló


@login_manager.user_loader
def cargar_usuario(usuario_id: str):
    return db.session.get(Usuario, int(usuario_id))


def rol_requerido(*roles):
    """Restringe una vista a los roles indicados (RNF004)."""

    def decorador(vista):
        @wraps(vista)
        def envoltura(*args, **kwargs):
            if not current_user.is_authenticated:
                return login_manager.unauthorized()
            if current_user.rol not in roles:
                abort(403)
            return vista(*args, **kwargs)

        return envoltura

    return decorador


@bp.before_app_request
def sesion_con_expiracion():
    # Con session.permanent, Flask aplica PERMANENT_SESSION_LIFETIME (15 min, RNF004).
    session.permanent = True


@bp.route("/login", methods=["GET", "POST"])
def iniciar_sesion():
    if current_user.is_authenticated:
        return redirect(url_for("expedientes.listar"))
    if request.method == "POST":
        correo = request.form.get("email", "").strip().lower()
        contrasena = request.form.get("password", "")
        usuario = Usuario.query.filter_by(correo=correo).first()
        if usuario is None or not usuario.activo or not usuario.verificar_contrasena(contrasena):
            flash(MENSAJE_ERROR, "error")
            return render_template("login.html", correo=correo), 401
        session.clear()
        login_user(usuario, remember=False)
        return redirect(url_for("expedientes.listar"))
    return render_template("login.html", correo="")


@bp.route("/logout", methods=["POST"])
@login_required
def cerrar_sesion():
    logout_user()
    session.clear()
    flash("You have logged out.", "info")
    return redirect(url_for("autenticacion.iniciar_sesion"))
