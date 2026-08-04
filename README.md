# Compras Públicas Perú 2025

Pipeline reproducible en Python para descubrir, validar, descargar, versionar y perfilar datasets abiertos de contrataciones públicas del Perú.

El repositorio cubre exclusivamente los cinco datasets OECE/SEACE de 2025: convocatoria, adjudicación, contratos, proveedores individuales y consorcios. No incluye componentes de consulta, almacenamiento analítico ni transformación de datos.

## Comandos

Instala el proyecto desde la raíz:

```bash
python -m pip install -e .
```

Después ejecuta los pasos en orden:

```bash
python -m public_procurement.pipeline discover-sources --year 2025
python -m public_procurement.pipeline download --year 2025
python -m public_procurement.pipeline profile --year 2025
```

`discover-sources` valida las páginas y redirecciones oficiales sin transferir los XLSX. `download` descarga y valida los XLSX, conserva versiones reemplazadas y genera manifiestos. `profile` genera perfiles JSON y Markdown sin modificar los originales.

## Estructura

```text
configs/                 Catálogo declarativo de fuentes
src/public_procurement/  Paquete del pipeline
tests/                   Pruebas automatizadas
data/raw/                XLSX originales ignorados por Git
data/manifests/          Manifiestos de ejecución ignorados por Git
data/profiling/          Perfiles JSON ignorados por Git
reports/profiling/       Informes Markdown ignorados por Git
docs/                    Alcance, arquitectura, fuentes y decisiones
```

Los archivos descargados son inmutables y no se versionan en Git. Consulta la [documentación](docs/00-project-status.md) para el estado del proyecto, la arquitectura y las fuentes.
