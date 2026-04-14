# Ejecución real del plan

## Alcance ejecutado
- Se descargaron y procesaron fuentes primarias abiertas reales para `M1`, `M2`, `M3` y dos controles:
- `M1`: dataset oficial `Computadores Para Educar` de MinTIC en `datos.gov.co` (`pyqj-s96k`), con cortes mensuales y cobertura 2010–2022.
- `M2`: bases oficiales SNIES de `Estudiantes matriculados en primer curso` 2015–2024, descargadas desde el índice de bases consolidadas del MEN.
- `M3`: dataset nacional `CONFECÁMARAS/RUES` `c82u-588k`, filtrado por CIIU tecnológico, estado activo, fecha de matrícula 2015–2024 y permanencia mínima de un año documentado.
- Control 1: accesos de internet fijo agregados por departamento y trimestre desde `n48w-gutb`.
- Control 2: PIB departamental a precios constantes de 2015 desde `kgyi-qc7j`, agregado por departamento y año.

## Transformaciones aplicadas
- `M1` se agregó a `departamento × trimestre` sumando PC y tabletas reportados por corte mensual.
- `M2` se restringió a `pregrado` y se clasificó STEAM con una regla conservadora:
- inclusión de campos CINE amplios `05`, `06` y `07`;
- retrocompatibilidad 2015–2023 mediante un cruce `NBC -> CINE` derivado de 2024;
- inclusión del campo `02` solo cuando el programa o NBC muestra componente tecnológico explícito.
- `M2` se desagregó de semestre a trimestre distribuyendo 50/50 el flujo semestral entre los dos trimestres del semestre.
- El PIB anual se replicó a los cuatro trimestres del año como control estructural.
- `M3` se territorializó por jurisdicción de cámara de comercio como proxy departamental y se excluyeron jurisdicciones ambiguas multi-departamento.

## Validación en cuatro pasadas
- Revisión 1: trazabilidad física de archivos y rutas.
- Revisión 2: verificación de estructura, encabezados y compatibilidad entre años.
- Revisión 3: pruebas de consistencia de contenido y spot checks sobre series reales.
- Revisión 4: coherencia analítica sobre el panel final y estimación estadística real para `M1` vs `M2`.

## Resultado analítico real disponible
- Correlación y FE `M1 -> M2`:
- lag 4: Pearson `0.1359`, Spearman `0.2177`, beta FE `0.011359`, `p≈0.4495`
- lag 8: Pearson `0.1001`, Spearman `0.3732`, beta FE `0.006575`, `p≈0.5014`
- lag 12: Pearson `0.0346`, Spearman `0.1806`, beta FE `0.019752`, `p≈0.0358`
- Correlación y FE `M1 -> M3`:
- lag 20: Pearson `0.1698`, Spearman `0.4546`, beta FE `-0.000026`, `p≈0.6054`
- lag 24: Pearson `0.1072`, Spearman `0.4340`, beta FE `-0.000071`, `p≈0.2066`
- lag 28: Pearson `0.1316`, Spearman `0.4492`, FE no identificable
- lag 32: sin observaciones utilizables

## Brechas reales detectadas
- El dataset abierto de `M1` no publica un campo usable de conectividad asociada por institución.
- `M3` sí pudo construirse con `CONFECÁMARAS/RUES`, pero con una limitación importante: el dataset nacional no trae departamento explícito y obligó a usar la jurisdicción de la cámara como proxy territorial.
- En consecuencia, `M3` quedó ejecutado de forma real pero parcial/conservadora, no como una serie departamental perfecta directamente observada en la fuente nacional.
