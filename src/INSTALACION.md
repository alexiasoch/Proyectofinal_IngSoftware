# LexBellaDoc — versión 0.2 (primera entrega, 29-nov-2026)

Sistema web de redacción y revisión de Demand Letters para Lex Bellator, APLC (y Carbon Law Group como cliente del proyecto).
En esta entrega el primer borrador se arma con la **biblioteca de bloques de la firma, sin IA** (B-033), solo California. El ciclo de retroalimentación con IA (CU06–CU07) queda para la fase 2; su código se conserva con el servicio simulado.

> Los textos que arma el sistema son propuestas: el contenido jurídico, las citas y la decisión de enviar cada carta son responsabilidad de los abogados de la firma.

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
flask --app lexbelladoc seed       # cuentas de prueba e instrucciones ficticias
flask --app lexbelladoc run --debug
```

Abre http://127.0.0.1:5000 y entra con `drafter@lexbelladoc.test` o `supervisor@lexbelladoc.test`
(la contraseña es tu `SEED_PASSWORD`). Para crear cuentas reales: `flask --app lexbelladoc create-user`.

Datos de demostración (B-026, opcionales pero recomendados para la demo):

```bash
python -m datos_demo.importar_casos   # 50 casos ficticios de California, sin duplicados
```

Pruebas automatizadas:

```bash
python -m pytest -q               # 45 passed
```

## Flujo de la demostración (v0.2)

1. El Redactor crea un expediente (CU02) y carga documentos y notas (CU03), o usa un caso ficticio importado.
2. **Build first draft** (CU05): elige destinataria (instalador o financiera), ajusta los reclamos premarcados, completa los campos del caso y **confirma que la propiedad está en California**. El sistema arma la carta con los bloques de la firma; lo que falta queda `[MISSING: …]` y lo dudoso `[VERIFY ON LEXIS …]`.
3. El Redactor completa los marcadores con **Edit** (CU08) y envía a revisión (CU10).
4. El Supervisor revisa (CU11): si quedan placeholders, **Approve está deshabilitado y el servidor lo rechaza (B-023)**; puede devolver con comentarios. Sin placeholders, aprueba.
5. La carta aprobada se exporta a Word con el membrete de la firma (CU12).

## IA simulada y API de Claude (fase 2, conservada sin uso en la entrega)

Por defecto `IA_PROVEEDOR=simulado`: los borradores de la fase 2 son de muestra y **ningún dato sale del sistema**. El armador de la v0.2 no usa IA en ningún caso.

Para usar Claude en la fase 2, cambia en `.env` a `IA_PROVEEDOR=claude` y agrega `ANTHROPIC_API_KEY`. Hazlo solo con:

1. la autorización escrita de la firma para enviar información de casos al servicio de IA (supuesto de la sección 2.5 del SRS);
2. una clave de la cuenta de la firma;
3. la confirmación de un abogado de que los términos del servicio cumplen RNF004 (sin entrenamiento con los datos de la firma).

El modelo se configura con `CLAUDE_MODEL` y se registra en cada versión y en la bitácora (RNF005).

**Nota sobre RNF003:** en la v0.2 el armado es local e inmediato. En la fase 2, una carta completa (4,000–6,000 palabras) con verificación web puede tardar varios minutos; el tiempo límite del servicio es de 600 s. La meta de ≤ 120 s del SRS aplica a la fase 2 y conviene revalidarla o pasar la generación a segundo plano.

## Estructura

Ver `README.md` de este directorio: paquete `lexbelladoc/` con los módulos por caso de uso, `armado.py` + `bloques_carta.py` + `formato_carta.py` para la v0.2, `redaccion_ia.py` conservado para la fase 2, `datos_demo/` y `tests/`.

## Membrete y formato de las cartas (RNF006)

La exportación usa la plantilla `lexbelladoc/plantillas/membrete_lex_bellator.docx`, creada a partir de una carta real de la firma: conserva el encabezado con el logotipo, los márgenes y el pie, y elimina todo el cuerpo y la imagen de firma. Gotham 11, cuerpo justificado, encabezados en negritas, citas con sangría en cursiva y listas con sangría francesa.

El marcado ligero (`formato_carta.py`): `## ` sección, `### ` subsección, `**negritas**`, `*cursivas*`, `> ` cita, `- ` viñeta, `1. ` lista, `^ ` línea centrada. Debajo de `=== NOTES FOR THE DRAFTER ===` van notas para la redactora que se muestran en pantalla y **nunca se exportan**.

Para otro membrete (por ejemplo, Carbon Law Group):

```bash
python -m flask --app lexbelladoc create-template carta_de_la_firma.docx plantillas/membrete_clg.docx
```

Abre el resultado en Word para confirmar que no quedó información de clientes y pon su ruta en `PLANTILLA_CARTA`.

## Despliegue público (Render, demo de la entrega)

El repo incluye `render.yaml` (blueprint). En render.com: **New → Blueprint**, conecta
`alexiasoch/Proyectofinal_IngSoftware` y Render crea el servicio `lexbelladoc`. Al aplicar,
pide el valor de `SEED_PASSWORD` (no se guarda en el repo); elige una contraseña de demo y
compártela con quien evalúe. `SECRET_KEY` se genera sola.

El arranque ejecuta `init-db`, `seed` y el importador de casos ficticios en cada despliegue
(el disco del plan free es efímero), y sirve la app con Gunicorn detrás del HTTPS de Render.
Cuentas: `drafter@lexbelladoc.test` y `supervisor@lexbelladoc.test` con ese `SEED_PASSWORD`.

Notas del plan free: el servicio se duerme tras ~15 min sin uso (la primera apertura tarda
~1 min) y los archivos subidos no persisten entre reinicios; para producción real usa
PostgreSQL y almacenamiento persistente (abajo).

## Pendiente antes de producción

- **Base de datos:** PostgreSQL con TLS (`DATABASE_URL`) y migraciones con Flask-Migrate en lugar de `init-db`.
- **Inmutabilidad en la base de datos:** revocar `UPDATE` y `DELETE` sobre `version_borrador` y `registro_bitacora` al usuario de la aplicación, para que RNF005 no dependa solo del código.
- **Servidor:** Gunicorn detrás de HTTPS; `--timeout` acorde al tiempo de generación de la fase 2.
- **Archivos:** almacenamiento cifrado en lugar de la carpeta `instance/archivos`.
- **Seguridad:** límite de intentos de inicio de sesión y, de preferencia, inicio de sesión con Google Workspace y MFA.
- **Fase 2:** ciclo de retroalimentación (CU06–CU07), más reclamos (crédito fiscal, dealer fee, gravamen inexigible) y estados (Arizona, Texas).
- **Prueba de usabilidad** con la firma (RNF002) y apertura de cartas exportadas en Word (RNF006).

## Datos de clientes

No cargues documentos reales de clientes en esta versión. Usa los casos ficticios de `datos_demo/` o los casos anonimizados que la firma se comprometió a entregar (sección 1.2 del SRS). El uso con datos reales requiere la revisión y autorización de un abogado supervisor.
