# Propuesta acotada de tratamiento de alertas — NO APLICADA

El resultado oficial sigue siendo DENY. Esta propuesta no instala la skill, no cambia umbrales ni sustituye la versión 2.9.6.

## Alcance propuesto para decisión humana

Revisar como posibles exclusiones de alcance solo los archivos de documentación/detección de la tabla siguiente, fijados al hash indicado. No excluir carpetas completas ni archivos futuros. El comportamiento ejecutable se revisó por separado y tiene pruebas de regresión; una exclusión no equivale a demostrar ausencia de riesgos.

| Ruta relativa a cyber-neo | Reglas detectadas | SHA-256 del blob Git |
|---|---|---|
| references/cicd-security.md | SC2, TM2 | EB18D7EDABDF77B63E41E465716DC74DC459C2419FEAC356E2AC5F647CC41A43 |
| references/controls-27.md | PE3 | F04C92ADF80DF267D762A1DB98C1379C282D11D00A073C57D9BD77A5A496C2F4 |
| references/cwe-top-25.md | TM1 | 7976054F5DFFFF682E1DD2EED6346F12F5FC6CF00CFD2A7A7657D86E7F1350B3 |
| references/iac-docker.md | PE3, PE4, RP1, TM4 | 456E6C3C8E52AC4F410987FAD2C858D30EC7EC185A4117BC5239D2B02F31A550 |
| references/lang-javascript.md | OH1, PE3 | E12C8C6D246C1DDF6B05B0A47BF7887AA840956A00CCA81FE840EA6A4BE7F8CA |
| references/lang-python.md | PE3, YR2 | 780110F04FD50C49A1949B7067CA8D78D9C75C9F07B09EABA84355A758B24AD7 |
| references/owasp-top-10.md | AR3 | DC61E13A630D4223DBDB0379102B406DBFF1BF31FCC2DEE025F188652B369CDB |
| references/secrets-patterns.md | P3, PE3 | 5D0E38BDD50DE967FA6300244D9621F08632690949C01BEAB2D009E1877D0EA6 |
| references/supply-chain.md | PE3 | E546D2C9D2F297C773821EBD24AEDE53582B57ECF5E53DA7F5A80DBB38F83B72 |
| references/web-security-patterns.md | PE3, SSRF1 | DB4014B240FEAE76A8694722297A454AF7C3214D1CCC43AD1347350C959B8F57 |
| scripts/scan_secrets.py | PE3 | 7E2409020A3BFA5228CAD30E11A0DCAA6EEF4E89BA3609E8708EF384EF06D062 |

No se propone excluir SKILL.md, check_lockfiles.py, tests/, evals/ ni otras rutas. Sus alertas requieren revisión puntual; no se presume qué puntuación resultaría.

## Condiciones antes de aplicar

1. Aprobación humana explícita de las rutas y motivos; una excepción existente para skill-scanner no se hereda.
2. Preparar un cambio revisable equivalente en el workflow de CI y en el runner local. Mantener el umbral y la versión. Si el hash revisado cambia, invalidar la excepción y volver a revisión.
3. Ejecutar otra vez el gate completo con el alcance aprobado, conservar resultado y revisar alertas restantes. Si da REVIEW, tramitar revisión/waiver explícito; si da DENY, no promover.
4. Solo después completar _INDEX.csv con Python/BOM único, hash del blob Git, resultado y referencia de revisión; ejecutar lint e index-check sobre el commit candidato.
5. Push/PR, aprobación/merge y deployment son etapas separadas. Ninguna está realizada o autorizada por esta propuesta.

Fuente de la regla: C:/skills-library/README.md, secciones Validate / False positive exceptions y Promote. Las excepciones requieren PR con rutas/reglas/motivo y registro de waiver. La documentación de una amenaza no autoriza ejecutarla.
