"""Armado del primer borrador con la biblioteca de bloques de la firma (CU05, sin IA)."""
from datetime import date

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from . import estados
from .autenticacion import rol_requerido
from .bitacora import registrar
from .bloques_carta import TIPOS, OpcionesInvalidas, armar_carta
from .datos import OrigenVersion, Rol, TipoEvento, VersionBorrador, db
from .expedientes import obtener_expediente

bp = Blueprint("armado", __name__)

CAMPOS = ("contrato", "correo", "propiedad", "fecha_contrato", "precio", "tamano", "vendedor")
PREMARCADOS = {"instalador": {"enganos", "divulgacion", "domicilio", "registros"},
               "financiera": {"holder", "registros_fin"}}


def _contexto(expediente, valores, tipo):
    return dict(expediente=expediente, tipos=TIPOS, valores=valores, tipo=tipo, premarcados=PREMARCADOS,
                hoy=date.today().isoformat())


@bp.route("/files/<int:expediente_id>/build-draft", methods=["GET", "POST"])
@login_required
@rol_requerido(Rol.REDACTOR)
def formulario(expediente_id):
    expediente = obtener_expediente(expediente_id)
    if expediente.version_actual() is not None:
        flash("This file already has a first draft.", "error")
        return redirect(url_for("expedientes.detalle", expediente_id=expediente.id))
    try:
        estados.exigir_versiones(expediente)
    except estados.TransicionInvalida as error:
        flash(str(error), "error")
        return redirect(url_for("expedientes.detalle", expediente_id=expediente.id))

    if request.method == "GET":
        return render_template("armado/formulario.html", **_contexto(expediente, {}, ""))

    valores = {c: request.form.get(c, "").strip() for c in CAMPOS}
    valores["fecha_envio"] = request.form.get("fecha_envio", "").strip()
    valores["confirma_ca"] = request.form.get("confirma_ca", "")
    tipo = request.form.get("tipo", "")
    reclamos = request.form.getlist("reclamos")
    if not request.form.get("confirma_ca"):
        flash("Confirm that Client's property is in California. This letter library covers California law only.", "error")
        return render_template("armado/formulario.html", **_contexto(expediente, valores, tipo)), 400
    try:
        envio = date.fromisoformat(valores["fecha_envio"]) if valores["fecha_envio"] else date.today()
        opciones = dict(valores, tipo=tipo, reclamos=reclamos, fecha_envio=envio)
        texto = armar_carta(expediente, opciones)
    except ValueError:
        flash("Enter the mailing date as a valid date.", "error")
        return render_template("armado/formulario.html", **_contexto(expediente, valores, tipo)), 400
    except OpcionesInvalidas as error:
        flash(str(error), "error")
        return render_template("armado/formulario.html", **_contexto(expediente, valores, tipo)), 400

    version = VersionBorrador(expediente=expediente, numero=1, texto=texto, origen=OrigenVersion.ARMADO_PLANTILLA,
                              autor_id=current_user.id)
    db.session.add(version)
    expediente.tocar()
    registrar(TipoEvento.ARMADO_BORRADOR, f"First draft assembled ({tipo}): {', '.join(reclamos)}.", expediente)
    db.session.commit()
    flash("First draft assembled. Complete every [MISSING] and [VERIFY ON LEXIS] marker before sending it to review.", "info")
    return redirect(url_for("versiones.ver", expediente_id=expediente.id, numero=1))
