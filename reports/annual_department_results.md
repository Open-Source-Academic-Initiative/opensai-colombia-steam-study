# Resultados anuales departamentales

La reestimación anual agrega el panel `departamento × semestre` a `departamento × año` para alinear la inferencia con la semántica temporal real de `M1`.

## Decisión metodológica

- `M1` no es semestral homogéneo en toda la serie 2015-2024; por eso la inferencia principal complementaria se reestima en frecuencia anual.
- `M2` se suma por año desde el panel corregido SNIES.
- `M3` se suma por año desde el panel departamental vigente.
- Los controles usan promedio anual de internet fijo y promedio anual de PIB replicado desde la fuente anual original.

## M1 -> M2 anual

| Lag años | n | Pearson | Spearman | Beta FE M1_lag | p aprox | Controles FE |
|---:|---:|---:|---:|---:|---:|---|
| 1 | 229 | 0.1739 | 0.3755 | -0.0461 | 0.2981 | m1_lag_dm, internet_dm, pib_dm |
| 2 | 226 | 0.1640 | 0.4873 | 0.0175 | 0.5731 | m1_lag_dm, internet_dm, pib_dm |
| 3 | 194 | 0.1478 | 0.4634 | 0.0776 | 0.0198 | m1_lag_dm, internet_dm, pib_dm |

## M1 -> M3 anual

| Lag años | n | Pearson | Spearman | Beta FE M1_lag | p aprox | Controles FE |
|---:|---:|---:|---:|---:|---:|---|
| 5 | 120 | 0.1910 | 0.5387 | 0.0001 | 0.6396 | m1_lag_dm, internet_dm, pib_dm |
| 6 | 90 | 0.1881 | 0.5697 | -0.0003 | 0.0523 | m1_lag_dm, internet_dm, pib_dm |
| 7 | 60 | 0.1580 | 0.5733 | -0.0001 | 0.1348 | m1_lag_dm, internet_dm, pib_dm |
| 8 | 30 | 0.1569 | 0.6265 |  |  | m1_lag_dm |

## Archivos

- Panel anual: `data/processed/panel_annual_m1_m2_m3_controls.csv`
- Resultados anuales `M1 -> M2`: `data/processed/m1_m2_annual_results.csv`
- Resultados anuales `M1 -> M3`: `data/processed/m1_m3_annual_results.csv`
- Totales anuales nacionales: `data/processed/national_annual_totals_panel.csv`
- Totales acumulados por departamento: `data/processed/department_annual_totals.csv`

## Lectura

- Esta reestimación anual es metodológicamente más coherente para `M1` que la versión semestral.
- Debe leerse como una capa complementaria que corrige la falsa precisión temporal de `M1`, no como un reemplazo de toda la trazabilidad departamental previa.
