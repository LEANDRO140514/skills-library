# Cyber Neo: excepciones aprobadas y validación repetida

Mode: EXECUTE — worktree / external-development-workspace. Fecha: 10 de diciembre de 2026.

**Resultado: REVIEW, 45/100, 0 hallazgos críticos y 5 alertas restantes.** Antes de aplicar las excepciones, el resultado era DENY, 100/100 y 62 alertas.

## Excepciones aplicadas

Se aplicaron exclusivamente las 11 rutas y hashes de la propuesta aprobada por el usuario. El manifiesto `docs/scan-exceptions/cyber-neo.json` conserva la autorización y los hashes; `scripts/prepare-skill-scan.py` comprueba todos antes de generar una copia de análisis y vuelve a comprobarlos en la copia antes de excluirlos.

Los 11 archivos originales permanecen intactos. Una ruta inesperada, archivo ausente, hash cambiado o enlace invalida la preparación. No se excluyen carpetas completas, archivos futuros, SKILL.md, check_lockfiles.py, tests/ ni evals/. La normalización de CRLF a LF corresponde a los hashes de blobs Git aprobados.

El runner local y el paso de preparación de CI llaman al mismo mecanismo. También se añadieron disparadores para que cambiar esa infraestructura o el manifiesto vuelva a ejecutar la validación de Cyber Neo. La versión fijada 2.9.6 y los umbrales permanecen iguales.

## Comprobaciones

| Comprobación | Resultado |
|---|---|
| Hashes aprobados, disco e índice Git | 11 de 11 coinciden |
| Pruebas del mecanismo de excepciones | 9 aprobadas, 0 fallos |
| Regresiones de Cyber Neo | 12 aprobadas, 3 omitidas por falta de permiso para crear enlaces simbólicos, 0 fallos |
| Preparación local frente a preparación de CI | Mismos 11 excluidos y mismos 12 archivos conservados, comprobados por contenido |
| YAML y bloques de shell del workflow | Sintaxis comprobada localmente |
| Runner Bash | Sintaxis aprobada |
| Formato de _INDEX.csv | Lint aprobado; archivo sin cambios |
| SkillSpector 2.9.6 --no-llm | Exit 0 del runner: REVIEW / CAUTION, 45 puntos, 0 críticos, 5 alertas |

No se ejecutó un workflow en GitHub: se comprobó localmente su preparación y sintaxis. No se repitieron las evaluaciones de modelos de la fase anterior, porque esta fase no modifica el contenido de la skill.

## Interpretación del resultado

El gate deja de bloquear por puntuación, pero **REVIEW no equivale a ALLOW ni a promoción aprobada**. La regla de la biblioteca exige revisión contextual y aceptación/waiver explícito antes de una promoción futura.

Permanecen dos AST4 (ejecuciones del escáner con argumentos fijos y shell=False en pruebas), un LP1 (modelo de permisos de esas pruebas), un EA3 (una prohibición de ampliar el alcance) y un EA1 (comentario sobre el riesgo de scripts de instalación). Se documentó el contexto; ninguno recibió una excepción adicional ni un waiver nuevo.

El escáner inspecciona completamente 11 de los 12 componentes conservados (91,7% del subconjunto). La prosa de evals/evals.json queda fuera del análisis estático de patrones por comportamiento propio de la versión fijada. Los 11 archivos excluidos por autorización son adicionales a esa limitación y se identifican en el recibo. Los analizadores semánticos siguen desactivados por --no-llm. No se presenta esa cobertura como cobertura completa de los 23 archivos originales ni como certificación de seguridad.

## Límites y estado

- Cambios preparados solo en `feat/cyber-neo-27-controls`, sobre el worktree adjunto al chat.
- No se cambió el registro canónico ni se escribió un nuevo scan_waiver en _INDEX.csv.
- No hubo promoción, instalación, despliegue, commit, push, PR ni merge.
- La copia canónica C:/skills-library conserva su rama y cambios preexistentes.
- La propuesta original y el recibo DENY anterior se conservan como evidencia histórica; el recibo vigente refleja REVIEW 45.

Esta fase solicitada está completada. El siguiente paso, fuera de esta autorización, es resolver la revisión contextual antes de considerar una futura promoción. El despliegue sigue siendo otra autorización independiente.

## Actualización: revisión contextual completada

La revisión solicitada posteriormente clasificó las cinco alertas como falsos positivos y no identificó correcciones obligatorias de Cyber Neo por los comportamientos denunciados. La causa de LP1 se reprodujo en el lector de permisos de SkillSpector2.9.6. Detalle en `five-alert-review.md`; dos pruebas dirigidas aprobadas y28 archivos de entrada conservados.

El resultado automático sigue siendo REVIEW45. No se otorgó waiver ni se añadieron exclusiones; no hubo promoción o despliegue. El texto anterior conserva el resultado de la fase de validación de excepciones. La revisión contextual ahora está completa; falta decidir su aceptación/waiver en una fase posterior.

## Actualización: waiver aprobado y preparación verificada

El usuario aprobó el waiver de las cinco alertas. Ya está registrado en la fila candidata de _INDEX.csv como review45. El hash canónico y el waiver pasaron el verificador oficial contra un commit local. Detalle vigente en `promotion-readiness.md`, `waiver-approval.md` y sus recibos JSON. No se promovió ni desplegó;el CI alojado y la autorización de publicación/merge siguen para la siguiente fase.

READY_FOR_PROMOTION
