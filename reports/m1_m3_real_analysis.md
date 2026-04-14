# Análisis real M1 vs M3

Resultados sobre el panel parcial `M3` construido con CONFECÁMARAS filtrado por CIIU tecnológico y regla mínima de un año de operación documentada.

| Lag | n | Pearson | Spearman | Beta FE M1_lag | p aprox |
|---:|---:|---:|---:|---:|---:|
| 20 | 81 | 0.1698 | 0.4546 | -0.000026 | 0.6054 |
| 24 | 54 | 0.1072 | 0.4340 | -0.000071 | 0.2066 |
| 28 | 28 | 0.1316 | 0.4492 | NA | NA |
| 32 | 0 | nan | nan | NA | NA |

## Notas
- Lags evaluados: 20, 24, 28 y 32 trimestres, coherentes con un efecto esperado de 5 a 8 años.
- La territorialización de `M3` usa la jurisdicción de la cámara de comercio como proxy departamental y excluye cámaras multi-departamento ambiguas.
- El panel es parcial dentro del rango analítico vigente `2015-2024`: no cubre todos los departamentos en todos los periodos bajo el criterio de un año mínimo documentado.
- Cuando la especificación FE completa fue singular, se usó una versión reducida eliminando controles colineales.

## Especificaciones FE usadas

- Lag 20: m1_lag_dm, internet_dm, pib_dm
- Lag 24: m1_lag_dm, internet_dm, pib_dm
- Lag 28: m1_lag_dm
- Lag 32: 
