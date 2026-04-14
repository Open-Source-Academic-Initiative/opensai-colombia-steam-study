# Resultados semestrales departamentales

El panel final quedó restringido a `departamento × semestre` con fuentes primarias abiertas y trazables.

- Panel: `660` filas.
- Cobertura observada: `M1` 528 celdas, `M2` 643 celdas, `M3` 579 celdas.
- Regla departamental de `M2`: departamento de oferta del programa (única geografía departamental pública disponible en la fuente abierta oficial).

## M1 -> M2

| Lag semestres | n | Pearson | Spearman | Beta FE M1_lag | p aprox | Controles FE |
|---:|---:|---:|---:|---:|---:|---|
| 2 | 455 | 0.1745 | 0.3410 | -0.0284 | 0.3897 | m1_lag_dm, internet_dm, pib_dm |
| 4 | 451 | 0.1631 | 0.4473 | 0.0220 | 0.3513 | m1_lag_dm, internet_dm, pib_dm |
| 6 | 387 | 0.1465 | 0.4227 | 0.0703 | 0.0063 | m1_lag_dm, internet_dm, pib_dm |

## M1 -> M3

| Lag semestres | n | Pearson | Spearman | Beta FE M1_lag | p aprox | Controles FE |
|---:|---:|---:|---:|---:|---:|---|
| 10 | 235 | 0.1847 | 0.5016 | 0.0002 | 0.4079 | m1_lag_dm, internet_dm, pib_dm |
| 12 | 176 | 0.1817 | 0.5341 | -0.0003 | 0.0572 | m1_lag_dm, internet_dm, pib_dm |
| 14 | 117 | 0.1492 | 0.5182 | -0.0001 | 0.5156 | m1_lag_dm, internet_dm, pib_dm |
| 16 | 58 | 0.1429 | 0.5666 | 0.0044 | 0.9821 | m1_lag_dm, internet_dm |

## Archivos generados

- Tabla `M1 -> M2`: `data/processed/m1_m2_semester_results.csv`
- Tabla `M1 -> M3`: `data/processed/m1_m3_semester_results.csv`
- Totales departamentales: `data/processed/department_semester_totals.csv`
- Totales nacionales por semestre: `data/processed/national_semester_totals.csv`
- Figura tendencias M1/M2: `reports/figures/m1_m2_semester_trends.svg`
- Figura tendencias M1/M3: `reports/figures/m1_m3_semester_trends.svg`
- Figura dispersión M1/M2: `reports/figures/m1_m2_semester_scatter.svg`
- Figura dispersión M1/M3: `reports/figures/m1_m3_semester_scatter.svg`
- Figura top departamentos M2: `reports/figures/top_departments_m2.svg`
- Figura top departamentos M3: `reports/figures/top_departments_m3.svg`

## Notas metodológicas

- `M2` sigue limitado a la geografía departamental pública disponible en la fuente abierta oficial: departamento de oferta del programa.
- `M3` usa proxy departamental por jurisdicción de cámara, con exclusión de cámaras ambiguas y permanencia mínima de un año documentado.
- Los p-valores se aproximan con cola normal por ausencia de SciPy; deben leerse como evidencia orientativa, no como inferencia final cerrada.
