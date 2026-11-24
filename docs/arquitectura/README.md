# Arquitectura

- **drawio/**: 14 archivos editables en draw.io.
  - `00_General_LexBellaDoc.drawio`: diagrama de casos de uso, modelo de dominio, componentes general y despliegue general.
  - `CU01_…drawio` a `CU13_…drawio`: un archivo por caso de uso, con siete páginas: secuencia, comunicación, clases, estados, actividades, componentes y despliegue (nodos).
- **pdf/**: `Arquitectura_LexBellaDoc.pdf`, con los 95 diagramas, portada e índice.

## Cómo se construyeron los diagramas

Todos los diagramas se derivan de los procesos especificados en las TDCU del SRS:

- **Secuencia y comunicación:** cada mensaje corresponde a un paso del flujo normal; los fragmentos `alt`, `opt` y `loop` representan los flujos alternativos y las excepciones. Los mensajes están numerados igual en ambos diagramas.
- **Clases:** las clases de interfaz, control y entidad que participan en el caso de uso, con sus atributos, métodos y relaciones.
- **Estados:** la máquina de estados del objeto principal del caso de uso (por ejemplo, la sesión en CU01 o el expediente en CU10 y CU11).
- **Actividades:** el flujo del caso de uso por carriles (usuario, sistema y, cuando aplica, servicio de IA), con las decisiones de las excepciones.
- **Componentes y despliegue:** los módulos del servidor y los nodos que intervienen en el caso de uso.

## Requerimientos no funcionales

Los RNF no se diagraman por separado. Cada diagrama incluye una nota con los RNF que responde y cómo, por ejemplo: HTTPS y expiración de sesión (RNF004), tiempo máximo de 120 s (RNF003) o registro en la bitácora (RNF005).

## Arquitectura propuesta

Aplicación web en Python 3.12 con Flask y SQLAlchemy, base de datos PostgreSQL 16, almacenamiento de archivos privado, generación de DOCX con python-docx y la API de Claude (Anthropic) como servicio de IA, desplegada en un servidor Linux en la nube. Toda la comunicación usa HTTPS (TLS 1.2+).
