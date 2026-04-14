# Suplemento oficial de M1 con MinTIC / Computadores para Educar

Este suplemento no reemplaza el panel departamental base.
Su función es corregir el hueco nacional visible en `M1` para visualización agregada, usando solo cifras oficiales de `equipos entregados` publicadas por CPE/MinTIC.

## Reglas aplicadas

- Solo se usaron cifras de equipos efectivamente entregados, no de equipos adquiridos para entrega futura.
- `2023` se incorporó como cota inferior oficial: el comunicado reporta `más de 60.000` equipos entregados; se registró `60.000` como mínimo conservador.
- `2024` se incorporó con suma exacta de entregas reportadas en la rendición de cuentas: `16.055` a estudiantes, `1.639` para sedes y `1.469` para docentes, total `19.163`.
- La conversión a semestres fue `50/50` porque la fuente oficial disponible es anual, no semestral.
- `2022` no se suplementó porque no se encontró, en esta pasada, una cifra anual oficial comparable de equipos entregados que cumpliera el mismo criterio.

## Archivos generados

- Serie nacional suplementada: `data/processed/national_semester_totals_m1_supplemented.csv`
- Hechos oficiales base: `data/processed/m1_mintic_official_complements.csv`
- Gráfica M1 observado vs suplementado: `reports/figures/m1_observed_vs_supplemented.svg`
- Gráfica M1 suplementado vs M2: `reports/figures/m1_m2_semester_trends_supplemented.svg`

## Fuentes oficiales

- CPE 2023: https://www.cpe.gov.co/publicaciones/5448/computadores-para-educar-llego-a-mas-regiones-en-el-2023/
- CPE 2024: https://www.cpe.gov.co/publicaciones/5560/rendicion-de-cuentas-2024/
