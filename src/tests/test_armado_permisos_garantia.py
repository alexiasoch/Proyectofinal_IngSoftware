"""Bloques de permisos y garantía para la carta al instalador."""
from lexbelladoc.bloques_carta import TIPOS, armar_carta
from lexbelladoc.datos import Expediente, NotaCaso, db
from lexbelladoc.formato_carta import SEPARADOR_NOTAS


def _expediente():
    e = Expediente(nombre_cliente="Ana Ejemplo", compania="Sol Ficticio, Inc.", direccion_compania="1 Calle Falsa\nCiudad, CA 90000",
                   asunto_clio="DEMO-901", descripcion="Installation problems.", creado_por_id=1)
    db.session.add(e)
    db.session.flush()
    db.session.add(NotaCaso(expediente_id=e.id, texto="The system was installed in April 2026 and the permit was never finaled.", autor_id=1))
    db.session.commit()
    return e


def test_los_dos_reclamos_existen_solo_para_el_instalador():
    instalador = {r.clave for r in TIPOS["instalador"]["reclamos"]}
    financiera = {r.clave for r in TIPOS["financiera"]["reclamos"]}
    assert {"permisos", "garantia"} <= instalador
    assert not ({"permisos", "garantia"} & financiera)


def test_carta_con_permisos_y_garantia(app):
    with app.app_context():
        texto = armar_carta(_expediente(), {"tipo": "instalador", "reclamos": ["permisos", "garantia"]})
    carta, notas = texto.split(SEPARADOR_NOTAS)
    assert "### A. Permitting and Defective or Incomplete Installation" in carta
    assert "### B. Federal and State Warranty Act Violations" in carta
    assert "Business and Professions Code § 7110" in carta and "§ 7109(a)" in carta
    assert "15 U.S.C. § 2310(d)(1)–(2)" in carta and "“bring suit for damages and other legal and equitable relief,”" in carta
    assert "[VERIFY ON LEXIS" in carta and "Song-Beverly" in carta  # la aplicabilidad no se afirma sin confirmar
    assert "licensing-discipline provisions" in notas and "Confirm on Lexis whether the Song-Beverly" in notas
    assert "Business and Professions Code §§ 7109 and 7110" in carta.split("## VII.")[1]  # en la reserva de derechos
    assert "{" not in carta and ".." not in carta
