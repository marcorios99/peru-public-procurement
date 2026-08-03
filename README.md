# Compras Públicas Perú 2025

> Nombre provisional del proyecto.

Plataforma para descargar, validar, integrar y consultar datos abiertos de contrataciones públicas peruanas correspondientes a 2025.

El producto combinará tres capacidades:

1. Un pipeline reproducible que obtiene y prepara archivos oficiales.
2. Una API que consulta un modelo unificado en SQL Server.
3. Una aplicación web con filtros y consultas en lenguaje natural.

## Problema

La información de una contratación se encuentra distribuida entre convocatorias, adjudicaciones, contratos, proveedores y consorcios. Consultarla exige conocer los archivos, sus columnas y las relaciones entre ellos.

El proyecto busca convertir esas fuentes separadas en una experiencia de consulta trazable. Una persona podrá formular preguntas como:

- ¿Cuál fue el monto contratado por una entidad en servicios de seguridad durante 2025?
- ¿Qué proveedores acumularon mayor monto contratado con gobiernos locales?
- ¿Qué contratos estuvieron relacionados con mantenimiento de redes de agua?
- ¿Cómo evolucionó mensualmente el monto adjudicado para obras?

## Aclaración semántica esencial

Este proyecto trabajará con datos de contratación pública. Por ello, una pregunta coloquial como «¿cuánto se gastó?» no debe presentarse automáticamente como gasto presupuestal ejecutado o dinero efectivamente pagado.

La plataforma deberá responder con la métrica realmente disponible, por ejemplo:

- monto adjudicado;
- monto contratado;
- valor referencial;
- número de contratos o procedimientos.

Toda respuesta deberá mostrar la métrica, los filtros y los registros que la sustentan.

## Alcance inicial

- Periodo: 2025.
- Dominio: contrataciones públicas registradas en SEACE y publicadas por el OECE.
- Fuentes iniciales: convocatorias, adjudicaciones, contratos, proveedores individuales y consorcios.
- Base de datos: SQL Server.
- Backend: Python y FastAPI.
- Frontend: Vue 3 y TypeScript.
- IA: intérprete intercambiable para OpenAI y un modelo local mediante Ollama.

## Arquitectura resumida

```text
Portal de Datos Abiertos del OECE
                │
                ▼
       Pipeline de extracción
                │
      raw → staging → core
                │
                ▼
            SQL Server
                │
                ▼
             FastAPI
       ┌────────┴─────────┐
       ▼                  ▼
 Explorador web     Intérprete de IA
                           │
                           ▼
                    QueryPlan validado
```

La IA no ejecutará SQL libre. Interpretará la pregunta como un plan estructurado, validado y traducido por el backend a consultas parametrizadas.

## Estructura objetivo

```text
.
├── backend/
│   ├── src/public_procurement/
│   │   ├── pipeline/
│   │   ├── api/
│   │   ├── ai/
│   │   └── domain/
│   └── tests/
├── web/
├── configs/
├── data/
│   ├── raw/
│   ├── staging/
│   ├── processed/
│   ├── profiling/
│   └── manifests/
├── docs/
├── notebooks/
├── prompts/
├── reports/
│   └── profiling/
└── sql/
    ├── staging/
    ├── core/
    └── analytics/
```

## Estado actual

El proyecto está en el **Hito 2: descarga trazable de fuentes 2025**.

El pipeline descubre enlaces oficiales y descarga los XLSX originales a `data/raw/` con validación, SHA-256 y manifiestos. No se diseñarán tablas finales ni endpoints antes de perfilar los archivos reales.

Para ejecutar los pasos disponibles:

```bash
python -m public_procurement.pipeline discover-sources --year 2025
python -m public_procurement.pipeline download --year 2025
python -m public_procurement.pipeline profile --year 2025
```

## Documentación

- [Estado y siguiente tarea](docs/00-project-status.md)
- [Visión del producto](docs/01-product-vision.md)
- [Alcance y semántica](docs/02-scope-and-semantics.md)
- [Arquitectura](docs/03-architecture.md)
- [Plan de exploración](docs/04-data-exploration-plan.md)
- [Hoja de ruta](docs/05-roadmap.md)
- [Catálogo de fuentes](docs/06-source-catalog.md)
- [Notas de migración del prototipo anterior](docs/07-migration-notes.md)

## Principios

- Los archivos originales son inmutables.
- Toda cifra debe ser trazable hasta sus registros fuente.
- La exploración debe ser reproducible mediante scripts.
- Los notebooks son opcionales y no constituyen la fuente de verdad.
- La IA interpreta intención; SQL Server calcula los resultados.
- No se presentarán indicadores exploratorios como acusaciones o hallazgos de irregularidad.
