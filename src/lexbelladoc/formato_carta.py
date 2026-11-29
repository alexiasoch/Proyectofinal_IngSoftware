"""Marcado ligero de las cartas.

El modelo escribe la carta con un marcado mínimo que este módulo convierte en
bloques; la exportación DOCX y la vista web usan los mismos bloques, así que la
carta se ve igual en pantalla y en Word.

Marcado admitido (una línea en blanco separa bloques):
    ^ texto              línea centrada
    ## I. TÍTULO         encabezado de sección
    ### A. Subtítulo     encabezado de subsección
    > texto              cita textual con sangría (una línea por renglón)
    - texto              viñeta (una por línea)
    1. texto             lista numerada (una por línea)
    **negritas** y *cursivas* dentro del texto
Un bloque de varias líneas sin marcado (dirección, firma) conserva sus saltos.
"""
import html
import re
from dataclasses import dataclass, field

SEPARADOR_NOTAS = "=== NOTES FOR THE DRAFTER ==="

_NUMERADA = re.compile(r"^(\d+)\.\s+(.*)$")
_INLINE = re.compile(r"(\*\*.+?\*\*|(?<!\*)\*(?!\s)[^*\n]+?(?<!\s)\*(?!\*))")


@dataclass
class Bloque:
    tipo: str  # parrafo, lineas, centrado, seccion, subseccion, cita, vinetas, numerada
    lineas: list = field(default_factory=list)
    marcas: list = field(default_factory=list)  # para listas: "•" o "1."


def separar_notas(texto: str):
    """Devuelve (carta, notas). Las notas nunca se exportan."""
    if SEPARADOR_NOTAS in texto:
        carta, notas = texto.split(SEPARADOR_NOTAS, 1)
        return carta.strip(), notas.strip()
    return texto.strip(), ""


_PLACEHOLDER = re.compile(r"\[\s*(VERIFY ON LEXIS|MISSING)", re.IGNORECASE)


def contar_placeholders(texto: str) -> dict[str, int]:
    """Cuenta los placeholders sin resolver en el cuerpo de la carta (B-023, CU11).

    Solo revisa la carta: las notas para el redactor mencionan los placeholders
    a propósito y no se exportan. No distingue mayúsculas de minúsculas.
    """
    carta, _ = separar_notas(texto)
    conteo = {"VERIFY ON LEXIS": 0, "MISSING": 0}
    for coincidencia in _PLACEHOLDER.finditer(carta):
        conteo[coincidencia.group(1).upper()] += 1
    return conteo


def bloques(texto: str) -> list[Bloque]:
    resultado = []
    for crudo in re.split(r"\n\s*\n", texto.replace("\r\n", "\n").strip()):
        lineas = [l.rstrip() for l in crudo.split("\n") if l.strip()]
        if not lineas:
            continue
        if all(l.startswith("- ") for l in lineas):
            resultado.append(Bloque("vinetas", [l[2:].strip() for l in lineas], ["•"] * len(lineas)))
        elif all(_NUMERADA.match(l) for l in lineas):
            partes = [_NUMERADA.match(l) for l in lineas]
            resultado.append(Bloque("numerada", [p.group(2) for p in partes], [p.group(1) + "." for p in partes]))
        elif all(l.startswith(">") for l in lineas):
            resultado.append(Bloque("cita", [l.lstrip(">").strip() for l in lineas]))
        elif all(l.startswith("^ ") for l in lineas):
            for l in lineas:
                resultado.append(Bloque("centrado", [l[2:].strip()]))
        elif len(lineas) == 1 and lineas[0].startswith("### "):
            resultado.append(Bloque("subseccion", [lineas[0][4:].strip()]))
        elif len(lineas) == 1 and lineas[0].startswith("## "):
            resultado.append(Bloque("seccion", [lineas[0][3:].strip()]))
        elif len(lineas) == 1:
            resultado.append(Bloque("parrafo", lineas))
        else:
            resultado.append(Bloque("lineas", lineas))
    return resultado


def fragmentos(texto: str):
    """Divide una línea en (texto, negrita, cursiva)."""
    salida = []
    for parte in _INLINE.split(texto):
        if not parte:
            continue
        if parte.startswith("**") and parte.endswith("**") and len(parte) > 4:
            salida.append((parte[2:-2], True, False))
        elif parte.startswith("*") and parte.endswith("*") and len(parte) > 2:
            salida.append((parte[1:-1], False, True))
        else:
            salida.append((parte, False, False))
    return salida


# ----------------------------------------------------------------- HTML (vista web)


def _linea_html(texto: str) -> str:
    piezas = []
    for t, negrita, cursiva in fragmentos(texto):
        t = html.escape(t)
        if negrita:
            t = f"<strong>{t}</strong>"
        if cursiva:
            t = f"<em>{t}</em>"
        piezas.append(t)
    return "".join(piezas)


def a_html(texto: str) -> str:
    partes = []
    for b in bloques(texto):
        if b.tipo == "seccion":
            partes.append(f'<h3 class="c-seccion">{_linea_html(b.lineas[0])}</h3>')
        elif b.tipo == "subseccion":
            partes.append(f'<h4 class="c-subseccion">{_linea_html(b.lineas[0])}</h4>')
        elif b.tipo == "centrado":
            partes.append(f'<p class="c-centrado">{_linea_html(b.lineas[0])}</p>')
        elif b.tipo == "cita":
            partes.append(f'<blockquote class="c-cita">{"<br>".join(_linea_html(l) for l in b.lineas)}</blockquote>')
        elif b.tipo in ("vinetas", "numerada"):
            items = "".join(
                f'<li><span class="c-marca">{html.escape(m)}</span>{_linea_html(l)}</li>'
                for m, l in zip(b.marcas, b.lineas)
            )
            partes.append(f'<ul class="c-lista">{items}</ul>')
        elif b.tipo == "lineas":
            partes.append(f'<p class="c-lineas">{"<br>".join(_linea_html(l) for l in b.lineas)}</p>')
        else:
            partes.append(f'<p class="c-parrafo">{_linea_html(b.lineas[0])}</p>')
    return "\n".join(partes)
