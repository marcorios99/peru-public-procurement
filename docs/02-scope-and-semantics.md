# Alcance

## Periodo y fuentes

El proyecto utiliza únicamente datos correspondientes a 2025 publicados por OECE/SEACE:

1. Convocatoria o invitación.
2. Adjudicaciones.
3. Contratos.
4. Proveedores adjudicados individuales.
5. Consorcios e integrantes.

La disponibilidad de un dataset no prueba llaves, granularidad ni relaciones entre filas. El pipeline registra y perfila la evidencia disponible sin transformarla.

## Dentro del alcance

- Descubrimiento de páginas y enlaces oficiales.
- Validación de procedencia, HTTPS y redirecciones.
- Descarga segura, revalidable e idempotente de XLSX.
- Validación ZIP/XLSX, hash SHA-256 y versionado de reemplazos.
- Manifiestos trazables de enlaces y descargas.
- Perfilado reproducible en JSON y Markdown.
- Pruebas automatizadas del pipeline.

## Fuera del alcance

- Otros años, datasets o transformaciones de datos.
- Inferencia o análisis de relaciones, llaves y modelos de datos.
- Cualquier capacidad posterior a la ingesta, incluido almacenamiento analítico, consulta, interfaz o automatización externa.

## Regla de trazabilidad

Cada perfil debe poder identificar dataset, año, nombre observado, URL resuelta, fecha de descarga, hash SHA-256, hoja analizada y número de filas. Los perfiles no cambian ni sustituyen el XLSX fuente.
