# Diagramas en PNG

Exportados desde los archivos draw.io de `docs/arquitectura/drawio` (draw.io 32.7.4, escala 2×, 29-nov-2026).

## Vistas generales (nombres de la estructura pedida)

- `casos_uso.png`: diagrama de casos de uso (con nota de alcance v0.2).
- `secuencia.png`: secuencia general de punta a punta de la v0.2 (crear → cargar → armar → editar → enviar → revisar → aprobar → exportar).
- `comunicacion.png`: comunicación general de la v0.2.
- `clases.png` / `clases_dominio.png`: modelo de dominio.
- `estados.png`: ciclo de vida del expediente en la v0.2 (incluye bloqueo B-023).
- `actividades.png`: actividad general de punta a punta por carriles (Redactor / Sistema / Supervisor).
- `componentes_general.png` y `despliegue_general.png`: vistas generales (con notas v0.2).
- `despliegue.png`: alias de la vista general de despliegue.

Las vistas generales de secuencia, comunicación, estados y actividades salen de las páginas 5–8 de `00_General_LexBellaDoc.drawio`.

## Una carpeta por tipo, un PNG por caso de uso

`secuencia/`, `comunicacion/`, `clases/`, `estados/`, `actividades/`, `componentes/`, `despliegue/`, cada una con `CU01_…png` a `CU13_…png` (91 PNG).

Actualizados a la v0.2: `CU05_*` (armado con bloques, sin IA), `CU11_*` (bloqueo por placeholders, B-023) y `CU06_*`/`CU07_*` (nota de aplazamiento a la fase 2, B-036).

Para editar un diagrama, use el archivo `.drawio`; los PNG son solo para consulta.
