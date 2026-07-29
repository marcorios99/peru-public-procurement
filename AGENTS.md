# Instrucciones para agentes de código

## Fuente de verdad

Antes de modificar el repositorio, leer en este orden:

1. `docs/00-project-status.md`
2. `docs/02-scope-and-semantics.md`
3. `docs/03-architecture.md`
4. `docs/04-data-exploration-plan.md`
5. el ADR relacionado con la tarea

El agente debe ejecutar únicamente el hito solicitado. No debe adelantar API, frontend, IA o modelo SQL si la tarea actual pertenece a extracción o exploración.

## Reglas del proyecto

- El alcance inicial es exclusivamente 2025.
- Las fuentes iniciales son convocatoria, adjudicación, contratos, proveedores individuales y consorcios.
- No asumir llaves, granularidad o relaciones sin evidencia de los archivos reales.
- Conservar los archivos descargados sin modificaciones dentro de `data/raw/`.
- Toda transformación debe producir un artefacto nuevo y trazable.
- No guardar secretos, API keys, credenciales ni cadenas de conexión en Git.
- No exponer una clave de OpenAI en el frontend.
- No permitir que un LLM ejecute SQL libre.
- No confundir monto adjudicado o contratado con gasto ejecutado o pago efectuado.
- No introducir Airflow, Prefect, Dagster, Kubernetes u otra infraestructura hasta que exista una necesidad documentada.
- Favorecer funciones pequeñas, tipos explícitos, logs útiles y errores accionables.
- Agregar pruebas para validaciones, parsing y comportamiento idempotente.

## Exploración de datos

- La exploración principal debe ejecutarse mediante scripts o comandos versionados.
- Los resultados deben guardarse como JSON para consumo automático y Markdown para lectura humana.
- Un notebook puede utilizarse para gráficos o hipótesis puntuales, pero nunca será la única evidencia de una decisión.
- Las conclusiones deben registrar archivo, hash, fecha de descarga, hoja analizada y número de filas.

## Flujo esperado de cada tarea

1. Inspeccionar los archivos relacionados.
2. Resumir brevemente el enfoque.
3. Implementar solo el alcance solicitado.
4. Ejecutar pruebas y verificaciones.
5. Actualizar `docs/00-project-status.md` si el hito avanzó.
6. Informar archivos modificados, comandos ejecutados, resultados y pendientes.

## Criterio de finalización

Una tarea no está terminada solo porque el código compila. Debe cumplir sus criterios de aceptación, incluir pruebas razonables y dejar evidencia reproducible de su ejecución.
