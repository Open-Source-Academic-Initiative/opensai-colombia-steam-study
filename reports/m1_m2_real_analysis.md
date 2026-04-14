# Análisis real M1 vs M2

Resultados sobre el panel real construido con fuentes oficiales abiertas de MinTIC, MEN y datos.gov.co.

| Lag | n | Pearson | Spearman | Beta FE M1_lag | p aprox |
|---:|---:|---:|---:|---:|---:|
| 4 | 165 | 0.1359 | 0.2177 | 0.011359 | 0.4495 |
| 8 | 194 | 0.1001 | 0.3732 | 0.006575 | 0.5014 |
| 12 | 162 | 0.0346 | 0.1806 | 0.019752 | 0.0358 |

## Notas
- Correlaciones calculadas sobre observaciones con `M1` rezagado disponible y `M2` observado.
- La regresión FE usa de-mean de dos vías por departamento y periodo, con controles de internet fijo y PIB anual replicado por trimestre.
- El p-valor es aproximado con cola normal, no t exacta, debido a la ausencia de SciPy.
- M3 no se estimó porque no se obtuvo una serie pública nacional trimestral departamental verificable desde RUES/Confecámaras con CIIU tecnológico en acceso abierto.
