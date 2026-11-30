# Plan de pruebas

Cada caso de uso tiene al menos un caso de prueba del flujo normal y uno de excepción. Los requerimientos no funcionales tienen pruebas específicas. El plan se mapea a la suite automática de `src/tests/` (**45 pruebas, 45 passed el 29-nov-2026**, `python -m pytest -q` desde `src/`).

En la v0.2, CU05 se prueba con el armado de bloques (sin IA) y CU09 con el bloqueo por placeholders (B-023). El ciclo de retroalimentación con IA de versiones anteriores (fase 2) conserva sus pruebas con el servicio **simulado** (`IA_PROVEEDOR=simulado`, ningún dato sale del sistema). Los CU están numerados de CU01 a CU11, igual que en el SRS v3.1.

## Pruebas funcionales

| ID | CU | Tipo | Entrada / acción | Resultado esperado | Prueba automática (src/tests/) |
|---|---|---|---|---|---|
| CP-01-01 | CU01 | Flujo normal | Iniciar sesión con cada rol y recorrer sus pantallas. | Sesión autenticada y pantallas del rol. | test_pantallas.py::test_pantallas_del_redactor, test_pantallas_del_supervisor |
| CP-01-02 | CU01 | Excepción | Credenciales inválidas; ruta inexistente. | “Correo o contraseña incorrectos” sin revelar cuál; error genérico. | test_reglas.py::test_error_de_acceso_no_revela_el_dato; test_pantallas.py::test_pagina_inexistente |
| CP-02-01 | CU02 | Flujo normal | Crear expediente (también vía importador demo). | Expediente en Drafting en la lista. | test_flujo_armado_demo.py::test_flujo_completo_con_caso_ficticio_de_california; test_importar_casos.py::test_importar_crea_expedientes_con_nota_y_no_duplica |
| CP-02-02 | CU02 | Excepción | El Supervisor intenta crear expediente. | Rechazado por rol. | test_reglas.py::test_supervisor_no_crea_expedientes |
| CP-03-01 | CU03 | Flujo normal | Cargar documentos y notas del caso ficticio. | Texto disponible para el armado. | test_flujo_armado_demo.py::test_flujo_completo_con_caso_ficticio_de_california |
| CP-03-02 | CU03 | Excepción | Archivo de otro tipo o mayor al límite. | Rechazado con motivo. | test_reglas.py::test_documentos_rechazados |
| CP-04-01 | CU04 | Flujo normal | Abrir Files con cada rol. | Lista de expedientes con estado y versión. | test_pantallas.py::test_pantallas_del_redactor, test_pantallas_del_supervisor |
| CP-04-02 | CU04 | Excepción | Acceso sin sesión o a expediente ajeno. | Redirección a login / error genérico. | test_reglas.py::test_pantallas_protegidas_por_rol, test_error_de_acceso_no_revela_el_dato |
| CP-05-01 | CU05 | Flujo normal (v0.2) | Build first draft con tipo instalador o financiera, reclamos elegidos y confirmación de California. | Versión 1 con origen ARMADO_PLANTILLA, solo los reclamos elegidos, marcas [VERIFY ON LEXIS] y notas; evento ARMADO_BORRADOR. | test_armado.py::test_ambos_tipos_arman_una_carta_completa (×2), test_solo_aparecen_los_reclamos_elegidos, test_marcas_de_verificacion_para_el_abogado, test_pantalla_y_ruta_crean_la_version_1, test_plazo_estandar |
| CP-05-02 | CU05 | Excepción (v0.2) | Sin confirmar California; fecha inválida; tipo/reclamos desconocidos; expediente con borrador previo. | HTTP 400 con mensaje; nada guardado. | test_armado.py::test_exige_confirmar_que_la_propiedad_esta_en_california, test_fecha_invalida_y_permisos, test_opciones_invalidas |
| CP-05-03 | CU05 | Biblioteca (B-035) | Reclamos de permisos y garantía (solo instalador). | Subsecciones presentes con sus reservas y marcas para el abogado. | test_armado_permisos_garantia.py::test_los_dos_reclamos_existen_solo_para_el_instalador, test_carta_con_permisos_y_garantia |
| CP-05-04 | CU05 | Fase 2 (IA simulada) | Generación con IA simulada; expediente sin documentos; solicitud oversized. | Versión guardada con bitácora; error sin guardar; límite de tamaño. | test_flujo_completo.py::test_ciclo_completo; test_reglas.py::test_sin_documentos_no_genera, test_limite_de_tamano_de_la_solicitud |
| CP-F2-01 | Fase 2 | Fase 2 (aplazado) | Registrar retroalimentación sobre una versión. | Retro guardada y vinculada; pantalla oculta en la demo (B-036). | test_flujo_completo.py::test_ciclo_completo |
| CP-F2-02 | Fase 2 | Fase 2 (aplazado) | Generate revised draft con IA simulada. | Nueva versión vinculada a la retro; reglas según búsqueda web. | test_flujo_completo.py::test_ciclo_completo; test_formato.py::test_reglas_segun_busqueda_web, test_texto_final_descarta_preambulo_de_busqueda |
| CP-06-01 | CU06 | Flujo normal | Editar el borrador y completar marcadores. | Nueva versión manual; la anterior no cambia. | test_flujo_armado_demo.py::test_flujo_completo_con_caso_ficticio_de_california; test_flujo_completo.py::test_ciclo_completo |
| CP-07-01 | CU07 | Flujo normal | Comparar dos versiones. | Diferencias por palabras; sin modificar nada. | test_reglas.py::test_comparacion_por_palabras |
| CP-08-01 | CU08 | Flujo normal | Submit for review. | Estado In review y pendiente del Supervisor. | test_flujo_armado_demo.py::test_flujo_completo_con_caso_ficticio_de_california |
| CP-08-02 | CU08 | Excepción | Transición de estado inválida (p. ej. enviar sin versión). | TransicionInvalida; el estado no cambia. | test_reglas.py::test_transiciones_invalidas |
| CP-09-01 | CU09 | Flujo normal | Approve sin placeholders. | Approved + bitácora + exportación habilitada. | test_bloqueo_placeholders.py::test_carta_limpia_se_aprueba |
| CP-09-02 | CU09 | Excepción | Devolución sin comentarios. | Exige comentarios. | test_flujo_completo.py::test_ciclo_completo (flujo de devolución) |
| CP-09-03 | CU09 | Bloqueo B-023 | Approve con [MISSING]/[VERIFY ON LEXIS] (pantalla y servidor). | Pantalla muestra conteo y deshabilita Approve; servidor HTTP 400 con cuántos faltan; Return sigue permitido; notas para la redactora no cuentan; mayúsculas/espacios tolerados. | test_bloqueo_placeholders.py::test_cuenta_placeholders_del_cuerpo, test_no_distingue_mayusculas_y_tolera_espacios, test_ignora_las_notas_para_el_redactor, test_otros_corchetes_no_cuentan, test_pantalla_muestra_cuantos_faltan_y_deshabilita_approve, test_servidor_rechaza_aprobar_con_placeholders, test_devolver_sigue_permitido_con_placeholders |
| CP-10-01 | CU10 | Flujo normal | Export DOCX de carta aprobada. | DOCX con membrete y formato de la firma; nombre de archivo correcto; evento EXPORTACION. | test_armado.py::test_la_carta_armada_se_exporta_a_word_con_membrete; test_formato.py::test_docx_con_membrete_y_formato; test_reglas.py::test_nombre_de_archivo |
| CP-10-02 | CU10 | Excepción | Marcado ligero inválido / HTML del borrador. | Bloques y fragmentos correctos; HTML escapado. | test_formato.py::test_bloques_y_fragmentos, test_html_escapa_y_formatea |
| CP-11-01 | CU11 | Flujo normal | Administrar instrucciones (Supervisor). | Nueva versión de instrucciones guardada. | test_pantallas.py::test_pantallas_del_supervisor; test_flujo_completo.py::test_ciclo_completo |
| CP-11-02 | CU11 | Excepción | Rol Redactor intenta administrar. | Rechazado por rol. | test_reglas.py::test_pantallas_protegidas_por_rol |
| CP-DEMO-01 | B-026 | Flujo normal | Importar los 50 casos ficticios. | Expedientes con nota; sin duplicados; Excel completo. | test_importar_casos.py::test_excel_ficticio_completo, test_importar_crea_expedientes_con_nota_y_no_duplica |
| CP-DEMO-02 | B-026 | Excepción | Excel incompleto. | Rechazado con motivo. | test_importar_casos.py::test_importar_rechaza_archivo_incompleto |

## Pruebas de requerimientos no funcionales

| ID | RNF | Prueba | Criterio de aceptación | Estado |
|---|---|---|---|---|
| CP-RNF-01 | RNF001 | Monitorear el servidor durante un mes | ≥ 99.9% de disponibilidad | Pendiente de producción. |
| CP-RNF-02 | RNF002 | Prueba de usabilidad con 2 paralegales tras 30 min de capacitación | Completan un ciclo en ≤ 2 acciones | Pendiente (Gantt act. 13). |
| CP-RNF-03 | RNF003 | v0.2: armado local (sin espera de IA). Fase 2: 20 generaciones con expedientes de hasta 50 páginas | v0.2 inmediato; fase 2 ≥ 95% en ≤ 120 s | v0.2 por construcción; fase 2 pendiente. |
| CP-RNF-04 | RNF004 | Revisar tabla de usuarios, dejar la sesión inactiva 15 min, provocar errores de acceso | Solo hashes; sesión cerrada; error genérico; HTTPS en producción | test_contrasenas_solo_como_hash, test_sesion_expira_a_los_15_minutos, test_error_de_acceso_no_revela_el_dato. |
| CP-RNF-05 | RNF005 | Generar/armar, aprobar, devolver y exportar; intentar modificar una versión o bitácora | Todos los eventos registrados; versión inmutable | test_versiones_y_bitacora_son_inmutables + eventos en los flujos. |
| CP-RNF-06 | RNF006 | Abrir 10 cartas exportadas en Word 2016 o posterior | Abren sin errores y con el formato de la firma | DOCX verificado en pruebas; apertura manual en Word pendiente. |
