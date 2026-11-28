"""Configuración de LexBellaDoc, leída de variables de entorno (.env)."""
import os
from datetime import timedelta


def _bool(nombre: str, defecto: bool = False) -> bool:
    return os.environ.get(nombre, str(defecto)).strip().lower() in {"1", "true", "yes", "si"}


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "")
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", "sqlite:///lexbelladoc.db")

    # RNF004: la sesión expira tras 15 minutos de inactividad.
    # La cookie se renueva en cada solicitud, así que el plazo cuenta desde la última actividad.
    PERMANENT_SESSION_LIFETIME = timedelta(minutes=15)
    SESSION_REFRESH_EACH_REQUEST = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = _bool("SESSION_COOKIE_SECURE")
    REMEMBER_COOKIE_DURATION = timedelta(seconds=0)

    # RF003: documentos PDF, DOCX o TXT de hasta 10 MB cada uno.
    TAMANO_MAXIMO_DOCUMENTO = 10 * 1024 * 1024
    MAX_CONTENT_LENGTH = 60 * 1024 * 1024  # varios archivos en una sola carga
    CARPETA_ARCHIVOS = os.environ.get("CARPETA_ARCHIVOS", "")  # vacío: instance/archivos

    # Servicio de IA (IServicioIA).
    IA_PROVEEDOR = os.environ.get("IA_PROVEEDOR", "simulado")
    ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")
    CLAUDE_MODEL = os.environ.get("CLAUDE_MODEL", "claude-sonnet-5-5")
    # Una demand letter completa ronda las 4,000–6,000 palabras.
    IA_MAX_TOKENS_SALIDA = int(os.environ.get("IA_MAX_TOKENS_SALIDA", "16000"))
    # RNF003 pide 120 s; una carta completa con verificación web tarda más (ver README).
    IA_TIMEOUT_SEGUNDOS = int(os.environ.get("IA_TIMEOUT_SEGUNDOS", "600"))
    # Búsqueda web para verificar autoridades, como exigen las instrucciones de la firma.
    IA_BUSQUEDA_WEB = _bool("IA_BUSQUEDA_WEB")
    IA_BUSQUEDAS_MAX = int(os.environ.get("IA_BUSQUEDAS_MAX", "10"))
    # Estimación conservadora del texto que se envía al modelo (instrucciones + caso).
    LIMITE_TOKENS_ENTRADA = int(os.environ.get("LIMITE_TOKENS_ENTRADA", "150000"))

    # RNF006: plantilla DOCX con el membrete. Vacío: se usa la plantilla incluida
    # (lexbelladoc/plantillas/membrete_lex_bellator.docx).
    PLANTILLA_CARTA = os.environ.get("PLANTILLA_CARTA", "")

    SEED_PASSWORD = os.environ.get("SEED_PASSWORD", "")
