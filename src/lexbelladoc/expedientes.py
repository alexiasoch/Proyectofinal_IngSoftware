"""Módulo de expedientes: alta, carga de documentos y notas, lista y filtro (CU02–CU05)."""
from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from . import estados
from .autenticacion import rol_requerido
from .bitacora import registrar
from .datos import DocumentoCaso, EstadoExpediente, Expediente, NotaCaso, Rol, TipoEvento, db
from .documentos import DocumentoInvalido, borrar_archivo, procesar_carga
from .redaccion_ia import ErrorServicioIA, generar_primer_borrador

bp = Blueprint("expedientes", __name__)

CAMPOS = {
    "nombre_cliente": "Client name",
    "compania": "Recipient company",
    "direccion_compania": "Company address",
    "asunto_clio": "Clio matter number",
    "descripcion": "Case description",
}


def obtener_expediente(expediente_id: int) -> Expediente:
    expediente = db.session.get(Expediente, expediente_id)
    if expediente is None:
        abort(404)
    return expediente


@bp.route("/")
@login_required
def listar():
    """CU04: lista de expedientes con filtro por estado."""
    filtro = request.args.get("status", "")
    consulta = Expediente.query.order_by(Expediente.fecha_ultimo_cambio.desc())
    if filtro in EstadoExpediente.__members__:
        consulta = consulta.filter_by(estado=EstadoExpediente[filtro])
    conteo = {
        e.name: Expediente.query.filter_by(estado=e).count() for e in EstadoExpediente
    }
    return render_template(
        "expedientes/lista.html",
        expedientes=consulta.all(),
        estados=EstadoExpediente,
        filtro=filtro,
        conteo=conteo,
    )


@bp.route("/files/new", methods=["GET", "POST"])
@login_required
@rol_requerido(Rol.REDACTOR)
def crear():
    """CU02: crear un expediente de demand letter."""
    valores = {campo: request.form.get(campo, "").strip() for campo in CAMPOS}
    if request.method == "POST":
        faltantes = [etiqueta for campo, etiqueta in CAMPOS.items() if not valores[campo]]
        if faltantes:
            flash("Complete these fields: " + ", ".join(faltantes) + ".", "error")
            return render_template("expedientes/nuevo.html", valores=valores, campos=CAMPOS), 400
        expediente = Expediente(**valores, creado_por_id=current_user.id)
        db.session.add(expediente)
        db.session.flush()
        registrar(TipoEvento.CREACION_EXPEDIENTE, f"Matter {expediente.asunto_clio}.", expediente)
        db.session.commit()
        flash("File created. Add the case documents and notes.", "info")
        return redirect(url_for("expedientes.detalle", expediente_id=expediente.id))
    return render_template("expedientes/nuevo.html", valores=valores, campos=CAMPOS)


@bp.route("/files/<int:expediente_id>")
@login_required
def detalle(expediente_id):
    expediente = obtener_expediente(expediente_id)
    return render_template("expedientes/detalle.html", expediente=expediente, E=EstadoExpediente)


@bp.route("/files/<int:expediente_id>/documents", methods=["POST"])
@login_required
@rol_requerido(Rol.REDACTOR)
def cargar_documentos(expediente_id):
    """CU03: cargar documentos (PDF, DOCX, TXT, máximo 10 MB cada uno)."""
    expediente = obtener_expediente(expediente_id)
    if not expediente.admite_nuevas_versiones():
        flash("Documents can't change while the file is " + expediente.estado.value + ".", "error")
        return redirect(url_for("expedientes.detalle", expediente_id=expediente.id))
    archivos = [a for a in request.files.getlist("documents") if a and a.filename]
    if not archivos:
        flash("Choose at least one file.", "error")
    cargados = 0
    for archivo in archivos:
        contenido = archivo.read()
        try:
            tipo, texto, ruta, nombre = procesar_carga(
                archivo.filename, contenido, f"expediente_{expediente.id}"
            )
        except DocumentoInvalido as error:
            flash(str(error), "error")
            continue
        documento = DocumentoCaso(
            expediente=expediente,
            nombre_archivo=nombre,
            tipo=tipo,
            tamano_bytes=len(contenido),
            ruta_almacen=ruta,
            texto_extraido=texto,
        )
        db.session.add(documento)
        registrar(TipoEvento.CARGA_DOCUMENTO, nombre, expediente)
        cargados += 1
    if cargados:
        expediente.tocar()
        db.session.commit()
        flash(f"{cargados} document(s) added.", "info")
    return redirect(url_for("expedientes.detalle", expediente_id=expediente.id))


@bp.route("/files/<int:expediente_id>/documents/<int:documento_id>/remove", methods=["POST"])
@login_required
@rol_requerido(Rol.REDACTOR)
def quitar_documento(expediente_id, documento_id):
    expediente = obtener_expediente(expediente_id)
    documento = db.session.get(DocumentoCaso, documento_id)
    if documento is None or documento.expediente_id != expediente.id:
        abort(404)
    if not expediente.admite_nuevas_versiones():
        flash("Documents can't change while the file is " + expediente.estado.value + ".", "error")
        return redirect(url_for("expedientes.detalle", expediente_id=expediente.id))
    ruta, nombre = documento.ruta_almacen, documento.nombre_archivo
    db.session.delete(documento)
    registrar(TipoEvento.ELIMINACION_DOCUMENTO, nombre, expediente)
    expediente.tocar()
    db.session.commit()
    borrar_archivo(ruta)
    flash(f"{nombre} removed.", "info")
    return redirect(url_for("expedientes.detalle", expediente_id=expediente.id))


@bp.route("/files/<int:expediente_id>/notes", methods=["POST"])
@login_required
@rol_requerido(Rol.REDACTOR)
def agregar_nota(expediente_id):
    expediente = obtener_expediente(expediente_id)
    texto = request.form.get("text", "").strip()
    if not expediente.admite_nuevas_versiones():
        flash("Notes can't change while the file is " + expediente.estado.value + ".", "error")
    elif not texto:
        flash("Write the note before saving it.", "error")
    else:
        db.session.add(NotaCaso(expediente=expediente, texto=texto, autor_id=current_user.id))
        expediente.tocar()
        db.session.commit()
        flash("Note saved.", "info")
    return redirect(url_for("expedientes.detalle", expediente_id=expediente.id))


@bp.route("/files/<int:expediente_id>/generate", methods=["POST"])
@login_required
@rol_requerido(Rol.REDACTOR)
def generar(expediente_id):
    """CU05: generar el primer borrador."""
    expediente = obtener_expediente(expediente_id)
    try:
        version = generar_primer_borrador(expediente, current_user)
        db.session.commit()
    except (ErrorServicioIA, estados.TransicionInvalida) as error:
        db.session.rollback()
        flash(str(error), "error")
        return redirect(url_for("expedientes.detalle", expediente_id=expediente.id))
    flash("First draft ready. Review it before sending it anywhere.", "info")
    return redirect(url_for("versiones.ver", expediente_id=expediente.id, numero=version.numero))


@bp.route("/files/<int:expediente_id>/reopen", methods=["POST"])
@login_required
def reabrir(expediente_id):
    """Apéndice B: una carta aprobada vuelve a Drafting y requiere nueva aprobación."""
    expediente = obtener_expediente(expediente_id)
    try:
        estados.aplicar(expediente, "reabrir")
    except estados.TransicionInvalida as error:
        flash(str(error), "error")
        return redirect(url_for("expedientes.detalle", expediente_id=expediente.id))
    registrar(TipoEvento.REAPERTURA, "Approved letter reopened for changes.", expediente)
    db.session.commit()
    flash("File reopened. The letter needs a new approval.", "info")
    return redirect(url_for("expedientes.detalle", expediente_id=expediente.id))
