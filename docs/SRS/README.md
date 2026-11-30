# Especificación de requerimientos de software (IEEE 830-1998)

`SRS_LexBellaDoc_IEEE830.docx` — **versión 3.1 (29-nov-2026)**: describe únicamente la versión final entregada del software (v0.2), sin funciones de fase 2.

1. **Introducción:** propósito, alcance (lo que hace y lo que no), glosario, referencias.
2. **Descripción general:** producto, funciones, roles, restricciones, supuestos e interfaces.
3. **Requerimientos específicos:**
   - 3.1 Tabla de **11 requerimientos funcionales** (RF001–RF011) y diagrama de casos de uso. Casos de uso numerados **CU01–CU11 sin saltos**; el ciclo con IA de versiones anteriores queda como material de fase 2 (`FASE2_*`).
   - 3.2 Una TDCU por CU, cada una con su **diagrama de secuencia embebido**.
   - 3.3 Seis RNF con justificación y cómo se cumplen hoy.
   - 3.4 **La interfaz paso a paso con mockups** (8 capturas reales en `mockups/`); revisión y exportación se describen sin captura.
   - 3.5 Trazabilidad RF → CU → diagramas → prueba automática.
4. **Cómo se construyó el software:** backend (Flask/SQLAlchemy/Gunicorn), frontend (Jinja2/CSS propio), herramientas, decisiones (bloques de la firma en lugar de la API de Claude, por la recomendación de la barra de abogados de California sobre datos sensibles y reentrenamiento), y la base de datos de clientes con sus tablas y relaciones, con diagramas de dominio, componentes, despliegue y estados.
5. **Apéndice A:** dónde están los demás entregables.

Las versiones anteriores (v2.0/v2.1, con IA y 13 CU) quedaron como histórico; este documento ya no las describe como parte del sistema.
