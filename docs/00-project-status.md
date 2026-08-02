# Estado del proyecto

## Fase actual

**Hito 1 — Descubrimiento seguro de fuentes 2025.**

El descubrimiento de enlaces 2025 está implementado con procedencia de página oficial, resolución manual y validada de redirecciones, y manifiesto auditable. Todavía no se han descargado ni perfilado los archivos, ni se ha confirmado su contrato de datos.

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

Ejecutar y conservar la evidencia del **descubrimiento de fuentes de 2025**:

1. Leer el catálogo declarativo de fuentes.
2. Visitar las páginas oficiales configuradas.
3. localizar el enlace correspondiente a 2025;
4. resolver redirecciones;
5. generar un manifiesto con la URL final, fecha y metadatos;
6. no descargar todavía los archivos completos.

La confianza se separa entre páginas de aterrizaje oficiales, intermediarios permitidos y destinos institucionales. `tinyurl.com` solo es admisible como salto publicado directamente por una página oficial; nunca es una fuente oficial ni un destino final confiable.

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
