# Estado del proyecto

## Fase actual

**Hito 2 — Descarga reproducible de fuentes 2025.**

El pipeline implementa descubrimiento seguro y descarga trazable de los cinco XLSX 2025. Los archivos se conservan inmutables en `data/raw/`; cada descarga válida registra URL, tamaño, SHA-256 y resultado de validación. Todavía no se han perfilado los archivos ni se ha confirmado su contrato de datos.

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

Ejecutar y conservar la evidencia de la **descarga de fuentes de 2025**:

1. Ejecutar `discover-sources` para actualizar el manifiesto v2.
2. Ejecutar `download` para transmitir los XLSX a `data/raw/`.
3. Verificar `downloads_2025.json`, tamaño y SHA-256.
4. No leer todavía hojas, columnas ni filas.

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
