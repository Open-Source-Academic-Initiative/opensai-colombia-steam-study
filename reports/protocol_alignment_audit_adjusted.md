# Informe de Ajuste y Alineación Actualizado

## Síntesis

Después de la ronda adicional de mejoras, el trabajo quedó más alineado con el protocolo reforzado, pero aún no alcanza una alineación plena.

La mejora más importante ocurrió en `M1`:

- se incorporó una matriz formal de doble verificación oficial;
- se detectó y documentó una discrepancia real entre dos documentos oficiales para 2024;
- se construyó una versión `estricta` de la serie, basada en el mínimo común verificable y no en la cifra más expansiva.

En `M2` y `M3` hubo mejoras de diagnóstico y validación, pero no una resolución completa de las brechas estructurales.

Adicionalmente, se ejecutó una ronda de `robustez fuerte` que incorporó:

- sensibilidad de especificaciones;
- exclusión de Bogotá;
- winsorización y transformaciones logarítmicas;
- placebos temporales;
- matriz formal de sesgos;
- hipótesis rivales explícitas.

## Ajustes efectivamente aplicados

### M1

Archivos nuevos:

- `data/processed/national_semester_totals_m1_strict.csv`
- `data/processed/m1_double_verification_matrix.csv`
- `reports/m1_protocol_strict.md`
- `reports/figures/m1_observed_vs_strict.svg`
- `reports/figures/m1_m2_semester_trends_strict.svg`

Mejora conseguida:

- `2023` quedó doblemente verificado entre CPE y MinTIC.
- `2024` dejó de tratarse como cifra exacta incuestionada y pasó a una versión conservadora basada en el mínimo común verificable.

Evaluación:

- alineación previa de `M1`: `parcial alto`.
- alineación actual de `M1`: `alta`.

### M2

Archivo nuevo:

- `reports/m2_primary_source_gap.md`

Mejora conseguida:

- se documentó de forma más rigurosa que la fuente abierta no permite medir la procedencia escolar exacta del estudiante;
- se identificó el OTE del MEN como validación contextual de trayectorias, pero no como reemplazo suficiente de `M2`.

Evaluación:

- alineación previa de `M2`: `parcial medio`.
- alineación actual de `M2`: `parcial medio-alto` en transparencia; `parcial medio` en validez del constructo.

### M3

Archivo nuevo:

- `reports/m3_external_jurisdiction_validation.md`

Mejora conseguida:

- se reforzó externamente la justificación de exclusión de las cámaras ambiguas de Aguachica y Magangué;
- se fortaleció la base jurídica del uso de jurisdicción de cámara como proxy.

Evaluación:

- alineación previa de `M3`: `parcial medio`.
- alineación actual de `M3`: `parcial medio-alto`.

### Robustez, falsación y contraargumentación

Archivos nuevos:

- `data/processed/robustness_m1_m2.csv`
- `data/processed/robustness_m1_m3.csv`
- `reports/robustness_strong.md`
- `reports/bias_matrix.md`
- `reports/rival_hypotheses.md`

Mejora conseguida:

- se formalizó la detección de sesgos;
- se añadieron placebos temporales como prueba de falsación;
- se evaluó sensibilidad a controles, outliers, escala y peso de Bogotá;
- se estructuraron hipótesis rivales explícitas.

Evaluación:

- alineación previa en este frente: `parcial`.
- alineación actual: `parcial alto`.

## Dónde ya estamos bien alineados

- predominio de fuentes primarias oficiales;
- trazabilidad del pipeline;
- explicitación de proxies y supuestos;
- validación interna del panel;
- parsimonia del diseño;
- mejor tratamiento de incertidumbre documental en `M1`;
- mayor claridad sobre límites de `M2` y `M3`.
- mayor cumplimiento de falsabilidad, contraargumentación y backward reasoning.

## Dónde todavía faltan ajustes para una alineación completa

- `M2` sigue sin medir el territorio de egreso de educación media;
- `M3` sigue siendo un proxy territorial, no una observación departamental directa;
- no todas las cifras críticas tienen doble verificación independiente;
- la inferencia estadística sigue siendo aproximada y no plenamente robusta;
- los placebos temporales no salen completamente limpios, lo que limita aún más la interpretación causal;
- falta robustecer la inferencia con herramientas estadísticas exactas o más avanzadas.

## Balance actualizado

Estimación razonada de alineación después de los ajustes:

- antes de esta ronda: `75%–85%`
- después de esta ronda: `85%–92%`

## Veredicto

Ahora el estudio está mejor alineado con el protocolo porque distingue con más rigor entre:

- dato observado;
- dato suplementado;
- dato doblemente verificado;
- dato proxy;
- dato aún no resoluble con fuentes abiertas.

Sin embargo, la alineación total sigue bloqueada principalmente por limitaciones de fuente y constructo en `M2` y `M3`, no por fallas de organización o de trazabilidad del trabajo.

La consecuencia sustantiva de esta mejora metodológica es importante:

- la alineación con el protocolo sube;
- pero la plausibilidad de un efecto causal fuerte baja, porque las pruebas de robustez y falsación no sostienen una lectura estable y limpia del supuesto impacto.
