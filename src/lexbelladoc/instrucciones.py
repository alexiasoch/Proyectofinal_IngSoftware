"""Módulo de instrucciones (CU11): instrucciones de redacción versionadas y cartas de ejemplo."""
from flask import Blueprint, abort, current_app, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from .autenticacion import rol_requerido
from .bitacora import registrar
from .datos import CartaEjemplo, InstruccionesRedaccion, Rol, TipoEvento, db
from .documentos import DocumentoInvalido, extraer_texto, tipo_por_nombre

bp = Blueprint("instrucciones", __name__)


def _a_pantalla():
    return redirect(url_for("instrucciones.administrar"))


def guardar_version(texto: str, autor) -> InstruccionesRedaccion:
    """Crea una versión nueva y vigente; las anteriores se conservan."""
    ultima = InstruccionesRedaccion.query.order_by(InstruccionesRedaccion.numero_version.desc()).first()
    InstruccionesRedaccion.query.filter_by(vigente=True).update({"vigente": False})
    nueva = InstruccionesRedaccion(
        numero_version=(ultima.numero_version + 1) if ultima else 1,
        texto=texto,
        autor_id=autor.id,
        vigente=True,
    )
    db.session.add(nueva)
    return nueva


@bp.route("/instructions")
@login_required
@rol_requerido(Rol.SUPERVISOR)
def administrar():
    versiones = InstruccionesRedaccion.query.order_by(InstruccionesRedaccion.numero_version.desc()).all()
    cartas = CartaEjemplo.query.order_by(CartaEjemplo.fecha.desc()).all()
    vigente = next((v for v in versiones if v.vigente), None)
    return render_template("instrucciones/administrar.html", versiones=versiones, vigente=vigente, cartas=cartas)


@bp.route("/instructions", methods=["POST"])
@login_required
@rol_requerido(Rol.SUPERVISOR)
def guardar():
    texto = request.form.get("text", "").replace("\r\n", "\n").strip()
    vigente = InstruccionesRedaccion.vigentes()
    if not texto:
        flash("The instructions can't be empty.", "error")
        return _a_pantalla()
    if vigente and vigente.texto.strip() == texto:
        flash("No changes to save.", "info")
        return _a_pantalla()
    nueva = guardar_version(texto, current_user)
    db.session.flush()
    registrar(TipoEvento.CAMBIO_INSTRUCCIONES, f"Instructions version {nueva.numero_version} saved.")
    db.session.commit()
    flash(f"Instructions version {nueva.numero_version} is now in use.", "info")
    return _a_pantalla()


@bp.route("/instructions/<int:numero>/restore", methods=["POST"])
@login_required
@rol_requerido(Rol.SUPERVISOR)
def restaurar(numero):
    anterior = InstruccionesRedaccion.query.filter_by(numero_version=numero).first()
    if anterior is None:
        abort(404)
    nueva = guardar_version(anterior.texto, current_user)
    db.session.flush()
    registrar(
        TipoEvento.CAMBIO_INSTRUCCIONES,
        f"Version {numero} restored as instructions version {nueva.numero_version}.",
    )
    db.session.commit()
    flash(f"Version {numero} restored as version {nueva.numero_version}.", "info")
    return _a_pantalla()


@bp.route("/instructions/examples", methods=["POST"])
@login_required
@rol_requerido(Rol.SUPERVISOR)
def agregar_ejemplo():
    """Las cartas de ejemplo se cargan como archivo o se pegan como texto."""
    archivo = request.files.get("file")
    nombre = request.form.get("name", "").strip()
    texto = request.form.get("text", "").strip()
    try:
        if archivo and archivo.filename:
            contenido = archivo.read()
            if len(contenido) > current_app.config["TAMANO_MAXIMO_DOCUMENTO"]:
                raise DocumentoInvalido(f"{archivo.filename}: the file is larger than 10 MB.")
            texto = extraer_texto(contenido, tipo_por_nombre(archivo.filename), archivo.filename)
            nombre = nombre or archivo.filename
    except DocumentoInvalido as error:
        flash(str(error), "error")
        return _a_pantalla()
    if not texto or not nombre:
        flash("Give the example a name and upload a file or paste its text.", "error")
        return _a_pantalla()
    db.session.add(CartaEjemplo(nombre_archivo=nombre, texto=texto))
    registrar(TipoEvento.CAMBIO_INSTRUCCIONES, f"Example letter added: {nombre}.")
    db.session.commit()
    flash(f"Example letter “{nombre}” added.", "info")
    return _a_pantalla()


@bp.route("/instructions/examples/<int:carta_id>/toggle", methods=["POST"])
@login_required
@rol_requerido(Rol.SUPERVISOR)
def alternar_ejemplo(carta_id):
    carta = db.session.get(CartaEjemplo, carta_id)
    if carta is None:
        abort(404)
    carta.activa = not carta.activa
    accion = "activated" if carta.activa else "set aside"
    registrar(TipoEvento.CAMBIO_INSTRUCCIONES, f"Example letter {accion}: {carta.nombre_archivo}.")
    db.session.commit()
    flash(f"“{carta.nombre_archivo}” {accion}.", "info")
    return _a_pantalla()
