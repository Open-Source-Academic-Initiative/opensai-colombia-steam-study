#!/usr/bin/env python3
from __future__ import annotations

import csv
import html
from collections import defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "processed"
REPORT_DIR = ROOT / "reports"
FIG_DIR = REPORT_DIR / "figures"
MANIFEST = REPORT_DIR / "figures_manifest.md"
ANNUAL_TOTALS = DATA_DIR / "national_annual_totals_for_figures.csv"

STRICT_NATIONAL = DATA_DIR / "national_semester_totals_m1_strict.csv"
PANEL = DATA_DIR / "panel_semester_m1_m2_m3_controls.csv"
M2_RESULTS = DATA_DIR / "m1_m2_semester_results.csv"
M3_RESULTS = DATA_DIR / "m1_m3_semester_results.csv"
DEPT_TOTALS = DATA_DIR / "department_semester_totals.csv"

DEPT_NAMES = {
    "05": "Antioquia",
    "08": "Atlántico",
    "11": "Bogotá, D.C.",
    "13": "Bolívar",
    "15": "Boyacá",
    "17": "Caldas",
    "18": "Caquetá",
    "19": "Cauca",
    "20": "Cesar",
    "23": "Córdoba",
    "25": "Cundinamarca",
    "27": "Chocó",
    "41": "Huila",
    "44": "La Guajira",
    "47": "Magdalena",
    "50": "Meta",
    "52": "Nariño",
    "54": "Norte de Santander",
    "63": "Quindío",
    "66": "Risaralda",
    "68": "Santander",
    "70": "Sucre",
    "73": "Tolima",
    "76": "Valle del Cauca",
    "81": "Arauca",
    "85": "Casanare",
    "86": "Putumayo",
    "88": "San Andrés y Providencia",
    "91": "Amazonas",
    "94": "Guainía",
    "95": "Guaviare",
    "97": "Vaupés",
    "99": "Vichada",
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


def parse_float(value: str) -> float | None:
    return None if value == "" else float(value)


def series_to_index(values: list[float]) -> list[float]:
    base = None
    for value in values:
        if value > 0:
            base = value
            break
    if base in {None, 0}:
        return [0.0 for _ in values]
    return [(value / base) * 100.0 for value in values]


def svg_line_chart(path: Path, title: str, subtitle: str, footer: str, labels: list[str], series_a: list[float], name_a: str, color_a: str, series_b: list[float], name_b: str, color_b: str) -> None:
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
    svg.append(f'<text x="{margin_left}" y="{height - 52}" font-family="Arial" font-size="11" fill="#5f6368">{html.escape(footer)}</text>')
    svg.append("</svg>")
    path.write_text("\n".join(svg))


def svg_scatter(path: Path, title: str, subtitle: str, footer: str, x_label: str, y_label: str, dataset: list[dict]) -> None:
    width = 960
    height = 520
    margin_left = 80
    margin_right = 40
    margin_top = 50
    margin_bottom = 80
    plot_w = width - margin_left - margin_right
    plot_h = height - margin_top - margin_bottom
    xs = [row["m1_lag"] for row in dataset]
    ys = [row["target"] for row in dataset]
    xmin, xmax = min(xs), max(xs)
    ymin, ymax = min(ys), max(ys)
    if xmax == xmin:
        xmax = xmin + 1.0
    if ymax == ymin:
        ymax = ymin + 1.0

    def point(x_val: float, y_val: float) -> tuple[float, float]:
        x = margin_left + ((x_val - xmin) / (xmax - xmin) * plot_w)
        y = margin_top + plot_h - ((y_val - ymin) / (ymax - ymin) * plot_h)
        return x, y

    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#fffdf7"/>',
        f'<text x="{margin_left}" y="28" font-family="Arial" font-size="20" font-weight="700" fill="#202124">{html.escape(title)}</text>',
        f'<text x="{margin_left}" y="46" font-family="Arial" font-size="12" fill="#5f6368">{html.escape(subtitle)}</text>',
        f'<line x1="{margin_left}" y1="{margin_top + plot_h}" x2="{width - margin_right}" y2="{margin_top + plot_h}" stroke="#202124" stroke-width="1.2"/>',
        f'<line x1="{margin_left}" y1="{margin_top}" x2="{margin_left}" y2="{margin_top + plot_h}" stroke="#202124" stroke-width="1.2"/>',
    ]
    for step in range(6):
        x_val = xmin + (xmax - xmin) * step / 5
        x = margin_left + plot_w * step / 5
        svg.append(f'<line x1="{x:.1f}" y1="{margin_top}" x2="{x:.1f}" y2="{margin_top + plot_h}" stroke="#f1f3f4" stroke-width="1"/>')
        svg.append(f'<text x="{x:.1f}" y="{height - 20}" text-anchor="middle" font-family="Arial" font-size="11" fill="#5f6368">{x_val:.0f}</text>')
    for step in range(6):
        y_val = ymin + (ymax - ymin) * step / 5
        y = margin_top + plot_h - plot_h * step / 5
        svg.append(f'<line x1="{margin_left}" y1="{y:.1f}" x2="{width - margin_right}" y2="{y:.1f}" stroke="#f1f3f4" stroke-width="1"/>')
        svg.append(f'<text x="{margin_left - 10}" y="{y + 4:.1f}" text-anchor="end" font-family="Arial" font-size="11" fill="#5f6368">{y_val:.0f}</text>')
    for row in dataset:
        x, y = point(row["m1_lag"], row["target"])
        tooltip = f'{row["dept_name"]} {row["period"]}'
        svg.append(f'<g><title>{html.escape(tooltip)}</title><circle cx="{x:.1f}" cy="{y:.1f}" r="3.5" fill="#1a73e8" fill-opacity="0.55"/></g>')
    svg.append(f'<text x="{width / 2:.1f}" y="{height - 5}" text-anchor="middle" font-family="Arial" font-size="13" fill="#202124">{html.escape(x_label)}</text>')
    svg.append(f'<text x="18" y="{height / 2:.1f}" transform="rotate(-90 18 {height / 2:.1f})" text-anchor="middle" font-family="Arial" font-size="13" fill="#202124">{html.escape(y_label)}</text>')
    svg.append(f'<text x="{margin_left}" y="{height - 24}" font-family="Arial" font-size="11" fill="#5f6368">{html.escape(footer)}</text>')
    svg.append("</svg>")
    path.write_text("\n".join(svg))


def svg_bar_chart(path: Path, title: str, subtitle: str, footer: str, rows: list[dict], value_key: str, label_key: str, color: str) -> None:
    width = 960
    height = 520
    margin_left = 220
    margin_right = 40
    margin_top = 50
    bar_h = 24
    gap = 10
    plot_w = width - margin_left - margin_right
    max_value = max(row[value_key] for row in rows) if rows else 1.0
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#fffdf7"/>',
        f'<text x="{margin_left}" y="28" font-family="Arial" font-size="20" font-weight="700" fill="#202124">{html.escape(title)}</text>',
        f'<text x="{margin_left}" y="46" font-family="Arial" font-size="12" fill="#5f6368">{html.escape(subtitle)}</text>',
    ]
    for idx, row in enumerate(rows):
        y = margin_top + idx * (bar_h + gap)
        bar_w = 0 if max_value == 0 else (row[value_key] / max_value) * plot_w
        svg.append(f'<text x="{margin_left - 10}" y="{y + 17}" text-anchor="end" font-family="Arial" font-size="12" fill="#202124">{html.escape(row[label_key])}</text>')
        svg.append(f'<rect x="{margin_left}" y="{y}" width="{bar_w:.1f}" height="{bar_h}" fill="{color}" rx="4"/>')
        svg.append(f'<text x="{margin_left + bar_w + 8:.1f}" y="{y + 17}" font-family="Arial" font-size="12" fill="#5f6368">{row[value_key]:,.0f}</text>')
    svg.append(f'<text x="{margin_left}" y="{height - 12}" font-family="Arial" font-size="11" fill="#5f6368">{html.escape(footer)}</text>')
    svg.append("</svg>")
    path.write_text("\n".join(svg))


def load_panel() -> list[dict]:
    rows = []
    for row in read_csv(PANEL):
        row["year"] = int(row["year"])
        row["semester"] = int(row["semester"])
        for key in [
            "m1_total_devices",
            "m2_steam_first_course",
            "m3_new_tech_firms",
            "internet_fixed_accesses_avg",
            "pib_const_2015_bn_cop",
        ]:
            row[key] = parse_float(row[key])
        row["dept_name"] = DEPT_NAMES.get(row["dept_code"], row["dept_code"])
        rows.append(row)
    return rows


def sort_key(row: dict) -> tuple:
    return (row["dept_code"], row["year"], row["semester"])


def build_lagged_dataset(rows: list[dict], lag: int, target_field: str) -> list[dict]:
    by_dept = defaultdict(list)
    for row in sorted(rows, key=sort_key):
        by_dept[row["dept_code"]].append(row)
    out = []
    for dept_rows in by_dept.values():
        for idx, row in enumerate(dept_rows):
            j = idx - lag
            if j < 0:
                continue
            lag_row = dept_rows[j]
            if lag_row["m1_total_devices"] is None or row[target_field] is None:
                continue
            out.append(
                {
                    "dept_code": row["dept_code"],
                    "dept_name": row["dept_name"],
                    "period": row["period"],
                    "m1_lag": lag_row["m1_total_devices"],
                    "target": row[target_field],
                }
            )
    return out


def best_lag(path: Path) -> int:
    best = None
    for row in read_csv(path):
        p = row.get("fe_p_approx", "")
        if not p:
            continue
        pval = float(p)
        if best is None or pval < best[0]:
            best = (pval, int(row["lag_semesters"]))
    return best[1] if best else int(read_csv(path)[0]["lag_semesters"])


def build_annual_totals(rows: list[dict]) -> list[dict]:
    agg = defaultdict(lambda: {"m1_observed": 0.0, "m1_strict": 0.0, "m2": 0.0, "m3": 0.0})
    for row in rows:
        year = int(row["year"])
        agg[year]["m1_observed"] += parse_float(row["m1_total_devices_observed"]) or 0.0
        agg[year]["m1_strict"] += parse_float(row["m1_total_devices_strict"]) or 0.0
        agg[year]["m2"] += parse_float(row["m2_steam_first_course"]) or 0.0
        agg[year]["m3"] += parse_float(row["m3_new_tech_firms"]) or 0.0
    out = []
    for year in sorted(agg):
        out.append(
            {
                "year": year,
                "m1_total_devices_observed_annual": round(agg[year]["m1_observed"], 2),
                "m1_total_devices_strict_annual": round(agg[year]["m1_strict"], 2),
                "m2_steam_first_course_annual": round(agg[year]["m2"], 2),
                "m3_new_tech_firms_annual": round(agg[year]["m3"], 2),
            }
        )
    return out


def main() -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)

    strict_rows = read_csv(STRICT_NATIONAL)
    annual_rows = build_annual_totals(strict_rows)
    write_csv(
        ANNUAL_TOTALS,
        annual_rows,
        [
            "year",
            "m1_total_devices_observed_annual",
            "m1_total_devices_strict_annual",
            "m2_steam_first_course_annual",
            "m3_new_tech_firms_annual",
        ],
    )
    labels = [str(row["year"]) for row in annual_rows]
    m1_observed = [row["m1_total_devices_observed_annual"] for row in annual_rows]
    m1_strict = [row["m1_total_devices_strict_annual"] for row in annual_rows]
    m2 = [row["m2_steam_first_course_annual"] for row in annual_rows]
    m3 = [row["m3_new_tech_firms_annual"] for row in annual_rows]

    svg_line_chart(
        FIG_DIR / "m1_observed_vs_strict.svg",
        "Serie observada y serie consolidada estricta de entrega de equipos",
        "Comparación nacional anual indexada, 2015-2024",
        "Fuente: CPE datos abiertos y verificación oficial CPE/MinTIC. Se usa agregación anual porque M1 no tiene frecuencia semestral homogénea en toda la serie.",
        labels,
        series_to_index(m1_observed),
        "M1 observado anual",
        "#b3261e",
        series_to_index(m1_strict),
        "M1 consolidado estricto anual",
        "#0f9d58",
    )
    svg_line_chart(
        FIG_DIR / "m1_m2_semester_trends.svg",
        "Entrega de equipos y matrícula nueva STEAM",
        "Índice nacional anual con M1 consolidado estricto y M2 agregado desde el panel departamental",
        "Fuente: CPE/MinTIC, SNIES-MEN. Se usa escala anual para evitar falsa precisión semestral en M1; M2 representa oferta territorial del programa.",
        labels,
        series_to_index(m1_strict),
        "M1 consolidado estricto anual",
        "#0f9d58",
        series_to_index(m2),
        "M2 matrícula STEAM anual",
        "#1a73e8",
    )
    svg_line_chart(
        FIG_DIR / "m1_m3_semester_trends.svg",
        "Entrega de equipos y nuevas firmas tecnológicas",
        "Índice nacional anual con M1 consolidado estricto y M3 agregado desde el panel departamental",
        "Fuente: CPE/MinTIC y CONFECÁMARAS-RUES. Se usa escala anual para evitar falsa precisión semestral en M1; M3 usa proxy territorial por jurisdicción de cámara.",
        labels,
        series_to_index(m1_strict),
        "M1 consolidado estricto anual",
        "#0f9d58",
        series_to_index(m3),
        "M3 nuevas firmas tecnológicas anuales",
        "#d93025",
    )

    panel_rows = load_panel()
    lag_m2 = best_lag(M2_RESULTS)
    lag_m3 = best_lag(M3_RESULTS)
    ds_m2 = build_lagged_dataset(panel_rows, lag_m2, "m2_steam_first_course")
    ds_m3 = build_lagged_dataset(panel_rows, lag_m3, "m3_new_tech_firms")
    svg_scatter(
        FIG_DIR / "m1_m2_semester_scatter.svg",
        "Asociación entre entrega rezagada de equipos y matrícula STEAM",
        f"Observaciones departamentales semestrales; lag base seleccionado = {lag_m2} semestres",
        "Fuente: panel departamental consolidado. Lectura asociativa, no causal.",
        "M1 dispositivos entregados rezagados",
        "M2 matrícula STEAM primer curso",
        ds_m2,
    )
    svg_scatter(
        FIG_DIR / "m1_m3_semester_scatter.svg",
        "Asociación entre entrega rezagada de equipos y nuevas firmas tecnológicas",
        f"Observaciones departamentales semestrales; lag base seleccionado = {lag_m3} semestres",
        "Fuente: panel departamental consolidado. M3 usa proxy territorial por jurisdicción de cámara.",
        "M1 dispositivos entregados rezagados",
        "M3 nuevas firmas tecnológicas",
        ds_m3,
    )

    dept_rows = read_csv(DEPT_TOTALS)
    top_m2 = sorted(dept_rows, key=lambda row: float(row["m2_steam_first_course_2015_2024"]), reverse=True)[:12]
    top_m3 = sorted(dept_rows, key=lambda row: float(row["m3_new_tech_firms_2015_2024"]), reverse=True)[:12]
    svg_bar_chart(
        FIG_DIR / "top_departments_m2.svg",
        "Departamentos con mayor matrícula nueva STEAM acumulada",
        "Acumulado 2015-2024 sobre el panel departamental vigente",
        "Fuente: SNIES-MEN. La medida corresponde a departamento de oferta del programa.",
        [{"label": row["dept_name"], "value": float(row["m2_steam_first_course_2015_2024"])} for row in top_m2],
        "value",
        "label",
        "#1a73e8",
    )
    svg_bar_chart(
        FIG_DIR / "top_departments_m3.svg",
        "Departamentos con mayor número acumulado de nuevas firmas tecnológicas",
        "Acumulado 2015-2024 sobre el panel departamental vigente",
        "Fuente: CONFECÁMARAS-RUES. Clasificación por CIIU y proxy territorial por jurisdicción de cámara.",
        [{"label": row["dept_name"], "value": float(row["m3_new_tech_firms_2015_2024"])} for row in top_m3],
        "value",
        "label",
        "#d93025",
    )

    manifest = [
        "# Manifiesto de Figuras Consolidadas",
        "",
        "Las figuras vigentes fueron regeneradas desde la base consolidada más reciente.",
        "",
        "## Criterios de consolidación",
        "",
        "- `M1` nacional usa la serie estricta doblemente verificada.",
        "- Las figuras de tendencia nacional se expresan en frecuencia anual porque `M1` no tiene frecuencia semestral homogénea en 2015-2024.",
        "- `M2` y `M3` nacionales se agregan desde el panel departamental vigente y luego se suman por año para las líneas de tendencia.",
        "- Las dispersiones usan el panel departamental vigente y el mejor lag base del análisis principal.",
        "- Se eliminaron las figuras antiguas suplementadas o duplicadas.",
        "",
        "## Figuras vigentes",
        "",
        "- `reports/figures/m1_observed_vs_strict.svg`",
        "- `reports/figures/m1_m2_semester_trends.svg`",
        "- `reports/figures/m1_m3_semester_trends.svg`",
        "- `reports/figures/m1_m2_semester_scatter.svg`",
        "- `reports/figures/m1_m3_semester_scatter.svg`",
        "- `reports/figures/top_departments_m2.svg`",
        "- `reports/figures/top_departments_m3.svg`",
        "",
    ]
    MANIFEST.write_text("\n".join(manifest))
    print("\n".join(manifest[:18]))


if __name__ == "__main__":
    main()
