# Auditoría de alineación temporal y cierre definitivo del rango

## Conclusión ejecutiva

El proyecto quedó **formalmente fijado en 2015S1–2024S2**. Este documento conserva la auditoría que demostró por qué no era metodológicamente válido extenderlo a `2025S2` con los insumos archivados.

La extensión a `2025S1–2025S2` no puede hacerse con rigor completo usando solo los datos crudos actualmente archivados en el workspace, porque faltan insumos primarios locales para `M2`, `M3` y parte de los controles.

## 1. Estado real de los datos

### 1.1 Datos crudos disponibles en el workspace

- `M1` crudo local: [computadores_para_educar.csv](/home/andres/Estudio/data/m1/raw/computadores_para_educar.csv) con cobertura utilizable hasta `2022`; `2023–2024` se complementan solo a nivel nacional con documentos oficiales.
- `M2` crudo local: bases SNIES [2015–2024](/home/andres/Estudio/data/snies/raw), sin archivo `primer_curso_2025.xlsx`.
- `M3` crudo local: [confecamaras_tech_ciiu_2015_2024.csv](/home/andres/Estudio/data/m3/raw/confecamaras_tech_ciiu_2015_2024.csv), explícitamente cortado en `2024`.
- Internet fijo: [internet_fijo_depto_trimestre.csv](/home/andres/Estudio/data/controls/raw/internet_fijo_depto_trimestre.csv), sin verificación local de continuidad a `2025Q2`.
- PIB: [pib_departamental_constante_full.csv](/home/andres/Estudio/data/controls/raw/pib_departamental_constante_full.csv), sin evidencia local de `2025`.

### 1.2 Qué sí existe para 2025

Solo hay evidencia oficial **parcial y agregada** para `M1` en 2025, no un panel departamental completo:

- MinTIC, informe de gestión 2025: entrega de `21.542` equipos en modalidad directa a estudiantes y `29.063` a `869` sedes educativas durante el periodo reportado, para un total de `50.605` equipos reportados en el documento oficial consultado.
- Esa evidencia es útil como complemento nacional descriptivo, pero **no sustituye** una base departamental homogénea ni cubre `M2`, `M3` y controles.

## 2. Estado real de paneles y agregados

### 2.1 Panel semestral vigente

Archivo: [panel_semester_m1_m2_m3_controls.csv](/home/andres/Estudio/data/processed/panel_semester_m1_m2_m3_controls.csv)

- Primera celda temporal: `2015S1`
- Última celda temporal: `2024S2`
- Filas actuales: `660`

Si el rango fuera `2015S1–2025S2` para `33` unidades territoriales, el panel completo debería tener:

- `11` años × `2` semestres × `33` departamentos = `726` filas

Faltan por tanto `66` filas estructurales del calendario `2025S1–2025S2`.

### 2.2 Panel anual vigente

Archivo: [panel_annual_m1_m2_m3_controls.csv](/home/andres/Estudio/data/processed/panel_annual_m1_m2_m3_controls.csv)

- Primera observación: `2015`
- Última observación: `2024`
- Filas actuales: `330`

Con rango anual `2015–2025`, deberían existir:

- `11` años × `33` departamentos = `363` filas

Faltan `33` filas del año `2025`.

### 2.3 Agregados nacionales vigentes

Todos los agregados inspeccionados terminan en `2024`:

- [national_semester_totals.csv](/home/andres/Estudio/data/processed/national_semester_totals.csv)
- [national_semester_totals_m1_strict.csv](/home/andres/Estudio/data/processed/national_semester_totals_m1_strict.csv)
- [national_annual_totals_panel.csv](/home/andres/Estudio/data/processed/national_annual_totals_panel.csv)
- [national_annual_totals_for_figures.csv](/home/andres/Estudio/data/processed/national_annual_totals_for_figures.csv)

## 3. Estado real de scripts

Los scripts están programados para cortar en `2024`, no en `2025S2`.

### 3.1 Casos explícitos

- [build_semester_panel.py](/home/andres/Estudio/scripts/build_semester_panel.py): referencia `confecamaras_tech_ciiu_2015_2024.csv`, define `SNIES_FILES` hasta `2024`, filtra `year > 2024`, y construye el calendario con `range(2015, 2025)`.
- [build_m3_confecamaras.py](/home/andres/Estudio/scripts/build_m3_confecamaras.py): filtra `2015–2024`.
- [analyze_annual_department.py](/home/andres/Estudio/scripts/analyze_annual_department.py): usa nombres de columnas `*_2015_2024`.
- [regenerate_consolidated_figures.py](/home/andres/Estudio/scripts/regenerate_consolidated_figures.py): títulos y captions con `2015-2024`.

## 4. Estado real de figuras y tablas

### 4.1 Figuras

Las figuras vigentes reflejan `2015–2024`, no `2015–2025`:

- [m1_observed_vs_strict.svg](/home/andres/Estudio/reports/figures/m1_observed_vs_strict.svg)
- [m1_m2_semester_trends.svg](/home/andres/Estudio/reports/figures/m1_m2_semester_trends.svg)
- [m1_m3_semester_trends.svg](/home/andres/Estudio/reports/figures/m1_m3_semester_trends.svg)
- [top_departments_m2.svg](/home/andres/Estudio/reports/figures/top_departments_m2.svg)
- [top_departments_m3.svg](/home/andres/Estudio/reports/figures/top_departments_m3.svg)

Hay referencias textuales explícitas a `2015-2024` o etiquetas que terminan en `2024`.

### 4.2 Tablas derivadas

Las tablas de resultados y acumulados usan columnas `2015_2024`:

- [department_annual_totals.csv](/home/andres/Estudio/data/processed/department_annual_totals.csv)
- [department_semester_totals.csv](/home/andres/Estudio/data/processed/department_semester_totals.csv)
- [m1_m2_annual_results.csv](/home/andres/Estudio/data/processed/m1_m2_annual_results.csv)
- [m1_m3_annual_results.csv](/home/andres/Estudio/data/processed/m1_m3_annual_results.csv)

## 5. Estado real de manuscritos

### 5.1 Manuscrito principal

Archivo: [final_paper_ieee.tex](/home/andres/Estudio/reports/final_paper_ieee.tex)

Inconsistencias con el rango objetivo:

- Resumen: declara panel `2015S1--2024S2`
- Métodos: declara unidad temporal `2015S1–2024S2`
- Variables y discusión: toda la narrativa de `M1` reciente se cierra en `2024`
- Figuras 4 y 5: captions `2015--2024`
- Referencias y soportes de `M1`: llegan a `2024`, con mención metodológica al OTE en `2025`, pero no como serie del panel

### 5.2 Otros manuscritos/reportes

También permanecen en `2015–2024`:

- [final_paper_imrad.md](/home/andres/Estudio/reports/final_paper_imrad.md)
- [annual_department_results.md](/home/andres/Estudio/reports/annual_department_results.md)
- [full_protocol_audit.md](/home/andres/Estudio/reports/full_protocol_audit.md)
- [validation_four_passes_semester_department.md](/home/andres/Estudio/reports/validation_four_passes_semester_department.md)

## 6. Diagnóstico metodológico

No sería correcto “ajustar” todo a `2015S1–2025S2` únicamente cambiando textos, captions o rangos del calendario.

Eso introduciría una inconsistencia metodológica grave, porque:

- `M2` no tiene base local `2025`;
- `M3` no tiene base local `2025`;
- `M1` solo tiene evidencia oficial agregada parcial para `2025`, no departamental homogénea;
- los controles no están completos ni verificados localmente para `2025S1–2025S2`.

En otras palabras: hoy el estudio puede describir una **aspiración de extensión a 2025S2**, pero no puede afirmar honestamente que el panel empírico final ya cubre ese rango.

## 7. Qué tendría que ocurrir para alinear realmente el proyecto a 2015S1–2025S2

### Requisitos mínimos

1. Incorporar fuente primaria `M2` para `2025`, idealmente bases SNIES de primer curso 2025.
2. Incorporar fuente primaria `M3` con matrículas mercantiles 2025 y la misma lógica de filtrado/persistencia.
3. Incorporar control de internet fijo hasta `2025Q2`.
4. Incorporar o definir tratamiento del PIB 2025:
   - usar dato oficial si ya existe;
   - o documentar explícitamente su ausencia y ajustar especificaciones.
5. Definir si `M1` 2025 será:
   - nacional agregado descriptivo, o
   - departamental reproducible.

### Luego habría que rehacer

- scripts de construcción;
- paneles semestrales y anuales;
- tablas de resultados;
- figuras;
- manuscritos;
- auditoría de replicabilidad;
- cadena de custodia.

## 8. Veredicto

### Alineación temporal actual

**No alineado con 2015S1–2025S2.**

### Alineación temporal real

**Sí alineado con 2015S1–2024S2.**

### Recomendación operativa

No conviene forzar un cambio cosmético del rango en los manuscritos. El paso correcto es escoger entre dos rutas:

- **Ruta A**: congelar y declarar formalmente el estudio como `2015S1–2024S2`.
- **Ruta B**: extenderlo de verdad a `2015S1–2025S2` solo después de incorporar fuentes primarias 2025 y reconstruir todo el pipeline.
