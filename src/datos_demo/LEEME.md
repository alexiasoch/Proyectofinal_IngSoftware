# Casos ficticios de demostración

`casos_ficticios.xlsx` tiene 50 casos inventados (personas, empresas, financieras, direcciones y montos).
No representa a ningún cliente ni empresa real. Los expedientes se llaman `DEMO-001-Apellido`.

Columnas: Expediente, Cliente, Narrativa de los hechos, Compañía demandada, Dirección de la compañía.

Cargarlos al software (desde `src/`, con el entorno virtual activado):

    python -m datos_demo.importar_casos

Se puede repetir sin duplicar. Para generar otro juego de casos: `python -m datos_demo.generar_casos`.
