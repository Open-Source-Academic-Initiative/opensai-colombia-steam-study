# opensai-colombia-steam-study

Panel departamental (Colombia, 2015–2024): efecto rezagado de la entrega escolar de equipos de cómputo (**Computadores para Educar**) sobre la matrícula nueva en programas STEAM de pregrado (**SNIES**) y la creación de empresas de base tecnológica (**Confecámaras / RUES**). Pipeline reproducible, auditoría iterativa y manuscrito final IEEE.

Estudio producido por **Open Source Academic Initiative (OpenSAI)**, organización sin ánimo de lucro dedicada a promover el uso, producción y apropiación social de tecnologías abiertas, datos abiertos y ciencia abierta. Todos los artefactos de este repositorio son abiertos por definición.

---

## Pregunta de investigación

¿La entrega masiva de equipos de cómputo a instituciones educativas oficiales en Colombia se asoció, con rezago temporal, con:

- **(a)** mayor ingreso de estudiantes nuevos a programas STEAM de educación superior, y
- **(b)** mayor creación de empresas de base tecnológica?

## Hallazgos principales

| Relación | Rezago | β (FE bidir.) | p aprox. | Lectura |
|---|---|---|---|---|
| **M1 → M2** (equipos → matrícula STEAM) | 3 años | **0.0776** | **0.0198** | Señal positiva específica |
| **M1 → M3** (equipos → firmas tecnológicas) | 6 años | −0.000257 | 0.0523 | Señal negativa débil |

Bajo medición conservadora y fuentes abiertas, la evidencia es compatible con una **asociación educativa rezagada y limitada hacia STEAM**, y **no con un incremento robusto en la creación de empresas de base tecnológica**.

## Datos y fuentes primarias

| Módulo | Variable | Fuente | Dataset |
|---|---|---|---|
| M1 | Equipos entregados en escuelas | Computadores para Educar + MinTIC | `pyqj-s96k` |
| M2 | Matrícula STEAM de primer curso | SNIES-MEN | bases consolidadas 2015–2024 |
| M3 | Nuevas firmas tecnológicas | Confecámaras / RUES | `c82u-588k` |
| C1 | Accesos de internet fijo | MinTIC | `n48w-gutb` |
| C2 | PIB departamental constante 2015 | DANE | `kgyi-qc7j` |

## Estructura del repositorio

```
.
├── data/
│   ├── m1/raw/           # Computadores para Educar (CSV crudo)
│   ├── m3/raw/           # Confecámaras/RUES filtrado por CIIU tecnológicos
│   ├── snies/raw/        # SNIES primer curso 2015–2024 (XLSX)
│   ├── controls/raw/     # internet fijo + PIB departamental
│   └── processed/        # paneles anual/semestral, robustez, resultados
├── scripts/              # pipeline Python (16 scripts)
├── reports/
│   ├── final_paper_ieee.tex   # manuscrito IEEE (fuente LaTeX)
│   ├── final_paper_ieee.pdf   # manuscrito IEEE compilado
│   ├── final_paper_imrad.md   # versión IMRaD en Markdown
│   ├── figures/               # figuras SVG
│   ├── figures_pdf/           # figuras PDF (para LaTeX)
│   └── audit_history/         # auditorías iterativas de replicabilidad
└── full_pipeline_audit.sh     # runner reproducible end-to-end
```

## Reproducción del estudio

### Requisitos

- Python 3.12+
- `numpy`, `pandas`, `openpyxl` (ver `venv/` en la distribución local)
- [`tectonic`](https://tectonic-typesetting.github.io/) (opcional, solo para recompilar el PDF)

### Pipeline completo

```bash
python3 -m venv venv
source venv/bin/activate
pip install numpy pandas openpyxl
chmod +x full_pipeline_audit.sh
./full_pipeline_audit.sh
```

El script ejecuta secuencialmente los 11 pasos del pipeline (reconstrucción M1/M2/M3, construcción de paneles, análisis anual y semestral, robustez y auditoría maestra), produciendo los CSVs en `data/processed/` y los reportes en `reports/`.

### Recompilar el manuscrito IEEE

```bash
cd reports && tectonic -X compile final_paper_ieee.tex
```

## Metodología (resumen)

- **Unidad de análisis:** departamento × año (33 departamentos × 10 años = 330 celdas potenciales).
- **Inferencia principal:** correlaciones de Pearson/Spearman y modelos con efectos fijos bidireccionales (departamento, año) vía transformación de-mean, con controles por internet fijo y PIB departamental.
- **Rezagos evaluados:** 1, 2, 3 años para M1→M2; 5, 6, 7, 8 años para M1→M3.
- **Robustez:** exclusión de Bogotá, winsorización 1 %, transformación logarítmica, muestra balanceada, placebos temporales con "M1 futura".
- **Replicación independiente:** los coeficientes principales fueron replicados con un solver OLS implementado desde cero en Python puro, con coincidencia a 5–6 decimales.
- **Cadena de custodia:** hashes SHA-256 de todos los artefactos críticos en el Apéndice A del manuscrito.

## Limitaciones declaradas

- M2 representa el **departamento de oferta del programa**, no la procedencia escolar del estudiante.
- M3 se territorializa por **jurisdicción de cámara de comercio**, no por operación económica.
- La serie M1 no tiene frecuencia semestral homogénea en todo el periodo; por ello la inferencia principal se reestimó a frecuencia anual.
- Los valores *p* son aproximaciones con errores estándar analíticos clásicos.

## Licencias

- **Contenido (texto, figuras, datos derivados, reportes):** [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
- **Software (scripts y pipeline):** [GPL v3](https://www.gnu.org/licenses/gpl-3.0.html)

## Cómo citar

> Open Source Academic Initiative (OpenSAI). *Entrega de equipos escolares y trayectorias STEAM y tecnológicas en Colombia*. 2026. Disponible en: https://github.com/Open-Source-Academic-Initiative/opensai-colombia-steam-study

## Contacto

Open Source Academic Initiative (OpenSAI) — academic@opensai.org

---

*Este estudio, sus datos, su código y todos sus artefactos derivados son abiertos por definición. La política editorial de OpenSAI es de apertura radical por defecto: todo el contenido y la evidencia asociada a sus estudios se publican bajo licencias libres en el momento mismo de su difusión.*
