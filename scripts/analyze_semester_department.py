#!/usr/bin/env python3
from __future__ import annotations

import csv
import html
import json
import math
from collections import defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "processed"
REPORT_DIR = ROOT / "reports"
FIG_DIR = REPORT_DIR / "figures"

PANEL_FILE = DATA_DIR / "panel_semester_m1_m2_m3_controls.csv"
PIPELINE_SUMMARY = REPORT_DIR / "semester_pipeline_summary.json"
M3_CAMERA_VALIDATION = DATA_DIR / "m3_camera_validation.csv"

M1_M2_RESULTS = DATA_DIR / "m1_m2_semester_results.csv"
M1_M3_RESULTS = DATA_DIR / "m1_m3_semester_results.csv"
DEPT_TOTALS = DATA_DIR / "department_semester_totals.csv"
NATIONAL_TOTALS = DATA_DIR / "national_semester_totals.csv"

RESULTS_REPORT = REPORT_DIR / "semester_department_results.md"
VALIDATION_REPORT = REPORT_DIR / "validation_four_passes_semester_department.md"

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


def parse_float(value: str) -> float | None:
    return None if value == "" else float(value)


def load_panel() -> list[dict]:
    rows = []
    with PANEL_FILE.open() as fh:
        reader = csv.DictReader(fh)
        for row in reader:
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


def rankdata(values: list[float]) -> list[float]:
    order = sorted(enumerate(values), key=lambda x: x[1])
    ranks = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and order[j + 1][1] == order[i][1]:
            j += 1
        avg_rank = (i + j + 2) / 2.0
        for k in range(i, j + 1):
            ranks[order[k][0]] = avg_rank
        i = j + 1
    return ranks


def pearson(x: list[float], y: list[float]) -> float:
    mx = sum(x) / len(x)
    my = sum(y) / len(y)
    num = sum((a - mx) * (b - my) for a, b in zip(x, y))
    denx = math.sqrt(sum((a - mx) ** 2 for a in x))
    deny = math.sqrt(sum((b - my) ** 2 for b in y))
    if denx == 0 or deny == 0:
        return float("nan")
    return num / (denx * deny)


def spearman(x: list[float], y: list[float]) -> float:
    return pearson(rankdata(x), rankdata(y))


def normal_pvalue_from_t(t: float) -> float:
    z = abs(t)
    cdf = 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))
    return max(0.0, min(1.0, 2.0 * (1.0 - cdf)))


def transpose(m: list[list[float]]) -> list[list[float]]:
    return [list(col) for col in zip(*m)]


def matmul(a: list[list[float]], b: list[list[float]]) -> list[list[float]]:
    out = []
    for row in a:
        out.append([sum(x * y for x, y in zip(row, col)) for col in zip(*b)])
    return out


def invert_matrix(m: list[list[float]]) -> list[list[float]]:
    n = len(m)
    aug = [row[:] + [1.0 if i == j else 0.0 for j in range(n)] for i, row in enumerate(m)]
    for i in range(n):
        pivot = max(range(i, n), key=lambda r: abs(aug[r][i]))
        aug[i], aug[pivot] = aug[pivot], aug[i]
        piv = aug[i][i]
        if abs(piv) < 1e-12:
            raise ValueError("Singular matrix")
        aug[i] = [x / piv for x in aug[i]]
        for r in range(n):
            if r == i:
                continue
            factor = aug[r][i]
            aug[r] = [x - factor * y for x, y in zip(aug[r], aug[i])]
    return [row[n:] for row in aug]


def two_way_demean(rows: list[dict], fields: list[str]) -> list[dict]:
    dept_means = {field: defaultdict(list) for field in fields}
    period_means = {field: defaultdict(list) for field in fields}
    overall = {field: [] for field in fields}
    for row in rows:
        for field in fields:
            dept_means[field][row["dept_code"]].append(row[field])
            period_means[field][row["period"]].append(row[field])
            overall[field].append(row[field])
    dept_avg = {f: {k: sum(v) / len(v) for k, v in d.items()} for f, d in dept_means.items()}
    period_avg = {f: {k: sum(v) / len(v) for k, v in d.items()} for f, d in period_means.items()}
    overall_avg = {f: sum(v) / len(v) for f, v in overall.items()}
    out = []
    for row in rows:
        new_row = row.copy()
        for field in fields:
            new_row[field + "_dm"] = row[field] - dept_avg[field][row["dept_code"]] - period_avg[field][row["period"]] + overall_avg[field]
        out.append(new_row)
    return out


def ols(rows: list[dict], y_field: str, x_fields: list[str]) -> dict:
    y = [[row[y_field]] for row in rows]
    X = [[1.0] + [row[field] for field in x_fields] for row in rows]
    Xt = transpose(X)
    XtX = matmul(Xt, X)
    inv = invert_matrix(XtX)
    beta = matmul(inv, matmul(Xt, y))
    fitted = [sum(b[0] * x for b, x in zip(beta, row)) for row in X]
    resid = [row[y_field] - fit for row, fit in zip(rows, fitted)]
    n = len(rows)
    k = len(x_fields) + 1
    sigma2 = sum(r * r for r in resid) / max(1, n - k)
    out = {"n": n, "params": {}}
    names = ["intercept"] + x_fields
    for i, name in enumerate(names):
        se = math.sqrt(max(0.0, sigma2 * inv[i][i]))
        coef = beta[i][0]
        t = coef / se if se > 0 else float("nan")
        out["params"][name] = {
            "coef": coef,
            "stderr": se,
            "t": t,
            "p_approx": normal_pvalue_from_t(t) if math.isfinite(t) else float("nan"),
        }
    return out


def safe_ols(rows: list[dict], y_field: str, x_fields: list[str]) -> tuple[dict | None, list[str]]:
    candidates = [
        x_fields,
        [field for field in x_fields if field != "pib_dm"],
        [field for field in x_fields if field not in {"pib_dm", "internet_dm"}],
    ]
    tried = []
    for fields in candidates:
        if not fields:
            continue
        tried.append(fields)
        try:
            return ols(rows, y_field, fields), fields
        except ValueError:
            continue
    return None, tried[-1] if tried else []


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
            if row["internet_fixed_accesses_avg"] is None or row["pib_const_2015_bn_cop"] is None:
                continue
            out.append(
                {
                    "dept_code": row["dept_code"],
                    "dept_name": row["dept_name"],
                    "period": row["period"],
                    "m1_lag": lag_row["m1_total_devices"],
                    "target": row[target_field],
                    "internet": row["internet_fixed_accesses_avg"],
                    "pib": row["pib_const_2015_bn_cop"],
                }
            )
    return out


def analyze_relation(rows: list[dict], target_field: str, lags: tuple[int, ...], use_safe_ols: bool) -> tuple[list[dict], dict]:
    results = []
    best = None
    best_dataset = []
    for lag in lags:
        dataset = build_lagged_dataset(rows, lag, target_field)
        if not dataset:
            results.append(
                {
                    "lag_semesters": lag,
                    "n": 0,
                    "pearson": "",
                    "spearman": "",
                    "fe_beta_m1_lag": "",
                    "fe_p_approx": "",
                    "fe_controls": "",
                }
            )
            continue
        x = [r["m1_lag"] for r in dataset]
        y = [r["target"] for r in dataset]
        dm = two_way_demean(dataset, ["target", "m1_lag", "internet", "pib"])
        if use_safe_ols:
            reg, fields = safe_ols(dm, "target_dm", ["m1_lag_dm", "internet_dm", "pib_dm"])
        else:
            reg = ols(dm, "target_dm", ["m1_lag_dm", "internet_dm", "pib_dm"])
            fields = ["m1_lag_dm", "internet_dm", "pib_dm"]
        beta = ""
        p_value = ""
        score = (-1, -1.0)
        if reg is not None:
            beta = reg["params"]["m1_lag_dm"]["coef"]
            p_value = reg["params"]["m1_lag_dm"]["p_approx"]
            finite = 1 if math.isfinite(p_value) else 0
            score = (finite, -p_value if finite else -abs(spearman(x, y)))
        row = {
            "lag_semesters": lag,
            "n": len(dataset),
            "pearson": pearson(x, y),
            "spearman": spearman(x, y),
            "fe_beta_m1_lag": beta,
            "fe_p_approx": p_value,
            "fe_controls": ", ".join(fields),
        }
        results.append(row)
        if best is None or score > best["score"]:
            best = {"lag": lag, "score": score, "result": row}
            best_dataset = dataset
    return results, {"best": best, "dataset": best_dataset}


def write_csv(path: Path, rows: list[dict], fieldnames: list[str]) -> None:
    with path.open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def format_num(value) -> str:
    if value == "" or value is None:
        return ""
    if isinstance(value, int):
        return f"{value}"
    if abs(value) >= 1000:
        return f"{value:,.2f}"
    return f"{value:.4f}"


def build_department_totals(rows: list[dict]) -> list[dict]:
    agg = defaultdict(lambda: defaultdict(float))
    obs = defaultdict(lambda: defaultdict(int))
    for row in rows:
        dept = row["dept_code"]
        for field in ["m1_total_devices", "m2_steam_first_course", "m3_new_tech_firms"]:
            value = row[field]
            if value is not None:
                agg[dept][field] += value
                obs[dept][field] += 1
    out = []
    for dept in sorted(agg):
        out.append(
            {
                "dept_code": dept,
                "dept_name": DEPT_NAMES.get(dept, dept),
                "m1_total_devices_2015_2024": round(agg[dept]["m1_total_devices"], 2),
                "m2_steam_first_course_2015_2024": round(agg[dept]["m2_steam_first_course"], 2),
                "m3_new_tech_firms_2015_2024": round(agg[dept]["m3_new_tech_firms"], 2),
                "m1_observed_semesters": obs[dept]["m1_total_devices"],
                "m2_observed_semesters": obs[dept]["m2_steam_first_course"],
                "m3_observed_semesters": obs[dept]["m3_new_tech_firms"],
            }
        )
    return out


def build_national_totals(rows: list[dict]) -> list[dict]:
    agg = defaultdict(lambda: defaultdict(float))
    obs = defaultdict(lambda: defaultdict(int))
    for row in rows:
        key = (row["year"], row["semester"], row["period"])
        for field in ["m1_total_devices", "m2_steam_first_course", "m3_new_tech_firms"]:
            value = row[field]
            if value is not None:
                agg[key][field] += value
                obs[key][field] += 1
    out = []
    for key in sorted(agg):
        year, sem, period = key
        out.append(
            {
                "year": year,
                "semester": sem,
                "period": period,
                "m1_total_devices": round(agg[key]["m1_total_devices"], 2),
                "m2_steam_first_course": round(agg[key]["m2_steam_first_course"], 2),
                "m3_new_tech_firms": round(agg[key]["m3_new_tech_firms"], 2),
                "m1_reporting_departments": obs[key]["m1_total_devices"],
                "m2_reporting_departments": obs[key]["m2_steam_first_course"],
                "m3_reporting_departments": obs[key]["m3_new_tech_firms"],
            }
        )
    return out


def series_to_index(values: list[float]) -> list[float]:
    base = None
    for value in values:
        if value > 0:
            base = value
            break
    if base in {None, 0}:
        return [0.0 for _ in values]
    return [(value / base) * 100.0 for value in values]


def svg_line_chart(path: Path, title: str, labels: list[str], series_a: list[float], name_a: str, color_a: str, series_b: list[float], name_b: str, color_b: str) -> None:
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
        f'<text x="{margin_left}" y="46" font-family="Arial" font-size="12" fill="#5f6368">Series indexadas, base 100 = primer semestre positivo reportado</text>',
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
    legend_x = width - 280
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


def svg_scatter(path: Path, title: str, x_label: str, y_label: str, dataset: list[dict]) -> None:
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
    xmin = min(xs)
    xmax = max(xs)
    ymin = min(ys)
    ymax = max(ys)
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
        svg.append(
            f'<g><title>{html.escape(tooltip)}</title><circle cx="{x:.1f}" cy="{y:.1f}" r="3.5" fill="#1a73e8" fill-opacity="0.55"/></g>'
        )
    svg.append(f'<text x="{width / 2:.1f}" y="{height - 5}" text-anchor="middle" font-family="Arial" font-size="13" fill="#202124">{html.escape(x_label)}</text>')
    svg.append(f'<text x="18" y="{height / 2:.1f}" transform="rotate(-90 18 {height / 2:.1f})" text-anchor="middle" font-family="Arial" font-size="13" fill="#202124">{html.escape(y_label)}</text>')
    svg.append("</svg>")
    path.write_text("\n".join(svg))


def svg_bar_chart(path: Path, title: str, rows: list[dict], value_key: str, label_key: str, color: str) -> None:
    width = 960
    height = 520
    margin_left = 220
    margin_right = 40
    margin_top = 50
    margin_bottom = 40
    plot_w = width - margin_left - margin_right
    bar_h = 24
    gap = 10
    max_value = max(row[value_key] for row in rows) if rows else 1.0
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#fffdf7"/>',
        f'<text x="{margin_left}" y="28" font-family="Arial" font-size="20" font-weight="700" fill="#202124">{html.escape(title)}</text>',
    ]
    for idx, row in enumerate(rows):
        y = margin_top + idx * (bar_h + gap)
        bar_w = 0 if max_value == 0 else (row[value_key] / max_value) * plot_w
        svg.append(f'<text x="{margin_left - 10}" y="{y + 17}" text-anchor="end" font-family="Arial" font-size="12" fill="#202124">{html.escape(row[label_key])}</text>')
        svg.append(f'<rect x="{margin_left}" y="{y}" width="{bar_w:.1f}" height="{bar_h}" fill="{color}" rx="4"/>')
        svg.append(f'<text x="{margin_left + bar_w + 8:.1f}" y="{y + 17}" font-family="Arial" font-size="12" fill="#5f6368">{row[value_key]:,.0f}</text>')
    svg.append("</svg>")
    path.write_text("\n".join(svg))


def render_result_table(title: str, rows: list[dict]) -> list[str]:
    lines = [f"## {title}", "", "| Lag semestres | n | Pearson | Spearman | Beta FE M1_lag | p aprox | Controles FE |", "|---:|---:|---:|---:|---:|---:|---|"]
    for row in rows:
        lines.append(
            f"| {row['lag_semesters']} | {row['n']} | {format_num(row['pearson'])} | {format_num(row['spearman'])} | {format_num(row['fe_beta_m1_lag'])} | {format_num(row['fe_p_approx'])} | {row['fe_controls']} |"
        )
    lines.append("")
    return lines


def render_validation_report(summary: dict, camera_rows: list[dict], dept_totals: list[dict], m2_results: list[dict], m3_results: list[dict]) -> str:
    top_m3 = sorted(dept_totals, key=lambda row: row["m3_new_tech_firms_2015_2024"], reverse=True)[:5]
    excluded = [row for row in camera_rows if row["excluded"] == "1"]
    lines = [
        "# Validación en cuatro pasadas del panel semestral departamental",
        "",
        "## Pasada 1. Integridad de fuentes y archivos",
        f"- Se confirmó la existencia del panel semestral departamental `{PANEL_FILE.name}` con {summary['panel_rows']} filas.",
        f"- Se confirmó la existencia de la validación por cámara `{M3_CAMERA_VALIDATION.name}` con {len(camera_rows)} jurisdicciones observadas.",
        f"- La frecuencia final quedó fijada en `{summary['time_frequency']}` y el nivel territorial en `{summary['territorial_level']}`.",
        "",
        "## Pasada 2. Coherencia estructural y temporal",
        f"- Cobertura con dato observado: `M1` {summary['m1_cells']} celdas, `M2` {summary['m2_cells']} celdas, `M3` {summary['m3_cells']} celdas.",
        f"- La regla departamental de `M2` quedó documentada como `{summary['m2_department_rule']}`.",
        "- El panel conserva 2015S1–2024S2 como calendario común, con celdas vacías cuando la fuente primaria no reporta observación utilizable.",
        "",
        "## Pasada 3. Validación territorial de M3",
        f"- Se mantuvo el proxy departamental por jurisdicción de cámara y se excluyeron {len(excluded)} cámaras ambiguas: " + ", ".join(f"{row['codigo_camara']} {row['camara_comercio']}" for row in excluded) + ".",
        f"- Se descartaron {summary['m3_excluded_no_one_year']} matrículas que no cumplieron permanencia mínima de un año documentado.",
        "- Los cinco departamentos con más empresas tecnológicas nuevas retenidas fueron:",
    ]
    for row in top_m3:
        lines.append(f"- {row['dept_name']}: {int(row['m3_new_tech_firms_2015_2024'])}")
    lines += [
        "",
        "## Pasada 4. Reproducibilidad analítica",
        f"- `M1 -> M2` se reestimó con lags semestrales {', '.join(str(row['lag_semesters']) for row in m2_results)}.",
        f"- `M1 -> M3` se reestimó con lags semestrales {', '.join(str(row['lag_semesters']) for row in m3_results)}.",
        "- Las especificaciones FE usan de-mean por departamento y semestre, con controles de internet fijo y PIB cuando la matriz es identificable.",
        "- Las tablas y figuras finales fueron generadas directamente del panel departamental semestral ya validado.",
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)

    rows = load_panel()
    with PIPELINE_SUMMARY.open() as fh:
        summary = json.load(fh)
    with M3_CAMERA_VALIDATION.open() as fh:
        camera_rows = list(csv.DictReader(fh))

    m2_results, m2_best = analyze_relation(rows, "m2_steam_first_course", (2, 4, 6), use_safe_ols=False)
    m3_results, m3_best = analyze_relation(rows, "m3_new_tech_firms", (10, 12, 14, 16), use_safe_ols=True)
    dept_totals = build_department_totals(rows)
    national_totals = build_national_totals(rows)

    write_csv(
        M1_M2_RESULTS,
        m2_results,
        ["lag_semesters", "n", "pearson", "spearman", "fe_beta_m1_lag", "fe_p_approx", "fe_controls"],
    )
    write_csv(
        M1_M3_RESULTS,
        m3_results,
        ["lag_semesters", "n", "pearson", "spearman", "fe_beta_m1_lag", "fe_p_approx", "fe_controls"],
    )
    write_csv(
        DEPT_TOTALS,
        dept_totals,
        [
            "dept_code",
            "dept_name",
            "m1_total_devices_2015_2024",
            "m2_steam_first_course_2015_2024",
            "m3_new_tech_firms_2015_2024",
            "m1_observed_semesters",
            "m2_observed_semesters",
            "m3_observed_semesters",
        ],
    )
    write_csv(
        NATIONAL_TOTALS,
        national_totals,
        [
            "year",
            "semester",
            "period",
            "m1_total_devices",
            "m2_steam_first_course",
            "m3_new_tech_firms",
            "m1_reporting_departments",
            "m2_reporting_departments",
            "m3_reporting_departments",
        ],
    )

    labels = [row["period"] for row in national_totals]
    m1_index = series_to_index([row["m1_total_devices"] for row in national_totals])
    m2_index = series_to_index([row["m2_steam_first_course"] for row in national_totals])
    m3_index = series_to_index([row["m3_new_tech_firms"] for row in national_totals])

    svg_line_chart(
        FIG_DIR / "m1_m2_semester_trends.svg",
        "M1 y M2 por semestre, índice nacional",
        labels,
        m1_index,
        "M1 dispositivos entregados",
        "#0f9d58",
        m2_index,
        "M2 matrícula STEAM primer curso",
        "#1a73e8",
    )
    svg_line_chart(
        FIG_DIR / "m1_m3_semester_trends.svg",
        "M1 y M3 por semestre, índice nacional",
        labels,
        m1_index,
        "M1 dispositivos entregados",
        "#0f9d58",
        m3_index,
        "M3 nuevas firmas tecnológicas",
        "#d93025",
    )
    if m2_best["dataset"]:
        svg_scatter(
            FIG_DIR / "m1_m2_semester_scatter.svg",
            f"M1 rezagado y M2, mejor lag semestral = {m2_best['best']['lag']}",
            "M1 dispositivos entregados rezagados",
            "M2 matrícula STEAM primer curso",
            m2_best["dataset"],
        )
    if m3_best["dataset"]:
        svg_scatter(
            FIG_DIR / "m1_m3_semester_scatter.svg",
            f"M1 rezagado y M3, mejor lag semestral = {m3_best['best']['lag']}",
            "M1 dispositivos entregados rezagados",
            "M3 nuevas firmas tecnológicas",
            m3_best["dataset"],
        )

    top_m2 = sorted(dept_totals, key=lambda row: row["m2_steam_first_course_2015_2024"], reverse=True)[:12]
    top_m3 = sorted(dept_totals, key=lambda row: row["m3_new_tech_firms_2015_2024"], reverse=True)[:12]
    svg_bar_chart(
        FIG_DIR / "top_departments_m2.svg",
        "Top departamentos por matrícula STEAM acumulada 2015-2024",
        [{"label": row["dept_name"], "value": row["m2_steam_first_course_2015_2024"]} for row in top_m2],
        "value",
        "label",
        "#1a73e8",
    )
    svg_bar_chart(
        FIG_DIR / "top_departments_m3.svg",
        "Top departamentos por nuevas firmas tecnológicas 2015-2024",
        [{"label": row["dept_name"], "value": row["m3_new_tech_firms_2015_2024"]} for row in top_m3],
        "value",
        "label",
        "#d93025",
    )

    report_lines = [
        "# Resultados semestrales departamentales",
        "",
        "El panel final quedó restringido a `departamento × semestre` con fuentes primarias abiertas y trazables.",
        "",
        f"- Panel: `{summary['panel_rows']}` filas.",
        f"- Cobertura observada: `M1` {summary['m1_cells']} celdas, `M2` {summary['m2_cells']} celdas, `M3` {summary['m3_cells']} celdas.",
        f"- Regla departamental de `M2`: {summary['m2_department_rule']}.",
        "",
    ]
    report_lines += render_result_table("M1 -> M2", m2_results)
    report_lines += render_result_table("M1 -> M3", m3_results)
    report_lines += [
        "## Archivos generados",
        "",
        f"- Tabla `M1 -> M2`: `{M1_M2_RESULTS.relative_to(ROOT)}`",
        f"- Tabla `M1 -> M3`: `{M1_M3_RESULTS.relative_to(ROOT)}`",
        f"- Totales departamentales: `{DEPT_TOTALS.relative_to(ROOT)}`",
        f"- Totales nacionales por semestre: `{NATIONAL_TOTALS.relative_to(ROOT)}`",
        f"- Figura tendencias M1/M2: `reports/figures/m1_m2_semester_trends.svg`",
        f"- Figura tendencias M1/M3: `reports/figures/m1_m3_semester_trends.svg`",
        f"- Figura dispersión M1/M2: `reports/figures/m1_m2_semester_scatter.svg`",
        f"- Figura dispersión M1/M3: `reports/figures/m1_m3_semester_scatter.svg`",
        f"- Figura top departamentos M2: `reports/figures/top_departments_m2.svg`",
        f"- Figura top departamentos M3: `reports/figures/top_departments_m3.svg`",
        "",
        "## Notas metodológicas",
        "",
        "- `M2` sigue limitado a la geografía departamental pública disponible en la fuente abierta oficial: departamento de oferta del programa.",
        "- `M3` usa proxy departamental por jurisdicción de cámara, con exclusión de cámaras ambiguas y permanencia mínima de un año documentado.",
        "- Los p-valores se aproximan con cola normal por ausencia de SciPy; deben leerse como evidencia orientativa, no como inferencia final cerrada.",
        "",
    ]
    RESULTS_REPORT.write_text("\n".join(report_lines))
    VALIDATION_REPORT.write_text(render_validation_report(summary, camera_rows, dept_totals, m2_results, m3_results))
    print("\n".join(report_lines[:20]))


if __name__ == "__main__":
    main()
