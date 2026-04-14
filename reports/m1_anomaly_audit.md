# Auditoría metodológica de M1 y corrección de anomalías

## Hallazgos

- `2015-2019`: la fuente abierta solo aporta un corte anual de diciembre. El método anterior asignaba todo el año a `S2`, creando un patrón artificial de `S1 = 0`.
- `2021`: se detectaron `fecha_corte = 1900-01-01` en 1.119 filas, con `22.048` dispositivos asociados. Esas filas no representan una fecha válida y sesgaban `S1`.
- `2020-2022`: se conservaron como flujos observados por semestre a partir de las fechas válidas disponibles.

## Regla corregida

- Años con único corte anual válido (`2015-2019`): reparto `50/50` entre `S1` y `S2`.
- Fechas inválidas (`1900-01-01`): exclusión del agregado semestral.
- Fechas válidas mensuales (`2020-2022`): agregación al semestre correspondiente.

## Impacto en M1

- Celdas `M1` observadas antes: `363`.
- Celdas `M1` observadas después: `528`.
- Filas con fecha inválida excluidas: `1119`.
- Dispositivos asociados a fecha inválida excluidos: `22048`.

## Comparación de periodos clave

| Periodo | M1 anterior | M1 corregido |
|---|---:|---:|
| 2015S1 | 0 | 308199 |
| 2015S2 | 616398 | 308199 |
| 2016S1 | 0 | 129502.5 |
| 2016S2 | 259005 | 129502.5 |
| 2019S1 | 0 | 13012 |
| 2019S2 | 26024 | 13012 |
| 2021S1 | 105931 | 83883 |
| 2021S2 | 62013 | 62013 |
| 2022S1 | 0 | 0 |
| 2022S2 | 800 | 800 |
