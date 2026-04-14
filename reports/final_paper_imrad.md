# Entrega de equipos escolares y trayectorias STEAM y tecnológicas en Colombia

**Tipo de artículo:** artículo original  
**Estilo de citación sugerido:** IEEE  
**Autores:** Open Source Academic Initiative (OpenSAI)  
**Filiación institucional:** Open Source Academic Initiative (OpenSAI), organización sin ánimo de lucro  
**Autor de correspondencia:** academic@opensai.org  

## Resumen

**Objetivo.** Evaluamos si la entrega de equipos de cómputo a instituciones educativas oficiales en Colombia se asoció, con rezago temporal, con un mayor ingreso de estudiantes nuevos a programas STEAM y con una mayor creación de empresas de base tecnológica.  

**Métodos.** Construimos un panel observacional `departamento × semestre` para 2015S1-2024S2 con datos administrativos oficiales, pero reestimamos la inferencia principal en frecuencia anual porque la fuente abierta de Computadores para Educar no tiene temporalidad semestral homogénea en toda la serie. La exposición principal (`M1`) se derivó del registro abierto de Computadores para Educar y, para lectura nacional reciente, se consolidó con una serie estricta doblemente verificada con documentos oficiales de Computadores para Educar y del Ministerio TIC. El resultado educativo (`M2`) se construyó con bases consolidadas del SNIES para matrícula de primer curso en pregrado, clasificadas como STEAM mediante reglas conservadoras basadas en CINE/NBC. El resultado empresarial (`M3`) se construyó a partir del registro nacional de Confecámaras/RUES, filtrando CIIU tecnológicos y exigiendo permanencia mínima de un año. Estimamos correlaciones y modelos con efectos fijos bidireccionales por departamento y año, con controles por accesos de internet fijo y PIB departamental. Además, ejecutamos pruebas de robustez, placebos temporales y una auditoría epistemológica explícita.  

**Resultados.** En la reestimación anual, `M1 -> M2` mostró una señal positiva específica en el rezago de 3 años (`beta FE = 0.0776; p ≈ 0.0198`), mientras que los rezagos de 1 y 2 años no fueron concluyentes. Para `M1 -> M3`, no encontramos evidencia robusta de efecto positivo; el rezago de 6 años fue más compatible con una señal negativa débil (`p ≈ 0.0523`).  

**Conclusiones.** Con fuentes primarias abiertas y un enfoque conservador de medición, la evidencia es compatible con una asociación educativa rezagada y limitada hacia STEAM, pero no con un incremento robusto en la creación de empresas de base tecnológica.

**Palabras clave:** econometría de panel; matrícula de primer curso; registro mercantil; efectos rezagados; trayectorias educativas; transformación digital.

## Abstract

**Objective.** We assess whether the delivery of computing devices to Colombian public schools was associated, with time lags, with higher first-year enrolment in STEAM undergraduate programmes and with higher creation of technology-based firms. **Methods.** We built a `department × semester` panel for 2015S1-2024S2 from official open administrative sources and re-estimated the main inference at annual frequency, given that the open Computadores para Educar register is not homogeneously semestral across the full series. Exposure (`M1`) combines the open CPE record with a strictly verified consolidation for 2023-2024 using official CPE and Ministry of ICT documents. The educational outcome (`M2`) is STEAM first-year undergraduate enrolment from SNIES, classified conservatively via CINE/NBC rules. The business outcome (`M3`) is newly registered technology firms from the Confecámaras/RUES national register, filtered by technology ISIC codes and one-year minimum activity. We estimated Pearson/Spearman correlations and two-way fixed-effects panel models controlling for fixed broadband access and departmental GDP, and ran robustness checks, temporal placebos and an explicit epistemic audit. **Results.** In the annual specification, `M1 → M2` shows a positive association at a 3-year lag (`β_FE = 0.0776; p ≈ 0.0198`), while 1- and 2-year lags are inconclusive. For `M1 → M3`, we find no robust evidence of a positive effect; the 6-year lag is most consistent with a weak negative signal (`p ≈ 0.0523`). **Conclusions.** Under conservative measurement and open primary sources, the evidence is consistent with a limited, lagged educational association towards STEAM, and not with a robust increase in technology-firm creation. All data, code, artifacts and derived outputs are openly released (see *Data and artifact availability*).

**Keywords:** panel econometrics; first-year enrolment; business register; lagged effects; educational trajectories; digital transformation.

## 1. Introducción

La dotación tecnológica en la educación básica y media ha sido presentada en América Latina como una política capaz de reducir brechas digitales y de modificar trayectorias educativas y productivas de mediano plazo. En Colombia, Computadores para Educar y el Ministerio TIC han mantenido durante años una estrategia amplia de entrega de equipos, laboratorios e insumos pedagógicos en sedes oficiales [1], [6], [8]. Sin embargo, el hecho de que exista una política de dotación sostenida no implica, por sí solo, que sus efectos posteriores sobre matrícula en educación superior o sobre creación de empresas tecnológicas sean medibles y robustos.

El problema empírico es exigente por tres razones. Primero, la política no fue implementada como experimento aleatorizado. Segundo, los resultados de interés son tardíos y dependen de múltiples procesos intermedios, entre ellos trayectorias escolares, oferta territorial de programas y ecosistemas productivos. Tercero, los registros administrativos abiertos disponibles no observan con igual calidad todos los eslabones del mecanismo causal. En particular, la geografía pública abierta del SNIES describe mejor la oferta territorial de los programas que la procedencia escolar del estudiante, mientras que el registro empresarial nacional no identifica de forma directa el departamento de operación económica de cada firma, sino la jurisdicción registral de la cámara correspondiente [2], [5].

En este contexto, el objetivo de este estudio fue evaluar si la entrega de equipos de cómputo a instituciones educativas oficiales se asoció, con rezagos temporales plausibles, con un mayor ingreso de estudiantes nuevos a programas STEAM y con una mayor creación de empresas de base tecnológica en Colombia. La hipótesis sustantiva inicial fue que una mayor exposición temprana a tecnologías digitales en la escuela podría aumentar la probabilidad de tránsito posterior hacia campos STEAM y, más tarde, de emprendimiento tecnológico. La hipótesis nula fue que dicha asociación no sería robusta una vez incorporadas heterogeneidad territorial, controles estructurales y pruebas de falsación.

## 2. Materiales y métodos

### 2.1 Diseño del estudio

Realizamos un estudio observacional longitudinal con estructura de panel ecológico `departamento × semestre`. La unidad de análisis fue el departamento colombiano, incluido Bogotá, D.C., entre 2015S1 y 2024S2. El panel potencial completo comprendió 660 celdas. No obstante, dado que la fuente de `M1` no observa con frecuencia semestral homogénea todo el periodo, derivamos además un panel anual `departamento × año` para la inferencia principal corregida.

### 2.2 Fuentes de datos

Usamos exclusivamente fuentes primarias oficiales abiertas como base del estudio. `M1` provino del dataset abierto de Computadores para Educar en datos.gov.co [1]. `M2` provino de las bases consolidadas de estudiantes matriculados en primer curso del SNIES [2]. `M3` se construyó con el registro nacional de Confecámaras/RUES filtrado por CIIU tecnológicos [5]. Los controles provinieron del registro oficial de accesos de internet fijo por departamento y trimestre [3] y del PIB departamental a precios constantes de 2015 [4]. Para resolver el vacío nacional reciente de `M1`, contrastamos el registro abierto con comunicados y reportes oficiales de Computadores para Educar y del Ministerio TIC [6]–[9].

### 2.3 Variables

La exposición principal (`M1`) fue el número de dispositivos entregados por departamento, sumando computadores y tabletas reportados en la fuente abierta de Computadores para Educar. La auditoría de semántica de fuente mostró que `M1` no es semestral homogéneo en todo el periodo: `2015-2019` aparecen como cortes anuales de diciembre, `2020-2022` como cortes mensuales irregulares, `2021` incluye fechas inválidas duplicadas y `2023-2024` presentan vacíos en la fuente abierta. Por ello, para la descripción nacional y la inferencia principal usamos agregación anual de `M1`. Además, construimos una serie nacional consolidada estricta basada en el mínimo común verificable entre dos fuentes oficiales para 2023 y 2024 [6]–[9]. Esta serie se usó en las gráficas nacionales y en la interpretación temporal agregada, sin reemplazar la trazabilidad departamental del panel base.

El resultado educativo (`M2`) fue la matrícula nueva en programas STEAM de pregrado. La clasificación incluyó campos CINE amplios 05, 06 y 07, y una regla conservadora para programas tecnológicos de artes digitales. Para años con información incompleta de CINE, usamos un cruce de apoyo `NBC -> CINE` derivado desde la estructura 2024. Es importante señalar que `M2` representa el **departamento de oferta del programa**, no el departamento donde el estudiante culminó grado 11, porque esa procedencia no estuvo disponible de manera abierta y consistente en la explotación utilizada [2], [10].

El resultado empresarial (`M3`) fue el número de firmas nuevas registradas en actividades tecnológicas con CIIU `6201, 6202, 6209, 6311, 2610, 2620, 2630, 2651, 2819, 7210, 3320, 9511 y 4651`. Exigimos estado activo y permanencia mínima de un año documentado para reducir registros efímeros. La territorialización se hizo por jurisdicción de cámara de comercio; excluimos jurisdicciones ambiguas multi-departamento, particularmente Aguachica y Magangué [5].

### 2.4 Controles y transformaciones

Incluimos dos controles estructurales: accesos de internet fijo por departamento y PIB departamental. El registro de internet estaba originalmente en frecuencia trimestral y se promedió a semestre; para la reestimación anual se promedió además a año. El PIB anual se mantuvo en su misma escala temporal.

### 2.5 Estrategia analítica

La estrategia inferencial principal se reestimó en frecuencia anual mediante correlaciones de Pearson y Spearman, seguidas por modelos con efectos fijos bidireccionales por departamento y año mediante transformación de-mean. Para `M1 -> M2` evaluamos lags de 1, 2 y 3 años. Para `M1 -> M3` evaluamos lags de 5, 6, 7 y 8 años, coherentes con una ventana de maduración empresarial más larga. La versión semestral previa se conservó solo como sensibilidad metodológica, ya no como lectura inferencial principal. Los valores *p* se reportan como aproximaciones basadas en errores estándar analíticos clásicos; la replicación independiente mediante un solver OLS implementado desde cero confirma los coeficientes a cinco-seis decimales.

### 2.6 Protocolo de robustez y evaluación epistemológica

Aplicamos explícitamente criterios de falsabilidad, parsimonia, consistencia teórica y validación interna. Además, ejecutamos una batería de robustez con: eliminación de controles, controles alternativos, exclusión de Bogotá, winsorización al 1 %, transformaciones logarítmicas, restricción a muestra balanceada y placebos temporales con “M1 futura”. También construimos una matriz formal de sesgos y una sección de hipótesis rivales, con énfasis en sesgo de selección, endogeneidad de focalización y problemas de medición.

## 3. Resultados

### 3.1 Consolidación descriptiva de la exposición

La primera decisión crítica del estudio fue diferenciar la serie observada de `M1` y la serie consolidada estricta. La **Figura 1** muestra que el colapso aparente de `M1` después de 2022 obedecía en buena medida a un problema de cobertura en la fuente abierta, no necesariamente a ausencia real de entregas. Por esa razón, las visualizaciones nacionales se reconstruyeron con una serie estricta doblemente verificada para 2023-2024.

![Figura 1. Serie observada y serie consolidada estricta de entrega de equipos](/home/andres/Estudio/reports/figures/m1_observed_vs_strict.svg)

**Figura 1.** Serie observada y serie consolidada estricta de entrega de equipos. La versión consolidada adopta el mínimo común verificable entre fuentes oficiales para 2023 y 2024. Fuente: Computadores para Educar y Ministerio TIC [1], [6]–[9].

### 3.2 Tendencias nacionales agregadas

La **Figura 2** compara la serie nacional anual consolidada de `M1` con la agregación anual de `M2`. El patrón visual no sugiere una relación simple ni monotónica entre ambas series. Aun con la corrección de `M1`, la trayectoria de matrícula STEAM parece responder a dinámicas adicionales de oferta institucional y expansión territorial de programas.

![Figura 2. Entrega de equipos y matrícula nueva STEAM](/home/andres/Estudio/reports/figures/m1_m2_semester_trends.svg)

**Figura 2.** Entrega de equipos y matrícula nueva STEAM. Índice nacional anual con `M1` consolidado estricto y `M2` agregado desde el panel departamental. Fuente: CPE/MinTIC y SNIES-MEN [1], [2], [6]–[9].

La **Figura 3** compara `M1` con `M3` en frecuencia anual. Aunque ambas series aumentan en ciertos tramos, la asociación agregada es insuficiente para sostener por sí misma una relación causal. La concentración territorial del emprendimiento tecnológico en pocos departamentos sugiere la intervención de ecosistemas urbanos y productivos más complejos.

![Figura 3. Entrega de equipos y nuevas firmas tecnológicas](/home/andres/Estudio/reports/figures/m1_m3_semester_trends.svg)

**Figura 3.** Entrega de equipos y nuevas firmas tecnológicas. Índice nacional anual con `M1` consolidado estricto y `M3` agregado desde el panel departamental. Fuente: CPE/MinTIC y Confecámaras-RUES [1], [5]–[9].

### 3.3 Estimaciones principales

La **Tabla 1** resume la reestimación anual principal. En `M1 -> M2`, la señal fue no concluyente en lags de 1 y 2 años, pero apareció una asociación positiva específica en el lag de 3 años. En `M1 -> M3`, los coeficientes siguieron siendo pequeños y no respaldaron un efecto positivo robusto.

**Tabla 1**  
**Estimaciones principales con efectos fijos bidireccionales**

| Relación | Lag | *n* | Pearson | Spearman | Beta FE de *M1* | *p* aprox |
|---|---:|---:|---:|---:|---:|---:|
| `M1 -> M2` | 1 año | 229 | 0.1739 | 0.3755 | -0.0461 | 0.2981 |
| `M1 -> M2` | 2 años | 226 | 0.1640 | 0.4873 | 0.0175 | 0.5731 |
| `M1 -> M2` | 3 años | 194 | 0.1478 | 0.4634 | 0.0776 | 0.0198 |
| `M1 -> M3` | 5 años | 120 | 0.1910 | 0.5387 | 0.0001 | 0.6396 |
| `M1 -> M3` | 6 años | 90 | 0.1881 | 0.5697 | -0.0003 | 0.0523 |
| `M1 -> M3` | 7 años | 60 | 0.1580 | 0.5733 | -0.0001 | 0.1348 |

*Nota.* Los modelos incluyeron controles por accesos de internet fijo y PIB departamental. Los valores *p* son aproximaciones exploratorias.

### 3.4 Concentración territorial

La concentración espacial de los resultados fue marcada. En `M2`, los mayores acumulados de matrícula nueva STEAM se observaron en Bogotá (1,046,191), Antioquia (428,721), Valle del Cauca (211,410), Santander (165,209) y Atlántico (164,472). En `M3`, los mayores acumulados correspondieron a Bogotá (12,764), Antioquia (4,315), Valle del Cauca (2,616), Atlántico (1,460) y Santander (1,118).

![Figura 4. Departamentos con mayor matrícula nueva STEAM acumulada](/home/andres/Estudio/reports/figures/top_departments_m2.svg)

**Figura 4.** Departamentos con mayor matrícula nueva STEAM acumulada, 2015-2024. La medida corresponde al departamento de oferta del programa. Fuente: SNIES-MEN [2].

![Figura 5. Departamentos con mayor número acumulado de nuevas firmas tecnológicas](/home/andres/Estudio/reports/figures/top_departments_m3.svg)

**Figura 5.** Departamentos con mayor número acumulado de nuevas firmas tecnológicas, 2015-2024. La territorialización se hizo por jurisdicción de cámara. Fuente: Confecámaras-RUES [5].

### 3.5 Evidencia asociativa departamental

La **Figura 6** muestra la relación departamental entre `M1` rezagado y `M2` para el lag base con mejor ajuste del análisis principal. La nube de puntos es dispersa y no sugiere una pendiente clara y estable.

![Figura 6. Asociación entre entrega rezagada de equipos y matrícula STEAM](/home/andres/Estudio/reports/figures/m1_m2_semester_scatter.svg)

**Figura 6.** Asociación entre entrega rezagada de equipos y matrícula STEAM. Observaciones departamentales semestrales; lectura asociativa y no causal. Fuente: panel departamental consolidado.

La **Figura 7** muestra la asociación departamental entre `M1` rezagado y `M3`. La dispersión es igualmente amplia y compatible con una relación débil o fuertemente condicionada por factores omitidos.

![Figura 7. Asociación entre entrega rezagada de equipos y nuevas firmas tecnológicas](/home/andres/Estudio/reports/figures/m1_m3_semester_scatter.svg)

**Figura 7.** Asociación entre entrega rezagada de equipos y nuevas firmas tecnológicas. `M3` usa proxy territorial por jurisdicción de cámara. Fuente: panel departamental consolidado.

### 3.6 Robustez fuerte y falsación

La **Tabla 2** sintetiza la evidencia de robustez semestral como sensibilidad, no como inferencia principal. En `M1 -> M2`, la señal positiva perdió estabilidad según especificación y, en el lag de 2 semestres, el placebo temporal mostró una asociación estadísticamente no trivial (*p* ≈ 0.0066). En `M1 -> M3`, la señal FE conservó signo predominantemente negativo, pero también aparecieron placebos problemáticos, especialmente en el lag de 10 semestres. Estos hallazgos reducen de forma sustantiva la credibilidad de una interpretación causal fuerte.

**Tabla 2**  
**Resumen de robustez, consistencia de signo y placebos**

| Relación | Lag | Consistencia de signo frente a base | Hallazgo clave de robustez | Lectura |
|---|---:|---|---|---|
| `M1 -> M2` | 2 | 5/8 especificaciones estimables | placebo temporal con *p* ≈ 0.0066 | evidencia inestable |
| `M1 -> M2` | 4 | 6/8 especificaciones estimables | sensibilidad alta a estructura de controles | evidencia débil |
| `M1 -> M2` | 6 | 6/8 especificaciones estimables | signo cambia en modelos log y sin controles | evidencia frágil |
| `M1 -> M3` | 10 | 8/8 especificaciones estimables | placebo temporal fuerte con *p* < 0.001 | interpretación causal muy débil |
| `M1 -> M3` | 12 | 7/8 especificaciones estimables | signo predominantemente negativo, no robusto | ausencia de efecto positivo robusto |
| `M1 -> M3` | 14 | 8/8 especificaciones estimables | magnitud pequeña y sensible a especificación | ausencia de efecto positivo robusto |

*Nota.* El detalle completo de las especificaciones alternativas se documentó en los archivos de robustez y en la matriz formal de sesgos.

## 4. Discusión

Los resultados no respaldan una tesis de impacto positivo robusto de la entrega de equipos sobre el ingreso a programas STEAM ni sobre la creación de empresas tecnológicas. Esto no implica que la política carezca de valor educativo o social. Implica, más bien, que el mecanismo de mediano plazo propuesto en este estudio no pudo demostrarse con suficiente solidez usando las fuentes primarias abiertas disponibles y una estrategia de análisis conservadora.

Para `M2`, la interpretación más prudente es que cualquier asociación positiva observada es débil y altamente sensible a la especificación. Ello es coherente con una explicación alternativa: el crecimiento de la matrícula STEAM depende más de la expansión de la oferta institucional y territorial de la educación superior que de la dotación digital previa en la escuela. Esta hipótesis rival adquiere fuerza porque `M2` mide mejor la geografía de oferta del programa que la procedencia escolar del estudiante.

Para `M3`, la evidencia es todavía menos favorable a una narrativa causal positiva. La creación de empresas tecnológicas aparece territorialmente concentrada en ecosistemas urbanos consolidados, especialmente Bogotá, Antioquia y Valle del Cauca. Esto es consistente con la literatura que asocia el emprendimiento tecnológico con densidad institucional, capital humano avanzado, infraestructura empresarial y financiamiento, más que con una política escolar histórica aislada.

El estudio también mostró que mejorar la calidad metodológica puede endurecer, y no suavizar, la conclusión sustantiva. La serie consolidada estricta de `M1`, la detección formal de sesgos y los placebos temporales hicieron al análisis más confiable, pero al mismo tiempo redujeron el margen para interpretaciones causalistas ad hoc. En términos epistemológicos, este resultado es valioso: una hipótesis útil no es la que sobrevive por complacencia analítica, sino la que resiste intentos sistemáticos de falsación.

## 5. Limitaciones

Este estudio tiene limitaciones importantes. Primero, `M2` no captura la procedencia escolar del estudiante, sino el departamento de oferta del programa. Segundo, `M3` usa un proxy territorial por jurisdicción de cámara y una definición de empresa tecnológica basada en CIIU, que no agota el concepto de empresa de base tecnológica. Tercero, los rezagos evaluados son plausibles, pero no únicos; otros horizontes temporales podrían arrojar patrones distintos. Cuarto, los valores *p* se interpretaron como aproximaciones exploratorias y no sustituyen inferencia robusta con errores estándar más avanzados. Quinto, la focalización de la política pudo responder a necesidades previas, introduciendo endogeneidad residual no eliminada por completo con efectos fijos. Sexto, la corrección anual mejora la coherencia temporal de `M1`, pero reduce la granularidad inferencial disponible. Séptimo, aunque las fuentes primarias utilizadas son oficiales y abiertas, la *vintage* exacta de cada extracción no puede verificarse plenamente con la evidencia archivada en este workspace. Octavo, la cobertura del control de accesos de internet fijo es incompleta en los primeros años del panel, especialmente en 2015 y de forma parcial en 2016.

## 6. Conclusiones

Con base en un panel departamental corregido y una reestimación anual alineada con la semántica temporal real de `M1`, encontramos evidencia compatible con una asociación positiva específica entre la entrega de equipos y la matrícula nueva STEAM en un rezago de 3 años, pero no con un efecto educativo positivo generalizado en todos los rezagos plausibles. Para la creación de empresas de base tecnológica, no encontramos evidencia robusta de impacto positivo.

El principal aporte del estudio no es confirmar una narrativa optimista predefinida, sino delimitar con precisión qué puede sostenerse y qué no puede sostenerse con las fuentes actualmente abiertas. En ese sentido, el trabajo deja tres tareas prioritarias para investigaciones futuras: acceder a microdatos que permitan observar la procedencia educativa del estudiante en `M2`; mejorar la validez territorial y conceptual del indicador empresarial `M3`; y desarrollar una serie primaria de `M1` con temporalidad homogénea observada, preferiblemente anual o con fecha efectiva de entrega.

## 7. Disponibilidad de datos, código y artefactos

Todos los artefactos del estudio —datos crudos, paneles derivados, scripts del pipeline, figuras, reportes de validación, auditorías iterativas, manuscrito IEEE y cadena de custodia con hashes SHA-256— están publicados de forma abierta en el repositorio oficial del estudio: <https://github.com/Open-Source-Academic-Initiative/opensai-colombia-steam-study>. Las fuentes primarias son registros oficiales abiertos de entidades públicas colombianas. Cualquier persona puede replicar el estudio de extremo a extremo ejecutando `full_pipeline_audit.sh` sobre el entorno Python documentado en el repositorio.

La política editorial de OpenSAI es de apertura radical por defecto: todo el contenido y la evidencia asociada a sus estudios se publican bajo licencias libres en el momento mismo de su difusión, sin etapas reservadas o internas.

## 8. Consideraciones éticas

No se requirió aval de comité de ética porque el estudio utilizó exclusivamente datos secundarios agregados y registros administrativos abiertos, sin intervención sobre personas ni acceso a información individual identificable.

## 9. Financiamiento

Open Source Academic Initiative (OpenSAI), organización sin ánimo de lucro, ejecutó este estudio con recursos propios y sin financiación externa pública, privada o comercial.

## 10. Conflicto de interés

OpenSAI declara que no mantiene conflictos de interés financieros, comerciales ni institucionales que hayan condicionado el diseño, la ejecución, el análisis o la interpretación de este estudio.

## 11. Contribuciones de autoría

Open Source Academic Initiative (OpenSAI): conceptualización, metodología, curación de datos, validación, análisis formal, visualización, redacción, revisión y edición del manuscrito final, administración del proyecto y supervisión.

## 12. Licencia, acceso abierto y compromiso institucional

Este trabajo se publica en acceso abierto bajo la licencia Creative Commons Atribución 4.0 Internacional (CC BY 4.0), que permite copiar, redistribuir, adaptar y reutilizar el contenido, incluso con fines comerciales, otorgando el crédito correspondiente a OpenSAI.

Open Source Academic Initiative (OpenSAI) es una organización sin ánimo de lucro dedicada a promover el uso, la producción y la apropiación social de tecnologías abiertas, datos abiertos y ciencia abierta. Todos los productos y resultados de OpenSAI —incluyendo datos derivados, código fuente, documentación, figuras, manuscritos y materiales de auditoría— son abiertos por definición, y se distribuyen junto con los estudios desde su primera publicación.

## 13. Licencia de software

Todo el software desarrollado para la recolección, depuración, integración, análisis y visualización de datos en este estudio se publica por OpenSAI bajo la licencia GNU General Public License versión 3 (GPL v3), garantizando acceso al código fuente, reutilización, auditoría y redistribución bajo los mismos términos de libertad de software.

## Referencias

[1] Computadores para Educar, “Computadores para Educar,” datos.gov.co, conjunto `pyqj-s96k`. Disponible en: https://www.datos.gov.co/d/pyqj-s96k  

[2] Ministerio de Educación Nacional, “Bases consolidadas del SNIES: estudiantes matriculados en primer curso,” SNIES. Disponible en: https://snies.mineducacion.gov.co/1778/w3-propertyvalue-67252.html?_noredirect=1  

[3] Ministerio TIC, “Accesos de internet fijo por departamento,” datos.gov.co, conjunto `n48w-gutb`. Disponible en: https://www.datos.gov.co/d/n48w-gutb  

[4] Departamento Administrativo Nacional de Estadística, “PIB departamental a precios constantes de 2015,” datos.gov.co, conjunto `kgyi-qc7j`. Disponible en: https://www.datos.gov.co/d/kgyi-qc7j  

[5] Confecámaras, “Registro nacional de empresas activas,” datos.gov.co, conjunto `c82u-588k`. Disponible en: https://www.datos.gov.co/d/c82u-588k  

[6] Computadores para Educar, “Computadores para Educar llegó a más regiones en el 2023,” 28 dic. 2023. Disponible en: https://www.cpe.gov.co/publicaciones/5448/computadores-para-educar-llego-a-mas-regiones-en-el-2023/  

[7] Ministerio TIC, “Así avanzaron las TIC en Colombia durante el 2023,” 2024. Disponible en: https://www.mintic.gov.co/portal/inicio/Sala-de-prensa/Noticias/333627:Asi-avanzaron-las-TIC-en-Colombia-durante-el-2023  

[8] Computadores para Educar, “Rendición de cuentas 2024,” 30 dic. 2024. Disponible en: https://www.cpe.gov.co/publicaciones/5560/rendicion-de-cuentas-2024/  

[9] Ministerio TIC, “Informe de gestión 2024,” PDF institucional, 2024. Disponible en: https://mintic.gov.co/portal/715/articles-399819_recurso_1.pdf  

## Apéndice A. Cadena de custodia y replicabilidad

**Fecha de auditoría iterativa (4 pasadas):** 2026-04-14T10:18:19-05:00

**Entorno:** Linux 6.17; Python 3.12.3; numpy 2.4.4, pandas 3.0.2 (venv). La replicación independiente de los coeficientes se ejecutó adicionalmente en Python puro (sin numpy/pandas) para aislar el resultado del stack científico.

**Hashes SHA-256 de artefactos críticos:**

| Artefacto | SHA-256 |
|---|---|
| `data/m1/raw/computadores_para_educar.csv` | `96e9638ccc13df6d11e70243ae320e6234effd65d8171bc5990cfb7a73232233` |
| `data/m3/raw/confecamaras_tech_ciiu_2015_2024.csv` | `1ddb85c5bf51a4239d68ab57f458e254e5b13ae0bd14cd8e58c0a73bfa4620a4` |
| `data/controls/raw/internet_fijo_depto_trimestre.csv` | `5007dfcb34615603450e593f60e108f959c643c6f5d419ed63ea905b9937c7f3` |
| `data/controls/raw/pib_departamental_constante.csv` | `a460b01f40d31af69d3655a5863cd52658d71ce9e616730aae8fbaef6757eff6` |
| `data/processed/panel_annual_m1_m2_m3_controls.csv` | `eb821f043eb22d3251f41d168e82b81aa3c3acba6ee25d289c0a2caebe1abbfd` |
| `data/processed/panel_semester_m1_m2_m3_controls.csv` | `f0006f9d1a09f9fd3ab59ddb9de76ebdb0740e42399dfb6c16cbe23cf22e4c13` |
| `data/processed/robustness_m1_m2.csv` | `25d0ffc0a20cfc7062c96e2a27e02b75bfe76986ea80c959eec870a3ab52ecaa` |
| `data/processed/robustness_m1_m3.csv` | `f454f67028e4cd9abc1c7ac6336b904e88e4bdaccb7307e98b96af38a9807737` |
| `data/processed/m1_m2_annual_results.csv` | `cfec49ba8aaf766406e99c628bc3125beadbf77b369df1ca794addc3e53f27a1` |
| `data/processed/m1_m3_annual_results.csv` | `9f6fa13f5dcdcad9b99df8382c5645142aff8b260f3725b9fd7f24b3065a03ab` |

**Vintage de los datasets primarios:** los archivos CSV locales carecen de metadatos de descarga. Las descargas se registran por la fecha del archivo local (abr. 2026-13 para los crudos de M1/M3/controles; los Excel SNIES `primer_curso_YYYY.xlsx` entre 2026-04-10 y 2026-04-13). Los portales citados `pyqj-s96k`, `c82u-588k`, `n48w-gutb` y `kgyi-qc7j` están sujetos a revisiones retroactivas; por tanto, los hashes anteriores fijan la versión exacta usada en este estudio.

**Notas de integridad:** la agregación del panel departamental a totales nacionales coincide exactamente en los 10 años (M1, M2, M3). Los coeficientes principales (`M1→M2 lag 3y`: β=0.0776, p=0.0198; `M1→M3 lag 6y`: β=-0.000257, p=0.0523) fueron replicados de forma independiente con un solver OLS implementado desde cero, obteniendo coincidencia a cinco-seis decimales con los CSVs del pipeline.

[10] Ministerio de Educación Nacional, “Observatorio de Trayectorias Educativas: sistema de consulta,” 2025. Disponible en: https://ote.mineducacion.gov.co/sistema-consulta/generar  
