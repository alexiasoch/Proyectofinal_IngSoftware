# Código fuente

La implementación inicia en la iteración 1 del plan (14 de diciembre de 2026). Estructura prevista, alineada con el diagrama de componentes:

```
src/
├── app.py                  Aplicación Flask
├── auth/                   Módulo de autenticación (CU01)
├── expedientes/            Módulo de expedientes (CU02, CU04)
├── documentos/             Módulo de documentos y extracción de texto (CU03)
├── redaccion/              Módulo de redacción con IA (CU05, CU07)
├── versiones/              Versiones, edición y comparación (CU06, CU08, CU09)
├── revision/               Revisión y aprobación (CU10, CU11)
├── exportacion/            Exportación DOCX (CU12)
├── instrucciones/          Instrucciones de redacción (CU13)
├── bitacora/               Bitácora de actividad (RNF005)
├── datos/                  Modelos SQLAlchemy y acceso a datos
└── templates/              Interfaz web (Jinja2)
```

## Reglas de revisión (CU11)

- **Bloqueo por placeholders (B-023):** el Supervisor no puede aprobar una carta si la versión enviada conserva algún placeholder `[VERIFY ON LEXIS` o `[MISSING` (sin distinguir mayúsculas). Solo se revisa el texto de la carta; la sección `=== NOTES FOR THE DRAFTER ===` se ignora.
- La pantalla de revisión muestra cuántos placeholders quedan y deshabilita **Approve**. El servidor también rechaza la aprobación (HTTP 400) con un mensaje que indica cuántos faltan.
- **Return to drafter** sigue disponible: el redactor resuelve los placeholders, edita la carta (CU08) y envía una versión nueva (CU10).
