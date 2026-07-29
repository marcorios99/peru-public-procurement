# Alcance y semántica

## Periodo

El MVP utiliza únicamente registros correspondientes a 2025.

No se agregarán otros años hasta que el pipeline completo, las relaciones, la API y una consulta web funcionen de extremo a extremo.

## Fuentes iniciales

1. Convocatoria o invitación.
2. Adjudicaciones.
3. Contratos.
4. Proveedores adjudicados individuales.
5. Consorcios e integrantes.

La disponibilidad de un dataset no significa que todas sus filas puedan relacionarse de inmediato. Cada relación deberá medirse y documentarse.

## Consultas dentro del alcance

- Monto adjudicado por entidad, proveedor, periodo u objeto contractual.
- Monto contratado por entidad, proveedor, periodo u objeto contractual.
- Cantidad de procedimientos, adjudicaciones y contratos.
- Proveedores con mayor monto o cantidad de registros.
- Búsqueda textual sobre descripción de procedimiento, ítem o contrato.
- Consulta detallada de los registros que componen una agregación.

## Diferencia entre contratación y gasto

### Monto adjudicado

Valor asociado al otorgamiento de la buena pro o adjudicación según la fuente correspondiente.

### Monto contratado

Valor registrado para el contrato según la fuente correspondiente.

### Gasto ejecutado o pago efectuado

Implica información presupuestal, financiera o de pagos que no se presume disponible en estos datasets.

Por tanto, ante la pregunta:

> ¿Cuánto gastó la entidad en tuberías durante 2025?

la aplicación deberá responder de manera similar a:

> Con los datos disponibles puedo calcular el monto contratado o adjudicado, no confirmar el gasto efectivamente ejecutado. El monto contratado relacionado con «tuberías» fue...

## Límites del lenguaje natural

El intérprete podrá identificar:

- métrica;
- periodo;
- entidad;
- proveedor;
- objeto contractual;
- términos de búsqueda;
- agrupación;
- orden y límite.

No podrá:

- inventar métricas;
- consultar tablas o columnas no autorizadas;
- ejecutar instrucciones de escritura;
- afirmar causalidad, fraude o corrupción;
- presentar aproximaciones como valores exactos.

## Fuera del MVP

- Todos los años históricos.
- Órdenes de compra y servicio mensuales.
- PAC, comités, desiertos, nulidades y pronunciamientos.
- Datos de ejecución presupuestal o pagos.
- Autenticación de usuarios.
- Alertas automáticas.
- Detección de corrupción.
- Chat conversacional abierto sin límites de dominio.
- Generación libre de SQL por un LLM.

## Regla de trazabilidad

Cada respuesta agregada debe poder explicar:

- dataset utilizado;
- fecha y hash del archivo fuente;
- métrica exacta;
- filtros aplicados;
- cantidad de registros;
- registros incluidos o enlace al detalle.
