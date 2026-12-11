# Cyber Neo: waiver aprobado para cinco falsos positivos

Fecha: 10 de diciembre de 2026. Registro en la rama candidata, no en main.

## Aprobación del usuario

> Sí, apruebo el waiver de las 5 alertas como falsos positivos. Regístralo para cyber-neo y verifica que quede lista para promoción, sin promover ni desplegar todavía.

La aprobación cubre las cinco alertas de la revisión contextual. No autoriza promoción, publicación de PR, merge, instalación ni despliegue.

## Resultado que se conserva

SkillSpector v2.9.6, --no-llm: 45/100, 0 críticos, 5 alertas. El veredicto permanece **review**, nunca allow. El waiver documenta la aceptación de falsos positivos; no borra alertas ni reduce la puntuación.

| Revisión | Regla | Archivo:línea | SHA-256 del blob Git revisado |
|---|---|---|---|
| R01 | AST4 | tests/test_scan_secrets.py:77 | E7F8169918FB13FBD3975AFBD77F363B8712B3EBF9D5623B0CF833F6C59AFD38 |
| R02 | AST4 | tests/test_scan_secrets.py:98 | E7F8169918FB13FBD3975AFBD77F363B8712B3EBF9D5623B0CF833F6C59AFD38 |
| R03 | LP1 | tests/test_scan_secrets.py:1 | E7F8169918FB13FBD3975AFBD77F363B8712B3EBF9D5623B0CF833F6C59AFD38 |
| R04 | EA3 | SKILL.md:45 | A25B6E88E70AFCA2D068F89559FA1FCE1721700D2AA8C13B6052BD3CC5BBFEA5 |
| R05 | EA1 | scripts/check_lockfiles.py:228 | F863F12350988AC3EE3D272E226AEADFD8205AD59DD7C3BDC6DDBC6293A58EC6 |

Justificación completa: `five-alert-review.md`. Registro legible por máquina: `waiver-approval.json`.

AST4×2 corresponde a pruebas sintéticas con argumentos fijos y shell=False. LP1 resulta de que el lector del escáner no reconoce Bash(...). EA3 coincide con una prohibición de ampliar autoridad. EA1 coincide con un comentario sobre hooks que el comprobador no ejecuta.

## Vigencia y límites

- Vinculado a Cyber Neo 0.2.0, al escáner fijado y a las reglas, ubicaciones y hashes de la tabla. Un hallazgo nuevo o un cambio en contenido/versión exige nueva validación y revisión; la aceptación no se extiende automáticamente.
- Las once exclusiones de alcance ya aprobadas siguen en su manifiesto separado, con comprobación de hash. Este waiver no agrega exclusiones ni modifica umbrales.
- La fila candidata de _INDEX.csv registra review, score45, versión, hash canónico, esta evidencia y el waiver aprobado. La fuente canónica C:/skills-library permanece protegida.
- La compatibilidad de permisos de un runtime no instalado sigue sin probarse. Tres pruebas de enlaces simbólicos se omiten por restricciones de Windows y permanecen documentadas; este waiver no las convierte en pruebas ejecutadas.
- La preparación y verificación local no sustituyen el CI de una futura PR ni la autorización explícita para merge/promoción. El despliegue es otra fase.
