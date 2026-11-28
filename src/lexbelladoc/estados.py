"""Ciclo de vida de un expediente (Apéndice B del SRS).

Todas las transiciones pasan por este módulo para que ninguna pantalla
pueda saltarse la aprobación del supervisor.
"""
from .datos import EstadoExpediente as E

TRANSICIONES = {
    "enviar_a_revision": ({E.DRAFTING, E.RETURNED}, E.IN_REVIEW),  # CU10
    "aprobar": ({E.IN_REVIEW}, E.APPROVED),  # CU11
    "devolver": ({E.IN_REVIEW}, E.RETURNED),  # CU11
    "reabrir": ({E.APPROVED}, E.DRAFTING),  # Apéndice B
}

# Mientras la revisión está pendiente o la carta está aprobada no se crean versiones (RF010).
ESTADOS_CON_VERSIONES = {E.DRAFTING, E.RETURNED}


class TransicionInvalida(Exception):
    pass


def admite_nuevas_versiones(estado: E) -> bool:
    return estado in ESTADOS_CON_VERSIONES


def aplicar(expediente, accion: str) -> None:
    origenes, destino = TRANSICIONES[accion]
    if expediente.estado not in origenes:
        raise TransicionInvalida(
            f"This action is not available while the file is {expediente.estado.value}."
        )
    expediente.estado = destino
    expediente.tocar()


def exigir_versiones(expediente) -> None:
    if not admite_nuevas_versiones(expediente.estado):
        raise TransicionInvalida(
            f"New versions can't be created while the file is {expediente.estado.value}."
        )
