#!/usr/bin/env python3
from __future__ import annotations

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
M3_RAW = ROOT / "data" / "m3" / "raw" / "confecamaras_tech_ciiu_2015_2024.csv"
PANEL_BASE = ROOT / "data" / "processed" / "panel_m1_m2_controls.csv"
OUT_PANEL = ROOT / "data" / "processed" / "panel_m1_m2_m3_controls_partial.csv"
OUT_M3 = ROOT / "data" / "processed" / "m3_confecamaras_dept_quarter.csv"
OUT_REPORT = ROOT / "reports" / "m3_confecamaras_method.md"

CAMERA_TO_DEPT = {
    "01": "63",
    "02": "68",
    "03": "08",
    "04": "11",
    "05": "68",
    "06": "76",
    "07": "76",
    "08": "76",
    "09": "13",
    "10": "76",
    "11": "54",
    "12": "17",
    "13": "15",
    "14": "25",
    "15": "73",
    "16": "73",
    "17": "52",
    "18": "17",
    "20": "17",
    "21": "05",
    "22": "23",
    "23": "41",
    "24": "76",
    "25": "54",
    "26": "52",
    "27": "66",
    "28": "19",
    "29": "27",
    "30": "44",
    "31": "88",
    "32": "47",
    "33": "66",
    "34": "70",
    "35": "15",
    "36": "76",
    "37": "52",
    "38": "15",
    "39": "20",
    "40": "50",
    "41": "18",
    "42": "91",
    "43": "76",
    "44": "05",
    "45": "73",
    "46": "86",
    "47": "25",
    "48": "81",
    "49": "54",
    "50": "85",
    "51": "05",
    "52": "05",
    "54": "66",
    "55": "05",
    "56": "81",
    "57": "95",
}

# Jurisdicciones donde la cámara cubre más de un departamento o la asignación no es suficientemente segura.
EXCLUDED_CAMERAS = {
    "19",  # Magangué
    "53",  # Aguachica
}


def parse_year(date_text: str) -> int:
    return int(date_text[:4])


def parse_quarter(date_text: str) -> int:
    month = int(date_text[4:6])
    return ((month - 1) // 3) + 1


def has_one_year_operation(row: dict) -> bool:
    reg_year = parse_year(row["fecha_matricula"])
    ult = row.get("ultimo_ano_renovado", "").strip()
    if ult.isdigit() and int(ult) >= reg_year + 1:
        return True
    ren = row.get("fecha_renovacion", "").strip()
    if len(ren) >= 8 and ren[:4].isdigit():
        return int(ren[:4]) >= reg_year + 1
    return False


def build_m3_rows() -> tuple[list[dict], dict]:
    agg = defaultdict(int)
    seen = 0
    kept = 0
    excluded_camera = Counter()
    unmapped = Counter()
    no_one_year = 0

    with M3_RAW.open() as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            seen += 1
            cam = row["codigo_camara"].zfill(2)
            if cam in EXCLUDED_CAMERAS:
                excluded_camera[cam] += 1
                continue
            dept = CAMERA_TO_DEPT.get(cam)
            if not dept:
                unmapped[cam] += 1
                continue
            if not has_one_year_operation(row):
                no_one_year += 1
                continue
            year = parse_year(row["fecha_matricula"])
            quarter = parse_quarter(row["fecha_matricula"])
            if year < 2015 or year > 2024:
                continue
            agg[(dept, year, quarter)] += 1
            kept += 1

    rows = []
    for (dept, year, quarter), count in sorted(agg.items()):
        rows.append(
            {
                "dept_code": dept,
                "year": year,
                "quarter": quarter,
                "period": f"{year}Q{quarter}",
                "m3_new_tech_firms": count,
            }
        )
    meta = {
        "rows_seen": seen,
        "rows_kept": kept,
        "excluded_cameras": dict(excluded_camera),
        "unmapped_cameras": dict(unmapped),
        "excluded_no_one_year": no_one_year,
        "m3_cells": len(rows),
    }
    return rows, meta


def merge_panel(m3_rows: list[dict]) -> list[dict]:
    m3_map = {(r["dept_code"], r["year"], r["quarter"]): r["m3_new_tech_firms"] for r in m3_rows}
    merged = []
    with PANEL_BASE.open() as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            key = (row["dept_code"], int(row["year"]), int(row["quarter"]))
            row["m3_new_tech_firms"] = m3_map.get(key, "")
            merged.append(row)
    return merged


def write_csv(path: Path, rows: list[dict], fieldnames: list[str]) -> None:
    with path.open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def main() -> None:
    m3_rows, meta = build_m3_rows()
    write_csv(OUT_M3, m3_rows, ["dept_code", "year", "quarter", "period", "m3_new_tech_firms"])
    merged = merge_panel(m3_rows)
    write_csv(
        OUT_PANEL,
        merged,
        list(merged[0].keys()),
    )
    OUT_REPORT.write_text(
        "\n".join(
            [
                "# Método M3 con CONFECÁMARAS",
                "",
                "Fuente primaria base: dataset nacional `c82u-588k` de CONFECÁMARAS/RUES en datos.gov.co.",
                "Filtro CIIU aplicado: 6201, 6202, 6209, 6311, 2610, 2620, 2630, 2651, 2819, 7210, 3320, 9511, 4651.",
                "Estado exigido: ACTIVA.",
                "Periodo de matrícula incluido: 2015-01-01 a 2024-12-31.",
                "Regla de permanencia mínima: `ultimo_ano_renovado >= año(fecha_matricula)+1` o `año(fecha_renovacion) >= año(fecha_matricula)+1`.",
                "Asignación territorial: proxy por jurisdicción de cámara de comercio; se excluyeron cámaras ambiguas multi-departamento.",
                "",
                "## Resumen",
                json.dumps(meta, ensure_ascii=False, indent=2),
                "",
                "## Cámaras excluidas por ambigüedad",
                "- 19 Magangué",
                "- 53 Aguachica",
                "",
            ]
        )
    )
    print(json.dumps(meta, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
