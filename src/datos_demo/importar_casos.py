"""Importa casos desde un Excel a la base de datos de LexBellaDoc.

Uso, desde src/ y con el entorno virtual activado:
    python -m datos_demo.importar_casos [archivo.xlsx]

Sin argumento usa datos_demo/casos_ficticios.xlsx. Cada fila crea un expediente (a nombre
del primer usuario Redactor) con la narrativa como nota del caso. Los expedientes cuyo
número ya existe se omiten, así que se puede repetir sin duplicar.
"""
import sys
import unicodedata
from pathlib import Path

from openpyxl import load_workbook

RUTA_POR_DEFECTO = Path(__file__).with_name("casos_ficticios.xlsx")
CAMPOS = {  # encabezado (sin acentos, en minúsculas) -> campo
    "expediente": "numero", "cliente": "cliente", "narrativa": "narrativa",
    "compania": "compania", "direccion": "direccion",
}


class ArchivoInvalido(Exception):
    pass


def _clave(texto) -> str:
    plano = unicodedata.normalize("NFKD", str(texto or "")).encode("ascii", "ignore").decode()
    return plano.strip().lower()


def leer_casos(ruta) -> list[dict]:
    libro = load_workbook(ruta, read_only=True, data_only=True)
    hoja = libro["Casos"] if "Casos" in libro.sheetnames else libro.worksheets[0]
    filas = list(hoja.iter_rows(values_only=True))
    if not filas:
        raise ArchivoInvalido("The file is empty.")
    columnas = {}
    for indice, encabezado in enumerate(filas[0]):
        for prefijo, campo in CAMPOS.items():
            if _clave(encabezado).startswith(prefijo) and campo not in columnas:
                columnas[campo] = indice
    faltan = [c for c in CAMPOS.values() if c not in columnas]
    if faltan:
        raise ArchivoInvalido("Missing columns: " + ", ".join(faltan))
    casos = []
    for numero_fila, fila in enumerate(filas[1:], start=2):
        caso = {campo: str(fila[i]).strip() if fila[i] is not None else "" for campo, i in columnas.items()}
        if not any(caso.values()):
            continue
        vacios = [campo for campo, valor in caso.items() if not valor]
        if vacios:
            raise ArchivoInvalido(f"Row {numero_fila} is missing: {', '.join(vacios)}.")
        casos.append(caso)
    return casos


def _resumen(narrativa: str, limite: int = 300) -> str:
    """Resumen para el campo de descripción: el inicio del primer párrafo, cortado en una palabra."""
    primero = narrativa.strip().split("\n\n", 1)[0].replace("\n", " ")
    if len(primero) <= limite:
        return primero
    return primero[:limite].rsplit(" ", 1)[0].rstrip(",;:") + "…"


def importar(ruta=RUTA_POR_DEFECTO):
    """Crea los expedientes que falten. Requiere un contexto de aplicación activo."""
    from lexbelladoc.bitacora import registrar
    from lexbelladoc.datos import Expediente, NotaCaso, Rol, TipoEvento, Usuario, db

    redactor = Usuario.query.filter_by(rol=Rol.REDACTOR, activo=True).order_by(Usuario.id).first()
    if redactor is None:
        raise ArchivoInvalido("There is no drafter account yet. Run: python -m flask --app lexbelladoc seed")
    creados = omitidos = 0
    for caso in leer_casos(ruta):
        if Expediente.query.filter_by(asunto_clio=caso["numero"]).first():
            omitidos += 1
            continue
        expediente = Expediente(
            nombre_cliente=caso["cliente"], compania=caso["compania"], direccion_compania=caso["direccion"],
            asunto_clio=caso["numero"], descripcion=_resumen(caso["narrativa"]), creado_por_id=redactor.id,
        )
        db.session.add(expediente)
        db.session.flush()
        db.session.add(NotaCaso(expediente_id=expediente.id, texto=caso["narrativa"], autor_id=redactor.id))
        registrar(TipoEvento.CREACION_EXPEDIENTE, "Imported from demo spreadsheet.", expediente=expediente, usuario=redactor)
        creados += 1
    db.session.commit()
    return creados, omitidos


def main(argumentos=None):
    argumentos = sys.argv[1:] if argumentos is None else argumentos
    ruta = Path(argumentos[0]) if argumentos else RUTA_POR_DEFECTO
    from lexbelladoc import create_app
    from lexbelladoc.datos import db

    app = create_app()
    with app.app_context():
        db.create_all()
        try:
            creados, omitidos = importar(ruta)
        except ArchivoInvalido as error:
            sys.exit(f"Could not import: {error}")
    print(f"Done. {creados} case(s) created, {omitidos} already existed.")


if __name__ == "__main__":
    main()
