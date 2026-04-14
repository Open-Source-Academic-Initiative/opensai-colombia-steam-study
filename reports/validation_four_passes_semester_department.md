# Validación en cuatro pasadas del panel semestral departamental

## Pasada 1. Integridad de fuentes y archivos
- Se confirmó la existencia del panel semestral departamental `panel_semester_m1_m2_m3_controls.csv` con 660 filas.
- Se confirmó la existencia de la validación por cámara `m3_camera_validation.csv` con 57 jurisdicciones observadas.
- La frecuencia final quedó fijada en `semestral` y el nivel territorial en `departamento`.

## Pasada 2. Coherencia estructural y temporal
- Cobertura con dato observado: `M1` 528 celdas, `M2` 643 celdas, `M3` 579 celdas.
- La regla departamental de `M2` quedó documentada como `departamento de oferta del programa (única geografía departamental pública disponible en la fuente abierta oficial)`.
- El panel conserva 2015S1–2024S2 como calendario común, con celdas vacías cuando la fuente primaria no reporta observación utilizable.

## Pasada 3. Validación territorial de M3
- Se mantuvo el proxy departamental por jurisdicción de cámara y se excluyeron 2 cámaras ambiguas: 19 MAGANGUE, 53 AGUACHICA.
- Se descartaron 7142 matrículas que no cumplieron permanencia mínima de un año documentado.
- Los cinco departamentos con más empresas tecnológicas nuevas retenidas fueron:
- Bogotá, D.C.: 12764
- Antioquia: 4315
- Valle del Cauca: 2616
- Atlántico: 1460
- Santander: 1118

## Pasada 4. Reproducibilidad analítica
- `M1 -> M2` se reestimó con lags semestrales 2, 4, 6.
- `M1 -> M3` se reestimó con lags semestrales 10, 12, 14, 16.
- Las especificaciones FE usan de-mean por departamento y semestre, con controles de internet fijo y PIB cuando la matriz es identificable.
- Las tablas y figuras finales fueron generadas directamente del panel departamental semestral ya validado.
