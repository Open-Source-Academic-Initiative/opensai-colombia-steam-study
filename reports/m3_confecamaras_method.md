# Método M3 con CONFECÁMARAS

Fuente primaria base: dataset nacional `c82u-588k` de CONFECÁMARAS/RUES en datos.gov.co.
Filtro CIIU aplicado: 6201, 6202, 6209, 6311, 2610, 2620, 2630, 2651, 2819, 7210, 3320, 9511, 4651.
Estado exigido: ACTIVA.
Periodo de matrícula incluido: 2015-01-01 a 2024-12-31.
Regla de permanencia mínima: `ultimo_ano_renovado >= año(fecha_matricula)+1` o `año(fecha_renovacion) >= año(fecha_matricula)+1`.
Asignación territorial: proxy por jurisdicción de cámara de comercio; se excluyeron cámaras ambiguas multi-departamento.

## Resumen
{
  "rows_seen": 35724,
  "rows_kept": 28455,
  "excluded_cameras": {
    "19": 50,
    "53": 77
  },
  "unmapped_cameras": {},
  "excluded_no_one_year": 7142,
  "m3_cells": 1101
}

## Cámaras excluidas por ambigüedad
- 19 Magangué
- 53 Aguachica
