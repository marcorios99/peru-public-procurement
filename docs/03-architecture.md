# Arquitectura del pipeline

## Flujo

```text
Páginas oficiales OECE
          |
          v
Descubrimiento y validación de enlaces
          |
          v
Descarga validada y versionada
          |
          +--> data/raw/ (XLSX inmutables)
          |
          v
Perfilado reproducible
          +--> data/profiling/ (JSON)
          +--> reports/profiling/ (Markdown)
```

El paquete `public_procurement.pipeline` ofrece los comandos `discover-sources`, `download` y `profile`. `configs/sources.yml` define las fuentes, dominios de confianza y políticas de solicitud.

## Garantías

- El descubrimiento distingue páginas oficiales, intermediarios permitidos y destinos institucionales.
- La descarga usa archivo temporal, validación ZIP/XLSX, hash SHA-256 y publicación atómica.
- Las copias existentes se revalidan con ETag o Last-Modified cuando son confiables; un cambio de contenido conserva la versión anterior.
- El perfilado abre los XLSX en modo de solo lectura y escribe artefactos nuevos.

No hay capas de transformación, bases de datos, servicios ni clientes en esta arquitectura.
