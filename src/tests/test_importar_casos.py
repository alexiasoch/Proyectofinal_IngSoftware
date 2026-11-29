"""Casos ficticios de demostración: el Excel está completo y se importa sin duplicar."""
from pathlib import Path

import pytest
from openpyxl import Workbook, load_workbook

from datos_demo.importar_casos import ArchivoInvalido, importar, leer_casos
from lexbelladoc.datos import Expediente, NotaCaso, RegistroBitacora, TipoEvento

EXCEL = Path(__file__).resolve().parents[1] / "datos_demo" / "casos_ficticios.xlsx"


def test_excel_ficticio_completo():
    casos = leer_casos(EXCEL)
    assert len(casos) == 50
    assert len({c["numero"] for c in casos}) == 50
    assert all(c["numero"].startswith("DEMO-") for c in casos)
    assert all(len(c["narrativa"]) > 400 for c in casos)
    assert all(c["compania"] and c["direccion"] for c in casos)


def test_importar_crea_expedientes_con_nota_y_no_duplica(app):
    assert importar(EXCEL) == (50, 0)
    assert Expediente.query.count() == 50
    assert NotaCaso.query.count() == 50
    assert all(60 < len(e.descripcion) <= 301 for e in Expediente.query.all())
    assert RegistroBitacora.query.filter_by(tipo_evento=TipoEvento.CREACION_EXPEDIENTE).count() == 50
    assert importar(EXCEL) == (0, 50)  # repetir no duplica
    assert Expediente.query.count() == 50


def test_importar_rechaza_archivo_incompleto(app, tmp_path):
    libro = Workbook()
    libro.active.title = "Casos"
    libro.active.append(["Expediente", "Cliente", "Narrativa de los hechos", "Compañía demandada", "Dirección de la compañía"])
    libro.active.append(["DEMO-900-Prueba", "Ana Prueba", "", "Empresa Ficticia, Inc.", "1 Calle Falsa"])
    ruta = tmp_path / "malo.xlsx"
    libro.save(ruta)
    with pytest.raises(ArchivoInvalido, match="Row 2 is missing"):
        leer_casos(ruta)
    libro2 = Workbook()
    libro2.active.append(["Solo", "Dos"])
    ruta2 = tmp_path / "columnas.xlsx"
    libro2.save(ruta2)
    with pytest.raises(ArchivoInvalido, match="Missing columns"):
        leer_casos(ruta2)
