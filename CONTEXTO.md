# CONTEXTO DEL PROYECTO — LexBellaDoc

Léelo al empezar cada sesión. Las reglas de trabajo están en `CLAUDE.md`; aquí está el estado y las decisiones.

## Qué es

Software (aplicación web de uso interno) para redactar y revisar Demand Letters en Lex Bellator, APLC (consumer protection, sobre todo fraude en paneles solares). El software es solo para Lex Bellator. Es el proyecto final de Ingeniería de Software de un equipo de dos: Alexia Soto Ochoa (Desarrollador, Estimación, Administrador) y Karla Cerecer Vázquez (Analista, Arquitecto), y se desarrolla para la firma. Se entrega como software que se instala y funciona de punta a punta; en la primera entrega el primer borrador se arma con la biblioteca de bloques de la firma, sin IA (B-033). La especificación es el SRS en `docs/SRS/` (IEEE 830 v2.0, 13 casos de uso).

Reemplaza este flujo manual: copiar notas de Clio Grow y documentos a un proyecto de Claude, revisar en Lexis+ AI, pasar la retroalimentación por ChatGPT para armar un prompt, repetir dos o tres veces y enviar a Cristal. El sistema elimina el paso por ChatGPT y guarda todo el historial (el ciclo de retroalimentación queda para después de la primera entrega).

## Flujo del sistema en la entrega del 29 de noviembre

1. El Redactor crea un expediente y carga documentos y notas.
2. El Redactor arma el primer borrador con la biblioteca de bloques de la firma (solo California): elige a quién va dirigida la carta y qué reclamos aplican; los hechos salen de las notas; lo que depende del caso queda como `[MISSING: ...]` para completarlo.
3. El Redactor envía a revisión; el Supervisor aprueba o devuelve con comentarios.
4. Una carta aprobada se exporta a Word con el membrete de la firma.

Roles: Redactor y Supervisor. Cuentas de prueba: `drafter@lexbelladoc.test` y `supervisor@lexbelladoc.test` (la contraseña es `SEED_PASSWORD` en `src/.env`; nunca la muestres).

## Estado (29 de noviembre de 2026)

- Entregables actualizados a la v0.2 (B-037): SRS v2.1 (alcance de primera entrega, RF005 con bloques, RF011 con B-023, CU06/07 aplazados), 99 diagramas (CU05 y CU11 regenerados, CU06/07 con nota de aplazamiento, 4 vistas generales nuevas), Gantt re-planificado con hito de entrega 29-nov, COCOMO con tamaño real (3.79 KLOC entregadas, 4.70 con pruebas, desviación +14.8%), plan de pruebas mapeado a las 45 pruebas y métricas con valores reales.
- Repositorio público desde el 29-nov-2026 para la evaluación; `cerecerk-eng` (Karla) colaboradora con permiso de escritura.
- Projects board creado y enlazado al repo (B-038): <https://github.com/users/alexiasoch/projects/1>, con dailies, hito de entrega y responsabilidades por integrante.
- B-039: blueprint `render.yaml` + gunicorn para demo pública en Render (arranque idempotente: init-db, seed, datos demo). Activada y verificada el 29-nov-2026: <https://lexbelladoc.onrender.com> (login, 50 casos demo, armado, envío, bloqueo B-023 con 400 y devolución).
- B-041: SRS reescrito a v3.0 (solo versión final): 11 RF, TDCU simples con secuencias embebidas, mockups en docs/SRS/mockups/, sección 4 de construcción (backend/frontend/herramientas/decisión de bloques vs API de Claude por recomendación de la barra de abogados de California/base de datos). La API de Claude solo se menciona en 4.4 como decisión descartada.
- B-042: SRS v3.1 con las observaciones del equipo: Karla como autora en todas las versiones del historial; CU renumerados CU01–CU11 sin saltos (drawio, PNG, PDF y docs alineados; el ciclo con IA queda como FASE2_* sin numeración); columna "Justificación" sin calificativos. Los comentarios del código conservan los IDs históricos de CU.

- La entrega del 29 de noviembre incluye 11 casos de uso en `src/lexbelladoc/`: CU01 iniciar sesión, CU02 crear expediente, CU03 cargar documentos y notas, CU04 listar expedientes, CU05 armar el primer borrador con la biblioteca de bloques (sin IA), CU08 editar el borrador manualmente, CU09 comparar versiones, CU10 enviar a revisión, CU11 aprobar o devolver, CU12 exportar a Word y CU13 administrar las instrucciones de redacción.
- CU06 (registrar retroalimentación) y CU07 (borrador revisado por la IA) siguen en el código y quedan fuera de la demostración. Eliminarlos (B-031) es opcional y solo se hace después de crear la etiqueta `v0.2-completa` en `main`. No agregues tablas ni columnas sin avisar; agregar valores a las enumeraciones de `datos.py` se permite cuando un cambio lo requiere y se registra (B-033 agregó dos).
- Hay pruebas automáticas; ejecuta `python -m pytest -q` para ver el total.
- B-023: no se puede aprobar una carta que conserve `[VERIFY ON LEXIS` o `[MISSING`.
- B-026: 50 casos ficticios en `src/datos_demo/casos_ficticios.xlsx`; se cargan con `python -m datos_demo.importar_casos`.
- No se usa IA en la entrega (B-033). El armado está en `bloques_carta.py` y `armado.py` (pantalla Build first draft) y solo cubre California. El servicio de Claude y el simulado (`redaccion_ia.py`) se conservan sin cambios para después; el armador no usa las instrucciones de CU13.
- Meta inmediata: primer saque (versión 0.2) el domingo 29 de noviembre en la noche. Alcance recortado (B-025 y B-028): crear expediente, primer borrador, revisión del Supervisor y exportación a Word, con las instrucciones de Cristal cargadas, primer borrador armado con bloques y demostración; sin el ciclo de retroalimentación.

## Decisiones que no se deben revertir

- Python, Flask y plantillas Jinja. No React, Express ni CloudFront. SQLite en desarrollo, PostgreSQL en producción (pendiente). Sin pgvector por ahora.
- Toda llamada a la IA pasa por `IServicioIA` (`redaccion_ia.py`). En la entrega no se usa IA (B-033); el servicio de Claude y el simulado se conservan. No los modifiques sin que se te pida.
- Los textos legales de `bloques_carta.py` salen de cartas que la firma ya envió. No los reescribas ni los "mejores" sin que se te pida, y marca cualquier autoridad dudosa con `[VERIFY ON LEXIS — ...]`. Las cartas originales de la firma tienen datos reales de clientes: nunca las copies al repositorio.
- La carta se escribe con un marcado ligero (`formato_carta.py`): `## ` sección, `### ` subsección, `**negritas**`, `*cursivas*`, `> ` cita, `- ` viñeta, `1. ` lista, `^ ` línea centrada. Debajo de `=== NOTES FOR THE DRAFTER ===` van notas para la redactora que se muestran en pantalla y nunca se exportan.
- Placeholders: `[MISSING: ...]` para datos que solo el cliente puede dar y `[VERIFY ON LEXIS ...]` para autoridades sin verificar.
- El membrete es `src/lexbelladoc/plantillas/membrete_lex_bellator.docx`; la exportación usa Gotham 11.
- Los cambios de estado de un expediente pasan siempre por `estados.aplicar`. `VersionBorrador` y `RegistroBitacora` son de solo inserción.

## Lo que sigue, en orden

1. Probar el armador con dos casos ficticios de California: abrir el expediente, Build first draft, completar los marcadores con Edit, enviar a revisión, aprobar y exportar a Word.
2. Pedir al abogado que revise la biblioteca de bloques y confirme las autoridades en Lexis.
3. Preparar el guion de demostración.

Aplazado a propósito: IA real, ciclo de retroalimentación (B-031), Arizona y Texas, más reclamos en la biblioteca (faltan crédito fiscal, cargo oculto del dealer fee y gravamen inexigible), datos de intake, etiquetas en cartas de ejemplo y migraciones.

## Cómo trabajamos

- Primero un plan sin código; después la prueba; después la implementación. Cambios pequeños y una rama por cambio (`b-027-nombre-corto`).
- Después de cambiar código: `python -m pytest -q` y muestra el resultado.
- Los commits empiezan con el ID de la bitácora (B-033 es el armador de bloques; B-035 agregó los reclamos de permisos y garantía; B-037 fue la actualización de entregables a v0.2; el siguiente identificador libre es **B-038**).
- La bitácora de cambios vive en un documento aparte de Alexia. Al terminar cada cambio, entrega un resumen: qué cambió, por qué y qué documentos habrá que actualizar (SRS, diagramas, plan de pruebas, COCOMO, Gantt).
- No modifiques `docs/` ni `diagramas/` durante cambios de código: se actualizan al final, a partir de la bitácora (la actualización final a v0.2 se hizo el 29-nov-2026 en B-037).
- Datos ficticios únicamente. Nunca leas ni muestres `.env`.

## Para correr el proyecto

Desde `src/`, con el entorno virtual activado (`source .venv/bin/activate`):

    python -m pytest -q
    python -m flask --app lexbelladoc run --debug --port 5001
