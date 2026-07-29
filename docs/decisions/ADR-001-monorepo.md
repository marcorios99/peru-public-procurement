# ADR-001: Utilizar un monorepo

- Estado: aceptado
- Fecha: 2026-07-29

## Contexto

El producto requiere pipeline, SQL, API, intérpretes de IA y frontend. Todos dependen del mismo dominio y evolucionarán juntos durante la etapa inicial.

## Decisión

Mantener todos los componentes en un repositorio, con límites internos claros entre backend, web, configuraciones, SQL y documentación.

## Consecuencias

### Positivas

- Un cambio de modelo puede actualizar pipeline, API y frontend en un solo commit.
- La demo y documentación permanecen unificadas.
- Menor carga operativa para un proyecto individual.

### Negativas

- El repositorio será más grande.
- Se necesitarán comandos y CI diferenciados por componente.

## Revisión futura

Separar repositorios solo si el pipeline obtiene consumidores independientes, equipos distintos o ciclos de versión propios.
