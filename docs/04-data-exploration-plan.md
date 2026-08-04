# Plan de perfilado reproducible

## Objetivo

Describir de forma repetible la estructura observada de cada XLSX 2025, sin transformar datos ni establecer relaciones entre datasets.

El comando principal es:

```bash
python -m public_procurement.pipeline profile --year 2025
```

Produce perfiles JSON en `data/profiling/year=2025/` e informes Markdown en `reports/profiling/year=2025/`. Ambos son artefactos ignorados por Git.

## Evidencia por archivo

Los perfiles registran, como mínimo:

- dataset, año, nombre observado, URL resuelta, fecha de descarga y SHA-256;
- hojas analizadas, filas y columnas;
- encabezados, nombres normalizados propuestos y tipos observados;
- nulos, cardinalidad, muestras y duplicados exactos;
- indicios de fechas, montos e identificadores;
- errores de lectura o validación, si ocurren.

Los resultados son descriptivos. No constituyen un contrato de columnas, una llave candidata ni una conclusión sobre la granularidad o vínculos entre archivos.

## Política de resultados

Los XLSX en `data/raw/` no se editan. Cada ejecución genera perfiles nuevos y trazables a partir del manifiesto de descargas. Un notebook no forma parte de la evidencia operativa.
