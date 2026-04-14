# Ajuste estricto de M1 bajo el protocolo reforzado

Este ajuste reemplaza la idea de `completar al máximo` por la de `conservar solo lo más robustamente verificable`.

## Decisiones

- `2023` se conserva como `60.000` anual, porque dos fuentes oficiales coinciden en `más de 60.000` equipos entregados.
- `2024` se reduce a `16.053` anual como mínimo común verificable entre dos fuentes oficiales; la expansión a `19.163` no quedó suficientemente consistente entre documentos oficiales.
- `2022` no se suplementa porque no se halló un cierre anual comparable de equipos efectivamente entregados.
- La asignación a semestres sigue siendo `50/50` por ausencia de observación semestral oficial.

## Implicación metodológica

La serie estricta es más conservadora que la serie suplementada anterior. Mejora la robustez documental, pero reduce cobertura y probablemente subestima entregas reales en 2024.

## Archivos

- Serie nacional estricta: `data/processed/national_semester_totals_m1_strict.csv`
- Matriz de doble verificación: `data/processed/m1_double_verification_matrix.csv`
- Figura M1 observado vs estricto: `reports/figures/m1_observed_vs_strict.svg`
- Figura M1 estricto vs M2: `reports/figures/m1_m2_semester_trends_strict.svg`
