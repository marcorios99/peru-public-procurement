# ADR-003: La IA producirá un QueryPlan, no SQL libre

- Estado: aceptado
- Fecha: 2026-07-29

## Contexto

Permitir que un modelo genere y ejecute SQL libre aumenta el riesgo de consultas incorrectas, costosas, no reproducibles o fuera del alcance del producto.

## Decisión

El modelo convertirá la pregunta en una estructura validada con métricas, filtros, agrupaciones, orden y límite. El backend construirá SQL parametrizado a partir de una lista permitida.

## Consecuencias

- Mayor seguridad y explicabilidad.
- Evaluación objetiva del intérprete.
- Posibilidad de intercambiar OpenAI y Ollama.
- Menor flexibilidad que un agente SQL completamente abierto, aceptada intencionalmente.
