# Administración del proyecto

## Responsabilidades por integrante

| Integrante | Roles | Responsabilidades | Entregables |
|---|---|---|---|
| Karla Cerecer Vázquez (`cerecerk-eng`) | Analista, Arquitecto | Entrevistas con la firma, SRS IEEE 830, TDCU, diagramas UML en draw.io, prueba de usabilidad | SRS v3.0, 99 diagramas, plan de pruebas (parte funcional) |
| Alexia Jazmín Soto Ochoa (`alexiasoch`) | Desarrollador, Estimación, Administrador | Implementación por iteraciones (v0.1, v0.2, fase 2), pruebas automáticas, COCOMO, Gantt, repositorio, dailies y despliegue | src/, estimación, Gantt, dailies, CI |

El detalle por rol está en la hoja **Roles** de `Gantt_LexBellaDoc.xlsx`.

## Diagrama de Gantt

`Gantt_LexBellaDoc.xlsx` contiene las 15 actividades del proyecto, del 26 de octubre de 2026 al 12 de marzo de 2027, con su rol, entregable, fechas, días hábiles y estado, re-planificado el 29-nov-2026 tras la primera entrega:

- Actividades 1–9 **completadas** (análisis, SRS v1.0/v2.0, diagramas, estimación inicial, integración v0.1 B-019, alcance v0.2 y B-023, datos demo B-026, armado con bloques B-033/B-035/B-036).
- **Hito: primera entrega v0.2 el 29-nov-2026** (actividad 10) y actualización de entregables a v2.1 (actividad 11, en curso).
- Fase 2 (ciclo de retroalimentación con IA, más reclamos y estados), pruebas de sistema/usabilidad, despliegue en producción y cierre: pendientes hasta el 12-mar-2027.

Las barras semanales se colorean solas según el estado (completada, en curso o pendiente); si cambia una fecha en azul, el Gantt se actualiza.

![Gantt](Gantt_LexBellaDoc.png)

## Dailies

Los registros de las reuniones diarias están en [dailies/](dailies), del 21-oct al 29-nov-2026 (incluyen la jornada de implementación del 28-nov y la entrega del 29-nov). Use `_plantilla.md` y nombre cada archivo `AAAA-MM-DD.md`.

## Repositorio

Público desde el 29-nov-2026 para la evaluación: <https://github.com/alexiasoch/Proyectofinal_IngSoftware>. Colaboradora con permiso de escritura: `cerecerk-eng`. El workflow `.github/workflows/pruebas.yml` ejecuta `pytest` en cada push y PR.

## Projects board

<https://github.com/users/alexiasoch/projects/1> — enlazado al repositorio. Contiene las responsabilidades por integrante (Karla: Analista y Arquitecto; Alexia: Desarrollador, Estimación y Administrador), el hito de primera entrega v0.2 (29-nov), los seis dailies (21-oct → 29-nov, marcados Done) y la fase 2 pendiente.
