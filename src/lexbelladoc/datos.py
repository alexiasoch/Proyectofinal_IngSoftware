"""Capa de acceso a datos: modelo de dominio de LexBellaDoc (Figura 3 del SRS).

Las versiones del borrador y la bitácora son de solo inserción (RNF005).
"""
import enum
from datetime import datetime, timezone

from flask_login import UserMixin
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import UniqueConstraint, event, inspect
from sqlalchemy.orm import DeclarativeBase
from werkzeug.security import check_password_hash, generate_password_hash


class Base(DeclarativeBase):
    pass


db = SQLAlchemy(model_class=Base)


def ahora() -> datetime:
    """Fecha y hora en UTC, sin zona (compatible con SQLite y PostgreSQL)."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


def _enum(cls):
    return db.Enum(cls, native_enum=False, length=40, validate_strings=True)


# ---------------------------------------------------------------- Enumeraciones


class Rol(enum.Enum):
    REDACTOR = "Drafter"
    SUPERVISOR = "Supervisor"


class EstadoExpediente(enum.Enum):
    DRAFTING = "Drafting"
    IN_REVIEW = "In review"
    RETURNED = "Returned"
    APPROVED = "Approved"


class OrigenVersion(enum.Enum):
    GENERACION_IA = "AI first draft"
    REVISION_RETRO = "AI revision"
    EDICION_MANUAL = "Manual edit"
    ARMADO_PLANTILLA = "Template draft"


class OrigenRetro(enum.Enum):
    LEXIS_AI = "Lexis+ AI"
    SUPERVISOR = "Supervisor"
    REVISION_PROPIA = "Own review"


class Decision(enum.Enum):
    APROBADA = "Approved"
    DEVUELTA = "Returned"


class TipoArchivo(enum.Enum):
    PDF = "PDF"
    DOCX = "DOCX"
    TXT = "TXT"


class TipoEvento(enum.Enum):
    # Eventos que exige RNF005.
    GENERACION_IA = "AI generation"
    APROBACION = "Approval"
    DEVOLUCION = "Return"
    EXPORTACION = "Export"
    CAMBIO_INSTRUCCIONES = "Instructions change"
    # Eventos adicionales útiles para la trazabilidad completa del expediente.
    CREACION_EXPEDIENTE = "File created"
    CARGA_DOCUMENTO = "Document uploaded"
    ELIMINACION_DOCUMENTO = "Document removed"
    EDICION_MANUAL = "Manual edit"
    ENVIO_REVISION = "Sent to review"
    REAPERTURA = "Reopened"
    ARMADO_BORRADOR = "Template draft"


# ---------------------------------------------------------------------- Entidades


class Usuario(UserMixin, db.Model):
    __tablename__ = "usuario"

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(120), nullable=False)
    correo = db.Column(db.String(254), unique=True, nullable=False, index=True)
    hash_contrasena = db.Column(db.String(255), nullable=False)
    rol = db.Column(_enum(Rol), nullable=False)
    activo = db.Column(db.Boolean, nullable=False, default=True)

    def establecer_contrasena(self, contrasena: str) -> None:
        # Werkzeug genera un hash con sal (scrypt) — RNF004.
        self.hash_contrasena = generate_password_hash(contrasena)

    def verificar_contrasena(self, contrasena: str) -> bool:
        return check_password_hash(self.hash_contrasena, contrasena)

    def es_supervisor(self) -> bool:
        return self.rol == Rol.SUPERVISOR

    @property
    def is_active(self) -> bool:  # Flask-Login
        return bool(self.activo)


class Expediente(db.Model):
    __tablename__ = "expediente"

    id = db.Column(db.Integer, primary_key=True)
    nombre_cliente = db.Column(db.String(200), nullable=False)
    compania = db.Column(db.String(200), nullable=False)
    direccion_compania = db.Column(db.Text, nullable=False)
    asunto_clio = db.Column(db.String(50), nullable=False)
    descripcion = db.Column(db.Text, nullable=False, default="")
    estado = db.Column(_enum(EstadoExpediente), nullable=False, default=EstadoExpediente.DRAFTING)
    creado_por_id = db.Column(db.Integer, db.ForeignKey("usuario.id"), nullable=False)
    fecha_creacion = db.Column(db.DateTime, nullable=False, default=ahora)
    fecha_ultimo_cambio = db.Column(db.DateTime, nullable=False, default=ahora)

    creado_por = db.relationship("Usuario")
    documentos = db.relationship(
        "DocumentoCaso", back_populates="expediente", order_by="DocumentoCaso.fecha_carga"
    )
    notas = db.relationship("NotaCaso", back_populates="expediente", order_by="NotaCaso.fecha")
    versiones = db.relationship(
        "VersionBorrador", back_populates="expediente", order_by="VersionBorrador.numero"
    )
    revisiones = db.relationship(
        "Revision", back_populates="expediente", order_by="Revision.fecha_envio"
    )

    def version_actual(self):
        return self.versiones[-1] if self.versiones else None

    def admite_nuevas_versiones(self) -> bool:
        from .estados import admite_nuevas_versiones

        return admite_nuevas_versiones(self.estado)

    def revision_pendiente(self):
        return next((r for r in reversed(self.revisiones) if r.decision is None), None)

    def version_aprobada(self):
        if self.estado != EstadoExpediente.APPROVED:
            return None
        aprobadas = [r for r in self.revisiones if r.decision == Decision.APROBADA]
        return aprobadas[-1].version if aprobadas else None

    def tocar(self) -> None:
        self.fecha_ultimo_cambio = ahora()


class DocumentoCaso(db.Model):
    __tablename__ = "documento_caso"

    id = db.Column(db.Integer, primary_key=True)
    expediente_id = db.Column(db.Integer, db.ForeignKey("expediente.id"), nullable=False, index=True)
    nombre_archivo = db.Column(db.String(255), nullable=False)
    tipo = db.Column(_enum(TipoArchivo), nullable=False)
    tamano_bytes = db.Column(db.Integer, nullable=False)
    ruta_almacen = db.Column(db.String(500), nullable=False)
    texto_extraido = db.Column(db.Text, nullable=False)
    fecha_carga = db.Column(db.DateTime, nullable=False, default=ahora)

    expediente = db.relationship("Expediente", back_populates="documentos")


class NotaCaso(db.Model):
    __tablename__ = "nota_caso"

    id = db.Column(db.Integer, primary_key=True)
    expediente_id = db.Column(db.Integer, db.ForeignKey("expediente.id"), nullable=False, index=True)
    texto = db.Column(db.Text, nullable=False)
    autor_id = db.Column(db.Integer, db.ForeignKey("usuario.id"), nullable=False)
    fecha = db.Column(db.DateTime, nullable=False, default=ahora)

    expediente = db.relationship("Expediente", back_populates="notas")
    autor = db.relationship("Usuario")


class InstruccionesRedaccion(db.Model):
    __tablename__ = "instrucciones_redaccion"

    id = db.Column(db.Integer, primary_key=True)
    numero_version = db.Column(db.Integer, nullable=False, unique=True)
    texto = db.Column(db.Text, nullable=False)
    autor_id = db.Column(db.Integer, db.ForeignKey("usuario.id"), nullable=False)
    fecha = db.Column(db.DateTime, nullable=False, default=ahora)
    vigente = db.Column(db.Boolean, nullable=False, default=False)

    autor = db.relationship("Usuario")

    @staticmethod
    def vigentes():
        return InstruccionesRedaccion.query.filter_by(vigente=True).first()


class CartaEjemplo(db.Model):
    __tablename__ = "carta_ejemplo"

    id = db.Column(db.Integer, primary_key=True)
    nombre_archivo = db.Column(db.String(255), nullable=False)
    texto = db.Column(db.Text, nullable=False)
    activa = db.Column(db.Boolean, nullable=False, default=True)
    fecha = db.Column(db.DateTime, nullable=False, default=ahora)


class VersionBorrador(db.Model):
    """Versión inmutable del borrador: cada cambio crea una versión nueva (RF008, RNF005)."""

    __tablename__ = "version_borrador"
    __table_args__ = (UniqueConstraint("expediente_id", "numero", name="uq_version_numero"),)

    id = db.Column(db.Integer, primary_key=True)
    expediente_id = db.Column(db.Integer, db.ForeignKey("expediente.id"), nullable=False, index=True)
    numero = db.Column(db.Integer, nullable=False)
    texto = db.Column(db.Text, nullable=False)
    origen = db.Column(_enum(OrigenVersion), nullable=False)
    autor_id = db.Column(db.Integer, db.ForeignKey("usuario.id"), nullable=False)
    fecha = db.Column(db.DateTime, nullable=False, default=ahora)
    modelo_ia = db.Column(db.String(100))
    instrucciones_id = db.Column(db.Integer, db.ForeignKey("instrucciones_redaccion.id"))
    # Retroalimentación que originó esta versión (fase 2). use_alter resuelve la
    # referencia circular con la tabla retroalimentacion al crear el esquema.
    retroalimentacion_origen_id = db.Column(
        db.Integer, db.ForeignKey("retroalimentacion.id", use_alter=True, name="fk_version_retro")
    )
    # Instrucciones de revisión construidas a partir de la retroalimentación (RF007).
    instrucciones_revision = db.Column(db.Text)

    expediente = db.relationship("Expediente", back_populates="versiones")
    autor = db.relationship("Usuario")
    instrucciones = db.relationship("InstruccionesRedaccion")
    retroalimentaciones = db.relationship(
        "Retroalimentacion",
        foreign_keys="Retroalimentacion.version_id",
        back_populates="version",
        order_by="Retroalimentacion.fecha",
    )
    retroalimentacion_origen = db.relationship(
        "Retroalimentacion", foreign_keys=[retroalimentacion_origen_id]
    )

    def resumen(self, longitud: int = 160) -> str:
        texto = " ".join(self.texto.split())
        return texto if len(texto) <= longitud else texto[: longitud - 1] + "…"

    def retroalimentacion_pendiente(self):
        return [r for r in self.retroalimentaciones if not r.aplicada]


class Retroalimentacion(db.Model):
    __tablename__ = "retroalimentacion"

    id = db.Column(db.Integer, primary_key=True)
    version_id = db.Column(db.Integer, db.ForeignKey("version_borrador.id"), nullable=False, index=True)
    origen = db.Column(_enum(OrigenRetro), nullable=False)
    texto = db.Column(db.Text, nullable=False)
    autor_id = db.Column(db.Integer, db.ForeignKey("usuario.id"), nullable=False)
    fecha = db.Column(db.DateTime, nullable=False, default=ahora)
    aplicada = db.Column(db.Boolean, nullable=False, default=False)

    version = db.relationship(
        "VersionBorrador", foreign_keys=[version_id], back_populates="retroalimentaciones"
    )
    autor = db.relationship("Usuario")

    def marcar_aplicada(self) -> None:
        self.aplicada = True


class Revision(db.Model):
    __tablename__ = "revision"

    id = db.Column(db.Integer, primary_key=True)
    expediente_id = db.Column(db.Integer, db.ForeignKey("expediente.id"), nullable=False, index=True)
    version_id = db.Column(db.Integer, db.ForeignKey("version_borrador.id"), nullable=False)
    supervisor_id = db.Column(db.Integer, db.ForeignKey("usuario.id"))
    decision = db.Column(_enum(Decision))
    comentarios = db.Column(db.Text)
    nota_redactor = db.Column(db.Text, nullable=False, default="")
    enviado_por_id = db.Column(db.Integer, db.ForeignKey("usuario.id"), nullable=False)
    fecha_envio = db.Column(db.DateTime, nullable=False, default=ahora)
    fecha_resolucion = db.Column(db.DateTime)

    expediente = db.relationship("Expediente", back_populates="revisiones")
    version = db.relationship("VersionBorrador")
    supervisor = db.relationship("Usuario", foreign_keys=[supervisor_id])
    enviado_por = db.relationship("Usuario", foreign_keys=[enviado_por_id])


class RegistroBitacora(db.Model):
    """Bitácora de solo inserción (RNF005)."""

    __tablename__ = "registro_bitacora"

    id = db.Column(db.Integer, primary_key=True)
    tipo_evento = db.Column(_enum(TipoEvento), nullable=False, index=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey("usuario.id"))
    expediente_id = db.Column(db.Integer, db.ForeignKey("expediente.id"), index=True)
    modelo_ia = db.Column(db.String(100))
    fecha = db.Column(db.DateTime, nullable=False, default=ahora, index=True)
    detalle = db.Column(db.Text, nullable=False, default="")

    usuario = db.relationship("Usuario")
    expediente = db.relationship("Expediente")


# ------------------------------------------------------------ Solo inserción


class RegistroInmutable(Exception):
    """Se intentó modificar o eliminar una versión o un registro de la bitácora."""


def _error(objetivo):
    return RegistroInmutable(
        f"{type(objetivo).__name__} es de solo inserción: no puede modificarse ni eliminarse."
    )


def _impedir_modificacion(mapper, connection, objetivo):
    # SQLAlchemy también avisa cuando solo cambió una colección relacionada (por ejemplo,
    # se agregó retroalimentación); eso es válido. Solo se rechazan cambios en columnas.
    estado = inspect(objetivo)
    if any(estado.attrs[c.key].history.has_changes() for c in mapper.column_attrs):
        raise _error(objetivo)


def _impedir_eliminacion(mapper, connection, objetivo):
    raise _error(objetivo)


for _modelo in (VersionBorrador, RegistroBitacora):
    event.listen(_modelo, "before_update", _impedir_modificacion)
    event.listen(_modelo, "before_delete", _impedir_eliminacion)
