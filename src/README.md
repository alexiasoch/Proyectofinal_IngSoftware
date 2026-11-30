# Código fuente — LexBellaDoc v0.2

Primera entrega (29-nov-2026): 11 casos de uso operativos (CU01–CU05, CU08–CU13). El primer borrador se arma con la **biblioteca de bloques de la firma, sin IA** (B-033), solo California; CU06 y CU07 (ciclo de retroalimentación con IA) se conservan en el código para la fase 2, con su pantalla oculta en la demostración (B-036).

## Estructura real (alineada con el diagrama de componentes)

```
src/
├── lexbelladoc/
│   ├── __init__.py            create_app y comandos Flask (init-db, seed, create-user, create-template)
│   ├── autenticacion.py       CU01: login, roles, sesión de 15 min
│   ├── expedientes.py         CU02, CU03, CU04: alta, documentos, notas, lista, reabrir
│   ├── documentos.py          CU03: validación y extracción de texto (PDF/DOCX/TXT)
│   ├── armado.py              CU05 (v0.2): formulario Build first draft, confirma_ca, reclamos
│   ├── bloques_carta.py       CU05 (v0.2): biblioteca de bloques (instalador/financiera), [MISSING]/[VERIFY ON LEXIS]
│   ├── formato_carta.py       Marcado ligero, notas para la redactora, contar_placeholders (B-023)
│   ├── versiones.py           CU08, CU09: edición manual, historial y comparación
│   ├── revision.py            CU10, CU11: envío, pendientes, decidir con bloqueo B-023
│   ├── exportacion.py         CU12: DOCX con membrete de la firma
│   ├── instrucciones.py       CU13: instrucciones y cartas de ejemplo
│   ├── bitacora.py            RNF005: eventos de solo inserción
│   ├── estados.py             Ciclo de vida del expediente (Apéndice B del SRS)
│   ├── datos.py               Modelos SQLAlchemy; enums (OrigenVersion.ARMADO_PLANTILLA, TipoEvento.ARMADO_BORRADOR)
│   ├── redaccion_ia.py        IServicioIA + Claude + simulado: conservado SIN USO para la fase 2 (CU05/CU07 con IA)
│   ├── config.py / datos_prueba.py
│   ├── plantillas/membrete_lex_bellator.docx
│   ├── templates/             Interfaz Jinja (incluye armado/formulario.html y revision/revisar.html)
│   └── static/                estilos.css, app.js
├── datos_demo/                B-026: 50 casos ficticios + importar_casos
└── tests/                     45 pruebas automáticas (pytest)
```

## Reglas de revisión (CU11)

- **Bloqueo por placeholders (B-023):** el Supervisor no puede aprobar una carta si la versión enviada conserva algún placeholder `[VERIFY ON LEXIS` o `[MISSING` (sin distinguir mayúsculas). Solo se revisa el texto de la carta; la sección `=== NOTES FOR THE DRAFTER ===` se ignora.
- La pantalla de revisión muestra cuántos placeholders quedan y deshabilita **Approve**. El servidor también rechaza la aprobación (HTTP 400) con un mensaje que indica cuántos faltan.
- **Return to drafter** sigue disponible: el redactor resuelve los placeholders, edita la carta (CU08) y envía una versión nueva (CU10).

## Armado del primer borrador (CU05, v0.2)

- `Build first draft` exige confirmar que la propiedad del cliente está en **California**; la biblioteca cubre solo derecho de ese estado.
- Tipos de destinataria: instalador/vendedor y financiera/holder. Reclamos premarcados por tipo; el redactor ajusta.
- B-035 agregó los reclamos de **permisos** (§§ 7109/7110) y **garantía** (Magnuson-Moss / Song-Beverly con marca [VERIFY ON LEXIS]).
- Lo que depende del caso queda como `[MISSING: …]`; las autoridades dudosas como `[VERIFY ON LEXIS …]`; las notas para la redactora nunca se exportan.
- La versión 1 se guarda con origen `ARMADO_PLANTILLA` y evento `ARMADO_BORRADOR` en la bitácora.

## Datos de demostración (B-026)

`python -m datos_demo.importar_casos` carga los 50 casos ficticios de `datos_demo/casos_ficticios.xlsx` (sin duplicados). Nunca uses datos reales de clientes.

## Pruebas

```bash
python -m pytest -q     # 45 passed (29-nov-2026)
```

El workflow `.github/workflows/pruebas.yml` las ejecuta en cada push y PR con `IA_PROVEEDOR=simulado`.
