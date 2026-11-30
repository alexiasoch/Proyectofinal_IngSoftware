# Estimación (COCOMO básico, modo orgánico)

El proyecto es **orgánico**: equipo pequeño (dos personas), requisitos conocidos y un dominio familiar. Se usan las ecuaciones de Boehm (1981):

- Esfuerzo: **E = 2.4 × KLOC^1.05** (personas-mes)
- Duración: **T = 2.5 × E^0.38** (meses)
- Personal promedio: **P = E / T**

## KLOC estimadas por módulo (estimación inicial, 23-nov-2026)

| Módulo | KLOC | Casos de uso |
|---|---|---|
| Autenticación y sesiones | 0.30 | CU01 |
| Expedientes: alta, lista y filtro | 0.35 | CU02, CU04 |
| Documentos y extracción de texto | 0.30 | CU03 |
| Redacción con IA (fase 2; solicitudes y cliente de API) | 0.45 | CU05, CU07 |
| Retroalimentación (fase 2) | 0.20 | CU06 |
| Versiones, edición y comparación | 0.35 | CU08, CU09 |
| Revisión y aprobación | 0.25 | CU10, CU11 |
| Exportación DOCX | 0.20 | CU12 |
| Instrucciones de redacción | 0.25 | CU13 |
| Bitácora de actividad | 0.15 | RNF005 |
| Interfaz web (plantillas y estilos) | 0.50 | Todos |
| **Total** | **3.30** | |

## Resultados de la estimación inicial

| Resultado | Valor |
|---|---|
| Esfuerzo (E) | 8.41 personas-mes |
| Duración nominal (T) | 5.61 meses |
| Personal promedio (P) | 1.50 personas |
| Duración con una sola desarrolladora (E / 1) | 8.4 meses |
| Costo estimado (supuesto: MXN 30,000 por persona-mes) | MXN 252,216 |

## Tamaño real medido (v0.2, 29-nov-2026)

Líneas de código trackeadas en `src/` (conteo físico):

| Grupo | KLOC reales |
|---|---|
| Código de aplicación (`lexbelladoc/`, 17 archivos) | 2.60 |
| Interfaz web (plantillas, estilos, JS; 17 archivos) | 0.72 |
| Datos de demostración e importador | 0.47 |
| **Total entregado (sin pruebas)** | **3.79** |
| Pruebas automáticas (10 archivos, 45 pruebas) | 0.92 |
| **Total src/** | **4.70** |

**Desviación de tamaño:** lo entregado en v0.2 (3.79 KLOC) supera en **+14.8%** la estimación inicial de 3.30 KLOC, aun sin incluir la IA de la fase 2: el armado con bloques, la biblioteca legal y los datos de demostración no estaban estimados como módulos propios. Con el equipo de dos personas, la duración real de la primera entrega (26-oct → 29-nov, ~1.1 meses) fue muy inferior a la nominal porque el alcance se recortó (B-025/B-028) y se reutilizó la v0.1.

**Esfuerzo real:** no registrado (no hay bitácora de horas); la desviación de esfuerzo que define `docs/metricas` queda pendiente de medición. La hoja de cálculo conserva la estimación inicial como histórica y agrega el tamaño real y la desviación de tamaño.

`Estimacion_COCOMO_LexBellaDoc.xlsx` contiene las mismas fórmulas. Las KLOC, los coeficientes, el número de personas y el costo mensual (en azul) son editables, y los resultados se recalculan solos.
