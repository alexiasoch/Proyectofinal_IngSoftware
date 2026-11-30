# LexBellaDoc – Sistema de redacción y revisión de Demand Letters

Proyecto final de **Ingeniería de Software**.
**Cliente real:** Carbon Law Group y Lex Bellator (firma de abogados).
**Desarrolladora:** Alexia Jazmín Soto Ochoa y Karla María Cerecer Vázquez

## Problema

Hoy, cada Demand Letter requiere unos nueve pasos manuales en los que la redactora copia información entre Clio Grow, un proyecto de Claude, Lexis+ AI (Protégé) y ChatGPT, y repite el ciclo de revisión tres o más veces por carta.

## Propuesta

LexBellaDoc es una aplicación web que concentra el proceso en un solo lugar: el expediente se crea y los documentos se cargan una vez, la IA genera el primer borrador con las instrucciones de la firma, cada ronda de retroalimentación se convierte automáticamente en un borrador revisado (sin ChatGPT), cada versión se conserva, la abogada supervisora aprueba o devuelve dentro del sistema y la carta aprobada se exporta a Word. La revisión humana se mantiene en cada etapa. En la primera entrega (versión 0.2) el primer borrador se arma con la biblioteca de bloques de la firma (solo California), sin IA, y el ciclo de retroalimentación queda para una entrega posterior.

## Equipo y roles

El proyecto lo desarrolla un equipo de dos personas:

| Rol | Responsable | Responsabilidades |
|---|---|---|
| Analista | Karla Cerecer Vázquez (`cerecerk-eng`) | Entrevistas con la firma, SRS IEEE 830, TDCU, prueba de usabilidad |
| Arquitecto | Karla Cerecer Vázquez (`cerecerk-eng`) | Arquitectura y diagramas UML en draw.io |
| Desarrollador | Alexia Jazmín Soto Ochoa (`alexiasoch`) | Implementación por iteraciones, pruebas y despliegue |
| Estimación | Alexia Jazmín Soto Ochoa (`alexiasoch`) | Estimación COCOMO (modo orgánico) y revisión con tamaños reales |
| Administrador | Alexia Jazmín Soto Ochoa (`alexiasoch`) | Gantt, repositorio, dailies y seguimiento |

El repositorio es público desde el 29-nov-2026 para la evaluación; `cerecerk-eng` es colaboradora con permiso de escritura. El [Projects board](https://github.com/users/alexiasoch/projects/1) registra los dailies, el hito de entrega y las responsabilidades por integrante.

**Demo pública:** <https://lexbelladoc.onrender.com> (Render, blueprint `render.yaml`; cuentas `drafter@lexbelladoc.test` / `supervisor@lexbelladoc.test` con la contraseña de demo acordada). Verificada de punta a punta el 29-nov-2026, incluido el bloqueo B-023. En local: `python -m flask --app lexbelladoc run --debug --port 5001` desde `src/`.

## Entregables

| # | Entregable | Ubicación |
|---|---|---|
| 1 | Especificación de requerimientos de software (IEEE 830) v3.0: 11 RF y 6 RNF de la versión final, TDCU con diagramas, mockups de la interfaz y sección de cómo se construyó | [docs/SRS](docs/SRS) |
| 2 | Arquitectura: tabla de RF, TDCU (una por RF), casos de uso, secuencia, comunicación, clases, estados, actividades, nodos y componentes | [docs/arquitectura](docs/arquitectura), [diagramas](diagramas) |
| 3 | Gestión de proyecto (Gantt) | [docs/administracion](docs/administracion) |
| 4 | Estimación (COCOMO orgánico) | [docs/estimacion](docs/estimacion) |
| 5 | Repositorio con dailies y responsabilidades por integrante | [docs/administracion](docs/administracion) |

## Casos de uso y diagramas

Cada requerimiento funcional tiene su caso de uso, su TDCU en el SRS y un archivo draw.io con siete diagramas (secuencia, comunicación, clases, estados, actividades, componentes y despliegue).

| RF | CU | Caso de uso | Diagramas |
|---|---|---|---|
| RF001 | CU01 | Iniciar sesión | [drawio](docs/arquitectura/drawio/CU01_Iniciar_sesion.drawio) |
| RF002 | CU02 | Crear un expediente de demand letter | [drawio](docs/arquitectura/drawio/CU02_Crear_un_expediente_de_demand_letter.drawio) |
| RF003 | CU03 | Cargar documentos y notas del caso | [drawio](docs/arquitectura/drawio/CU03_Cargar_documentos_y_notas_del_caso.drawio) |
| RF004 | CU04 | Listar expedientes | [drawio](docs/arquitectura/drawio/CU04_Listar_expedientes.drawio) |
| RF005 | CU05 | Armar el primer borrador con la biblioteca de bloques (v0.2, sin IA, solo California) | [drawio](docs/arquitectura/drawio/CU05_Generar_el_primer_borrador.drawio) |
| RF006 | CU06 | Registrar retroalimentación sobre un borrador (aplazado a la fase 2) | [drawio](docs/arquitectura/drawio/CU06_Registrar_retroalimentacion_sobre_un_borrador.drawio) |
| RF007 | CU07 | Generar un borrador revisado a partir de la retroalimentación (aplazado a la fase 2) | [drawio](docs/arquitectura/drawio/CU07_Generar_un_borrador_revisado_a_partir_de_la_retroalimentacion.drawio) |
| RF008 | CU08 | Editar un borrador manualmente | [drawio](docs/arquitectura/drawio/CU08_Editar_un_borrador_manualmente.drawio) |
| RF009 | CU09 | Comparar versiones del borrador | [drawio](docs/arquitectura/drawio/CU09_Comparar_versiones_del_borrador.drawio) |
| RF010 | CU10 | Enviar un borrador a revisión | [drawio](docs/arquitectura/drawio/CU10_Enviar_un_borrador_a_revision.drawio) |
| RF011 | CU11 | Aprobar o devolver un borrador | [drawio](docs/arquitectura/drawio/CU11_Aprobar_o_devolver_un_borrador.drawio) |
| RF012 | CU12 | Exportar la carta aprobada en DOCX | [drawio](docs/arquitectura/drawio/CU12_Exportar_la_carta_aprobada_en_DOCX.drawio) |
| RF013 | CU13 | Administrar las instrucciones de redacción | [drawio](docs/arquitectura/drawio/CU13_Administrar_las_instrucciones_de_redaccion.drawio) |

## Resumen de la estimación

COCOMO básico, modo orgánico, con 3.30 KLOC estimadas inicialmente:

- **Esfuerzo:** 8.41 personas-mes
- **Duración nominal:** 5.61 meses
- **Personal promedio:** 1.50 personas

**Tamaño real medido (v0.2):** 3.79 KLOC entregadas (+0.92 de pruebas = 4.70 en `src/`), desviación de tamaño +14.8% sobre la estimación. El Gantt re-planificado el 29-nov-2026 va del 26-oct-2026 al 12-mar-2027, con el hito de primera entrega v0.2 el 29-nov-2026.

## Estructura del repositorio

```
/project-root
├── README.md
├── docs/
│   ├── SRS/               SRS IEEE 830 en Word
│   ├── arquitectura/
│   │   ├── pdf/           Los 99 diagramas en un solo PDF
│   │   └── drawio/        14 archivos .drawio editables (99 páginas)
│   ├── administracion/    Roles, Gantt y dailies
│   ├── estimacion/        Estimación COCOMO
│   ├── metricas/          Métricas del proyecto y de calidad
│   └── pruebas/           Plan de pruebas
├── diagramas/             Cada diagrama en PNG, por tipo
└── src/                   Código fuente (fase de implementación)
```

## Cómo abrir los diagramas

Abre cualquier archivo `.drawio` en [app.diagrams.net](https://app.diagrams.net) (Archivo > Abrir desde > Dispositivo) o en la aplicación de escritorio de draw.io. Cada archivo de caso de uso tiene siete páginas, una por diagrama, en las pestañas de la parte inferior.
