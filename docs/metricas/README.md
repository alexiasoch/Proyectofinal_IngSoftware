# Métricas

## Métricas de calidad (requerimientos no funcionales)

| RNF | Atributo | Métrica | Cómo se mide | Estado en v0.2 (29-nov-2026) |
|---|---|---|---|---|
| RNF001 | Disponibilidad | ≥ 99.9% mensual | Monitoreo de disponibilidad del servidor (minutos sin servicio al mes) | Pendiente de despliegue en producción. |
| RNF002 | Usabilidad | ≤ 2 acciones por ciclo de revisión; capacitación ≤ 30 min | Prueba de usabilidad con personal de la firma | Pendiente (actividad 13 del Gantt). En v0.2 el armado es un formulario con reclamos premarcados. |
| RNF003 | Rendimiento | v0.2: armado local sin espera perceptible. Fase 2: ≤ 120 s por generación con IA en el 95% de las solicitudes | Tiempo de respuesta registrado por solicitud | v0.2 cumple por construcción (sin IA). La meta de 120 s aplica a la fase 2. |
| RNF004 | Confidencialidad | 100% del tráfico por HTTPS; 0 contraseñas en texto plano; sesión de 15 min | Revisión de configuración TLS, de la tabla de usuarios y prueba de expiración | Verificado en pruebas: `test_contrasenas_solo_como_hash`, `test_sesion_expira_a_los_15_minutos`, `test_pantallas_protegidas_por_rol`. HTTPS lo da el servidor en producción. |
| RNF005 | Trazabilidad | 100% de los eventos en la bitácora; 0 versiones sobrescritas | Comparar eventos esperados contra registros de la bitácora | Verificado: `test_versiones_y_bitacora_son_inmutables`; eventos de armado, envío, aprobación, devolución y exportación. |
| RNF006 | Compatibilidad | 100% de las cartas abren en Word 2016+ con el formato de la firma | Abrir cada carta exportada de las pruebas en Word | DOCX con membrete verificado en `test_docx_con_membrete_y_formato` y `test_la_carta_armada_se_exporta_a_word_con_membrete`; apertura en Word pendiente de prueba manual. |

## Métricas del proyecto (valores al 29-nov-2026)

| Métrica | Fórmula | Fuente | Valor actual |
|---|---|---|---|
| Avance del plan | Actividades completadas / actividades totales | Gantt | 9 / 15 = 60% (más 2 en curso: hito de entrega y actualización de entregables). |
| Desviación de tamaño | (KLOC reales entregadas − KLOC estimadas) / KLOC estimadas | COCOMO y conteo de src/ | (3.79 − 3.30) / 3.30 = **+14.8%**. |
| Desviación de esfuerzo | (Esfuerzo real − esfuerzo estimado) / esfuerzo estimado | Estimación COCOMO y dailies | No medible aún: sin bitácora de horas. |
| Casos de uso implementados | CU terminados y probados / 13 | Plan de pruebas | 11 / 13 entregados y probados; CU06 y CU07 aplazados a la fase 2 (código conservado con IA simulada). |
| Defectos por iteración | Número de defectos encontrados en pruebas por iteración | Plan de pruebas | Sin registro formal de defectos; la suite de 45 pruebas pasa completa (45 passed, 29-nov-2026). |
| Trazabilidad de requerimientos | RF con caso de uso, diagramas y prueba / 13 | SRS (sección 3.4) | 13 / 13 RF con CU, TDCU y diagramas; 11 con prueba automática de la entrega y 2 con pruebas de fase 2 (IA simulada). |
