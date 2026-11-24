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
