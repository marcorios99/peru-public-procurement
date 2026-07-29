# Hoja de ruta

## Hito 0 — Fundación

**Objetivo:** limpiar el prototipo anterior y establecer documentación y estructura.

Criterios de aceptación:

- alcance documentado;
- arquitectura documentada;
- ADR principales creados;
- repositorio limpio;
- siguiente tarea definida.

## Hito 1 — Extracción reproducible

**Objetivo:** descubrir y descargar los cinco datasets de 2025.

Criterios de aceptación:

- catálogo declarativo de fuentes;
- resolución de enlaces oficiales;
- descarga con timeout y reintentos;
- archivo temporal y movimiento atómico;
- validación de XLSX;
- hash SHA-256;
- manifiesto por archivo;
- ejecución idempotente;
- pruebas sin depender permanentemente de internet.

## Hito 2 — Exploración y contratos de datos

**Objetivo:** conocer granularidad, llaves, relaciones y calidad.

Criterios de aceptación:

- perfiles JSON y Markdown;
- matriz de relaciones;
- diccionario de datos;
- contratos de columnas esperadas;
- anomalías documentadas;
- decisión del modelo staging/core.

## Hito 3 — SQL Server y carga

**Objetivo:** cargar datos trazables en capas `etl`, `stg`, `core` y `analytics`.

Criterios de aceptación:

- migraciones o scripts versionados;
- carga idempotente;
- claves y restricciones justificadas;
- métricas conciliadas con la fuente;
- reporte de calidad;
- usuario de consulta de solo lectura.

## Hito 4 — API determinista

**Objetivo:** responder consultas con filtros explícitos antes de usar IA.

Primera rebanada vertical sugerida:

> Monto contratado por entidad y búsqueda textual durante 2025, con detalle de contratos incluidos.

Criterios de aceptación:

- endpoint documentado;
- paginación estable;
- filtros parametrizados;
- definición de métricas;
- pruebas de integración;
- respuesta con trazabilidad.

## Hito 5 — Aplicación web

**Objetivo:** consultar la primera rebanada vertical desde Vue.

Criterios de aceptación:

- página de consulta;
- filtros visibles;
- resultado agregado;
- tabla paginada;
- detalle de registros;
- estados de carga, vacío y error.

## Hito 6 — Lenguaje natural con modelo alojado

**Objetivo:** convertir preguntas en `QueryPlan` validado.

Criterios de aceptación:

- esquema tipado;
- catálogo de métricas y filtros;
- adaptador OpenAI aislado;
- manejo de ambigüedad;
- límites de costo y uso;
- conjunto inicial de evaluación;
- ninguna ejecución de SQL libre.

## Hito 7 — Modelo local y comparación

**Objetivo:** implementar un adaptador Ollama compatible.

Criterios de aceptación:

- mismo contrato de entrada y salida;
- evaluación comparable;
- exactitud por campo;
- latencia;
- tasa de JSON válido;
- análisis de errores.

## Hito 8 — Publicación

**Objetivo:** presentar el proyecto de manera reproducible.

Criterios de aceptación:

- README final;
- diagrama de arquitectura;
- datos de ejemplo permitidos;
- capturas o demo;
- instrucciones de ejecución;
- decisiones y limitaciones explícitas;
- publicación técnica para portafolio o LinkedIn.
