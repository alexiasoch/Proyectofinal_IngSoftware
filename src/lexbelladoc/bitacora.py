"""Módulo de bitácora (IBitacora): registro de solo inserción (RNF005)."""
from flask import Blueprint, render_template, request
from flask_login import current_user, login_required

from .autenticacion import rol_requerido
from .datos import RegistroBitacora, Rol, TipoEvento, db

bp = Blueprint("bitacora", __name__)


def registrar(tipo: TipoEvento, detalle: str = "", expediente=None, usuario=None, modelo_ia=None):
    """Agrega un evento a la sesión de base de datos; quien llama hace el commit
    junto con el cambio que registra, para que ambos se guarden o ninguno."""
    if usuario is None and current_user and current_user.is_authenticated:
        usuario = current_user
    registro = RegistroBitacora(
        tipo_evento=tipo,
        detalle=detalle,
        expediente_id=expediente.id if expediente is not None else None,
        usuario_id=usuario.id if usuario is not None else None,
        modelo_ia=modelo_ia,
    )
    db.session.add(registro)
    return registro


@bp.route("/activity")
@login_required
@rol_requerido(Rol.SUPERVISOR)
def ver():
    tipo = request.args.get("type", "")
    consulta = RegistroBitacora.query.order_by(RegistroBitacora.fecha.desc())
    if tipo in TipoEvento.__members__:
        consulta = consulta.filter_by(tipo_evento=TipoEvento[tipo])
    registros = consulta.limit(300).all()
    return render_template("bitacora.html", registros=registros, tipos=TipoEvento, tipo=tipo)
