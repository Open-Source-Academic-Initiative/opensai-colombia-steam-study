# Validación en cuatro revisiones

## Revisión 1. Trazabilidad de fuentes
- `m1_raw`: {"path": "/home/andres/Estudio/data/m1/raw/computadores_para_educar.csv", "exists": true, "bytes": 8641817}
- `internet_raw`: {"path": "/home/andres/Estudio/data/controls/raw/internet_fijo_depto_trimestre.csv", "exists": true, "bytes": 33269}
- `pib_raw`: {"path": "/home/andres/Estudio/data/controls/raw/pib_departamental_constante_full.csv", "exists": true, "bytes": 2687468}
- `snies_raw`: {"files": {"2015": {"exists": true, "bytes": 6155176}, "2016": {"exists": true, "bytes": 6544477}, "2017": {"exists": true, "bytes": 6581134}, "2018": {"exists": true, "bytes": 6196949}, "2019": {"exists": true, "bytes": 7177180}, "2020": {"exists": true, "bytes": 7541326}, "2021": {"exists": true, "bytes": 8353138}, "2022": {"exists": true, "bytes": 8334865}, "2023": {"exists": true, "bytes": 8949865}, "2024": {"exists": true, "bytes": 9621024}}}

## Revisión 2. Esquema y estructura
- Cruzamiento CINE por NBC construido con 57 códigos NBC desde 2024.
- M1 agregado en 528 celdas departamento×trimestre.
- M2 agregado en 902 celdas departamento×trimestre.
- Internet agregado en 898 celdas departamento×trimestre.
- PIB agregado en 627 celdas departamento×año.

## Revisión 3. Consistencia de contenido
- M1 muestra Antioquia/Bogotá según datos disponibles: ejemplo depto 05 2021Q4 = 5635.0 dispositivos.
- M2 ejemplo depto 11 2024Q1 = 40613.5 estudiantes equivalentes trimestrales.
- El dataset de M1 no incluye un campo público de conectividad asociada por institución; queda documentado como brecha de fuente primaria.
- No se encontró en las fuentes abiertas cargadas una serie nacional pública RUES con creación trimestral departamental por CIIU tecnológico; M3 queda como brecha empírica pendiente.

## Revisión 4. Coherencia analítica
- Panel final generado con 1320 filas departamento×trimestre.
- Cobertura observada: M1 en 528 filas; M2 en 902 filas.
- Conversión semestre→trimestre para M2: distribución 50/50 del flujo semestral entre los dos trimestres del semestre, documentada como supuesto de desagregación temporal.
- Clasificación STEAM: inclusión conservadora de campos CINE 05, 06 y 07; campo 02 solo si hay componente tecnológico explícito en nombre del programa o NBC.
