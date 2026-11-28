# LexBellaDoc — instrucciones para Claude Code

Sistema web interno de Lex Bellator, APLC / Carbon Law Group para redactar y revisar
Demand Letters con IA. La especificación es el SRS (IEEE 830, v2.0) de LexBellaDoc,
en `docs/SRS/`; cualquier cambio debe poder ligarse a un RF, RNF o caso de uso (CU01–CU13).

## Disposición del repositorio

- `src/` contiene todo el código de la aplicación. **Ejecuta todos los comandos desde `src/`.**
- `docs/` y `diagramas/` son la documentación del proyecto (SRS, UML, COCOMO, Gantt, pruebas).
  No los modifiques salvo que te lo pida; se actualizan al final a partir de la bitácora de cambios.
- `.github/workflows/` contiene las pruebas automáticas.

## Antes de cambiar código

1. Explica tu plan en pasos y espera mi confirmación. No escribas código antes.
2. Haz cambios pequeños: un caso de uso o una mejora por sesión.
3. Escribe o actualiza primero la prueba en `tests/`, después la implementación.
4. Al terminar, ejecuta `python -m pytest -q` y muéstrame el resultado.
5. Sugiere un mensaje de commit que empiece con el ID de la bitácora que te indique (por ejemplo, `B-019: ...`).

## Stack y comandos

- Python 3.12, Flask, Flask-SQLAlchemy, Flask-Login, Flask-WTF, Jinja2, python-docx, pypdf, SDK de Anthropic.
- Desarrollo con SQLite; producción con PostgreSQL (pendiente).
- Ejecutar: `python -m flask --app lexbelladoc run --debug --port 5001`
  (siempre `python -m flask`, no `flask`; el puerto 5000 lo ocupa AirPlay en macOS).
- Pruebas: `python -m pytest -q`

## Estructura de `src/` (un archivo por componente del diagrama de componentes)

- `datos.py` modelo de dominio y capa de datos · `estados.py` ciclo de vida del expediente (Apéndice B)
- `autenticacion.py` CU01 · `expedientes.py` CU02–CU05 · `documentos.py` CU03
- `redaccion_ia.py` CU05 y CU07, interfaz `IServicioIA`, servicio de Claude y simulado, `REGLAS_DEL_SISTEMA`
- `versiones.py` CU06–CU09 · `revision.py` CU10–CU11 · `exportacion.py` CU12 · `instrucciones.py` CU13
- `bitacora.py` RNF005 · `formato_carta.py` marcado de la carta (vista web y Word)
- `lexbelladoc/plantillas/` membrete DOCX · `lexbelladoc/templates/` pantallas · `tests/` pruebas
  (rutas relativas a `src/`; los módulos están en `src/lexbelladoc/`)

## Reglas que no se rompen

- **Datos de clientes:** nunca uses, copies ni inventes datos reales de clientes en código, pruebas o ejemplos. Solo datos ficticios.
- **Secretos:** nunca leas, muestres ni modifiques `.env`. Nunca pongas claves en el código.
- **Inmutabilidad (RNF005):** `VersionBorrador` y `RegistroBitacora` son de solo inserción. Nunca agregues rutas o código que los modifiquen o borren.
- **Estados:** todo cambio de estado de un expediente pasa por `estados.aplicar`. Ninguna pantalla cambia `expediente.estado` directamente.
- **Bitácora:** toda acción que el SRS pide registrar llama a `bitacora.registrar` antes del `commit`, en la misma transacción.
- **Permisos:** toda ruta nueva lleva `@login_required` y, si corresponde, `@rol_requerido(...)`.
- **IA:** el código nunca llama a la API directamente; todo pasa por `IServicioIA`. Las pruebas usan el servicio simulado.
- **Modelo de datos:** si un cambio requiere columnas o tablas nuevas, dímelo antes; se hace con migraciones.

## Convenciones

- Identificadores, comentarios y docstrings en español; la interfaz y los mensajes al usuario en inglés.
- En los textos de la interfaz, comillas y apóstrofos tipográficos (“ ” ’).
- Mensajes de error que digan qué pasó y cómo corregirlo.
- Si cambias el comportamiento visible, actualiza el `README.md`.
