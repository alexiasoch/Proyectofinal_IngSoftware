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

`secuencia/`, `comunicacion/`, `clases/`, `estados/`, `actividades/`, `componentes/`, `despliegue/`, cada una con `CU01_…png` a `CU11_…png` (77 PNG, numeración vigente CU01–CU11).

Actualizados a la v0.2: `CU05_*` (armado con bloques, sin IA) y `CU09_*` (bloqueo por placeholders, B-023).

`fase2/`: 14 PNG del ciclo de retroalimentación con IA aplazado (`retro_*` y `revisado_*`, nota B-036).

Para editar un diagrama, use el archivo `.drawio`; los PNG son solo para consulta.
