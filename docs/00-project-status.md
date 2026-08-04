# Estado del proyecto

## Fase actual

**Pipeline de ingesta y perfilado reproducible para fuentes 2025.**

El repositorio implementa descubrimiento de fuentes, descarga trazable con revalidación remota, validación de integridad XLSX, versionado de reemplazos y perfilado exploratorio de los cinco datasets. Los originales permanecen inmutables y los perfiles son evidencia, no transformaciones ni contratos de datos definitivos.

## Decisiones vigentes

- Un único paquete Python en la raíz del repositorio.
- Alcance exclusivo: datasets OECE/SEACE de 2025.
- Los artefactos generados y XLSX descargados se mantienen fuera de Git.
- El pipeline no infiere llaves, relaciones ni un modelo de datos.
- Las ejecuciones se realizan con comandos propios y no requieren orquestadores externos.

## Próximo uso operativo

1. Ejecutar `discover-sources --year 2025` para actualizar el manifiesto de enlaces.
2. Ejecutar `download --year 2025` para revalidar y conservar los XLSX en `data/raw/`.
3. Ejecutar `profile --year 2025` para regenerar los perfiles JSON y Markdown.
4. Revisar los artefactos generados sin modificar los archivos fuente.

`tinyurl.com` solo es admisible como salto publicado directamente por una página oficial; nunca es una fuente oficial ni un destino final confiable.
