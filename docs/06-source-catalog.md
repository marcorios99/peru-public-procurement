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

El archivo `configs/sources.example.yml` contiene la forma inicial del catálogo. Las páginas específicas pendientes se incorporarán durante el Hito 1.

## Buenas prácticas

- User-Agent identificable.
- Timeout explícito.
- Reintentos con espera.
- Pocas solicitudes y sin paralelismo agresivo.
- Logs sin datos sensibles.
- Caché de enlaces resueltos.
- Validación antes de aceptar un archivo.
