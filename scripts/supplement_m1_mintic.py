#!/usr/bin/env python3
from __future__ import annotations

import csv
import html
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "processed"
REPORT_DIR = ROOT / "reports"
FIG_DIR = REPORT_DIR / "figures"

NATIONAL_TOTALS = DATA_DIR / "national_semester_totals.csv"
SUPPLEMENTED_TOTALS = DATA_DIR / "national_semester_totals_m1_supplemented.csv"
SUPPLEMENT_FACTS = DATA_DIR / "m1_mintic_official_complements.csv"
SUPPLEMENT_REPORT = REPORT_DIR / "m1_mintic_supplement.md"


OFFICIAL_ANNUAL = {
    2023: {
        "delivered_devices": 60000.0,
        "exactness": "cota_inferior",
        "source_label": "CPE comunicado 2023",
        "source_url": "https://www.cpe.gov.co/publicaciones/5448/computadores-para-educar-llego-a-mas-regiones-en-el-2023/",
        "quote_paraphrase": "más de 60.000 equipos de cómputo entregados a estudiantes y docentes en 2023",
        "semester_method": "distribución 50/50 del total anual oficial mínimo entre 2023S1 y 2023S2",
    },
    2024: {
        "delivered_devices": 19163.0,
        "exactness": "exacto",
        "source_label": "CPE rendición de cuentas 2024",
        "source_url": "https://www.cpe.gov.co/publicaciones/5560/rendicion-de-cuentas-2024/",
        "quote_paraphrase": "16.055 entregas directas a estudiantes, 1.639 equipos para sedes y 1.469 para docentes",
        "semester_method": "distribución 50/50 del total anual entregado entre 2024S1 y 2024S2",
    },
}


def read_csv(path: Path) -> list[dict]:
    with path.open() as fh:
        return list(csv.DictReader(fh))


def write_csv(path: Path, rows: list[dict], fieldnames: list[str]) -> None:
    with path.open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def parse_float(value: str) -> float:
    return 0.0 if value == "" else float(value)


def series_to_index(values: list[float]) -> list[float]:
    base = None
    for value in values:
        if value > 0:
            base = value
            break
    if base in {None, 0}:
        return [0.0 for _ in values]
    return [(value / base) * 100.0 for value in values]


def svg_line_chart(path: Path, title: str, subtitle: str, labels: list[str], series_a: list[float], name_a: str, color_a: str, series_b: list[float], name_b: str, color_b: str) -> None:
    width = 960
    height = 520
    margin_left = 70
    margin_right = 30
    margin_top = 50
    margin_bottom = 80
    plot_w = width - margin_left - margin_right
    plot_h = height - margin_top - margin_bottom
    values = series_a + series_b
    ymin = min(values)
    ymax = max(values)
    if ymax == ymin:
        ymax = ymin + 1.0

    def point(idx: int, value: float) -> tuple[float, float]:
        x = margin_left + (plot_w * idx / max(1, len(labels) - 1))
        y = margin_top + plot_h - ((value - ymin) / (ymax - ymin) * plot_h)
        return x, y

    def polyline(series: list[float]) -> str:
        return " ".join(f"{x:.1f},{y:.1f}" for i, val in enumerate(series) for x, y in [point(i, val)])

    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#fffdf7"/>',
        f'<text x="{margin_left}" y="28" font-family="Arial" font-size="20" font-weight="700" fill="#202124">{html.escape(title)}</text>',
        f'<text x="{margin_left}" y="46" font-family="Arial" font-size="12" fill="#5f6368">{html.escape(subtitle)}</text>',
    ]
    for step in range(6):
        y_val = ymin + (ymax - ymin) * step / 5
        y = margin_top + plot_h - plot_h * step / 5
        svg.append(f'<line x1="{margin_left}" y1="{y:.1f}" x2="{width - margin_right}" y2="{y:.1f}" stroke="#e8eaed" stroke-width="1"/>')
        svg.append(f'<text x="{margin_left - 10}" y="{y + 4:.1f}" text-anchor="end" font-family="Arial" font-size="11" fill="#5f6368">{y_val:.0f}</text>')
    svg.append(f'<line x1="{margin_left}" y1="{margin_top + plot_h}" x2="{width - margin_right}" y2="{margin_top + plot_h}" stroke="#202124" stroke-width="1.2"/>')
    svg.append(f'<line x1="{margin_left}" y1="{margin_top}" x2="{margin_left}" y2="{margin_top + plot_h}" stroke="#202124" stroke-width="1.2"/>')
    for idx, label in enumerate(labels):
        if idx % 2 == 0 or idx == len(labels) - 1:
            x, _ = point(idx, ymin)
            svg.append(f'<text x="{x:.1f}" y="{height - 20}" text-anchor="middle" font-family="Arial" font-size="11" fill="#5f6368">{html.escape(label)}</text>')
    svg.append(f'<polyline fill="none" stroke="{color_a}" stroke-width="2.5" points="{polyline(series_a)}"/>')
    svg.append(f'<polyline fill="none" stroke="{color_b}" stroke-width="2.5" points="{polyline(series_b)}"/>')
    legend_x = width - 320
    svg.extend(
        [
            f'<line x1="{legend_x}" y1="26" x2="{legend_x + 22}" y2="26" stroke="{color_a}" stroke-width="3"/>',
            f'<text x="{legend_x + 28}" y="30" font-family="Arial" font-size="12" fill="#202124">{html.escape(name_a)}</text>',
            f'<line x1="{legend_x}" y1="44" x2="{legend_x + 22}" y2="44" stroke="{color_b}" stroke-width="3"/>',
            f'<text x="{legend_x + 28}" y="48" font-family="Arial" font-size="12" fill="#202124">{html.escape(name_b)}</text>',
        ]
    )
    svg.append("</svg>")
    path.write_text("\n".join(svg))


def main() -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)

    rows = read_csv(NATIONAL_TOTALS)
    for row in rows:
        year = int(row["year"])
        semester = int(row["semester"])
        observed = parse_float(row["m1_total_devices"])
        row["m1_total_devices_observed"] = row["m1_total_devices"]
        row["m1_total_devices_supplemented"] = row["m1_total_devices"]
        row["m1_supplement_flag"] = "0"
        row["m1_supplement_source"] = ""
        row["m1_supplement_note"] = ""
        if year in OFFICIAL_ANNUAL and observed == 0.0:
            annual = OFFICIAL_ANNUAL[year]
            sem_value = annual["delivered_devices"] / 2.0
            row["m1_total_devices_supplemented"] = f"{sem_value:.1f}"
            row["m1_supplement_flag"] = "1"
            row["m1_supplement_source"] = annual["source_label"]
            row["m1_supplement_note"] = annual["semester_method"]

    write_csv(
        SUPPLEMENTED_TOTALS,
        rows,
        list(rows[0].keys()),
    )

    fact_rows = []
    for year, meta in sorted(OFFICIAL_ANNUAL.items()):
        fact_rows.append(
            {
                "year": year,
                "official_delivered_devices": meta["delivered_devices"],
                "exactness": meta["exactness"],
                "source_label": meta["source_label"],
                "source_url": meta["source_url"],
                "source_summary": meta["quote_paraphrase"],
                "semester_method": meta["semester_method"],
            }
        )
    write_csv(
        SUPPLEMENT_FACTS,
        fact_rows,
        ["year", "official_delivered_devices", "exactness", "source_label", "source_url", "source_summary", "semester_method"],
    )

    labels = [row["period"] for row in rows]
    observed = [parse_float(row["m1_total_devices_observed"]) for row in rows]
    supplemented = [parse_float(row["m1_total_devices_supplemented"]) for row in rows]
    m2 = [parse_float(row["m2_steam_first_course"]) for row in rows]

    svg_line_chart(
        FIG_DIR / "m1_observed_vs_supplemented.svg",
        "M1 observado y M1 suplementado con cifras oficiales MinTIC/CPE",
        "La suplementación 2023-2024 usa cifras anuales oficiales de entregas y reparto semestral 50/50 documentado",
        labels,
        series_to_index(observed),
        "M1 observado en fuente abierta",
        "#b3261e",
        series_to_index(supplemented),
        "M1 suplementado oficial",
        "#0f9d58",
    )
    svg_line_chart(
        FIG_DIR / "m1_m2_semester_trends_supplemented.svg",
        "M1 suplementado y M2 por semestre, índice nacional",
        "M1 2023-2024 complementado con cifras oficiales anuales de CPE/MinTIC; base 100 = primer semestre positivo",
        labels,
        series_to_index(supplemented),
        "M1 suplementado oficial",
        "#0f9d58",
        series_to_index(m2),
        "M2 matrícula STEAM primer curso",
        "#1a73e8",
    )

    lines = [
        "# Suplemento oficial de M1 con MinTIC / Computadores para Educar",
        "",
        "Este suplemento no reemplaza el panel departamental base.",
        "Su función es corregir el hueco nacional visible en `M1` para visualización agregada, usando solo cifras oficiales de `equipos entregados` publicadas por CPE/MinTIC.",
        "",
        "## Reglas aplicadas",
        "",
        "- Solo se usaron cifras de equipos efectivamente entregados, no de equipos adquiridos para entrega futura.",
        "- `2023` se incorporó como cota inferior oficial: el comunicado reporta `más de 60.000` equipos entregados; se registró `60.000` como mínimo conservador.",
        "- `2024` se incorporó con suma exacta de entregas reportadas en la rendición de cuentas: `16.055` a estudiantes, `1.639` para sedes y `1.469` para docentes, total `19.163`.",
        "- La conversión a semestres fue `50/50` porque la fuente oficial disponible es anual, no semestral.",
        "- `2022` no se suplementó porque no se encontró, en esta pasada, una cifra anual oficial comparable de equipos entregados que cumpliera el mismo criterio.",
        "",
        "## Archivos generados",
        "",
        f"- Serie nacional suplementada: `{SUPPLEMENTED_TOTALS.relative_to(ROOT)}`",
        f"- Hechos oficiales base: `{SUPPLEMENT_FACTS.relative_to(ROOT)}`",
        "- Gráfica M1 observado vs suplementado: `reports/figures/m1_observed_vs_supplemented.svg`",
        "- Gráfica M1 suplementado vs M2: `reports/figures/m1_m2_semester_trends_supplemented.svg`",
        "",
        "## Fuentes oficiales",
        "",
        "- CPE 2023: https://www.cpe.gov.co/publicaciones/5448/computadores-para-educar-llego-a-mas-regiones-en-el-2023/",
        "- CPE 2024: https://www.cpe.gov.co/publicaciones/5560/rendicion-de-cuentas-2024/",
        "",
    ]
    SUPPLEMENT_REPORT.write_text("\n".join(lines))
    print("\n".join(lines[:18]))


if __name__ == "__main__":
    main()
