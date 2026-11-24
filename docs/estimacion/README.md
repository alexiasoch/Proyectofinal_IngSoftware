# Estimación (COCOMO básico, modo orgánico)

El proyecto es **orgánico**: equipo pequeño (una persona), requisitos conocidos y un dominio familiar. Se usan las ecuaciones de Boehm (1981):

- Esfuerzo: **E = 2.4 × KLOC^1.05** (personas-mes)
- Duración: **T = 2.5 × E^0.38** (meses)
- Personal promedio: **P = E / T**

## KLOC estimadas por módulo

| Módulo | KLOC | Casos de uso |
|---|---|---|
| Autenticación y sesiones | 0.30 | CU01 |
| Expedientes: alta, lista y filtro | 0.35 | CU02, CU04 |
| Documentos y extracción de texto | 0.30 | CU03 |
| Redacción con IA (solicitudes y cliente de API) | 0.45 | CU05, CU07 |
| Retroalimentación | 0.20 | CU06 |
| Versiones, edición y comparación | 0.35 | CU08, CU09 |
| Revisión y aprobación | 0.25 | CU10, CU11 |
| Exportación DOCX | 0.20 | CU12 |
| Instrucciones de redacción | 0.25 | CU13 |
| Bitácora de actividad | 0.15 | RNF005 |
| Interfaz web (plantillas y estilos) | 0.50 | Todos |
| **Total** | **3.30** | |

## Resultados

| Resultado | Valor |
|---|---|
| Esfuerzo (E) | 8.41 personas-mes |
| Duración nominal (T) | 5.61 meses |
| Personal promedio (P) | 1.50 personas |
| Duración con una sola desarrolladora (E / 1) | 8.4 meses |
| Costo estimado (supuesto: MXN 30,000 por persona-mes) | MXN 252,216 |

`Estimacion_COCOMO_LexBellaDoc.xlsx` contiene las mismas fórmulas. Las KLOC, los coeficientes, el número de personas y el costo mensual (en azul) son editables, y los resultados se recalculan solos.

**Interpretación:** con una sola desarrolladora, la duración se ajusta al esfuerzo (unos 8.4 meses), que es la duración del plan en el Gantt. Con 1.5 personas, el proyecto se acercaría a la duración nominal de 5.6 meses.
