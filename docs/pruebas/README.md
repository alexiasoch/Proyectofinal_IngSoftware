# Plan de pruebas

Cada caso de uso tiene al menos un caso de prueba del flujo normal y uno de excepción. Los requerimientos no funcionales tienen pruebas específicas.

## Pruebas funcionales

| ID | CU | Tipo | Entrada / acción | Resultado esperado |
|---|---|---|---|---|
| CP-01-01 | CU01 | Flujo normal | El usuario abre la dirección del sistema en un navegador web. | Se inicia una sesión autenticada y se muestra la lista de expedientes. |
| CP-01-02 | CU01 | Excepción | Provocar: E1. Credenciales inválidas (paso 4): el sistema muestra “Correo o contraseña incorrectos” sin indicar cuál de los dos… | El sistema responde como indica la excepción. |
| CP-02-01 | CU02 | Flujo normal | El redactor selecciona New file. | Se guarda un expediente nuevo con el estado Drafting, que aparece en la lista de expedientes. |
| CP-02-02 | CU02 | Excepción | Provocar: E1. Datos faltantes (paso 4): el sistema resalta los campos obligatorios y no crea el expediente. | El sistema responde como indica la excepción. |
| CP-03-01 | CU03 | Flujo normal | El redactor abre el expediente y selecciona Add documents. | Los documentos y notas quedan guardados en el expediente, y su texto está disponible para generar borradores. |
| CP-03-02 | CU03 | Excepción | Provocar: E1. Archivo no admitido (paso 4): el sistema rechaza archivos de otro tipo o mayores de 10 MB y explica el motivo. | El sistema responde como indica la excepción. |
| CP-04-01 | CU04 | Flujo normal | El usuario abre la sección Files (también se muestra después de iniciar sesión). | Se muestra la lista de expedientes. |
| CP-04-02 | CU04 | Excepción | Provocar: E1. Error de base de datos (paso 2): el sistema muestra “No se pudo cargar la lista de expedientes. Intenta de nuevo.” | El sistema responde como indica la excepción. |
| CP-05-01 | CU05 | Flujo normal | El redactor abre el expediente y selecciona Generate first draft. | La versión 1 del borrador queda guardada en el expediente, y la actividad de la IA queda registrada en la bitácora. |
| CP-05-02 | CU05 | Excepción | Provocar: E1. Servicio de IA no disponible o tiempo excedido (paso 3): el sistema informa el error, no guarda nada y permite in… | El sistema responde como indica la excepción. |
| CP-06-01 | CU06 | Flujo normal | El redactor abre la versión actual y selecciona Add feedback. | La retroalimentación queda guardada, vinculada a la versión y marcada como pendiente de aplicar. |
| CP-06-02 | CU06 | Excepción | Provocar: E1. Retroalimentación vacía (paso 4): el sistema pide el texto y no guarda nada. | El sistema responde como indica la excepción. |
| CP-07-01 | CU07 | Flujo normal | El redactor selecciona Generate revised draft (desde la retroalimentación pendiente o d… | Se guarda una nueva versión vinculada a la retroalimentación, que queda marcada como aplicada, y la actividad de la IA queda registrada en la bitácora. |
| CP-07-02 | CU07 | Excepción | Provocar: E1. Servicio de IA no disponible o tiempo excedido (paso 3): el sistema informa el error, no crea la versión, la retr… | El sistema responde como indica la excepción. |
| CP-08-01 | CU08 | Flujo normal | El redactor abre la versión actual y selecciona Edit. | Se guarda una nueva versión con los cambios manuales. La versión anterior no se modifica. |
| CP-08-02 | CU08 | Excepción | Provocar: E1. Error de base de datos (paso 4): el sistema informa que no se pudo guardar la versión y conserva el texto editado… | El sistema responde como indica la excepción. |
| CP-09-01 | CU09 | Flujo normal | El usuario abre el expediente y selecciona Version history. | Se muestran las diferencias entre las versiones seleccionadas. No se modifica nada. |
| CP-09-02 | CU09 | Excepción | Provocar: E1. Solo existe una versión (paso 3): el sistema deshabilita la opción Compare. | El sistema responde como indica la excepción. |
| CP-10-01 | CU10 | Flujo normal | El redactor abre la versión actual y selecciona Submit for review. | El expediente cambia al estado In review y aparece en los pendientes del supervisor. |
| CP-10-02 | CU10 | Excepción | Provocar: E1. Error de base de datos (paso 4): el sistema informa el error y el estado no cambia. | El sistema responde como indica la excepción. |
| CP-11-01 | CU11 | Flujo normal | El supervisor filtra los expedientes In review (CU04) y abre uno. | El expediente queda en estado Approved, o en estado Returned con los comentarios del supervisor guardados como retroalimentación. |
| CP-11-02 | CU11 | Excepción | Provocar: E1. Devolución sin comentarios (A1): el sistema exige al menos un comentario antes de devolver el expediente. | El sistema responde como indica la excepción. |
| CP-12-01 | CU12 | Flujo normal | El usuario abre el expediente aprobado y selecciona Export DOCX. | La versión aprobada se descarga en formato DOCX y la exportación queda registrada en la bitácora. |
| CP-12-02 | CU12 | Excepción | Provocar: E1. Error de generación (paso 2): el sistema informa el error y no entrega un archivo incompleto. | El sistema responde como indica la excepción. |
| CP-13-01 | CU13 | Flujo normal | El supervisor abre la sección Drafting instructions. | Las instrucciones actualizadas quedan guardadas como una nueva versión y se usan en todas las generaciones posteriores. |
| CP-13-02 | CU13 | Excepción | Provocar: E1. Instrucciones vacías (paso 3): el sistema no permite guardar instrucciones sin texto. | El sistema responde como indica la excepción. |

## Pruebas de requerimientos no funcionales

| ID | RNF | Prueba | Criterio de aceptación |
|---|---|---|---|
| CP-RNF-01 | RNF001 | Monitorear el servidor durante un mes | ≥ 99.9% de disponibilidad |
| CP-RNF-02 | RNF002 | Prueba de usabilidad con 2 paralegales tras 30 min de capacitación | Completan un ciclo de revisión en ≤ 2 acciones |
| CP-RNF-03 | RNF003 | 20 generaciones con expedientes de hasta 50 páginas | ≥ 95% en ≤ 120 s |
| CP-RNF-04 | RNF004 | Acceder por HTTP, revisar la tabla de usuarios y dejar la sesión inactiva 15 min | Redirección a HTTPS, solo hashes, sesión cerrada |
| CP-RNF-05 | RNF005 | Generar, aprobar, devolver y exportar; intentar modificar una versión | Todos los eventos en la bitácora; la versión no cambia |
| CP-RNF-06 | RNF006 | Abrir 10 cartas exportadas en Word 2016 o posterior | Abren sin errores y con el formato de la firma |
