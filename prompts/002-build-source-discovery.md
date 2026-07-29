# Prompt para Codex — Descubrimiento de fuentes 2025

Implementa únicamente la primera parte del Hito 1: descubrir y resolver los enlaces oficiales de los cinco datasets de 2025.

## Fuentes de verdad

Lee primero:

- `AGENTS.md`
- `docs/00-project-status.md`
- `docs/02-scope-and-semantics.md`
- `docs/03-architecture.md`
- `docs/06-source-catalog.md`
- `configs/sources.example.yml`

## Objetivo

Crear un comando reproducible que lea un catálogo YAML, encuentre el enlace de 2025 en cada página oficial, siga redirecciones y escriba un manifiesto. En esta tarea no se deben descargar los archivos XLSX completos.

## Comportamiento esperado

Comando conceptual:

```bash
python -m public_procurement.pipeline discover-sources --year 2025
```

Salida:

```text
data/manifests/source_links_2025.json
```

Cada entrada debe incluir como mínimo:

- dataset_id;
- year;
- landing_page;
- link_text;
- redirect_url;
- resolved_url;
- resolved_at en UTC;
- HTTP status;
- content type observado mediante una solicitud mínima cuando sea seguro;
- estado y mensaje de error.

## Restricciones

- No descargar el contenido completo de los XLSX.
- No codificar URLs finales directamente en Python.
- Usar timeout, reintentos moderados y User-Agent configurado.
- No ejecutar solicitudes en paralelo de manera agresiva.
- Diseñar la lógica para que pueda probarse con HTML y respuestas simuladas.
- No implementar SQL Server, FastAPI, Vue ni IA.
- No añadir un framework de orquestación.

## Pruebas mínimas

- encuentra un enlace dentro de una sección anual;
- diferencia enlaces de otros años;
- sigue una redirección simulada;
- registra una fuente sin coincidencia sin detener las demás;
- serializa un manifiesto válido y determinista, salvo timestamps.

## Criterios de aceptación

- Los cinco datasets tienen una entrada en el manifiesto, incluso si alguna fuente falla.
- Los errores son accionables.
- Las pruebas no dependen de acceso permanente a internet.
- La ejecución real queda documentada en `docs/00-project-status.md`.

No hagas commit ni push.
