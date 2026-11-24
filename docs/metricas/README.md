# Métricas

## Métricas de calidad (requerimientos no funcionales)

| RNF | Atributo | Métrica | Cómo se mide |
|---|---|---|---|
| RNF001 | Disponibilidad | ≥ 99.9% mensual | Monitoreo de disponibilidad del servidor (minutos sin servicio al mes) |
| RNF002 | Usabilidad | ≤ 2 acciones por ciclo de revisión; capacitación ≤ 30 min | Prueba de usabilidad con personal de la firma |
| RNF003 | Rendimiento | ≤ 120 s por generación en el 95% de las solicitudes | Tiempo de respuesta registrado por solicitud a la IA |
| RNF004 | Confidencialidad | 100% del tráfico por HTTPS; 0 contraseñas en texto plano; sesión de 15 min | Revisión de configuración TLS, de la tabla de usuarios y prueba de expiración |
| RNF005 | Trazabilidad | 100% de los eventos en la bitácora; 0 versiones sobrescritas | Comparar eventos esperados contra registros de la bitácora |
| RNF006 | Compatibilidad | 100% de las cartas abren en Word 2016+ con el formato de la firma | Abrir cada carta exportada de las pruebas en Word |

## Métricas del proyecto

| Métrica | Fórmula | Fuente |
|---|---|---|
| Avance del plan | Actividades completadas / actividades totales | Gantt |
| Desviación de esfuerzo | (Esfuerzo real − esfuerzo estimado) / esfuerzo estimado | Estimación COCOMO y dailies |
| Casos de uso implementados | CU terminados y probados / 13 | Plan de pruebas |
| Defectos por iteración | Número de defectos encontrados en pruebas por iteración | Plan de pruebas |
| Trazabilidad de requerimientos | RF con caso de uso, diagramas y prueba / 13 | SRS (sección 3.4) |
