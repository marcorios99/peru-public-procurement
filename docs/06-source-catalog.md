# Catálogo inicial de fuentes

## Fuente principal

Portal de Datos Abiertos del Organismo Especializado para las Contrataciones Públicas Eficientes (OECE), basado en información registrada en SEACE.

Página institucional de entrada:

```text
https://www.gob.pe/14272-acceder-al-portal-de-datos-abiertos-del-oece
```

## Consideraciones conocidas

- El portal publica distintos conjuntos de datos de contrataciones.
- El alcance disponible comienza en 2018.
- La información se actualiza mensualmente.
- No se incluyen procedimientos en marcha o con información incompleta de adjudicación.
- La página de convocatoria indica que corresponde a procedimientos adjudicados.

Estas condiciones deberán mostrarse en la documentación del producto y considerarse al interpretar los resultados.

## Datasets iniciales

| ID interno | Dataset | Año | Prioridad | Estado |
| --- | --- | ---: | --- | --- |
| `convocatoria` | Convocatoria o invitación | 2025 | Alta | Por resolver enlace |
| `adjudicacion` | Adjudicaciones | 2025 | Alta | Por resolver enlace |
| `contrato` | Contratos | 2025 | Alta | Por resolver enlace |
| `proveedor` | Proveedores individuales adjudicados | 2025 | Alta | Por resolver enlace |
| `consorcio` | Consorcios e integrantes | 2025 | Alta | Por resolver enlace |

## Estrategia de descubrimiento

No se debe copiar manualmente una URL final y asumir que será permanente.

El proceso deberá:

1. abrir la página oficial del dataset;
2. localizar la sección 2025;
3. seleccionar el enlace correspondiente al archivo completo;
4. seguir redirecciones;
5. guardar tanto la página de origen como la URL final;
6. registrar la fecha de resolución;
7. validar que el recurso esperado sea un XLSX.

## Configuración

### Política de confianza para redirecciones

`configs/sources.yml` separa tres grupos de dominios: `official_landing_domains` para las páginas institucionales desde las que se extraen enlaces, `allowed_redirect_domains` para intermediarios (por ahora, solo `tinyurl.com`) y `allowed_final_domains` para los servidores institucionales de archivos (por ahora, `conosce.osce.gob.pe`).

Un dominio intermediario permitido no se considera una fuente oficial. Solo puede aceptarse cuando el enlace fue publicado directamente por una página oficial y termina en un dominio institucional permitido.

La resolución registra cada salto, limita su cantidad, detecta ciclos y exige HTTPS. Primero prueba `HEAD`; si el servidor no lo admite, usa un `GET` de rango pequeño. No descarga el XLSX completo. El manifiesto conserva la página de origen, URL publicada, cadena de redirecciones, URL resuelta, dominio final, nombres esperado y observado, tipo de contenido y método de verificación. La validación combina año y dataset esperados con extensión, `Content-Disposition`, tipo de contenido y, si está disponible, la firma ZIP `PK`.

### Descarga reproducible

`python -m public_procurement.pipeline download --year 2025` consume exclusivamente `data/manifests/source_links_2025.json` (v2). Exige que todas las fuentes solicitadas estén resueltas, descarga la URL final institucional por streaming a un archivo `.part`, valida ZIP/XLSX, calcula SHA-256 por bloques y publica con un movimiento atómico.

Los originales se guardan sin transformar en `data/raw/oece/<dataset>/year=2025/<nombre-observado>.xlsx`; no se incluyen en Git. El manifiesto `data/manifests/downloads_2025.json` registra URL, ruta relativa, tamaño, hash, tiempos, intentos, estado y validación. La política usa timeout de 60 segundos, hasta tres intentos con espera incremental de un segundo y un límite de 1 GB por archivo.

Una ejecución posterior omite un archivo válido si su hash y URL coinciden con el manifiesto de descarga anterior. Si la fuente cambia y el nuevo hash difiere, el original se conserva en `versions/` antes de publicar el nuevo archivo; un archivo existente corrupto nunca se considera válido.

### Revalidación remota

Una URL y un hash local no prueban que el recurso remoto no haya cambiado. Por ello, cada ejecución que encuentra una copia local válida realiza una solicitud remota. Si el manifiesto anterior contiene un `ETag` fuerte o `Last-Modified`, la solicitud incluye `If-None-Match` y/o `If-Modified-Since`; un `304 Not Modified` permite registrar `skipped_unchanged` sin transferir el XLSX.

Un `ETag` débil (`W/`) se conserva como evidencia, pero no se usa por sí solo para confirmar igualdad. Cuando no hay validadores confiables, o el servidor devuelve una representación nueva, el descargador transmite el archivo a `.part` y compara SHA-256: hash igual conserva el original; hash distinto archiva la versión anterior y publica la nueva como `updated`. `Content-Length` solo queda registrado como información auxiliar.

`downloads_2025.json` representa únicamente la última ejecución. Cada entrada incluye validadores HTTP, estado remoto, método de comprobación, hash anterior, hash resultante y si cambió el contenido.

### Perfilado exploratorio

`python -m public_procurement.pipeline profile --year 2025` consume exclusivamente el manifiesto de descargas, revalida cada XLSX y su SHA-256, y lo abre con `openpyxl` en modo `read_only`. Escribe perfiles JSON atómicos en `data/profiling/year=2025/` e informes Markdown en `reports/profiling/year=2025/`; ambos resultados están ignorados por Git. Los encabezados, nombres normalizados, identificadores y relaciones son hipótesis exploratorias que requieren validación posterior.

El archivo `configs/sources.example.yml` contiene la forma inicial del catálogo. Las páginas específicas pendientes se incorporarán durante el Hito 1.

## Buenas prácticas

- User-Agent identificable.
- Timeout explícito.
- Reintentos con espera.
- Pocas solicitudes y sin paralelismo agresivo.
- Logs sin datos sensibles.
- Caché de enlaces resueltos.
- Validación antes de aceptar un archivo.
