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
STRICT_TOTALS = DATA_DIR / "national_semester_totals_m1_strict.csv"
DOUBLE_CHECK = DATA_DIR / "m1_double_verification_matrix.csv"
STRICT_REPORT = REPORT_DIR / "m1_protocol_strict.md"


STRICT_ANNUAL = {
    2023: {
        "annual_delivered_devices_strict": 60000.0,
        "status": "doble_verificacion_consistente",
        "evidence_rule": "se usa la cota inferior 60.000, confirmada por CPE y MinTIC",
        "source_1_label": "CPE comunicado 2023",
        "source_1_url": "https://www.cpe.gov.co/publicaciones/5448/computadores-para-educar-llego-a-mas-regiones-en-el-2023/",
        "source_1_value": "más de 60.000 entregados",
        "source_2_label": "MinTIC balance 2023",
        "source_2_url": "https://www.mintic.gov.co/portal/inicio/Sala-de-prensa/Noticias/333627:Asi-avanzaron-las-TIC-en-Colombia-durante-el-2023",
        "source_2_value": "más de 60.000 entregados",
    },
    2024: {
        "annual_delivered_devices_strict": 16053.0,
        "status": "doble_verificacion_parcial_con_discrepancia",
        "evidence_rule": "se usa el mínimo común verificable centrado en entrega directa a estudiantes; no se incorporan entregas a sedes/docentes no consistentemente confirmadas",
        "source_1_label": "CPE rendición de cuentas 2024",
        "source_1_url": "https://www.cpe.gov.co/publicaciones/5560/rendicion-de-cuentas-2024/",
        "source_1_value": "16.055 directos a estudiantes; 1.639 sedes; 1.469 docentes",
        "source_2_label": "Informe oficial MinTIC 2024",
        "source_2_url": "https://mintic.gov.co/portal/715/articles-399819_recurso_1.pdf",
        "source_2_value": "16.053 directos a estudiantes; 305 para sedes; docentes proyectados a 2025",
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
    svg.append("</svg>")
    path.write_text("\n".join(svg))


def main() -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    rows = read_csv(NATIONAL_TOTALS)

    for row in rows:
        year = int(row["year"])
        observed = parse_float(row["m1_total_devices"])
        row["m1_total_devices_observed"] = row["m1_total_devices"]
        row["m1_total_devices_strict"] = row["m1_total_devices"]
        row["m1_strict_flag"] = "0"
        row["m1_strict_status"] = ""
        row["m1_strict_note"] = ""
        if year in STRICT_ANNUAL and observed == 0.0:
            meta = STRICT_ANNUAL[year]
            row["m1_total_devices_strict"] = f"{meta['annual_delivered_devices_strict'] / 2.0:.1f}"
            row["m1_strict_flag"] = "1"
            row["m1_strict_status"] = meta["status"]
            row["m1_strict_note"] = meta["evidence_rule"]

    write_csv(STRICT_TOTALS, rows, list(rows[0].keys()))

    matrix_rows = []
    for year, meta in sorted(STRICT_ANNUAL.items()):
        matrix_rows.append(
            {
                "year": year,
                "annual_delivered_devices_strict": meta["annual_delivered_devices_strict"],
                "status": meta["status"],
                "evidence_rule": meta["evidence_rule"],
                "source_1_label": meta["source_1_label"],
                "source_1_url": meta["source_1_url"],
                "source_1_value": meta["source_1_value"],
                "source_2_label": meta["source_2_label"],
                "source_2_url": meta["source_2_url"],
                "source_2_value": meta["source_2_value"],
            }
        )
    write_csv(
        DOUBLE_CHECK,
        matrix_rows,
        [
            "year",
            "annual_delivered_devices_strict",
            "status",
            "evidence_rule",
            "source_1_label",
            "source_1_url",
            "source_1_value",
            "source_2_label",
            "source_2_url",
            "source_2_value",
        ],
    )

    labels = [row["period"] for row in rows]
    strict = [parse_float(row["m1_total_devices_strict"]) for row in rows]
    observed = [parse_float(row["m1_total_devices_observed"]) for row in rows]
    svg_line_chart(
        FIG_DIR / "m1_observed_vs_strict.svg",
        "M1 observado vs M1 estricto por doble verificación",
        "El M1 estricto conserva solo lo verificable con mayor robustez documental",
        labels,
        series_to_index(observed),
        "M1 observado",
        "#b3261e",
        series_to_index(strict),
        "M1 estricto",
        "#0f9d58",
    )

    report = [
        "# Ajuste estricto de M1 bajo el protocolo reforzado",
        "",
        "Este ajuste reemplaza la idea de `completar al máximo` por la de `conservar solo lo más robustamente verificable`.",
        "",
        "## Decisiones",
        "",
        "- `2023` se conserva como `60.000` anual, porque dos fuentes oficiales coinciden en `más de 60.000` equipos entregados.",
        "- `2024` se reduce a `16.053` anual como mínimo común verificable entre dos fuentes oficiales; la expansión a `19.163` no quedó suficientemente consistente entre documentos oficiales.",
        "- `2022` no se suplementa porque no se halló un cierre anual comparable de equipos efectivamente entregados.",
        "- La asignación a semestres sigue siendo `50/50` por ausencia de observación semestral oficial.",
        "",
        "## Implicación metodológica",
        "",
        "La serie estricta es más conservadora que la serie suplementada anterior. Mejora la robustez documental, pero reduce cobertura y probablemente subestima entregas reales en 2024.",
        "",
        "## Archivos",
        "",
        f"- Serie nacional estricta: `{STRICT_TOTALS.relative_to(ROOT)}`",
        f"- Matriz de doble verificación: `{DOUBLE_CHECK.relative_to(ROOT)}`",
        "- Figura M1 observado vs estricto: `reports/figures/m1_observed_vs_strict.svg`",
        "",
    ]
    STRICT_REPORT.write_text("\n".join(report))
    print("\n".join(report[:14]))


if __name__ == "__main__":
    main()
