"""Módulo de revisión y aprobación (CU08 y CU09)."""
from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from . import estados
from .autenticacion import rol_requerido
from .bitacora import registrar
from .datos import (
    Decision,
    EstadoExpediente,
    OrigenRetro,
    Retroalimentacion,
    Revision,
    Rol,
    TipoEvento,
    ahora,
    db,
)
from .expedientes import obtener_expediente
from .formato_carta import contar_placeholders

bp = Blueprint("revision", __name__)


def _mensaje_placeholders(placeholders: dict[str, int]) -> str:
    """Mensaje de error de B-023: cuántos placeholders faltan y cómo resolverlos."""
    total = sum(placeholders.values())
    detalle = ", ".join(f"{n} [{tipo}]" for tipo, n in placeholders.items() if n)
    plural = "placeholder" if total == 1 else "placeholders"
    return (
        f"This letter still has {total} unresolved {plural} ({detalle}), so it can’t be approved. "
        "Return it to the drafter with comments; the drafter must resolve them, edit the letter, "
        "and send a new version."
    )


def _pantalla_revision(revision, codigo=200, **extra):
    placeholders = contar_placeholders(revision.version.texto)
    return render_template(
        "revision/revisar.html",
        revision=revision,
        expediente=revision.expediente,
        placeholders=placeholders,
        total_placeholders=sum(placeholders.values()),
        **extra,
    ), codigo


@bp.route("/files/<int:expediente_id>/submit", methods=["POST"])
@login_required
@rol_requerido(Rol.REDACTOR)
def enviar(expediente_id):
    """CU08: enviar la versión actual al supervisor y bloquear nuevas versiones."""
    expediente = obtener_expediente(expediente_id)
    version = expediente.version_actual()
    if version is None:
        flash("There is no draft to send yet.", "error")
        return redirect(url_for("expedientes.detalle", expediente_id=expediente.id))
    try:
        estados.aplicar(expediente, "enviar_a_revision")
    except estados.TransicionInvalida as error:
        flash(str(error), "error")
        return redirect(url_for("expedientes.detalle", expediente_id=expediente.id))
    db.session.add(
        Revision(
            expediente=expediente,
            version=version,
            nota_redactor=request.form.get("note", "").strip(),
            enviado_por_id=current_user.id,
        )
    )
    registrar(TipoEvento.ENVIO_REVISION, f"Version {version.numero} sent to review.", expediente)
    db.session.commit()
    flash(f"Version {version.numero} sent to review.", "info")
    return redirect(url_for("expedientes.detalle", expediente_id=expediente.id))


@bp.route("/reviews")
@login_required
@rol_requerido(Rol.SUPERVISOR)
def pendientes():
    revisiones = (
        Revision.query.filter(Revision.decision.is_(None)).order_by(Revision.fecha_envio).all()
    )
    return render_template("revision/lista.html", revisiones=revisiones)


def _obtener_revision(revision_id) -> Revision:
    revision = db.session.get(Revision, revision_id)
    if revision is None:
        abort(404)
    return revision


@bp.route("/reviews/<int:revision_id>")
@login_required
@rol_requerido(Rol.SUPERVISOR)
def revisar(revision_id):
    return _pantalla_revision(_obtener_revision(revision_id))


@bp.route("/reviews/<int:revision_id>/decide", methods=["POST"])
@login_required
@rol_requerido(Rol.SUPERVISOR)
def decidir(revision_id):
    """CU09: aprobar o devolver con comentarios obligatorios (que se guardan como retroalimentación)."""
    revision = _obtener_revision(revision_id)
    expediente = revision.expediente
    decision = request.form.get("decision")
    comentarios = request.form.get("comments", "").strip()

    if revision.decision is not None or expediente.estado != EstadoExpediente.IN_REVIEW:
        flash("This review was already resolved.", "error")
        return redirect(url_for("expedientes.detalle", expediente_id=expediente.id))
    if decision not in {"approve", "return"}:
        abort(400)
    if decision == "return" and not comentarios:
        flash("Write your comments so the drafter knows what to change.", "error")
        return _pantalla_revision(revision, 400, comentarios=comentarios)
    # B-023: el servidor rechaza la aprobación aunque la interfaz deshabilite el botón.
    if decision == "approve":
        placeholders = contar_placeholders(revision.version.texto)
        if sum(placeholders.values()):
            flash(_mensaje_placeholders(placeholders), "error")
            return _pantalla_revision(revision, 400, comentarios=comentarios)

    revision.supervisor_id = current_user.id
    revision.fecha_resolucion = ahora()
    revision.comentarios = comentarios or None
    numero = revision.version.numero
    if decision == "approve":
        estados.aplicar(expediente, "aprobar")
        revision.decision = Decision.APROBADA
        registrar(TipoEvento.APROBACION, f"Version {numero} approved.", expediente)
        mensaje = f"Version {numero} approved. It can be exported now."
    else:
        estados.aplicar(expediente, "devolver")
        revision.decision = Decision.DEVUELTA
        db.session.add(
            Retroalimentacion(
                version=revision.version,
                origen=OrigenRetro.SUPERVISOR,
                texto=comentarios,
                autor_id=current_user.id,
            )
        )
        registrar(TipoEvento.DEVOLUCION, f"Version {numero} returned with comments.", expediente)
        mensaje = f"Version {numero} returned to the drafter."
    db.session.commit()
    flash(mensaje, "info")
    return redirect(url_for("revision.pendientes"))
