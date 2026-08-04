# ADR-001: Un único paquete Python para el pipeline

- Estado: aceptado
- Fecha: 2026-08-03

## Contexto

El repositorio se limita a ingesta y perfilado reproducible de fuentes abiertas de contrataciones públicas. Solo existe una aplicación ejecutable: el pipeline Python.

## Decisión

Mantener un único paquete `public_procurement` en `src/`, con pruebas en `tests/` y configuración de empaquetado en la raíz. No se conservarán directorios de aplicaciones inexistentes.

## Consecuencias

- Los comandos y pruebas se ejecutan desde la raíz.
- La estructura coincide con un proyecto Python convencional.
- Se eliminan los límites internos destinados a componentes fuera de alcance.
