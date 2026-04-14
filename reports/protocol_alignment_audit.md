# Informe de Ajuste y Alineación con el Protocolo Operativo

## Objeto de la auditoría

Este informe evalúa el estado actual de todo lo desarrollado en el workspace frente al protocolo solicitado:

- procesamiento interno en inglés y respuesta final en español neutro académico;
- uso estricto de fuentes primarias y secundarias de alto nivel;
- doble verificación y jerarquización por robustez metodológica;
- evaluación epistemológica mediante falsabilidad, parsimonia, consistencia teórica y validación interna/externa;
- detección activa de sesgos;
- uso sistemático de triangulación, contraargumentación y backward reasoning.

La auditoría se aplicó sobre estos productos:

- `data/processed/panel_semester_m1_m2_m3_controls.csv`
- `data/processed/national_semester_totals.csv`
- `data/processed/national_semester_totals_m1_supplemented.csv`
- `data/processed/m1_m2_semester_results.csv`
- `data/processed/m1_m3_semester_results.csv`
- `data/processed/m3_camera_validation.csv`
- `reports/semester_department_results.md`
- `reports/validation_four_passes_semester_department.md`
- `reports/m1_mintic_supplement.md`

## Diagnóstico ejecutivo

Estado global de alineación: `parcial alto`, pero no `100%`.

La construcción actual sí cumple de forma fuerte en:

- trazabilidad de archivos y fuentes oficiales;
- explicitación de supuestos críticos;
- separación entre dato observado y dato suplementado;
- validación interna básica del panel;
- uso de fuentes oficiales primarias abiertas como columna vertebral del estudio.

La construcción actual no cumple todavía al nivel `100%` en:

- doble verificación sistemática por dato y por serie;
- validación externa independiente de todos los módulos;
- cierre estricto de sesgos de medición y selección;
- estandarización epistemológica explícita en cada hipótesis;
- uso sistemático y documentado de triangulación, contraargumentación y backward reasoning en todos los resultados;
- exactitud territorial de `M2` y `M3`;
- inferencia estadística plenamente robusta.

## Matriz de alineación por criterio

| Criterio del protocolo | Estado | Evaluación |
|---|---|---|
| Procesamiento interno en inglés; salida final en español académico | `Parcial` | La salida final ha sido consistente en español. El procesamiento interno no es auditable desde los artefactos producidos, por lo que no puede certificarse documentalmente. |
| Uso estricto de fuentes primarias | `Alto` | `M1`, `M2`, `M3`, internet y PIB se apoyan principalmente en datos oficiales abiertos y documentos oficiales de CPE/MinTIC. |
| Uso complementario de fuentes secundarias de alto nivel | `Parcial` | Se usó muy poco soporte secundario metodológico externo. Falta una capa bibliográfica o normativa más robusta para la parte inferencial y de clasificación. |
| Doble verificación por dato, en lo posible | `Parcial bajo` | Hay verificación interna y revisión manual, pero no hay segunda fuente independiente para muchas cifras clave, especialmente `M2` y `M3`. |
| Jerarquización por robustez metodológica | `Parcial alto` | Se distinguió entre dato observado, proxy, suplemento y aproximación. Sin embargo, esa jerarquización no quedó convertida en un scoring integral de evidencia por variable. |
| Falsabilidad | `Parcial alto` | Las hipótesis son falsables y los resultados admiten refutación empírica. Falta explicitar pruebas de sensibilidad como criterio formal de falsación. |
| Parsimonia | `Alto` | El modelo final es relativamente sobrio: panel departamental semestral, pocos controles, reglas conservadoras de inclusión. |
| Consistencia teórica | `Parcial alto` | La lógica causal general es coherente. Persisten tensiones entre teoría y medición, sobre todo en `M2` y `M3`. |
| Validación interna | `Alto` | Existe validación estructural, temporal, territorial y analítica básica. |
| Validación externa | `Parcial bajo` | No todas las series fueron contrastadas contra una fuente independiente externa al pipeline. |
| Detección de sesgos | `Parcial alto` | Se identificaron varios sesgos relevantes, pero no existe aún una matriz formal de sesgos y mitigaciones. |
| Triangulación | `Parcial` | Hubo triangulación en algunas etapas, pero no sistemática en todos los módulos ni en todos los resultados. |
| Contraargumentación | `Parcial` | Se reconocieron límites y explicaciones alternativas, pero no se estructuró una sección formal de hipótesis rivales. |
| Backward reasoning | `Parcial` | Se usó implícitamente para revisar si ciertos resultados podían explicarse por huecos de fuente; falta documentarlo como procedimiento replicable. |

## Evaluación por módulo

### M1. Entrega de equipos

Estado de alineación: `parcial alto`.

Fortalezas:

- La base principal proviene de un dataset oficial abierto de `Computadores para Educar`.
- La suplementación 2023-2024 usa documentos oficiales de CPE/MinTIC.
- Se separó explícitamente la serie observada de la serie suplementada.
- No se mezclaron entregas con adquisiciones futuras en la suplementación 2024.

Brechas:

- La suplementación 2023 usa una `cota inferior` y no un total exacto.
- La distribución `50/50` por semestre es una imputación, no una observación.
- La suplementación es nacional, no departamental.
- No se cerró todavía una segunda verificación independiente para los totales anuales complementarios.

Conclusión de ajuste:

- `M1` está razonablemente alineado para análisis descriptivo nacional.
- `M1` no está 100% alineado para inferencia departamental 2023-2024.

### M2. Matrícula nueva STEAM

Estado de alineación: `parcial medio`.

Fortalezas:

- La fuente base es oficial y primaria.
- La frecuencia fue corregida a semestral para evitar interpolación trimestral artificial.
- La clasificación STEAM se revisó de forma conservadora y explícita.

Brechas:

- La geografía usada es `departamento de oferta del programa`, no `departamento de egreso de grado 11`.
- Parte de la clasificación depende de un cruce `NBC -> CINE` derivado desde 2024 hacia años anteriores.
- No hay verificación independiente de la clasificación STEAM contra una taxonomía externa ya validada por el MEN para toda la serie.
- No existe doble verificación de la medición territorial con una fuente de procedencia estudiantil.

Conclusión de ajuste:

- `M2` es útil como proxy departamental de oferta de formación STEAM.
- `M2` no está 100% alineado con el constructo original de interés sobre trayectoria del estudiante desde la educación media.

### M3. Creación de empresas de base tecnológica

Estado de alineación: `parcial medio`.

Fortalezas:

- Se usó fuente oficial nacional de registro empresarial.
- Se aplicó filtro CIIU explícito y trazable.
- Se exigió permanencia mínima de un año para evitar contar altas de muy corta duración.
- Se documentaron cámaras excluidas y cobertura retenida.

Brechas:

- El `departamento` no viene observado directamente; se aproxima mediante jurisdicción de cámara.
- La definición de empresa tecnológica descansa en CIIU, lo cual no captura completamente el concepto de base tecnológica.
- La regla de permanencia mínima introduce un sesgo de supervivencia.
- No existe contraste externo con otra serie nacional independiente sobre startups o empresas tecnológicas nacientes.

Conclusión de ajuste:

- `M3` está suficientemente alineado como proxy conservador de nacimientos empresariales tecnológicos registrados.
- `M3` no está 100% alineado con una medición exhaustiva y directa de empresas de base tecnológica por departamento.

## Evaluación epistemológica

### Falsabilidad

Sí hay falsabilidad operativa. Las hipótesis sustantivas eran:

- mayor entrega de equipos `->` mayor matrícula nueva STEAM con rezago;
- mayor entrega de equipos `->` mayor creación de empresas tecnológicas con rezago.

Los resultados actuales permiten refutación parcial:

- para `M2`, la señal positiva no es robusta;
- para `M3`, no aparece un efecto positivo convincente.

Brecha:

- falta una batería explícita de pruebas de sensibilidad que intente falsar activamente la relación estimada bajo otras especificaciones.

### Parsimonia

La parsimonia es adecuada. Se evitó sobrecargar el modelo con demasiados controles o transformaciones. Esto alinea bien con el protocolo.

### Consistencia teórica

La teoría de cambio general es consistente:

- acceso temprano a tecnología educativa;
- mejor exposición a habilidades digitales;
- posibles efectos posteriores en trayectorias educativas y productivas.

Pero la consistencia baja en dos puntos:

- `M2` mide oferta territorial del programa, no procedencia del estudiante;
- `M3` mide registro formal filtrado por CIIU, no necesariamente emprendimiento tecnológico en sentido amplio.

### Validación interna

La validación interna es una de las áreas más fuertes del trabajo:

- revisión de estructura;
- revisión de cobertura;
- revisión de proxies;
- revisión de singularidad de modelos FE;
- separación entre dato observado y dato imputado o suplementado.

### Validación externa

Aquí está una de las brechas principales. Para estar 100% alineados faltaría:

- contrastar `M1` 2023-2024 con una segunda fuente oficial o un anexo desagregado;
- contrastar `M2` con una estadística alternativa del MEN sobre origen del estudiante;
- contrastar `M3` con una fuente empresarial independiente o una validación manual más profunda por cámaras clave.

## Detección activa de sesgos

### Sesgos ya detectados correctamente

- sesgo de selección en `M2`, por medir oferta del programa y no procedencia del estudiante;
- sesgo de medición en `M3`, por usar jurisdicción de cámara como proxy territorial;
- sesgo de supervivencia en `M3`, por exigir un año mínimo de existencia;
- sesgo de imputación temporal en `M1` suplementado 2023-2024, por reparto 50/50;
- sesgo de cobertura en `M1`, por huecos de fuente abierta en los años recientes.

### Sesgos todavía insuficientemente formalizados

- sesgo institucional de publicación o comunicación en los comunicados oficiales de CPE;
- sesgo de clasificación en la definición STEAM;
- sesgo por variables omitidas, especialmente calidad escolar, contexto de seguridad, capital humano local y política territorial;
- sesgo por simultaneidad o endogeneidad de focalización de entregas.

## Triangulación, contraargumentación y backward reasoning

### Triangulación

Estado: `parcial`.

Sí hubo triangulación entre:

- dataset abierto CPE;
- comunicados y rendición de cuentas CPE;
- SNIES / MEN;
- CONFECÁMARAS;
- datos oficiales de internet fijo y PIB.

Falta:

- triangulación externa más fuerte para `M2` y `M3`;
- triangulación metodológica mediante especificaciones alternativas.

### Contraargumentación

Estado: `parcial`.

Se sostuvo que la ausencia de evidencia robusta podría deberse a:

- medición imperfecta;
- huecos de fuente;
- heterogeneidad territorial;
- rezagos mal calibrados.

Falta formalizar hipótesis rivales como:

- la focalización de equipos respondió a necesidades preexistentes, no a un shock cuasi exógeno;
- el crecimiento de matrícula STEAM depende más de expansión de oferta de IES que de dotación escolar previa;
- la creación de empresas tecnológicas depende más de ecosistemas urbanos y financiamiento que de dotación escolar histórica.

### Backward reasoning

Estado: `parcial`.

Se aplicó implícitamente cuando:

- se detectó que `M1` colapsaba a cero por hueco de fuente y no necesariamente por ausencia real de entregas;
- se revisó la imposibilidad de identificar FE en ciertos rezagos largos de `M3`;
- se documentó que algunos resultados no podían sostenerse causalmente.

Falta:

- documentar este razonamiento como una secuencia formal de descarte de explicaciones ad hoc.

## Puntos donde estamos alineados

- Uso predominante de fuentes oficiales primarias.
- Trazabilidad de datasets, scripts y salidas.
- Distinción explícita entre dato observado, proxy e imputación.
- Diseño relativamente parsimonioso.
- Hipótesis empíricamente falsables.
- Validación interna suficiente para una versión de trabajo robusta.
- Reconocimiento explícito de limitaciones metodológicas.
- Ajuste conservador de `M1` con cifras oficiales 2023-2024.

## Puntos donde hacen falta ajustes y mejoras

- Conseguir una segunda verificación externa para `M1` 2023 y 2024, idealmente con anexos oficiales descargables o series administrativas más finas.
- Encontrar una fuente oficial que permita aproximar mejor el departamento de procedencia escolar del estudiante para `M2`.
- Reforzar `M3` con una validación cámara por cámara más profunda o con otra fuente empresarial oficial.
- Reemplazar p-valores aproximados por inferencia estadística exacta o robusta.
- Ejecutar pruebas de sensibilidad para rezagos, controles y reglas de clasificación.
- Construir una matriz formal de sesgos con impacto esperado y estrategia de mitigación.
- Añadir una sección explícita de hipótesis rivales y contraargumentos.
- Etiquetar cada serie o indicador con un nivel de evidencia: `observado directo`, `proxy`, `imputado`, `suplementado`.

## Qué falta para estar 100% alineados

Para declarar alineación completa con el protocolo haría falta, como mínimo:

1. Un anexo metodológico con jerarquía formal de evidencia por variable y por periodo.
2. Doble verificación documental de las cifras suplementadas de `M1`.
3. Una mejora sustantiva en la validez territorial de `M2` o aceptación explícita de que el constructo estudiado es otro.
4. Una mejora sustantiva en la validez territorial y conceptual de `M3`.
5. Inferencia estadística más robusta y pruebas de sensibilidad.
6. Una matriz formal de sesgos, triangulación y hipótesis rivales.

## Veredicto final

El trabajo actual está suficientemente alineado para ser considerado una base analítica seria, transparente y conservadora.

Sin embargo, no está aún 100% alineado con el protocolo epistemológico y metodológico más exigente que acabas de fijar.

El mayor déficit no está en la organización del pipeline ni en la trazabilidad, sino en:

- la validez exacta de algunos constructos;
- la doble verificación externa;
- la formalización de sesgos e hipótesis rivales;
- la robustez inferencial.

En síntesis:

- alineación actual estimada: `75% a 85%`, según el criterio;
- alineación potencial con ajustes adicionales: `>95%`;
- alineación plena `100%`: solo alcanzable si se resuelven las brechas de fuente y validación externa en `M2` y `M3`.
