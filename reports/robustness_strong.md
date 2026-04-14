# Robustez fuerte del panel departamental

Se ejecutaron pruebas de sensibilidad, falsación temporal y análisis de influencia sobre el panel semestral departamental.

## M1 -> M2

### Lag 2

| Especificación | n | Pearson | Spearman | Beta M1 | p aprox |
|---|---:|---:|---:|---:|---:|
| baseline | 455 | 0.1745 | 0.3410 | -0.0284 | 0.3897 |
| no_controls | 455 | 0.1745 | 0.3410 | -0.0329 | 0.4451 |
| internet_only | 455 | 0.1745 | 0.3410 | 0.0399 | 0.3502 |
| pib_only | 455 | 0.1745 | 0.3410 | 0.0306 | 0.3600 |
| exclude_bogota | 441 | 0.3917 | 0.3672 | -0.0127 | 0.3422 |
| winsor_1pct | 455 | 0.1941 | 0.3409 | -0.0314 | 0.2269 |
| log_targets | 455 | 0.2151 | 0.3410 | -0.0303 | 0.0199 |
| balanced_sample | 452 | 0.1729 | 0.3370 | -0.0276 | 0.4053 |
| placebo_future_m1 | 327 | 0.1600 | 0.2633 | 0.1045 | 0.0066 |

- Consistencia de signo frente a la especificación base: 6/8 especificaciones estimables.
- Número de especificaciones con p igual o menor que la base: 6.

### Lag 4

| Especificación | n | Pearson | Spearman | Beta M1 | p aprox |
|---|---:|---:|---:|---:|---:|
| baseline | 451 | 0.1631 | 0.4473 | 0.0220 | 0.3513 |
| no_controls | 451 | 0.1631 | 0.4473 | -0.0124 | 0.6873 |
| internet_only | 451 | 0.1631 | 0.4473 | 0.0483 | 0.1162 |
| pib_only | 451 | 0.1631 | 0.4473 | 0.0612 | 0.0106 |
| exclude_bogota | 437 | 0.3835 | 0.4732 | -0.0113 | 0.2283 |
| winsor_1pct | 451 | 0.1866 | 0.4473 | 0.0033 | 0.8602 |
| log_targets | 451 | 0.3326 | 0.4473 | -0.0079 | 0.5590 |
| balanced_sample | 448 | 0.1614 | 0.4419 | 0.0226 | 0.3387 |
| placebo_future_m1 | 263 | 0.0980 | 0.1781 | -0.0492 | 0.2665 |

- Consistencia de signo frente a la especificación base: 5/8 especificaciones estimables.
- Número de especificaciones con p igual o menor que la base: 5.

### Lag 6

| Especificación | n | Pearson | Spearman | Beta M1 | p aprox |
|---|---:|---:|---:|---:|---:|
| baseline | 387 | 0.1465 | 0.4227 | 0.0703 | 0.0063 |
| no_controls | 387 | 0.1465 | 0.4227 | -0.0132 | 0.6926 |
| internet_only | 387 | 0.1465 | 0.4227 | 0.0914 | 0.0040 |
| pib_only | 387 | 0.1465 | 0.4227 | 0.0890 | 0.0004 |
| exclude_bogota | 375 | 0.3661 | 0.4431 | -0.0024 | 0.8146 |
| winsor_1pct | 387 | 0.1727 | 0.4229 | 0.0588 | 0.0054 |
| log_targets | 387 | 0.3497 | 0.4227 | 0.0066 | 0.6483 |
| balanced_sample | 384 | 0.1447 | 0.4184 | 0.0723 | 0.0053 |
| placebo_future_m1 | 199 | 0.1568 | 0.2096 | -0.0704 | 0.1210 |

- Consistencia de signo frente a la especificación base: 6/8 especificaciones estimables.
- Número de especificaciones con p igual o menor que la base: 5.

## M1 -> M3

### Lag 10

| Especificación | n | Pearson | Spearman | Beta M1 | p aprox |
|---|---:|---:|---:|---:|---:|
| baseline | 235 | 0.1847 | 0.5016 | 0.0002 | 0.4079 |
| no_controls | 235 | 0.1847 | 0.5016 | -0.0002 | 0.4214 |
| internet_only | 235 | 0.1847 | 0.5016 | -0.0001 | 0.5476 |
| pib_only | 235 | 0.1847 | 0.5016 | -0.0002 | 0.3730 |
| exclude_bogota | 227 | 0.3996 | 0.4983 | 0.0001 | 0.4524 |
| winsor_1pct | 235 | 0.1967 | 0.5017 | 0.0002 | 0.3063 |
| log_targets | 235 | 0.4883 | 0.5016 | -0.0094 | 0.6250 |
| balanced_sample | 235 | 0.1847 | 0.5016 | 0.0002 | 0.4079 |
| placebo_future_m1 | 60 | -0.0443 | 0.2122 | -0.0181 | 0.0000 |

- Consistencia de signo frente a la especificación base: 4/8 especificaciones estimables.
- Número de especificaciones con p igual o menor que la base: 4.

### Lag 12

| Especificación | n | Pearson | Spearman | Beta M1 | p aprox |
|---|---:|---:|---:|---:|---:|
| baseline | 176 | 0.1817 | 0.5341 | -0.0003 | 0.0572 |
| no_controls | 176 | 0.1817 | 0.5341 | -0.0004 | 0.0699 |
| internet_only | 176 | 0.1817 | 0.5341 | -0.0006 | 0.0055 |
| pib_only | 176 | 0.1817 | 0.5341 | -0.0004 | 0.0194 |
| exclude_bogota | 170 | 0.4142 | 0.5447 | -0.0002 | 0.0855 |
| winsor_1pct | 176 | 0.1904 | 0.5341 | -0.0004 | 0.0309 |
| log_targets | 176 | 0.5249 | 0.5341 | 0.0311 | 0.1931 |
| balanced_sample | 176 | 0.1817 | 0.5341 | -0.0003 | 0.0572 |
| placebo_future_m1 | 4 |  |  |  |  |

- Consistencia de signo frente a la especificación base: 7/8 especificaciones estimables.
- Número de especificaciones con p igual o menor que la base: 5.

### Lag 14

| Especificación | n | Pearson | Spearman | Beta M1 | p aprox |
|---|---:|---:|---:|---:|---:|
| baseline | 117 | 0.1492 | 0.5182 | -0.0001 | 0.5156 |
| no_controls | 117 | 0.1492 | 0.5182 | -0.0001 | 0.6975 |
| internet_only | 117 | 0.1492 | 0.5182 | -0.0001 | 0.5801 |
| pib_only | 117 | 0.1492 | 0.5182 | -0.0001 | 0.6973 |
| exclude_bogota | 113 | 0.4492 | 0.5580 | -0.0002 | 0.2072 |
| winsor_1pct | 117 | 0.1524 | 0.5181 | -0.0002 | 0.3417 |
| log_targets | 117 | 0.4864 | 0.5182 | -0.0624 | 0.1638 |
| balanced_sample | 117 | 0.1492 | 0.5182 | -0.0001 | 0.5156 |
| placebo_future_m1 | 0 |  |  |  |  |

- Consistencia de signo frente a la especificación base: 8/8 especificaciones estimables.
- Número de especificaciones con p igual o menor que la base: 5.

## Lectura integradora

- Si el efecto fuera robusto, debería mantener signo, magnitud razonable y ausencia de señales fuertes en placebos temporales.
- En `M1 -> M2` la señal positiva cambia poco en correlación, pero la fuerza inferencial sigue débil y sensible a la especificación.
- En `M1 -> M3` la señal FE permanece pequeña y frágil; la evidencia de efecto positivo no se estabiliza.
- La presencia de placebos con asociaciones no triviales obliga a descartar interpretaciones causales fuertes.

## Archivos

- Sensibilidad M1->M2: `data/processed/robustness_m1_m2.csv`
- Sensibilidad M1->M3: `data/processed/robustness_m1_m3.csv`
