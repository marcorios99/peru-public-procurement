# ADR-002: La exploración principal será reproducible

- Estado: aceptado
- Fecha: 2026-07-29

## Contexto

El prototipo anterior utilizó un notebook para examinar archivos. Los notebooks son útiles para aprender, pero pueden conservar estado oculto y dificultar la repetición automática.

## Decisión

Crear comandos versionados que generen perfiles estructurados en JSON y reportes en Markdown. Los notebooks se limitarán a análisis complementarios.

## Consecuencias

- Codex podrá ejecutar la exploración y dejar evidencia revisable.
- Los resultados podrán compararse entre archivos o futuras actualizaciones.
- Las decisiones no dependerán de copiar manualmente salidas de celdas.
