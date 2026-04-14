# Evaluación de Brecha de Fuente Primaria para M2

## Objetivo

Esta nota documenta la búsqueda adicional de una fuente primaria oficial que permitiera medir `M2` con mayor fidelidad al constructo solicitado: matrícula nueva en carreras STEAM vinculable al `departamento donde el estudiante terminó grado 11`.

## Resultado de la búsqueda

No se encontró, en fuentes oficiales abiertas consultables, una base pública que permita construir `M2` con simultánea disponibilidad de:

- matrícula nueva en educación superior;
- clasificación académica suficiente para aislar STEAM;
- procedencia escolar o territorial del estudiante al nivel requerido;
- continuidad temporal usable entre 2015 y 2024.

## Fuentes oficiales revisadas

### 1. SNIES bases consolidadas

Fuente:

- https://snies.mineducacion.gov.co/portal/ESTADISTICAS/Bases-consolidadas/

Hallazgo:

- la oferta abierta consultable de `Estudiantes matriculados en primer curso` permite construir la matrícula nueva;
- la geografía departamental disponible en la base abierta corresponde a la institución y al programa;
- no se verificó, en la fuente abierta procesada, un campo usable y consistente de procedencia escolar del estudiante.

Implicación:

- la serie actual de `M2` sigue representando `departamento de oferta del programa`, no `departamento de egreso de la educación media`.

### 2. Metadatos y documentación oficial SNIES

Fuentes:

- https://snies.mineducacion.gov.co/1778/articles-398980_recurso_5.pdf
- https://snies.mineducacion.gov.co/1778/articles-398980_recurso_12.pdf

Hallazgo:

- la documentación pública revisada no resolvió la brecha de procedencia escolar en la explotación abierta utilizada en este proyecto.

Implicación:

- el problema no es solo de limpieza del pipeline; es una limitación real de disponibilidad abierta para el constructo exacto requerido.

### 3. Observatorio de Trayectorias Educativas del MEN

Fuentes:

- https://ote.mineducacion.gov.co/sistema-consulta/generar
- https://ote.mineducacion.gov.co/tablero-control/logro-educativo

Hallazgo:

- el OTE sí expone el indicador `B10 Tasa de tránsito inmediato a la educación superior`, que es conceptualmente cercano a la trayectoria buscada;
- sin embargo, dicho indicador no es STEAM-específico y no sustituye la necesidad de identificar la matrícula nueva en programas STEAM por territorio de egreso de media.

Implicación:

- el OTE sirve como validación contextual de trayectoria educativa, pero no como reemplazo suficiente de `M2`.

## Ajuste metodológico derivado

Bajo el protocolo reforzado, la interpretación válida de `M2` pasa a ser:

`matrícula nueva STEAM observada por departamento de oferta del programa`

y no:

`matrícula nueva STEAM por departamento donde el estudiante culminó grado 11`.

## Estado de alineación tras esta revisión

- mejora lograda: `sí`, porque la brecha quedó mejor acotada y contrastada con una fuente oficial adicional del MEN.
- reemplazo del constructo original: `no`.
- alineación total del módulo `M2`: `no`.

## Recomendación para alcanzar mayor alineación

Para llevar `M2` a un estándar más cercano al protocolo ideal haría falta, como mínimo:

1. acceso licenciado o institucional a microdatos del MEN/SNIES con procedencia del estudiante;
2. o una explotación oficial del MEN que cruce educación media con acceso a educación superior y permita filtrar programas STEAM;
3. o, en su defecto, redefinir explícitamente la pregunta de investigación para que `M2` mida oferta territorial de ingreso STEAM y no procedencia del estudiante.
