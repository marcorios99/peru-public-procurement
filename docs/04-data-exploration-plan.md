# Plan de exploración de datos

## Objetivo

Comprender la estructura real de los archivos de 2025 antes de diseñar tablas finales, relaciones o endpoints.

La exploración debe responder preguntas de ingeniería, no solo mostrar `head()` y `info()`.

## Política sobre notebooks

Los notebooks son permitidos para:

- inspecciones visuales;
- gráficos puntuales;
- hipótesis rápidas;
- comparar ejemplos difíciles.

No son la fuente de verdad porque:

- su orden de ejecución puede quedar inconsistente;
- los resultados pueden no corresponder al código visible;
- son difíciles de ejecutar automáticamente;
- no producen por sí solos contratos de datos verificables.

La exploración principal será un comando reproducible que genere:

```text
data/profiling/<dataset>/profile.json
reports/profiling/<dataset>.md
```

## Información mínima por archivo

### Identidad

- dataset;
- año;
- nombre original;
- URL resuelta;
- fecha de descarga;
- tamaño;
- SHA-256;
- hoja analizada.

### Forma

- número de filas;
- número de columnas;
- nombres originales;
- nombres normalizados propuestos;
- tipos observados;
- porcentaje de nulos;
- cardinalidad;
- muestras representativas.

### Calidad

- filas duplicadas exactas;
- valores vacíos y marcadores especiales;
- identificadores con ceros a la izquierda;
- fechas inválidas;
- montos inválidos o negativos;
- monedas observadas;
- valores extremos;
- cambios de tipo dentro de una columna.

### Granularidad

El informe debe completar esta frase:

> Una fila representa...

Por ejemplo, una fila podría representar un procedimiento, un ítem adjudicado, un contrato, un proveedor adjudicado o un integrante de consorcio. No se asumirá la respuesta por el nombre del archivo.

### Llaves candidatas

Para cada combinación candidata:

- columnas;
- porcentaje de unicidad;
- cantidad de duplicados;
- cantidad de nulos;
- ejemplos conflictivos.

### Relaciones

Para cada join propuesto:

- columnas izquierda y derecha;
- cobertura en ambos sentidos;
- multiplicidad observada;
- cantidad de registros sin correspondencia;
- ejemplos de colisiones;
- conclusión provisional.

## Preguntas prioritarias

1. ¿Cuál es la granularidad real de cada archivo?
2. ¿Qué identifica de forma estable un procedimiento?
3. ¿La adjudicación está a nivel de procedimiento, ítem o proveedor?
4. ¿Cómo se relaciona un contrato con una adjudicación?
5. ¿Un contrato puede tener varios proveedores o consorcios?
6. ¿Cómo se identifican los integrantes de un consorcio?
7. ¿Qué columna representa monto adjudicado y cuál monto contratado?
8. ¿Qué monedas aparecen y cómo se tratarán?
9. ¿Qué campos textuales sirven para buscar un tema?
10. ¿Qué porcentaje de relaciones queda sin correspondencia?

## Resultado del hito de exploración

La exploración termina cuando existan:

- cinco perfiles reproducibles;
- una matriz de relaciones;
- un diccionario de datos inicial;
- contratos de datos por dataset;
- decisiones documentadas para staging y core;
- una lista explícita de incertidumbres restantes.

## Plantilla de conclusión por dataset

```text
Dataset:
Archivo y hash:
Una fila representa:
Llave candidata:
Campos monetarios:
Campos de fecha:
Campos textuales útiles:
Relaciones confirmadas:
Problemas de calidad:
Decisiones:
Pendientes:
```
