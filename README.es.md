# Pipeline de Datos de Contrataciones Públicas del Perú

[English](README.md) | Español

## Descripción general

Pipeline reproducible en Python para descubrir, validar, descargar, versionar y perfilar datasets abiertos de contrataciones públicas del Perú.

Trabaja con cinco datasets OECE/SEACE para cada edición de catálogo configurada explícitamente: convocatorias o invitaciones, adjudicaciones, contratos, proveedores individuales y consorcios y sus integrantes. La edición original verificada es 2025; 2024 también está configurada y verificada.

La etiqueta de una edición identifica los archivos catalogados oficialmente. Las filas individuales pueden contener fechas anteriores o posteriores a ese año calendario, según el significado de cada columna de la fuente.

## Características

- Descubrimiento desde páginas de aterrizaje oficiales con listas de dominios separadas para aterrizaje, redirección y destino final.
- Cadenas de redirección solo HTTPS; TinyURL se acepta únicamente como intermediario publicado por una página oficial.
- Descargas por streaming con timeouts explícitos, reintentos, límites de tamaño de archivo y archivos temporales `.part`.
- Rechazo de HTML y cargas inválidas, validación estructural ZIP/XLSX, cálculo SHA-256 y publicación atómica.
- Conservación de archivos reemplazados en `versions/`.
- Solicitudes condicionales con ETag y Last-Modified, con comparación SHA-256 cuando no hay validadores remotos confiables.
- Manifiestos JSON trazables.
- Perfilado de Excel en modo de solo lectura con estadísticas de encabezados, tipos, nulos, cardinalidad y muestras, emitido como JSON y Markdown.
- Pruebas automatizadas.

## Flujo del pipeline

```text
Páginas oficiales OECE/SEACE
        ↓
Descubrimiento de fuentes y validación de confianza
        ↓
Manifiesto de fuentes
        ↓
Descarga XLSX validada y versionada
        ↓
Archivos raw y manifiesto de descargas
        ↓
Perfilado en modo de solo lectura
        ↓
Perfiles JSON e informes Markdown
```

## Requisitos

- Python 3.10 o una versión posterior.
- Acceso de red a las fuentes oficiales al ejecutar descubrimiento o descarga.

## Instalación

Crea y activa un entorno virtual:

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Linux/macOS:

```bash
source .venv/bin/activate
```

Instala para uso normal:

```bash
python -m pip install --upgrade pip
python -m pip install -e .
```

Para desarrollo y pruebas, instala en su lugar la dependencia opcional de pruebas:

```bash
python -m pip install -e ".[dev]"
```

## Uso

Ejecuta los comandos en orden desde la raíz del repositorio:

```bash
python -m public_procurement.pipeline --help
python -m public_procurement.pipeline discover-sources --year 2025
python -m public_procurement.pipeline download --year 2025
python -m public_procurement.pipeline profile --year 2025
```

`--help` muestra los comandos y opciones disponibles. `discover-sources` resuelve enlaces oficiales y escribe el manifiesto de fuentes sin descargar archivos XLSX completos. `download` consume ese manifiesto, revalida recursos remotos y escribe los archivos raw junto con un manifiesto de descargas. `profile` consume el manifiesto de descargas y escribe perfiles JSON e informes Markdown sin modificar los archivos XLSX raw.

De forma predeterminada, cada comando muestra un resultado breve por dataset y las rutas de los manifiestos, archivos raw, perfiles e informes generados. Usa `--quiet` para ocultar la salida de progreso exitosa, conservando los errores y códigos de salida.

## Añadir otro año del catálogo

`--year` no hace que el pipeline invente fuentes. El año solicitado debe tener entradas explícitas en `configs/sources.yml`, una por dataset y año; sus URLs, etiquetas de enlace y nombres esperados deben verificarse en páginas oficiales. La identidad lógica de una fuente es `year + id` y los resultados se separan automáticamente por año. Un año no configurado falla antes de realizar solicitudes de red. Usa `--catalog` para seleccionar un catálogo alternativo verificado.

```yaml
sources:
  - id: convocatoria
    year: 2024
    landing_page: "https://bi.seace.gob.pe/pentaho/api/repos/%3Apublic%3Aportal%3Adatosabiertosconvocatorias.html/content?password=key&userid=public"
    link_label: "DESCARGAR TODOS LOS PROCESOS"
    expected_filename: "CONOSCE_CONVOCATORIAS2024_0.xlsx"
    dataset_tokens: ["convocatoria"]
    enabled: true
```

## Archivos generados

Los datos generados se ignoran intencionalmente en Git:

```text
data/manifests/source_links_<year>.json
data/manifests/downloads_<year>.json
data/raw/oece/<dataset>/year=<year>/
data/profiling/year=<year>/
reports/profiling/year=<year>/
```

Todos los archivos generados se ignoran en Git. `data/raw/` es inmutable después de publicar un XLSX aceptado. Los manifiestos describen la ejecución más reciente, los perfiles pueden regenerarse y los datasets se descargan directamente desde las fuentes oficiales configuradas. Los perfiles e informes son evidencia derivada, no datasets transformados ni contratos de datos.

## Modelo de confianza e integridad

```text
Página de aterrizaje oficial
        ↓
TinyURL publicado (solo intermediario)
        ↓
Dominio final institucional permitido
```

Solo se confía en páginas de aterrizaje oficiales configuradas, intermediarios de redirección aprobados y dominios finales institucionales. TinyURL no es una fuente oficial: solo es aceptable cuando se extrae de HTML oficial. Cada salto debe usar HTTPS, se registra la cadena completa y la descarga valida estructura y SHA-256. Una copia local válida nunca se omite únicamente porque su URL y hash local coincidan con un manifiesto previo: cada ejecución contacta al servidor remoto.

Cuando existe un ETag fuerte o Last-Modified, el descargador envía `If-None-Match` y/o `If-Modified-Since`; `304 Not Modified` confirma que el recurso remoto no cambió. Sin validadores confiables, descarga a un archivo temporal y compara SHA-256. `Content-Length` se registra como metadato, pero nunca es evidencia suficiente de igualdad.

## Pruebas

```bash
python -m pytest
```

## Fuentes oficiales de datos

El pipeline usa el [Portal de Datos Abiertos del OECE](https://www.gob.pe/14272-acceder-al-portal-de-datos-abiertos-del-oece), basado en información registrada en SEACE. Las URLs de fuentes, listas de dominios y políticas de solicitud se declaran en `configs/sources.yml`.

## Alcance y limitaciones

El flujo es configurable por edición de catálogo y está actualmente verificado para 2024 y 2025. No admite automáticamente todas las ediciones publicadas por OECE/SEACE. Las páginas oficiales pueden cambiar y una edición puede requerir ajustar etiquetas, nombres de archivo o configuración de fuentes. Los perfiles son exploratorios y las sugerencias de columnas no son contratos de datos.

Este proyecto no define relaciones, no limpia ni transforma datos, no unifica datasets, no carga una base de datos, no proporciona API, dashboard ni interfaz de consulta y no reemplaza portales o herramientas institucionales. No es una herramienta oficial del OECE. No afirma que todas las filas pertenezcan al año calendario indicado por la edición de catálogo seleccionada.

## Estado del proyecto

La versión `0.2.0` proporciona el pipeline reproducible de ingesta y perfilado. Consulta [la documentación del proyecto](docs/00-project-status.md) para conocer el estado operativo, arquitectura, fuentes y decisiones.

## Licencia

Este proyecto se distribuye bajo la licencia MIT. Consulta [LICENSE](LICENSE).
