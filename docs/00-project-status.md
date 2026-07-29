# Estado del proyecto

## Fase actual

**Hito 0 — Fundación y documentación.**

Todavía no se ha implementado el pipeline productivo ni se ha confirmado el contrato de datos de los archivos de 2025.

## Decisiones vigentes

- Un solo repositorio.
- Backend Python con módulos separados para pipeline, API, dominio e IA.
- Frontend Vue 3 independiente dentro del mismo repositorio.
- SQL Server como almacenamiento analítico principal.
- Exploración reproducible mediante scripts; notebooks opcionales.
- Año inicial: 2025.
- La IA producirá un `QueryPlan` estructurado, no SQL libre.
- La plataforma distinguirá monto adjudicado, monto contratado y gasto ejecutado.

## Próxima tarea

Implementar el **descubrimiento de fuentes de 2025**:

1. Leer el catálogo declarativo de fuentes.
2. Visitar las páginas oficiales configuradas.
3. localizar el enlace correspondiente a 2025;
4. resolver redirecciones;
5. generar un manifiesto con la URL final, fecha y metadatos;
6. no descargar todavía los archivos completos.

Prompt sugerido: `prompts/002-build-source-discovery.md`.

## Pendientes que no deben resolverse todavía

- Modelo relacional final.
- Llaves entre adjudicaciones y contratos.
- Elección definitiva de librería para leer XLSX de gran tamaño.
- Endpoints de FastAPI.
- Diseño visual del frontend.
- Proveedor de IA predeterminado.
- Despliegue público.

## Definición de avance del Hito 0

- [x] Visión documentada.
- [x] Alcance y exclusiones documentados.
- [x] Arquitectura inicial documentada.
- [x] Estrategia de exploración documentada.
- [x] ADR principales creados.
- [x] Repositorio limpio preparado.
- [x] Primera verificación automatizada ejecutada.
