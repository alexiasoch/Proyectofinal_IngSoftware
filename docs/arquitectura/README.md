# Arquitectura

- **drawio/**: 14 archivos editables en draw.io, 99 páginas de diagrama.
  - `00_General_LexBellaDoc.drawio`: casos de uso, modelo de dominio, componentes general y despliegue general, más cuatro vistas generales de la v0.2 (secuencia, comunicación, estados y actividades de punta a punta).
  - `CU01_…drawio` a `CU11_…drawio`: un archivo por caso de uso de la versión final (numeración vigente CU01–CU11, B-042), con siete páginas: secuencia, comunicación, clases, estados, actividades, componentes y despliegue (nodos).
  - `FASE2_Registrar_retroalimentacion.drawio` y `FASE2_Generar_borrador_revisado.drawio`: material aplazado del ciclo con IA, sin numeración de CU.
- **pdf/**: `Arquitectura_LexBellaDoc.pdf`, con los 99 diagramas, portada e índice (regenerado el 29-nov-2026).

## Estado de los diagramas (v0.2, 29-nov-2026)

- **CU05** regenerado: el primer borrador se arma con la biblioteca de bloques de la firma (`armado.py` + `bloques_carta.py`), solo California, sin IA; marcadores `[MISSING: …]` y `[VERIFY ON LEXIS …]`; origen `ARMADO_PLANTILLA` y evento `ARMADO_BORRADOR` (B-033/B-035).
- **CU09** regenerado: bloqueo de aprobación por placeholders (B-023) en pantalla y servidor (HTTP 400); `Return to drafter` sigue disponible.
- **FASE2_***: conservan el diseño del ciclo de retroalimentación con IA con una nota de **aplazado en la primera entrega** (B-036).
- **00_General**: notas de alcance v0.2 y cuatro vistas generales nuevas del flujo sin IA.
- Los demás CU no cambiaron de comportamiento entre v0.1 y v0.2.

## Cómo se construyeron los diagramas

Todos los diagramas se derivan de los procesos especificados en las TDCU del SRS (v3.1):

- **Secuencia y comunicación:** cada mensaje corresponde a un paso del flujo normal; los fragmentos `alt`, `opt` y `loop` representan los flujos alternativos y las excepciones. Los mensajes están numerados igual en ambos diagramas.
- **Clases:** las clases de interfaz, control y entidad que participan en el caso de uso, con sus atributos, métodos y relaciones.
- **Estados:** la máquina de estados del objeto principal del caso de uso (por ejemplo, la sesión en CU01 o el expediente en CU08 y CU09).
- **Actividades:** el flujo del caso de uso por carriles (usuario y sistema; el carril de servicio de IA solo aplica a la fase 2).
- **Componentes y despliegue:** los módulos del servidor y los nodos que intervienen en el caso de uso.

## Requerimientos no funcionales

Los RNF no se diagraman por separado. Cada diagrama incluye una nota con los RNF que responde y cómo, por ejemplo: HTTPS y expiración de sesión (RNF004), armado local sin espera de IA en la v0.2 (RNF003) o registro en la bitácora (RNF005).

## Arquitectura de la primera entrega (v0.2)

Aplicación web en Python 3.12 con Flask y SQLAlchemy. SQLite en desarrollo y PostgreSQL 16 pendiente para producción. El primer borrador se arma localmente con la biblioteca de bloques de la firma (`bloques_carta.py`, `armado.py`), que cubre solo derecho de California y exige confirmar la ubicación de la propiedad; el marcado ligero y los placeholders los maneja `formato_carta.py`. La aprobación se bloquea en el servidor si la carta conserva placeholders (B-023). La exportación usa `python-docx` con el membrete de la firma. **No se usa IA en la entrega**: `redaccion_ia.py` (`IServicioIA`, servicio de Claude y simulado) se conserva sin cambios para la fase 2, junto con el ciclo de retroalimentación (material `FASE2_*`). Los datos de demostración (50 casos ficticios) se cargan con `datos_demo.importar_casos` (B-026).

## Arquitectura objetivo (fase 2 y producción)

API de Claude (Anthropic) como servicio de IA para el armado con IA y el borrador revisado (fase 2), PostgreSQL con TLS, almacenamiento de archivos cifrado y Gunicorn detrás de HTTPS (TLS 1.2+), según `src/INSTALACION.md`.
