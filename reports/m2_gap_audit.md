# Auditoría del vacío de M2 en 2020-2022

## Hallazgo

- Las bases SNIES 2020-2022 sí contienen información de matrícula de primer curso.
- El hueco provino del parser: buscaba `MATRICULADOS_PRIMER_CURSO` o `PRIMER_CURSO_<año>`, pero en 2020-2022 la columna se llama simplemente `PRIMER CURSO`.

## Efecto

- Celdas `M2` antes: `643`.
- Celdas `M2` después: `643`.
- La ausencia de matrícula en `2020-2022` era un fallo de extracción, no un cero real del sistema.

## Filas leídas por año

| Año | Filas vistas |
|---:|---:|
| 2015 | 35453 |
| 2016 | 42067 |
| 2017 | 44255 |
| 2018 | 40918 |
| 2019 | 44180 |
| 2020 | 45342 |
| 2021 | 47221 |
| 2022 | 47273 |
| 2023 | 50248 |
| 2024 | 53859 |

## Comparación de periodos clave

| Periodo | M2 anterior | M2 corregido |
|---|---:|---:|
| 2019S1 | 146068 | 146068 |
| 2019S2 | 115905 | 115905 |
| 2020S1 | 156309 | 156309 |
| 2020S2 | 118398 | 118398 |
| 2021S1 | 176015 | 176015 |
| 2021S2 | 136060 | 136060 |
| 2022S1 | 157913 | 157913 |
| 2022S2 | 142551 | 142551 |
| 2023S1 | 179316 | 179316 |
| 2023S2 | 168135 | 168135 |
