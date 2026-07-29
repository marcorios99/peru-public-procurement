# Prompt para Codex — Descargador validado

Implementa únicamente la segunda parte del Hito 1: descargar los archivos previamente resueltos y generar manifiestos verificables.

## Precondición

Debe existir un manifiesto de descubrimiento válido para 2025. No vuelvas a descubrir enlaces dentro del descargador.

## Objetivo

Crear un comando idempotente:

```bash
python -m public_procurement.pipeline download --year 2025
```

## Comportamiento requerido

- Leer las URLs del manifiesto de descubrimiento.
- Descargar hacia un archivo temporal `.part`.
- Aplicar timeout y reintentos.
- Rechazar páginas HTML disfrazadas de archivo.
- Validar que el archivo sea un contenedor ZIP/XLSX legible.
- Calcular SHA-256 y tamaño.
- Mover atómicamente al destino final.
- No sobrescribir un archivo idéntico.
- Conservar una nueva versión si el contenido cambió.
- Crear un manifiesto por descarga.
- Continuar con las demás fuentes cuando una falle.

## Organización sugerida

```text
data/raw/oece/<dataset>/year=2025/<archivo>
data/manifests/downloads/<dataset>/year=2025/<timestamp>.json
```

## Pruebas mínimas

- descarga correcta simulada;
- respuesta HTML rechazada;
- XLSX corrupto rechazado;
- reintento ante error temporal;
- archivo `.part` eliminado después de fallo;
- segunda ejecución no redescarga contenido idéntico;
- contenido distinto conserva trazabilidad.

## Fuera del alcance

- lectura de filas;
- perfilado;
- transformación;
- SQL Server;
- API;
- frontend;
- IA.

No hagas commit ni push.
