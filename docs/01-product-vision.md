# Visión del producto

## Propuesta

Crear una plataforma abierta y explicable para explorar contrataciones públicas peruanas de 2025 mediante filtros tradicionales y preguntas en lenguaje natural.

El valor del producto no estará en «poner un chat sobre una base de datos», sino en:

- integrar fuentes que llegan separadas;
- definir correctamente el significado de sus métricas;
- construir consultas seguras y reproducibles;
- mostrar evidencia y trazabilidad;
- permitir comparar un modelo alojado con un modelo local.

## Usuarios iniciales

### Persona no técnica

Quiere resolver una pregunta concreta sin conocer el esquema de la base de datos.

Ejemplo: «Muéstrame contratos de mantenimiento de agua potable registrados por municipalidades durante 2025».

### Analista o periodista

Necesita filtrar, agrupar, descargar resultados y verificar cada cifra.

### Desarrollador o evaluador técnico

Quiere comprender cómo se descargaron, limpiaron, relacionaron y consultaron los datos.

## Experiencia principal

1. El usuario escribe una pregunta.
2. La plataforma muestra cómo la interpretó.
3. El usuario puede corregir entidad, periodo, métrica o palabras clave.
4. El backend ejecuta una consulta segura.
5. La respuesta presenta cifra, desglose y registros relacionados.
6. La persona puede abrir el detalle o usar el explorador tradicional.

## Capacidades del MVP

- Buscar por entidad, proveedor, descripción y objeto contractual.
- Filtrar por fechas, tipo de entidad, procedimiento y rango de monto.
- Calcular montos adjudicados o contratados.
- Contar procedimientos, adjudicaciones, contratos y proveedores.
- Agrupar por entidad, proveedor, mes, departamento u objeto contractual.
- Mostrar contratos y registros que sustentan una respuesta.

## Criterios de éxito

- Una ejecución limpia puede obtener y preparar los archivos de 2025.
- Las relaciones principales están documentadas y medidas.
- Las métricas poseen definiciones y pruebas.
- La API responde consultas deterministas antes de incorporar IA.
- Las preguntas de evaluación producen planes estructurados consistentes.
- Toda respuesta de IA puede reproducirse mediante filtros visibles.

## Identidad provisional

Nombre técnico del repositorio: `peru-public-procurement`.

El nombre del producto visual se definirá cuando exista una primera rebanada vertical funcional.
