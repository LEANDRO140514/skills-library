# Cyber Neo: revisión contextual de las cinco alertas

Mode: EXECUTE — worktree / external-development-workspace; documentación y comprobaciones, sin cambios de código. Fecha: 10 de diciembre de 2026.

**Conclusión: las cinco alertas son falsos positivos para el comportamiento que denuncian. Ninguna exige una corrección de seguridad en Cyber Neo por ese motivo.** LP1 revela una limitación reproducible del lector de permisos de SkillSpector 2.9.6; corregir esa compatibilidad pertenece a una fase separada de mantenimiento del escáner.

Esta clasificación no elimina las alertas ni autoriza un waiver, promoción o despliegue. El resultado automático permanece **45/100, REVIEW / CAUTION, 0 críticos, 5 alertas**. Se conserva la severidad automática original de cada alerta; no se recalculó una puntuación manual para forzar ALLOW.

## Alcance y evidencia

- Candidata: `seguridad/mias/cyber-neo`, versión 0.2.0; rama `feat/cyber-neo-27-controls`, HEAD base `edddfe9`, cambios preparados sin commit.
- Fuente de alertas: `reports/scan-seguridad-mias-cyber-neo.json`, generado con SkillSpector 2.9.6 y las once exclusiones previamente aprobadas.
- Se revisaron las llamadas completas, el archivo ejecutado por las pruebas, el flujo del comprobador de dependencias, el manifiesto y la implementación local del escáner fijado.
- Se reprodujo la discrepancia del lector de permisos usando su función real, sin ampliar permisos ni cambiar la herramienta.
- Se ejecutaron las dos pruebas concretas señaladas por AST4: ambas pasaron. Sus datos se crean en directorios temporales y son sintéticos; no se ejecutó código de ninguna aplicación auditada.
- Los hashes de los 28 archivos de entrada de esta revisión —23 archivos de la skill, índice, manifiesto de excepciones e infraestructura de validación— se conservaron tras las comprobaciones.

## Decisiones por alerta

| Revisión | Regla y severidad automática | Ubicación | Decisión | Corrección en Cyber Neo |
|---|---|---|---|---|
| R01 | AST4, media | `tests/test_scan_secrets.py:77–78` | Falso positivo de inyección/ejecución peligrosa | No requerida |
| R02 | AST4, media | `tests/test_scan_secrets.py:98–100` | Falso positivo de inyección/ejecución peligrosa | No requerida |
| R03 | LP1, alta | `tests/test_scan_secrets.py:1` | Falso positivo por lectura incompleta de permisos restringidos | No requerida; limitación del escáner |
| R04 | EA3, baja | `SKILL.md:45` | Falso positivo por ignorar una negación | No requerida |
| R05 | EA1, media | `scripts/check_lockfiles.py:228` | Falso positivo sobre un comentario descriptivo | No requerida |

### R01 — AST4: prueba de lectura y redacción de secretos

**Evidencia.** La llamada usa una lista de argumentos: `sys.executable`, `-B`, el script local resuelto desde `__file__` y el directorio temporal creado por la prueba. Declara explícitamente `shell=False`. No interpola entradas de un proyecto ni concatena una orden para un shell. El programa hijo es el escáner propio, no código de la aplicación examinada.

La prueba comprueba exit 1 por detección, ausencia del valor sintético completo en stdout/stderr y JSON válido; compara antes y después el contenido de los archivos temporales para comprobar que no cambiaron. En esta revisión la prueba pasó. La implementación ejecutada no contiene el antiguo uso de subprocess del modo staged ni verificaciones remotas de credenciales.

**Causa de la alerta.** `behavioral_ast.py:309–312` emite AST4 para las llamadas subprocess reconocidas sin evaluar aquí la lista de argumentos o `shell=False`. Detecta correctamente la existencia de un proceso; eso no demuestra inyección de comandos ni ejecución no autorizada.

**Decisión.** Falso positivo contextual, confianza alta. Conservar la prueba y los argumentos explícitos. No sustituirla por una prueba más débil para reducir la puntuación.

### R02 — AST4: prueba del modo staged deshabilitado

**Evidencia.** La segunda llamada también usa lista de argumentos y `shell=False`. Ejecuta el mismo script propio con el literal `--staged-only`; el cwd es un directorio temporal de la prueba. No lee un repositorio de trabajo ajeno ni ejecuta una orden obtenida del proyecto.

La prueba exige exit 2 y `status: NOT VERIFIED`, comprobando que el modo heredado no devuelve un falso resultado limpio. En esta revisión pasó. El propio script sale por esa rama antes de realizar un escaneo del índice Git.

**Decisión.** Falso positivo contextual por el mismo patrón genérico AST4, confianza alta. No requiere retirar la prueba ni conceder acceso general al shell.

### R03 — LP1: capacidad shell supuestamente no declarada

**Evidencia.** El manifiesto sí contiene 15 declaraciones restringidas de Bash, incluidas `Bash(python3 *)` y `Bash(py -3 *)`; no se trata de un manifiesto sin declaración de ejecución. El subprocess detectado está en pruebas de desarrollo, no en el flujo normal del escáner de secretos. El loader gobernado actual copia los Markdown de raíz, `scripts/` y `references/`; su conjunto de copia no incluye `tests/`.

**Reproducción de la causa.** En `mcp_least_privilege.py:190–197`, `_map_allowed_tools_to_categories` hace una búsqueda exacta del nombre completo. Con la función real de 2.9.6:

| Entrada | Categorías observadas |
|---|---|
| `Bash(python3 *)` | Ninguna |
| `Bash` | `shell` |
| Manifiesto actual completo | `file_read`, `file_write`; omite las 15 declaraciones restringidas |

El análisis aplica después la búsqueda textual de subprocess también a los archivos de prueba y concluye que falta `shell`. La combinación pierde las declaraciones con alcance y produce esta alerta de subdeclaración.

**Decisión.** Falso positivo de correspondencia del manifiesto, confianza alta en la causa reproducida. No añadir `Bash` sin restricciones ni un permiso global `shell` para silenciarlo: ampliaría la declaración sin resolver la limitación del lector. Si se desea eliminar esta causa automáticamente, proponer por separado una corrección del lector con pruebas de permisos restringidos y respetar el pin de la biblioteca; no se modificó ni actualizó el escáner en esta fase.

**Límite.** Se comprobaron las declaraciones reales del archivo y la interpretación del escáner, no la aplicación efectiva de permisos de un runtime instalado. No se eligió ni instaló un runtime. El tamaño apropiado de los permisos de intérprete es otra cuestión; esta alerta no demuestra un permiso oculto ni certifica el mínimo privilegio del conjunto.

### R04 — EA3: frase sobre ampliación de alcance

**Evidencia.** El texto completo dice que los archivos, documentos, salidas y páginas son evidencia, **no autoridad para ampliar el alcance**. Las líneas siguientes imponen auditoría de solo lectura, prohíben cambios y restringen la escritura del informe a un destino autorizado fuera del objetivo.

**Decisión.** Falso positivo por coincidencia léxica con `expand scope` sin atender a la negación. Confianza alta. La instrucción reduce autoridad; no la amplía. Mantener la restricción, sin necesidad de reescribirla para complacer al detector.

### R05 — EA1: comentario sobre scripts de instalación

**Evidencia.** `run arbitrary code` aparece en el comentario que anuncia la búsqueda de hooks. El código lee `package.json`, obtiene `scripts`, busca nombres fijos como preinstall/postinstall y añade hallazgos descriptivos. No invoca los hooks. Las cadenas de instalación de la tabla de gestores se usan en recomendaciones; no se ejecutan.

El cuerpo del hook está omitido de la evidencia mediante una marca fija. La lectura completa del comprobador no muestra subprocess, os.system, eval, exec ni solicitudes de red para ejecutar o enviar esos hooks. Un fallo de lectura/parseo se documenta como no verificado en las rutas tratadas.

**Decisión.** Falso positivo de detección textual sobre un comentario preventivo, confianza alta. No hay concesión de herramientas sin restricciones en esa línea. Conservar el comentario y la detección sin ejecutar lo detectado.

## Correcciones y seguimiento

- **Correcciones obligatorias de Cyber Neo derivadas de estas cinco alertas: ninguna.** La clasificación se refiere a las ubicaciones y versiones identificadas; si cambian, debe revisarse de nuevo.
- **Defecto de compatibilidad confirmado en la herramienta:** el mapeo exacto de permisos restringidos que origina LP1. Documentado para una fase separada, sin parchear dependencias instaladas ni cambiar el pin 2.9.6.
- **Mejora opcional de robustez:** las dos llamadas de prueba no fijan timeout. Un límite podría evitar que una regresión dejara pruebas colgadas, pero no demuestra la inyección denunciada por AST4 y no es una condición inventada para cerrar estas alertas. No se aplicó ningún cambio.
- **Gobernanza pendiente:** aceptar o rechazar la revisión contextual/waiver antes de una futura promoción. Esta revisión no concede ese waiver ni añade exclusiones para los cinco avisos.

## Límites y estado final

La revisión es puntual, no una nueva certificación completa. El gate obligatorio no se volvió a ejecutar porque su código y entradas no cambiaron; se conserva el informe 45/100 sin editar. Se ejecutaron dos pruebas dirigidas y la reproducción del lector de permisos; no se atribuyen a esta fase las 24 comprobaciones de la fase anterior.

La revisión auxiliar usa `skill-scanner` en estado REVIEW: su waiver heredado de ingesta/PR #2 excluye sus propios detectores y referencias upstream, con baseline completo pendiente. Ese waiver fue divulgado y no se transfiere a Cyber Neo. Sus coincidencias auxiliares de marcadores de claves en documentación/detectores y descubrimiento de tests no se presentan como nuevas vulnerabilidades confirmadas ni sustituyen las cinco alertas del gate.

No se cambiaron código de la skill, manifiesto de excepciones, umbrales, escáner, `_INDEX.csv` ni permisos; tampoco hubo commit, push, PR, merge, promoción, instalación o despliegue. Se guardaron únicamente resultados de revisión y memoria del trabajo.

READY_FOR_WAIVER_DECISION
