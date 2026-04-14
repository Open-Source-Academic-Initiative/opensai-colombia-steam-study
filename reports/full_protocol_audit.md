# Auditoría integral de replicabilidad y trazabilidad

## Alcance

Se auditó el manuscrito [final_paper_ieee.tex](/home/andres/Estudio/reports/final_paper_ieee.tex), sus datos crudos locales, los scripts de procesamiento y los artefactos derivados, siguiendo el protocolo de cinco fases solicitado: extracción documental, verificación de fuentes primarias, reproducción del procesamiento, validación de resultados y dictamen con cadena de custodia.

## Fase 1. Extracción documental

### Ficha de auditoría

| Componente | Fuente declarada | Cobertura declarada | Frecuencia declarada | Transformaciones declaradas |
|---|---|---|---|---|
| `M1` entrega de equipos | CPE datos abiertos `pyqj-s96k` + comunicados CPE/MinTIC para 2023-2024 | 2015-2024 | Semestral en panel base; anual en inferencia principal corregida | suma de computadores y tabletas; exclusión de fechas inválidas; reparto `50/50` para 2015-2019; consolidación estricta nacional 2023-2024 |
| `M2` matrícula STEAM | SNIES bases consolidadas de primer curso | 2015-2024 | Semestral en panel base; anual en inferencia principal | filtro a pregrado; clasificación STEAM por CINE 05/06/07 y regla conservadora NBC→CINE |
| `M3` firmas tecnológicas | Confecámaras/RUES `c82u-588k` filtrado | 2015-2024 | Semestral en panel base; anual en inferencia principal | filtro CIIU; estado activo; permanencia mínima de un año; proxy territorial por cámara |
| Control 1 | Internet fijo `n48w-gutb` | 2015-2024 | Trimestral original | promedio a semestre y luego a año |
| Control 2 | PIB departamental `kgyi-qc7j` | 2015-2024 | Anual | réplica de valor anual en ambos semestres del panel base |

### Modelos y resultados declarados

- Panel ecológico `departamento × semestre` como base de integración.
- Reestimación inferencial principal en `departamento × año` por problemas de semántica temporal de `M1`.
- Correlaciones de Pearson y Spearman.
- Modelos con efectos fijos bidireccionales por departamento y año mediante transformación `de-mean`.
- `M1 -> M2`: lags de `1`, `2` y `3` años.
- `M1 -> M3`: lags de `5`, `6`, `7` y `8` años.
- Robustez declarada: exclusión de Bogotá, winsorización, logaritmos, placebos temporales y muestra balanceada.

## Fase 2. Verificación de fuentes primarias

### Verificación de disponibilidad y correspondencia

Se verificó correspondencia entre lo declarado en el paper, los archivos crudos locales y los portales oficiales citados:

- SNIES bases consolidadas: página oficial del MEN/SNIES disponible y con enlaces a bases 2015-2024.
- CPE datos abiertos: identificado en el paper como `pyqj-s96k`.
- Internet fijo MinTIC: identificado en el paper como `n48w-gutb`.
- PIB departamental DANE en datos.gov.co: identificado en el paper como `kgyi-qc7j`.
- Confecámaras/RUES en datos.gov.co: identificado en el paper como `c82u-588k`.

### Estado de verificabilidad por fuente

| Fuente | Estado |
|---|---|
| `M1` CPE crudo local 2015-2022 | Verificable localmente |
| `M1` complemento 2023-2024 CPE/MinTIC | Parcialmente verificable; se dispone de matriz de doble verificación pero no de microdato departamental abierto |
| `M2` SNIES 2015-2024 | Verificable localmente |
| `M3` Confecámaras filtrado | Verificable localmente para el subconjunto extraído, no para la consulta original completa |
| Internet fijo | Verificable localmente |
| PIB departamental | Verificable localmente |

### Limitación de vintage

No fue posible verificar plenamente la `vintage` exacta de cada serie en la fecha de redacción del paper porque:

- los archivos locales no incluyen metadatos de descarga o timestamp de extracción desde el portal oficial;
- los portales citados no ofrecen aquí un snapshot inmutable asociado al manuscrito;
- los complementos 2023-2024 de `M1` provienen de documentos institucionales anuales, no de una base transaccional congelada.

Conclusión de fase 2: las fuentes son auténticas y primarias, pero la validación de versión histórica exacta es **parcial**.

## Fase 3. Reproducción del procesamiento

### Scripts auditados

- `scripts/build_semester_panel.py`
- `scripts/rebuild_m1_from_raw.py`
- `scripts/rebuild_m2_from_snies.py`
- `scripts/analyze_annual_department.py`
- `scripts/regenerate_consolidated_figures.py`

### Reproducción efectiva

Se reprodujo el procesamiento de dos formas:

1. lectura directa de los scripts y reconstrucción en memoria de las funciones críticas;
2. reejecución de la reestimación anual y de la regeneración de figuras sobre los artefactos vigentes.

### Hallazgos metodológicos confirmados

- `M1` no tiene frecuencia semestral homogénea en 2015-2024.
- `2015-2019` son efectivamente cortes anuales de diciembre y no flujos semestrales observados.
- `2021` contiene `1.119` filas con `fecha_corte = 1900-01-01`, equivalentes a `22.048` dispositivos; la exclusión está justificada.
- `2020-2022` sí deben tratarse como observación mensual irregular agregada al semestre correspondiente.
- `M2` tenía históricamente un bug de parser ya corregido: `2020-2022` usan la columna `PRIMER CURSO`.

### Equivalencia de reconstrucción

- El panel anual reconstruido coincide con el CSV almacenado en contenido numérico. La única discrepancia detectada fue de serialización `número vs texto`, no de valor.
- Las tablas `m1_m2_annual_results.csv` y `m1_m3_annual_results.csv` fueron reproducidas exactamente desde el script analítico.

## Fase 4. Validación de resultados

### Validación del núcleo inferencial

Los resultados replicados coincidieron exactamente con los CSV publicados:

| Relación | Lag | Beta FE replicado | p aprox replicado | Estado |
|---|---:|---:|---:|---|
| `M1 -> M2` | 1 | `-0.0460726569` | `0.2980521454` | Coincidencia exacta |
| `M1 -> M2` | 2 | `0.0175321726` | `0.5731171984` | Coincidencia exacta |
| `M1 -> M2` | 3 | `0.0775915693` | `0.0197949148` | Coincidencia exacta |
| `M1 -> M3` | 5 | `0.0000751668` | `0.6396202272` | Coincidencia exacta |
| `M1 -> M3` | 6 | `-0.0002566994` | `0.0522801889` | Coincidencia exacta |
| `M1 -> M3` | 7 | `-0.0001352819` | `0.1347630038` | Coincidencia exacta |

### Métricas de divergencia

- Tablas inferenciales anuales: `RMSE = 0`, `MAE = 0`, diferencia porcentual punto a punto `= 0%` respecto a los CSV publicados.
- Panel anual reconstruido vs CSV vigente: divergencia material `= 0`; diferencia observada solo en tipado/serialización.

### Discrepancia material detectada

Se detectó una inconsistencia en el texto del manuscrito, no en los datos ni en los modelos:

- el párrafo de concentración territorial de `M2` conservaba cifras antiguas;
- los valores correctos en los artefactos vigentes son:
  - Bogotá: `1.046.191`
  - Antioquia: `428.721`
  - Valle del Cauca: `211.410`
  - Santander: `165.209`
  - Atlántico: `164.472`
- el texto previo subreportaba esos acumulados entre `40.27%` y `42.23%`.

Esta discrepancia fue corregida en [final_paper_ieee.tex](/home/andres/Estudio/reports/final_paper_ieee.tex) y recompilada al PDF.

### Otras observaciones de validación

- La cobertura de internet fijo es incompleta en `2015` y casi nula en `2016`, lo que reduce el tamaño muestral de modelos con controles y debe considerarse una limitación real del panel.
- `M1` no tiene observación departamental abierta utilizable en `2023-2024`; por eso la serie estricta solo corrige lectura nacional agregada, no el panel departamental.
- `M3` sigue dependiendo de un proxy territorial por jurisdicción de cámara, por lo que su validez geográfica es parcial aunque trazable.

## Fase 5. Dictamen y trazabilidad

### Veredicto

**Parcialmente verificado.**

### Justificación del veredicto

El estudio es parcialmente verificado, y no plenamente verificado, por cuatro razones:

1. el núcleo inferencial anual y los artefactos principales sí son replicables con coincidencia exacta;
2. la semántica temporal corregida de `M1` está adecuadamente documentada y reproducida;
3. la `vintage` exacta de las fuentes no es plenamente verificable con la evidencia archivada en el workspace;
4. el manuscrito contenía al menos una discrepancia descriptiva material que debió corregirse durante esta auditoría.

Si el criterio de verificación se restringe a los resultados cuantitativos principales, el núcleo analítico queda **verificado**. Si el criterio incluye integridad editorial total del paper y trazabilidad histórica de versión de fuente, el estado global es **parcialmente verificado**.

### Recomendaciones para elevar el dictamen a “Verificado”

- conservar snapshots inmutables de cada fuente con fecha de descarga y hash en el momento de construcción del estudio;
- archivar metadatos de consulta o exportación para `M3`;
- documentar explícitamente la pérdida de muestra por cobertura de internet fijo en el cuerpo del paper;
- depositar datos derivados y scripts con DOI;
- congelar una versión final del paper tras esta corrección editorial.

### Cadena de custodia

La cadena de custodia con hashes SHA-256, tamaños y timestamps se dejó en:

[audit_chain_of_custody.csv](/home/andres/Estudio/data/processed/audit_chain_of_custody.csv)

