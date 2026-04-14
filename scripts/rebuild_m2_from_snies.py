#!/usr/bin/env python3
from __future__ import annotations

import csv
import importlib.util
import json
from collections import defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PANEL_FILE = ROOT / "data" / "processed" / "panel_semester_m1_m2_m3_controls.csv"
SUMMARY_FILE = ROOT / "reports" / "semester_pipeline_summary.json"
AUDIT_FILE = ROOT / "reports" / "m2_gap_audit.md"
SOURCE_SCRIPT = ROOT / "scripts" / "build_semester_panel.py"


def load_builder():
    spec = importlib.util.spec_from_file_location("build_semester_panel", SOURCE_SCRIPT)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def read_csv(path: Path) -> list[dict]:
    with path.open() as fh:
        return list(csv.DictReader(fh))


def write_csv(path: Path, rows: list[dict], fieldnames: list[str]) -> None:
    with path.open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def fmt(value: float) -> str:
    return f"{value:.2f}".rstrip("0").rstrip(".")


def rebuild_m2() -> None:
    builder = load_builder()
    crosswalk = builder.build_cine_crosswalk()
    m2, yearly_rows = builder.load_m2_semester(crosswalk)

    panel = read_csv(PANEL_FILE)
    old_totals = defaultdict(float)
    new_totals = defaultdict(float)
    old_cells = 0
    new_cells = len(m2)

    for row in panel:
        period = row["period"]
        if row["m2_steam_first_course"] != "":
            old_cells += 1
            old_totals[period] += float(row["m2_steam_first_course"])
        row["m2_steam_first_course"] = ""
        key = (row["dept_code"], int(row["year"]), int(row["semester"]))
        if key in m2:
            value = round(m2[key]["m2_steam_first_course"], 2)
            row["m2_steam_first_course"] = fmt(value)
            new_totals[period] += value

    write_csv(PANEL_FILE, panel, list(panel[0].keys()))

    summary = json.loads(SUMMARY_FILE.read_text())
    summary["m2_cells"] = new_cells
    SUMMARY_FILE.write_text(json.dumps(summary, ensure_ascii=False, indent=2))

    focus_periods = ["2019S1", "2019S2", "2020S1", "2020S2", "2021S1", "2021S2", "2022S1", "2022S2", "2023S1", "2023S2"]
    lines = [
        "# Auditoría del vacío de M2 en 2020-2022",
        "",
        "## Hallazgo",
        "",
        "- Las bases SNIES 2020-2022 sí contienen información de matrícula de primer curso.",
        "- El hueco provino del parser: buscaba `MATRICULADOS_PRIMER_CURSO` o `PRIMER_CURSO_<año>`, pero en 2020-2022 la columna se llama simplemente `PRIMER CURSO`.",
        "",
        "## Efecto",
        "",
        f"- Celdas `M2` antes: `{old_cells}`.",
        f"- Celdas `M2` después: `{new_cells}`.",
        "- La ausencia de matrícula en `2020-2022` era un fallo de extracción, no un cero real del sistema.",
        "",
        "## Filas leídas por año",
        "",
        "| Año | Filas vistas |",
        "|---:|---:|",
    ]
    for year, count in sorted(yearly_rows.items()):
        lines.append(f"| {year} | {count} |")
    lines += [
        "",
        "## Comparación de periodos clave",
        "",
        "| Periodo | M2 anterior | M2 corregido |",
        "|---|---:|---:|",
    ]
    for period in focus_periods:
        lines.append(f"| {period} | {fmt(old_totals.get(period, 0.0))} | {fmt(new_totals.get(period, 0.0))} |")
    lines.append("")
    AUDIT_FILE.write_text("\n".join(lines))


if __name__ == "__main__":
    rebuild_m2()
