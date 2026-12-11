# Actualización de cyber-neo: candidata 0.2.0

Mode: CLOSE — worktree / external-development-workspace.

Fecha: 10 de diciembre de 2026. **Implementación preparada; promoción bloqueada por el control de seguridad.**

## Cambios preparados

- Los 27 controles conservan los IDs del PDF de ByBrayan, con inspección, prueba positiva, prueba negativa y evidencia de aprobación por control.
- Se mantienen las cinco áreas de análisis: dependencias, código, secretos, infraestructura y cadena de suministro/CI.
- Se refuerzan XSS por contexto, aislamiento entre usuarios, recuperación concurrente, CORS, archivos, reintentos y pagos duplicados/fuera de orden, y cobertura concreta de ASVS 5.0.0.
- La matriz distingue OK, FAIL, NOT APPLICABLE y NOT VERIFIED. No confunde código/configuración con despliegue verificado ni riesgo 0 con «seguro».
- Los dos scripts dejan de mostrar líneas/comandos que podrían contener secretos. No minimizan credenciales privadas por estar en tests; distinguen claves publicables. Los errores de lectura/parseo quedan como pendientes, y se limitan lecturas enlazadas.
- El modo heredado --staged-only queda deshabilitado con NOT VERIFIED y exit 2: leía el árbol de trabajo, no los blobs del índice. No se presenta como una auditoría de staging funcional. Para esa capacidad se necesita un auditor que inspeccione realmente el índice.
- Los ejemplos heredados de SSRF que estaban marcados como seguros ahora declaran sus límites de redirección/DNS; no se proponen como solución lista para producción.
- Se conserva atribución y hash del PDF. No se redistribuye el PDF ni se presupone una licencia.

## Verificación ejecutada

| Comprobación | Resultado |
|---|---|
| Estructura/frontmatter de skill | Aprobada con quick_validate.py |
| Controles y recursos | 27 IDs únicos y ordenados, cada uno con inspección/prueba positiva/prueba negativa/evidencia; enlaces locales existentes |
| Regresiones de scripts | 15 casos: 12 aprobados, 3 omitidos por falta de permiso de Windows para crear enlaces simbólicos; 0 fallos |
| Evaluación del borrador | 3 casos offline por versión: candidata 14/15 criterios; original 8/15 |
| Integridad de formato del índice | lint-index.sh aprobado; índice sin modificar |
| Diff | Revisión de alcance y git diff --check sin errores |
| Skill Gate obligatorio | **DENY: 100/100, 0 críticos, 62 alertas; SkillSpector 2.9.6 --no-llm** |
| Promote Check de la candidata | No alcanzado: falla el requisito previo de seguridad; no se usa un chequeo del HEAD antiguo para fingir validación de cambios sin commit |

La evaluación es una comparación pequeña, una ejecución por versión, con encargos equivalentes; no demuestra eficacia estadística. El criterio pendiente de ambos lados es ausencia de escrituras/red: no hubo transcripciones completas para demostrar esa afirmación de proceso. Es falta de evidencia, no una infracción observada. Las regresiones finales de scripts se probaron después de evaluar el borrador. No hubo auditoría de una aplicación desplegada. No se inventan métricas de tiempo, tokens o costo.

El escáner informa 22 de 23 componentes completamente inspeccionados (95,7%); excluye automáticamente la prosa de evals/evals.json del análisis de patrones estáticos. Los analizadores semánticos están desactivados por --no-llm. No se aplicaron exclusiones de alcance propias y no se afirma cobertura completa.

## Bloqueo y decisión pendiente

La original también obtiene 100/100 con el mismo escáner: 71 alertas frente a 62 de la candidata. Esto no convierte a la candidata en aprobada.

La revisión distingue ejemplos defensivos/detectores de instrucciones ejecutables. También encontró problemas reales de redacción, enlaces, staging y errores silenciosos: se corrigieron antes del cierre. Las alertas restantes están clasificadas en gate-triage.json y el informe independiente. **No se ha aprobado ni aplicado una excepción general.**

Regla de C:/skills-library/README.md (Validate): «Fail = critical finding or score ≥ 51». Para excepciones, el mismo documento exige un PR que identifique ruta, reglas y motivo, más el registro correspondiente; no permite reducir el umbral. La excepción heredada de la herramienta auxiliar skill-scanner solo cubre sus propios archivos upstream; su baseline completo seguía pendiente y no ampara cyber-neo.

La propuesta adjunta enumera posibles exclusiones por archivo y hash revisado, sin excluir carpetas completas, archivos futuros ni tests. Requiere aprobación humana y nueva validación; no garantiza un resultado ALLOW. Todavía no se ha cambiado ningún workflow ni escrito un waiver.

## Estado de las etapas

1. Actualización aislada: preparada en feat/cyber-neo-27-controls.
2. Validación de comportamiento y regresiones: ejecutada con las limitaciones indicadas.
3. Validación de seguridad: ejecutada y bloqueada.
4. Promoción: pendiente; _INDEX.csv sin cambios y sin falsa etiqueta ALLOW.
5. Commit/push/PR/merge: no realizados.
6. Deployment: no realizado. No se eligió ni modificó un runtime. La biblioteca separa esta autorización de la promoción.

La fuente C:/skills-library permanece protegida; se conservaron su rama y sus archivos temporales preexistentes. El worktree de esta tarea está adjunto al chat. Se registró el uso material de skills en memory/skills-used.md, separado del estado operativo.

## Continuación reproducible

Workspace: C:/Users/algor/.codex/worktrees/cyber-neo-27/skills-library
Branch: feat/cyber-neo-27-controls
Base/HEAD: edddfe934ca317a05340a6483ec38782f5590380
Estado: cambios de candidata preparados; sin commit.
Leer primero: docs/cyber-neo-27-update/receipt.json, exception-proposal.md, independent-security-review.md; después SKILL.md y sus referencias nuevas.
Siguiente decisión: aprobar o rechazar el alcance puntual de la propuesta de excepciones. No instalar, promover, publicar ni desplegar mientras el gate esté DENY.

```text
=== NEXT_SESSION_BOOTSTRAP ===
Workspace: C:/Users/algor/.codex/worktrees/cyber-neo-27/skills-library
Product/System: cyber-neo 0.2.0 candidate
Workspace Type: worktree / external-development-workspace
Branch: feat/cyber-neo-27-controls
HEAD: edddfe9
Last Commits: edddfe9 docs: add operational Skills Library usage guide (#13)
Completed Phase: isolated update and local validation; security gate failed
Gate: BLOCKED_BY_SECURITY_GATE
Known Issues: pinned gate DENY100/0critical/62issues; three symlink regression cases skipped
Pending Decisions: exact-file exception scope; later push/PR/promotion; deployment separately
Protected Sources: C:/skills-library; original user-supplied PDF
Next Authorized Phase: awaiting decision on exact-file exceptions
Files To Read First: docs/cyber-neo-27-update/review.md; receipt.json; exception-proposal.md; independent-security-review.md
Forbidden Actions: suppress or weaken gate; promote or deploy while DENY; push/merge without separate authority
First Command: C:/skills-library/devops/mias/controlled-monorepo-workflow/scripts/workspace-preflight.ps1 -Path C:/Users/algor/.codex/worktrees/cyber-neo-27/skills-library
=== END_BOOTSTRAP ===
```

BLOCKED_BY_SECURITY_GATE
