# Prompt para Codex — Preparar el repositorio

Trabaja únicamente en el Hito 0 de este proyecto.

## Contexto

El repositorio contiene un prototipo exploratorio antiguo centrado en datos de 2024. Ya existe una nueva documentación que define un producto de consulta de contrataciones públicas de 2025.

## Antes de modificar

1. Lee `README.md`, `AGENTS.md` y todos los archivos de `docs/`.
2. Inspecciona el árbol actual.
3. Verifica si el estado antiguo ya está guardado en Git. No crees commits ni tags por tu cuenta.
4. Si hay cambios sin guardar que podrían perderse, detente e informa exactamente cuáles son.

## Objetivo

Dejar una estructura limpia para comenzar el desarrollo, sin implementar todavía extracción, SQL, API, frontend ni IA.

## Trabajo solicitado

- Elimina del árbol principal los documentos, scripts y notebook obsoletos de la exploración 2024, siempre que estén preservados en Git.
- Conserva la nueva documentación.
- Crea las carpetas vacías definidas por la estructura objetivo usando `.gitkeep` cuando sea necesario.
- Comprueba que `.gitignore` excluya datos, secretos, entornos, logs y artefactos generados.
- No agregues dependencias todavía.
- No inventes modelos de datos ni endpoints.
- Actualiza `docs/00-project-status.md` marcando «Repositorio limpio preparado» únicamente si quedó cumplido.

## Criterios de aceptación

- El árbol coincide con la arquitectura documentada.
- No quedan referencias activas a 2024 fuera de `docs/07-migration-notes.md` o del historial Git.
- No existe información sensible versionada.
- No se implementó funcionalidad fuera del Hito 0.

## Entrega

Resume:

1. archivos eliminados;
2. carpetas y archivos creados;
3. verificaciones realizadas;
4. cualquier riesgo o pendiente.

No hagas commit ni push.
