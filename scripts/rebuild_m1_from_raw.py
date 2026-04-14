#!/usr/bin/env python3
from __future__ import annotations

import csv
import json
import re
from collections import defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
M1_FILE = ROOT / "data" / "m1" / "raw" / "computadores_para_educar.csv"
PANEL_FILE = ROOT / "data" / "processed" / "panel_semester_m1_m2_m3_controls.csv"
SUMMARY_FILE = ROOT / "reports" / "semester_pipeline_summary.json"
AUDIT_FILE = ROOT / "reports" / "m1_anomaly_audit.md"

M1_FIELDS = ["m1_total_devices", "m1_pc_mintic", "m1_tablets_mintic", "m1_pc_et", "m1_tablets_et"]


def parse_num(value: str | None) -> float:
    if value is None:
        return 0.0
    text = str(value).strip()
    if not text or text in {",00", "-", "NA"}:
        return 0.0
    text = text.replace(".", "").replace(",", ".")
    try:
        return float(text)
    except ValueError:
        return 0.0


def canonical_dept_code(value: str | None) -> str:
    text = str(value or "").strip()
    if not text:
        return ""
    if text.isdigit():
        return text.zfill(2)
    return re.sub(r"\D", "", text).zfill(2)


def month_from_iso_date(date_text: str | None) -> int | None:
    text = str(date_text or "").strip()
    match = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", text)
    if not match:
        return None
    year = int(match.group(1))
    month = int(match.group(2))
    if year < 1901 or month < 1 or month > 12:
        return None
    return month


def legacy_month_from_date(date_text: str | None) -> int | None:
    text = str(date_text or "").strip()
    match = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", text)
    if not match:
        return None
    month = int(match.group(2))
    if month < 1 or month > 12:
        return None
    return month


def semester_from_month(month: int) -> int:
    return 1 if month <= 6 else 2


def load_corrected_m1() -> tuple[dict[tuple[str, int, int], dict[str, float]], dict]:
    out = defaultdict(lambda: {field: 0.0 for field in M1_FIELDS})
    raw_rows = []
    valid_months_by_year = defaultdict(set)
    monthly_rows_by_year = defaultdict(int)

    with M1_FILE.open() as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            year = int(row["anio"])
            if year < 2015 or year > 2022:
                continue
            dept = canonical_dept_code((row["coddane"] or "")[:2])
            if not dept:
                continue
            pc_mintic = parse_num(row["pc_entregados_mintic"]) + parse_num(row["pc_mintic_docentes"])
            tablets_mintic = parse_num(row["tabletas_mintic_estudiantes"]) + parse_num(row["tabletas_mintic_docentes"])
            pc_et = parse_num(row["pc_aportados_por_et"])
            tablets_et = parse_num(row["tabletas_aportadas_por_et"])
            month = month_from_iso_date(row["fecha_corte"])
            if month is not None:
                valid_months_by_year[year].add(month)
                monthly_rows_by_year[year] += 1
            raw_rows.append(
                {
                    "dept": dept,
                    "year": year,
                    "fecha_corte": row["fecha_corte"],
                    "month": month,
                    "m1_total_devices": pc_mintic + tablets_mintic + pc_et + tablets_et,
                    "m1_pc_mintic": pc_mintic,
                    "m1_tablets_mintic": tablets_mintic,
                    "m1_pc_et": pc_et,
                    "m1_tablets_et": tablets_et,
                }
            )

    annual_snapshot_years = {year for year, months in valid_months_by_year.items() if months == {12}}
    invalid_date_rows = 0
    invalid_date_devices = 0.0

    for row in raw_rows:
        year = row["year"]
        month = row["month"]
        if month is None:
            invalid_date_rows += 1
            invalid_date_devices += row["m1_total_devices"]
            continue
        if year in annual_snapshot_years:
            semesters = (1, 2)
            divisor = 2.0
        else:
            semesters = (semester_from_month(month),)
            divisor = 1.0
        for sem in semesters:
            rec = out[(row["dept"], year, sem)]
            for field in M1_FIELDS:
                rec[field] += row[field] / divisor

    meta = {
        "annual_snapshot_years": sorted(annual_snapshot_years),
        "invalid_date_rows": invalid_date_rows,
        "invalid_date_devices": round(invalid_date_devices, 2),
        "monthly_rows_by_year": {str(year): monthly_rows_by_year[year] for year in sorted(monthly_rows_by_year)},
    }
    return out, meta


def load_legacy_m1() -> dict[tuple[str, int, int], dict[str, float]]:
    out = defaultdict(lambda: {field: 0.0 for field in M1_FIELDS})
    with M1_FILE.open() as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            year = int(row["anio"])
            if year < 2015 or year > 2022:
                continue
            dept = canonical_dept_code((row["coddane"] or "")[:2])
            if not dept:
                continue
            month = legacy_month_from_date(row["fecha_corte"])
            if month is None:
                continue
            sem = semester_from_month(month)
            pc_mintic = parse_num(row["pc_entregados_mintic"]) + parse_num(row["pc_mintic_docentes"])
            tablets_mintic = parse_num(row["tabletas_mintic_estudiantes"]) + parse_num(row["tabletas_mintic_docentes"])
            pc_et = parse_num(row["pc_aportados_por_et"])
            tablets_et = parse_num(row["tabletas_aportadas_por_et"])
            rec = out[(dept, year, sem)]
            rec["m1_total_devices"] += pc_mintic + tablets_mintic + pc_et + tablets_et
            rec["m1_pc_mintic"] += pc_mintic
            rec["m1_tablets_mintic"] += tablets_mintic
            rec["m1_pc_et"] += pc_et
            rec["m1_tablets_et"] += tablets_et
    return out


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


def rebuild_panel_m1() -> None:
    m1, meta = load_corrected_m1()
    legacy = load_legacy_m1()
    panel = read_csv(PANEL_FILE)

    old_cells = len(legacy)
    new_cells = 0
    old_totals = defaultdict(float)
    new_totals = defaultdict(float)
    for (dept, year, sem), values in legacy.items():
        old_totals[f"{year}S{sem}"] += values["m1_total_devices"]
    for row in panel:
        key = (row["dept_code"], int(row["year"]), int(row["semester"]))
        for field in M1_FIELDS:
            row[field] = ""
        if key in m1:
            for field in M1_FIELDS:
                row[field] = fmt(round(m1[key][field], 2))
            new_cells += 1
            new_totals[f"{row['year']}S{row['semester']}"] += m1[key]["m1_total_devices"]

    write_csv(PANEL_FILE, panel, list(panel[0].keys()))

    summary = json.loads(SUMMARY_FILE.read_text())
    summary["m1_cells"] = new_cells
    summary["m1_annual_snapshot_years_split_50_50"] = meta["annual_snapshot_years"]
    summary["m1_invalid_fecha_corte_rows_excluded"] = meta["invalid_date_rows"]
    summary["m1_invalid_fecha_corte_devices_excluded"] = meta["invalid_date_devices"]
    SUMMARY_FILE.write_text(json.dumps(summary, ensure_ascii=False, indent=2))

    focus_periods = [
        "2015S1", "2015S2", "2016S1", "2016S2", "2019S1", "2019S2",
        "2021S1", "2021S2", "2022S1", "2022S2",
    ]
    lines = [
        "# Auditoría metodológica de M1 y corrección de anomalías",
        "",
        "## Hallazgos",
        "",
        "- `2015-2019`: la fuente abierta solo aporta un corte anual de diciembre. El método anterior asignaba todo el año a `S2`, creando un patrón artificial de `S1 = 0`.",
        "- `2021`: se detectaron `fecha_corte = 1900-01-01` en 1.119 filas, con `22.048` dispositivos asociados. Esas filas no representan una fecha válida y sesgaban `S1`.",
        "- `2020-2022`: se conservaron como flujos observados por semestre a partir de las fechas válidas disponibles.",
        "",
        "## Regla corregida",
        "",
        "- Años con único corte anual válido (`2015-2019`): reparto `50/50` entre `S1` y `S2`.",
        "- Fechas inválidas (`1900-01-01`): exclusión del agregado semestral.",
        "- Fechas válidas mensuales (`2020-2022`): agregación al semestre correspondiente.",
        "",
        "## Impacto en M1",
        "",
        f"- Celdas `M1` observadas antes: `{old_cells}`.",
        f"- Celdas `M1` observadas después: `{new_cells}`.",
        f"- Filas con fecha inválida excluidas: `{meta['invalid_date_rows']}`.",
        f"- Dispositivos asociados a fecha inválida excluidos: `{fmt(meta['invalid_date_devices'])}`.",
        "",
        "## Comparación de periodos clave",
        "",
        "| Periodo | M1 anterior | M1 corregido |",
        "|---|---:|---:|",
    ]
    for period in focus_periods:
        lines.append(f"| {period} | {fmt(old_totals.get(period, 0.0))} | {fmt(new_totals.get(period, 0.0))} |")
    lines.append("")
    AUDIT_FILE.write_text("\n".join(lines))


if __name__ == "__main__":
    rebuild_panel_m1()
