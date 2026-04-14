# Auditoría de semántica de fuente para M1

## Diagnóstico central

La inconsistencia principal de `M1` no proviene ya de una suma aritmética mal hecha, sino de una incompatibilidad de frecuencia en la fuente original de `Computadores para Educar`.

La serie bruta local no es un panel semestral homogéneo para `2015-2024`:

- `2015-2019`: solo existe un corte válido en diciembre por año. Eso describe un total anual, no un flujo semestral observado.
- `2020-2022`: existen varios cortes mensuales válidos, agregables con más legitimidad a semestre.
- `2021`: además aparecen filas con `fecha_corte = 1900-01-01`; estas no representan una fecha real. Las filas positivas en esa fecha son duplicados exactos de `2021-11-30`.
- `2023-2024`: la fuente abierta observada deja de reportar entregas utilizables a nivel departamental; por eso la serie estricta complementa esos años con documentos oficiales anuales de CPE/MinTIC.

## Evidencia resumida

Cobertura temporal observada en la fuente bruta `M1`:

| Año | Meses válidos en fuente | Meses con filas positivas | Lectura metodológica |
|---:|---|---|---|
| 2015 | 12 | 12 | total anual |
| 2016 | 12 | 12 | total anual |
| 2017 | 12 | 12 | total anual |
| 2018 | 12 | 12 | total anual |
| 2019 | 12 | 12 | total anual |
| 2020 | 02,03,05,06,07,08,09,10,11,12 | 02,03,05,06,07,10,11,12 | flujo mensual irregular |
| 2021 | 01-12 | 01,02,03,04,05,07,08,09,10,11,12 | flujo mensual con duplicados inválidos |
| 2022 | 06-12 | 11 | flujo mensual extremadamente escaso |

Duplicados por fecha inválida en `2021`:

- `1.119` filas con `fecha_corte = 1900-01-01`
- `22.048` dispositivos asociados a esas filas
- `170` municipios con valor positivo en `1900-01-01`
- en los `170` casos, el valor positivo coincide exactamente con `2021-11-30`

## Implicación

El error de fondo en las figuras de línea era forzar una lectura semestral continua de `M1` para todo el periodo, cuando la fuente no soporta esa precisión temporal de forma homogénea.

Por esa razón, las figuras nacionales de tendencia se corrigen a frecuencia anual:

- `m1_observed_vs_strict`
- `m1_m2_semester_trends`
- `m1_m3_semester_trends`

Los nombres de archivo se conservan por compatibilidad con artefactos ya enlazados, pero el contenido gráfico ahora está agregado por año y lo indica explícitamente en el título y subtítulo.

## Estado metodológico

- La agregación anual elimina la falsa precisión semestral de `M1`.
- El panel semestral sigue existiendo para fines analíticos y departamentales, pero debe leerse con cautela porque antes de `2020` la temporalidad de `M1` es imputada, no observada semestralmente.
- La serie estricta sigue siendo necesaria para `2023-2024`, pues la fuente abierta no ofrece cobertura departamental utilizable en esos años.
