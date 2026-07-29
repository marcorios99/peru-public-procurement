# Notas de migración del prototipo anterior

## Contenido revisado

El ZIP anterior contenía:

- cinco documentos de exploración;
- un notebook centrado en archivos de 2024;
- un verificador básico de páginas;
- un perfilador de CSV, XLSX y JSON;
- un `requirements.txt` mínimo.

## Qué se aprendió

El trabajo anterior ayudó a:

- identificar el dominio de compras públicas;
- encontrar datasets candidatos;
- observar columnas de adjudicaciones, contratos, proveedores, consorcios y órdenes;
- formular relaciones preliminares;
- reconocer la necesidad de trazabilidad y calidad de datos.

## Por qué no continuar directamente sobre esa estructura

- El alcance estaba centrado en 2024 y ahora será 2025.
- El notebook dependía de archivos locales no incluidos en el ZIP.
- La exploración mezclaba resultados manuales y automatizados.
- El modelo SQL fue propuesto antes de confirmar la granularidad real.
- El verificador comprobaba páginas, pero no resolvía ni descargaba archivos.
- Las dependencias declaradas no cubrían todo lo utilizado.
- No existía una estructura para API, frontend o IA.

## Recomendación

1. Guardar el estado anterior en Git mediante un commit o tag, por ejemplo `exploration-2024`.
2. Eliminar esos archivos del árbol principal.
3. Copiar este paquete como nueva raíz del proyecto.
4. No mantener una carpeta `legacy/` en el repositorio público salvo que aporte valor documental.

Git ya conserva el historial; mantener archivos obsoletos visibles solo añade ruido.

## Elemento conceptualmente reutilizable

El perfilador anterior puede servir como referencia, pero no debe copiarse sin revisión. La nueva implementación deberá:

- registrar hash y metadatos de fuente;
- separar resultados JSON y Markdown;
- analizar granularidad y llaves compuestas;
- producir matrices de joins;
- manejar identificadores como texto para conservar ceros a la izquierda;
- incluir pruebas.
