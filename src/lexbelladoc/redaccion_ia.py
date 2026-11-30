"""Módulo de redacción con IA (fase 2, aplazada en la v0.2).

Contiene la interfaz IServicioIA, dos implementaciones (Claude y simulada)
y el constructor de solicitudes. El resto del sistema solo conoce IServicioIA.
En la versión final el primer borrador se arma con bloques (armado.py), sin IA.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from typing import Protocol

from flask import current_app

from . import estados
from .bitacora import registrar
from .formato_carta import SEPARADOR_NOTAS, separar_notas
from .datos import (
    CartaEjemplo,
    InstruccionesRedaccion,
    OrigenVersion,
    TipoEvento,
    VersionBorrador,
    db,
)


class ErrorServicioIA(Exception):
    """El servicio de IA no respondió o la solicitud no puede enviarse."""


@dataclass
class SolicitudIA:
    tipo: str  # "primer_borrador" o "revision"
    sistema: str
    mensaje: str
    datos: dict = field(default_factory=dict)  # contexto estructurado (lo usa el simulado)


class IServicioIA(Protocol):
    modelo: str

    def generar(self, solicitud: SolicitudIA) -> str: ...


# ------------------------------------------------------------------ Servicios


def texto_final(contenido) -> str:
    """Texto de la respuesta posterior a la última búsqueda web: descarta frases
    como "I'll search for..." que el modelo escribe antes de buscar."""
    partes = []
    for bloque in contenido:
        tipo = getattr(bloque, "type", "")
        if tipo in ("server_tool_use", "web_search_tool_result"):
            partes = []
        elif tipo == "text":
            partes.append(bloque.text)
    return "".join(partes).strip()


class ServicioClaude:
    """Implementación con la API de Claude (Anthropic)."""

    def __init__(self, api_key: str, modelo: str, max_tokens: int, timeout: int,
                 busqueda_web: bool = False, busquedas_max: int = 10):
        if not api_key:
            raise ErrorServicioIA("ANTHROPIC_API_KEY is not configured.")
        import anthropic

        self._anthropic = anthropic
        self._cliente = anthropic.Anthropic(api_key=api_key, timeout=timeout, max_retries=1)
        self.modelo = modelo
        self._max_tokens = max_tokens
        self.busqueda_web = busqueda_web
        self._herramientas = (
            [{"type": "web_search_20250305", "name": "web_search", "max_uses": busquedas_max}]
            if busqueda_web else []
        )

    def generar(self, solicitud: SolicitudIA) -> str:
        mensajes = [{"role": "user", "content": solicitud.mensaje}]
        try:
            for _ in range(4):  # la búsqueda web puede pausar el turno (pause_turn)
                parametros = dict(model=self.modelo, max_tokens=self._max_tokens,
                                  system=solicitud.sistema, messages=mensajes)
                if self._herramientas:
                    parametros["tools"] = self._herramientas
                # Streaming: una carta completa puede ser larga y tardar varios minutos.
                with self._cliente.messages.stream(**parametros) as flujo:
                    respuesta = flujo.get_final_message()
                if respuesta.stop_reason != "pause_turn":
                    break
                mensajes = mensajes + [{"role": "assistant", "content": respuesta.content}]
        except self._anthropic.APIError as error:
            raise ErrorServicioIA(f"The AI service returned an error: {error}") from error
        texto = texto_final(respuesta.content)
        if not texto:
            raise ErrorServicioIA("The AI service returned an empty draft.")
        if respuesta.stop_reason == "max_tokens":
            texto += "\n\n[INCOMPLETE: the draft reached the maximum length. Raise IA_MAX_TOKENS_SALIDA or shorten the documents.]"
        return texto


class ServicioIASimulado:
    """Servicio de prueba: no envía nada fuera del sistema y responde al instante.
    Produce el esqueleto de la carta de la firma para revisar formato y flujo."""

    modelo = "simulated"
    busqueda_web = False

    def generar(self, solicitud: SolicitudIA) -> str:
        d = solicitud.datos
        if solicitud.tipo == "revision":
            carta, notas = separar_notas(d["texto_base"])
            puntos = "\n".join(f"- {p}" for p in d.get("puntos", []))
            return (
                f"{carta}\n\n**[SIMULATED REVISION — the AI would apply this feedback in the text above:]**\n\n{puntos}"
                f"\n\n{SEPARADOR_NOTAS}\n{notas}\n\nSimulated revision: {len(d.get('puntos', []))} feedback item(s) received."
            )
        direccion = "\n".join(l.strip() for l in d.get("direccion_compania", "").splitlines() if l.strip())
        return f"""^ **PRE-LITIGATION SETTLEMENT COMMUNICATION**

^ *Subject to [State] Rule of Evidence 408 and Federal Rule of Evidence 408*

**VIA CERTIFIED MAIL AND EMAIL**

{d.get('compania', '')}
{direccion}

Date: {date.today():%B %d, %Y}
Re: Demand for rescission — {d.get('nombre_cliente', '')}
Client: {d.get('nombre_cliente', '')}
Clio Matter: {d.get('asunto_clio', '')}
Response Deadline: [MAILING DATE + 14 calendar days]

Dear Sir or Madam:

[SIMULATED DRAFT — no AI service was used. This skeleton shows the firm’s structure and how the letterhead export looks. The real draft follows the firm’s drafting instructions.]

This firm represents {d.get('nombre_cliente', '')} (“Client”). {d.get('descripcion', '')}

## I. ISSUES PRESENTED

1. **[Issue one.]** [One-paragraph summary.]
2. **[Issue two.]** [One-paragraph summary.]

## II. BACKGROUND FACTS

[Chronological story drawn only from the {d.get('n_documentos', 0)} document(s) and {d.get('n_notas', 0)} note(s) in the file.]

## III. CLAIMS AND LEGAL VIOLATIONS

### A. [First claim]

According to Client’s copy of the [agreement], on page X of Y, it states:

> “[VERBATIM TEXT]”

**[VERIFY ON LEXIS — not verified in LexBellaDoc: example of how an unverified authority appears]**

## VII. FORMAL DEMAND — RESCISSION

- **Cancel the contract.** [Detail.]
- **Refund all amounts paid.** [Detail.]

## XI. CONCLUSION

[Three or four sentences in the client’s plain voice.]

Respectfully submitted,

Pankaj S. Raval, Founder
Lex Bellator, APLC

{SEPARADOR_NOTAS}
Simulated draft. Switch IA_PROVEEDOR to claude to generate a real letter."""


def obtener_servicio() -> IServicioIA:
    config = current_app.config
    proveedor = config.get("IA_PROVEEDOR", "simulado")
    if proveedor == "claude":
        return ServicioClaude(
            api_key=config["ANTHROPIC_API_KEY"],
            modelo=config["CLAUDE_MODEL"],
            max_tokens=config["IA_MAX_TOKENS_SALIDA"],
            timeout=config["IA_TIMEOUT_SEGUNDOS"],
            busqueda_web=config.get("IA_BUSQUEDA_WEB", False),
            busquedas_max=config.get("IA_BUSQUEDAS_MAX", 10),
        )
    if proveedor == "simulado":
        return ServicioIASimulado()
    raise ErrorServicioIA(f"Unknown IA_PROVEEDOR: {proveedor}")


# ------------------------------------------------------ Constructor de solicitudes

REGLAS_DEL_SISTEMA = """You draft letters for Lex Bellator, APLC / Carbon Law Group inside LexBellaDoc, the firm’s drafting system. Follow the firm’s drafting instructions below for structure, voice, claims, jurisdiction and quality control. Where they conflict with the rules in this block, these rules win, because of how this system works.

1. One pass, no questions. You cannot ask the user anything before drafting. Draft the complete letter now from the case information provided. Where the firm instructions say to stop and ask, apply their partial-information strategies instead (production demands, information and belief, reservation of rights). Use a [MISSING: short description] placeholder only for client-only facts that cannot be found in the documents or notes, and list every one of them in the notes section.
2. Facts. Use only facts found in the case documents and notes. Never invent facts, names, dates, amounts, quotations or page numbers. Quote documents only when the text is in front of you.
3. Authorities. {busqueda} Cite an authority only if the firm instructions mark it as verified{o_buscada}. Every other authority you believe applies goes into the letter only as a bold placeholder in exactly this form: **[VERIFY ON LEXIS — not verified in LexBellaDoc: <authority and one-line basis>]**. Never present an unverified authority as verified.
4. Format. Write in English using only this markup, which the system converts into the firm’s Word letterhead:
- Separate paragraphs with one blank line.
- A line that starts with "^ " is centered (use it for the pre-litigation header lines).
- "## " starts a section heading (for example "## I. ISSUES PRESENTED"); "### " starts a subsection heading (for example "### A. FTC Holder Rule Liability").
- **bold** and *italic* inside text.
- Every line of a verbatim quotation set off as a block starts with "> ".
- Bullet items start with "- " and numbered items with "1. ", one item per line.
- Lines of an address block, the Re block or the signature block go on consecutive lines with no blank line between them.
Use curly quotation marks and apostrophes. Do not use any other Markdown: no tables, links, code or horizontal rules.
5. The system adds the firm letterhead; do not write it. Do write the signature block the firm instructions require.
6. Output. Return the letter first, with nothing before it. Then, on its own line, write exactly {separador} and below it a short handoff note for the drafter: missing information, every placeholder you inserted, authorities to verify, and theories you considered but withheld."""



def construir_reglas(busqueda_web: bool) -> str:
    if busqueda_web:
        busqueda = "Web search is available in this request: use it to verify each authority, as the firm instructions require."
        o_buscada = ", or if you verified it with web search during this request and it is current"
    else:
        busqueda = "Web search is not available in this request, so you cannot verify authorities online."
        o_buscada = ""
    return REGLAS_DEL_SISTEMA.format(busqueda=busqueda, o_buscada=o_buscada, separador=SEPARADOR_NOTAS)


def construir_sistema(instrucciones: InstruccionesRedaccion, cartas: list[CartaEjemplo],
                      busqueda_web: bool = False) -> str:
    partes = [construir_reglas(busqueda_web),
              f"<firm_drafting_instructions>\n{instrucciones.texto}\n</firm_drafting_instructions>"]
    if cartas:
        ejemplos = "\n".join(
            f'<example_letter name="{c.nombre_archivo}">\n{c.texto}\n</example_letter>' for c in cartas
        )
        partes.append(
            "Example letters from the firm. Follow their structure, tone and format, "
            "but never copy their facts, names, amounts or citations into this case:\n" + ejemplos
        )
    return "\n\n".join(partes)


def _datos_caso(expediente) -> str:
    documentos = "\n".join(
        f'<document name="{d.nombre_archivo}">\n{d.texto_extraido}\n</document>'
        for d in expediente.documentos
    )
    notas = "\n".join(f"<note date=\"{n.fecha:%Y-%m-%d}\">\n{n.texto}\n</note>" for n in expediente.notas)
    return (
        "<case>\n"
        f"Client: {expediente.nombre_cliente}\n"
        f"Recipient company: {expediente.compania}\n"
        f"Recipient address:\n{expediente.direccion_compania}\n"
        f"Clio matter number: {expediente.asunto_clio}\n"
        f"Case description:\n{expediente.descripcion}\n"
        "</case>\n\n"
        f"<case_documents>\n{documentos}\n</case_documents>\n\n"
        f"<case_notes>\n{notas}\n</case_notes>"
    )


def construir_mensaje_primer_borrador(expediente) -> str:
    return (
        f"{_datos_caso(expediente)}\n\n"
        f"Today's date is {date.today():%B %d, %Y}. Draft the demand letter for this case."
    )


def construir_instrucciones_revision(retroalimentaciones) -> str:
    """RF007: convierte la retroalimentación en instrucciones de revisión, sin pasar por otra herramienta."""
    bloques = []
    for i, r in enumerate(retroalimentaciones, start=1):
        bloques.append(f"Feedback {i} (source: {r.origen.value}):\n{r.texto.strip()}")
    return (
        "Revise the current draft so that it addresses every point of the feedback below.\n"
        "- Keep everything that the feedback does not ask to change.\n"
        "- Feedback from the Supervisor takes priority if it conflicts with other feedback.\n"
        "- If a point asks for a fact or citation that is not in the case documents, write "
        "[MISSING: ...] instead of inventing it.\n\n" + "\n\n".join(bloques)
    )


def construir_mensaje_revision(expediente, version_base, instrucciones_revision: str) -> str:
    return (
        f"{_datos_caso(expediente)}\n\n"
        f'<current_draft version="{version_base.numero}">\n{version_base.texto}\n</current_draft>\n\n'
        f"<revision_instructions>\n{instrucciones_revision}\n</revision_instructions>\n\n"
        f"Return the complete revised letter, then {SEPARADOR_NOTAS} and the updated notes."
    )


def estimar_tokens(*textos: str) -> int:
    # Aproximación conservadora: unos 4 caracteres por token en inglés.
    return sum(len(t) for t in textos) // 4 + 1


def _verificar_tamano(solicitud: SolicitudIA) -> None:
    limite = current_app.config["LIMITE_TOKENS_ENTRADA"]
    tokens = estimar_tokens(solicitud.sistema, solicitud.mensaje)
    if tokens > limite:
        raise ErrorServicioIA(
            f"The case documents are too long for one request (about {tokens:,} tokens; "
            f"limit {limite:,}). Remove documents that aren't needed for the letter."
        )


def _requisitos(expediente):
    estados.exigir_versiones(expediente)
    instrucciones = InstruccionesRedaccion.vigentes()
    if instrucciones is None:
        raise ErrorServicioIA("There are no drafting instructions yet. A supervisor must add them first.")
    cartas = CartaEjemplo.query.filter_by(activa=True).order_by(CartaEjemplo.id).all()
    return instrucciones, cartas


def _nueva_version(expediente, texto, origen, usuario, servicio, instrucciones, **extra):
    version = VersionBorrador(
        expediente=expediente,
        numero=len(expediente.versiones) + 1,
        texto=texto,
        origen=origen,
        autor_id=usuario.id,
        modelo_ia=servicio.modelo,
        instrucciones_id=instrucciones.id,
        **extra,
    )
    db.session.add(version)
    expediente.tocar()
    return version


# ------------------------------------------------------------------ Casos de uso


def generar_primer_borrador(expediente, usuario, servicio: IServicioIA | None = None) -> VersionBorrador:
    """CU05: genera el primer borrador y lo guarda como versión 1."""
    if expediente.versiones:
        raise ErrorServicioIA("This file already has a first draft. Use feedback to revise it.")
    if not expediente.documentos and not expediente.notas:
        raise ErrorServicioIA("Add at least one document or note before generating the draft.")
    instrucciones, cartas = _requisitos(expediente)
    servicio = servicio or obtener_servicio()
    solicitud = SolicitudIA(
        tipo="primer_borrador",
        sistema=construir_sistema(instrucciones, cartas, getattr(servicio, "busqueda_web", False)),
        mensaje=construir_mensaje_primer_borrador(expediente),
        datos={
            "nombre_cliente": expediente.nombre_cliente,
            "compania": expediente.compania,
            "direccion_compania": expediente.direccion_compania,
            "asunto_clio": expediente.asunto_clio,
            "descripcion": expediente.descripcion,
            "n_documentos": len(expediente.documentos),
            "n_notas": len(expediente.notas),
        },
    )
    _verificar_tamano(solicitud)
    texto = servicio.generar(solicitud)
    version = _nueva_version(
        expediente, texto, OrigenVersion.GENERACION_IA, usuario, servicio, instrucciones
    )
    registrar(
        TipoEvento.GENERACION_IA,
        f"First draft (version 1) with instructions v{instrucciones.numero_version}.",
        expediente=expediente,
        usuario=usuario,
        modelo_ia=servicio.modelo,
    )
    return version


def generar_borrador_revisado(expediente, usuario, servicio: IServicioIA | None = None) -> VersionBorrador:
    """Fase 2 (aplazada): aplica la retroalimentación pendiente de la versión actual y crea una versión nueva."""
    base = expediente.version_actual()
    if base is None:
        raise ErrorServicioIA("Generate the first draft before revising it.")
    pendientes = base.retroalimentacion_pendiente()
    if not pendientes:
        raise ErrorServicioIA("There is no pending feedback on the current version.")
    instrucciones, cartas = _requisitos(expediente)
    servicio = servicio or obtener_servicio()
    instrucciones_revision = construir_instrucciones_revision(pendientes)
    solicitud = SolicitudIA(
        tipo="revision",
        sistema=construir_sistema(instrucciones, cartas, getattr(servicio, "busqueda_web", False)),
        mensaje=construir_mensaje_revision(expediente, base, instrucciones_revision),
        datos={"texto_base": base.texto, "puntos": [r.texto.strip() for r in pendientes]},
    )
    _verificar_tamano(solicitud)
    texto = servicio.generar(solicitud)
    version = _nueva_version(
        expediente,
        texto,
        OrigenVersion.REVISION_RETRO,
        usuario,
        servicio,
        instrucciones,
        retroalimentacion_origen_id=pendientes[-1].id,
        instrucciones_revision=instrucciones_revision,
    )
    for r in pendientes:
        r.marcar_aplicada()
    origenes = ", ".join(sorted({r.origen.value for r in pendientes}))
    registrar(
        TipoEvento.GENERACION_IA,
        f"Revised draft (version {version.numero}) from version {base.numero}; "
        f"{len(pendientes)} feedback item(s): {origenes}.",
        expediente=expediente,
        usuario=usuario,
        modelo_ia=servicio.modelo,
    )
    return version
