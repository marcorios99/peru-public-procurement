# Arquitectura inicial

## Decisión general

Se utilizará un monorepo con dos áreas ejecutables principales:

- `backend`: pipeline, API, dominio y adaptadores de IA;
- `web`: aplicación Vue.

El pipeline y la API compartirán conceptos del dominio, pero tendrán comandos y responsabilidades independientes.

## Flujo de datos

```text
Páginas oficiales OECE
          │
          ▼
  Descubrimiento de enlaces
          │
          ▼
 Descarga validada de XLSX
          │
          ▼
 data/raw (inmutable)
          │
          ├──────────────► perfiles JSON + Markdown
          │
          ▼
 Transformación y normalización
          │
          ▼
 SQL Server
 ├── etl       control y trazabilidad
 ├── stg       estructura cercana a la fuente
 ├── core      entidades y relaciones unificadas
 └── analytics vistas y métricas autorizadas
          │
          ▼
 FastAPI
 ├── endpoints con filtros
 ├── motor de consultas
 └── intérpretes de lenguaje natural
          │
          ▼
 Vue 3
 ├── pregunta en lenguaje natural
 ├── filtros interpretados
 ├── resultado y desglose
 └── explorador detallado
```

## Backend

```text
backend/src/public_procurement/
├── pipeline/
│   ├── sources
│   ├── download
│   ├── profiling
│   ├── transform
│   └── load
├── api/
│   ├── routes
│   ├── services
│   └── schemas
├── ai/
│   ├── base
│   ├── openai
│   ├── ollama
│   └── evaluation
└── domain/
    ├── metrics
    ├── filters
    └── query_plan
```

## Capas de datos

### Raw

Archivos oficiales exactamente como fueron descargados. Nunca se sobrescriben ni editan.

### Staging

Tablas cercanas a las columnas originales. Facilitan auditoría, tipado y reprocesamiento.

### Core

Modelo unificado confirmado después de explorar granularidad, llaves y cobertura de joins.

### Analytics

Vistas o consultas autorizadas para las métricas utilizadas por la API.

## Consulta en lenguaje natural

```text
Pregunta
  │
  ▼
AIQueryInterpreter
  │
  ▼
QueryPlan JSON
  │
  ▼
Validador de dominio
  │
  ▼
Constructor SQL parametrizado
  │
  ▼
Usuario SQL de solo lectura
```

Ejemplo conceptual:

```json
{
  "metric": "contracted_amount",
  "year": 2025,
  "filters": [
    {"field": "entity_name", "operator": "contains", "value": "SEDAPAL"},
    {"field": "description", "operator": "search", "value": "tuberías"}
  ],
  "group_by": [],
  "limit": 100
}
```

El SQL se construye en código a partir de métricas y campos permitidos. El modelo no recibe credenciales de base de datos.

## Orquestación

La primera versión utilizará un comando propio y pasos idempotentes. Una herramienta externa de orquestación solo se evaluará cuando existan ejecuciones recurrentes, dependencias, reintentos distribuidos o necesidad de observabilidad adicional.

## Despliegue futuro

Los componentes podrán desplegarse por separado aunque vivan en el mismo repositorio:

- pipeline como tarea programada;
- API como servicio;
- frontend como sitio estático;
- modelo local solo en entornos con recursos suficientes.
