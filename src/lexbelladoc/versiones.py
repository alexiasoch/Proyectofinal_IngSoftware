"""Módulo de versiones: edición manual y comparación (CU06–CU07); retroalimentación y borrador revisado conservados para la fase 2."""
import re
from difflib import SequenceMatcher

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from . import estados
from .autenticacion import rol_requerido
from .bitacora import registrar
from .datos import OrigenRetro, OrigenVersion, Retroalimentacion, Rol, TipoEvento, VersionBorrador, db
from .expedientes import obtener_expediente
from .redaccion_ia import ErrorServicioIA, generar_borrador_revisado

bp = Blueprint("versiones", __name__)


def obtener_version(expediente, numero: int) -> VersionBorrador:
    version = next((v for v in expediente.versiones if v.numero == numero), None)
    if version is None:
        abort(404)
    return version


def _a_version(expediente, numero):
    return redirect(url_for("versiones.ver", expediente_id=expediente.id, numero=numero))


@bp.route("/files/<int:expediente_id>/versions/<int:numero>")
@login_required
def ver(expediente_id, numero):
    expediente = obtener_expediente(expediente_id)
    version = obtener_version(expediente, numero)
    return render_template(
        "versiones/borrador.html",
        expediente=expediente,
        version=version,
        es_actual=version is expediente.version_actual(),
        origenes=[o for o in OrigenRetro if o != OrigenRetro.SUPERVISOR] + [OrigenRetro.SUPERVISOR],
    )


@bp.route("/files/<int:expediente_id>/versions/<int:numero>/feedback", methods=["POST"])
@login_required
@rol_requerido(Rol.REDACTOR)
def registrar_retroalimentacion(expediente_id, numero):
    """Fase 2 (aplazada): registrar retroalimentación (y generar el revisado de inmediato)."""
    expediente = obtener_expediente(expediente_id)
    version = obtener_version(expediente, numero)
    if version is not expediente.version_actual() or not expediente.admite_nuevas_versiones():
        flash("Feedback can only be added to the current version while drafting.", "error")
        return _a_version(expediente, numero)
    texto = request.form.get("text", "").strip()
    origen = request.form.get("source", "")
    if not texto or origen not in OrigenRetro.__members__:
        flash("Paste the feedback and choose where it comes from.", "error")
        return _a_version(expediente, numero)

    db.session.add(
        Retroalimentacion(
            version=version, origen=OrigenRetro[origen], texto=texto, autor_id=current_user.id
        )
    )
    expediente.tocar()
    if request.form.get("action") != "generate":
        db.session.commit()
        flash("Feedback saved.", "info")
        return _a_version(expediente, numero)

    db.session.flush()  # la retroalimentación necesita su id para vincularla a la nueva versión
    return _generar_revision(expediente, numero_si_falla=numero, guardar_retro_si_falla=True)


@bp.route("/files/<int:expediente_id>/revise", methods=["POST"])
@login_required
@rol_requerido(Rol.REDACTOR)
def generar_revisado(expediente_id):
    """Fase 2 (aplazada): generar un borrador revisado con la retroalimentación pendiente."""
    expediente = obtener_expediente(expediente_id)
    actual = expediente.version_actual()
    return _generar_revision(expediente, numero_si_falla=actual.numero if actual else None)


def _generar_revision(expediente, numero_si_falla, guardar_retro_si_falla=False):
    try:
        version = generar_borrador_revisado(expediente, current_user)
        db.session.commit()
    except (ErrorServicioIA, estados.TransicionInvalida) as error:
        if guardar_retro_si_falla:
            db.session.commit()  # la retroalimentación no se pierde si falla la IA
            flash(f"Feedback saved, but the revised draft wasn't generated. {error}", "error")
        else:
            db.session.rollback()
            flash(str(error), "error")
        if numero_si_falla is None:
            return redirect(url_for("expedientes.detalle", expediente_id=expediente.id))
        return _a_version(expediente, numero_si_falla)
    flash(f"Version {version.numero} is ready.", "info")
    return _a_version(expediente, version.numero)


@bp.route("/files/<int:expediente_id>/edit", methods=["GET", "POST"])
@login_required
@rol_requerido(Rol.REDACTOR)
def editar(expediente_id):
    """CU06: editar manualmente; se guarda como versión nueva."""
    expediente = obtener_expediente(expediente_id)
    actual = expediente.version_actual()
    if actual is None:
        flash("Generate the first draft before editing it.", "error")
        return redirect(url_for("expedientes.detalle", expediente_id=expediente.id))
    if not expediente.admite_nuevas_versiones():
        flash("The draft can't be edited while the file is " + expediente.estado.value + ".", "error")
        return _a_version(expediente, actual.numero)

    if request.method == "POST":
        texto = request.form.get("text", "").replace("\r\n", "\n").strip()
        if not texto:
            flash("The letter can't be empty.", "error")
            return render_template("versiones/editar.html", expediente=expediente, version=actual, texto=texto), 400
        if texto == actual.texto.strip():
            flash("No changes to save.", "info")
            return _a_version(expediente, actual.numero)
        nueva = VersionBorrador(
            expediente=expediente,
            numero=actual.numero + 1,
            texto=texto,
            origen=OrigenVersion.EDICION_MANUAL,
            autor_id=current_user.id,
            instrucciones_id=actual.instrucciones_id,
        )
        db.session.add(nueva)
        expediente.tocar()
        registrar(TipoEvento.EDICION_MANUAL, f"Version {nueva.numero} from version {actual.numero}.", expediente)
        db.session.commit()
        flash(f"Saved as version {nueva.numero}.", "info")
        return _a_version(expediente, nueva.numero)

    return render_template("versiones/editar.html", expediente=expediente, version=actual, texto=actual.texto)


# ------------------------------------------------------------------ Comparación


def comparar_textos(anterior: str, nuevo: str):
    """Diferencias por palabra: lista de (tipo, texto) con tipo en {'igual', 'quitado', 'agregado'}."""
    a = re.split(r"(\s+)", anterior)
    b = re.split(r"(\s+)", nuevo)
    segmentos = []
    for op, i1, i2, j1, j2 in SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == "equal":
            segmentos.append(("igual", "".join(a[i1:i2])))
        else:
            if i2 > i1:
                segmentos.append(("quitado", "".join(a[i1:i2])))
            if j2 > j1:
                segmentos.append(("agregado", "".join(b[j1:j2])))
    return segmentos


@bp.route("/files/<int:expediente_id>/history")
@login_required
def historial(expediente_id):
    """CU07: historial de versiones y comparación entre dos versiones."""
    expediente = obtener_expediente(expediente_id)
    versiones = expediente.versiones
    segmentos, a, b = None, None, None
    if len(versiones) >= 2:
        n_a = request.args.get("a", type=int) or versiones[-2].numero
        n_b = request.args.get("b", type=int) or versiones[-1].numero
        a, b = obtener_version(expediente, n_a), obtener_version(expediente, n_b)
        segmentos = comparar_textos(a.texto, b.texto)
    return render_template(
        "versiones/historial.html", expediente=expediente, versiones=versiones, a=a, b=b, segmentos=segmentos
    )
