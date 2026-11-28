# LexBellaDoc — versión 0.1

Sistema web de redacción y revisión de Demand Letters para Carbon Law Group y Lex Bellator.
Implementa los 13 casos de uso del SRS (IEEE 830, v2.0) con Python, Flask y SQLAlchemy.

> Borrador de trabajo. Los textos que genera la IA son propuestas: el contenido jurídico,
> las citas y la decisión de enviar cada carta son responsabilidad de los abogados de la firma.

## Puesta en marcha (unos 10 minutos)

Requisitos: Python 3.12 o superior.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env               # Windows: copy .env.example .env
```

Edita `.env`: pon una `SECRET_KEY` propia y una `SEED_PASSWORD` para las cuentas de prueba. Después:

```bash
flask --app lexbelladoc init-db
flask --app lexbelladoc seed       # cuentas de prueba, instrucciones y una carta de ejemplo ficticias
flask --app lexbelladoc run --debug
```

Abre http://127.0.0.1:5000 y entra con `drafter@lexbelladoc.test` o `supervisor@lexbelladoc.test`
(la contraseña es tu `SEED_PASSWORD`). Para crear cuentas reales: `flask --app lexbelladoc create-user`.

Pruebas automatizadas:

```bash
python -m pytest -q
```

## IA simulada y API de Claude

Por defecto `IA_PROVEEDOR=simulado`: los borradores son de muestra y **ningún dato sale del sistema**.
Así se prueba todo el flujo sin costo y sin enviar información de clientes.

Para usar Claude, cambia en `.env` a `IA_PROVEEDOR=claude` y agrega `ANTHROPIC_API_KEY`. Hazlo solo con:

1. la autorización escrita de la firma para enviar información de casos al servicio de IA (supuesto de la sección 2.5 del SRS);
2. una clave de la cuenta de la firma;
3. la confirmación de un abogado de que los términos del servicio cumplen RNF004 (sin entrenamiento con los datos de la firma).

El modelo se configura con `CLAUDE_MODEL` y se registra en cada versión y en la bitácora (RNF005).

## Estructura (diagrama de componentes, Figura 4 del SRS)

| Archivo | Componente | Casos de uso |
|---|---|---|
| `lexbelladoc/autenticacion.py` | Módulo de autenticación | CU01 |
| `lexbelladoc/expedientes.py` | Módulo de expedientes | CU02, CU03, CU04, inicio de CU05 |
| `lexbelladoc/documentos.py` | Módulo de documentos | CU03 |
| `lexbelladoc/redaccion_ia.py` | Módulo de redacción con IA (`IServicioIA`) | CU05, CU07 |
| `lexbelladoc/versiones.py` | Módulo de versiones | CU06, CU07, CU08, CU09 |
| `lexbelladoc/revision.py` | Módulo de revisión y aprobación | CU10, CU11 |
| `lexbelladoc/exportacion.py` | Módulo de exportación DOCX | CU12 |
| `lexbelladoc/instrucciones.py` | Módulo de instrucciones | CU13 |
| `lexbelladoc/bitacora.py` | Módulo de bitácora | RNF005 |
| `lexbelladoc/datos.py` | Capa de acceso a datos (modelo de dominio, Figura 3) | Todos |
| `lexbelladoc/estados.py` | Ciclo de vida del expediente (Apéndice B) | CU10, CU11 |
| `lexbelladoc/templates/` | Interfaz web (sección 2.6) | Todos |
| `tests/` | Pruebas: flujo completo, reglas y pantallas | Todos |

## Cómo responde a los requerimientos no funcionales

| RNF | En la v0.1 |
|---|---|
| RNF001 Disponibilidad | Depende del hosting; pendiente de despliegue. |
| RNF002 Usabilidad | Pegar la retroalimentación y pulsar **Generate revised draft**: dos acciones por ciclo. |
| RNF003 Rendimiento | Indicador de progreso y control del tamaño del expediente; el tiempo límite es de 600 s (ver nota). |
| RNF004 Confidencialidad | Contraseñas con hash y sal, sesión de 15 min, CSRF, permisos por rol, mensaje de error genérico. HTTPS lo da el servidor en producción (`SESSION_COOKIE_SECURE=true`). |
| RNF005 Trazabilidad | Versiones y bitácora de solo inserción (la aplicación rechaza cambios); modelo de IA registrado. |
| RNF006 Compatibilidad | DOCX con el membrete y el formato de las cartas reales de Lex Bellator. |

## Membrete y formato de las cartas (RNF006)

La exportación usa la plantilla `lexbelladoc/plantillas/membrete_lex_bellator.docx`, creada a partir de una carta real
de la firma: conserva el encabezado con el logotipo, los márgenes y el pie, y elimina todo el cuerpo y la imagen de firma.
El texto se escribe con el formato de las cartas de Lex Bellator: Gotham 11, cuerpo justificado, encabezados en negritas,
citas con sangría en cursiva y listas con sangría francesa.

El modelo escribe la carta con un marcado ligero que la vista web y la exportación entienden:
`## ` sección, `### ` subsección, `**negritas**`, `*cursivas*`, `> ` cita, `- ` viñeta, `1. ` lista numerada, `^ ` línea centrada.
Debajo de la línea `=== NOTES FOR THE DRAFTER ===` el modelo deja notas para la redactora (datos faltantes, autoridades por
verificar). Las notas se muestran en pantalla y **nunca se exportan**.

Para otro membrete (por ejemplo, Carbon Law Group):

```bash
python -m flask --app lexbelladoc create-template carta_de_la_firma.docx plantillas/membrete_clg.docx
```

Abre el resultado en Word para confirmar que no quedó información de clientes y pon su ruta en `PLANTILLA_CARTA`.

## Instrucciones de redacción de la firma

Las reglas propias del sistema (`REGLAS_DEL_SISTEMA` en `redaccion_ia.py`) adaptan las instrucciones del proyecto de Claude
de la firma a este flujo: el modelo no puede hacer preguntas antes de redactar, así que aplica las estrategias de información
parcial de la firma, marca con `[MISSING: ...]` los datos que solo la clienta puede dar y con
**[VERIFY ON LEXIS — not verified in LexBellaDoc: ...]** toda autoridad que no pudo verificar. El texto completo de las
instrucciones de la firma se pega en la pantalla Drafting instructions.

Con `IA_BUSQUEDA_WEB=true`, el modelo puede verificar leyes y casos en la web durante la generación, como piden las
instrucciones de la firma. Aumenta el tiempo y el costo de cada carta.

**Nota sobre RNF003:** una carta completa (4,000–6,000 palabras), y más con verificación web, tarda varios minutos, no 120 s.
Por eso el tiempo límite es de 600 s. Conviene actualizar RNF003 en el SRS o pasar la generación a segundo plano.

## Supuestos de esta versión

- La fecha del nombre del archivo exportado es la fecha de exportación.
- Las instrucciones de revisión (RF007) se construyen con una plantilla fija, sin una segunda llamada a la IA; quedan guardadas en cada versión revisada.
- Solo el rol Redactor crea expedientes y versiones, y solo el Supervisor aprueba, administra instrucciones y consulta la bitácora, según las TDCU.
- Ambos roles pueden reabrir una carta aprobada; vuelve a Drafting y necesita otra aprobación.
- Se registran en la bitácora eventos adicionales a los que exige RNF005 (alta de expediente, documentos, edición, envío a revisión, reapertura).

## Pendiente antes de producción

- **Base de datos:** PostgreSQL con TLS (`DATABASE_URL`) y migraciones con Flask-Migrate en lugar de `init-db`.
- **Inmutabilidad en la base de datos:** revocar `UPDATE` y `DELETE` sobre `version_borrador` y `registro_bitacora` al usuario de la aplicación, para que RNF005 no dependa solo del código.
- **Servidor:** Gunicorn con `--timeout 660` (la generación puede tardar varios minutos) detrás de HTTPS.
- **Archivos:** almacenamiento cifrado en lugar de la carpeta `instance/archivos`.
- **Seguridad:** límite de intentos de inicio de sesión y, de preferencia, inicio de sesión con Google Workspace y MFA.
- **Generación en segundo plano** si los tiempos reales se acercan a 120 s.
- **Prueba de usabilidad** con la firma (RNF002) y pruebas con los casos anonimizados que entregue la firma.

## Datos de clientes

No cargues documentos reales de clientes en esta versión. Usa los casos anonimizados que la firma se comprometió
a entregar (sección 1.2 del SRS). El uso con datos reales requiere la revisión y autorización de un abogado supervisor.
