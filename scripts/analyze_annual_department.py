#!/usr/bin/env python3
from __future__ import annotations

import csv
import math
from collections import defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "processed"
REPORT_DIR = ROOT / "reports"

SEMESTER_PANEL = DATA_DIR / "panel_semester_m1_m2_m3_controls.csv"
ANNUAL_PANEL = DATA_DIR / "panel_annual_m1_m2_m3_controls.csv"
OUT_M1_M2 = DATA_DIR / "m1_m2_annual_results.csv"
OUT_M1_M3 = DATA_DIR / "m1_m3_annual_results.csv"
OUT_NATIONAL = DATA_DIR / "national_annual_totals_panel.csv"
OUT_DEPT = DATA_DIR / "department_annual_totals.csv"
REPORT = REPORT_DIR / "annual_department_results.md"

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


def read_csv(path: Path) -> list[dict]:
    with path.open() as fh:
        return list(csv.DictReader(fh))


def write_csv(path: Path, rows: list[dict], fieldnames: list[str]) -> None:
    with path.open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def load_semester_panel() -> list[dict]:
    rows = []
    for row in read_csv(SEMESTER_PANEL):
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


def build_annual_panel(rows: list[dict]) -> list[dict]:
    agg = defaultdict(lambda: {
        "m1_total_devices": 0.0,
        "m2_steam_first_course": 0.0,
        "m3_new_tech_firms": 0.0,
        "internet_values": [],
        "pib_values": [],
        "m1_obs": 0,
        "m2_obs": 0,
        "m3_obs": 0,
    })
    for row in rows:
        key = (row["dept_code"], row["year"])
        rec = agg[key]
        if row["m1_total_devices"] is not None:
            rec["m1_total_devices"] += row["m1_total_devices"]
            rec["m1_obs"] += 1
        if row["m2_steam_first_course"] is not None:
            rec["m2_steam_first_course"] += row["m2_steam_first_course"]
            rec["m2_obs"] += 1
        if row["m3_new_tech_firms"] is not None:
            rec["m3_new_tech_firms"] += row["m3_new_tech_firms"]
            rec["m3_obs"] += 1
        if row["internet_fixed_accesses_avg"] is not None:
            rec["internet_values"].append(row["internet_fixed_accesses_avg"])
        if row["pib_const_2015_bn_cop"] is not None:
            rec["pib_values"].append(row["pib_const_2015_bn_cop"])

    out = []
    for (dept, year), rec in sorted(agg.items()):
        out.append(
            {
                "dept_code": dept,
                "dept_name": DEPT_NAMES.get(dept, dept),
                "year": year,
                "period": str(year),
                "m1_total_devices": round(rec["m1_total_devices"], 2) if rec["m1_obs"] else "",
                "m2_steam_first_course": round(rec["m2_steam_first_course"], 2) if rec["m2_obs"] else "",
                "m3_new_tech_firms": round(rec["m3_new_tech_firms"], 2) if rec["m3_obs"] else "",
                "internet_fixed_accesses_avg": round(sum(rec["internet_values"]) / len(rec["internet_values"]), 2) if rec["internet_values"] else "",
                "pib_const_2015_bn_cop": round(sum(rec["pib_values"]) / len(rec["pib_values"]), 2) if rec["pib_values"] else "",
                "m1_observed_semesters": rec["m1_obs"],
                "m2_observed_semesters": rec["m2_obs"],
                "m3_observed_semesters": rec["m3_obs"],
            }
        )
    return out


def sort_key(row: dict) -> tuple:
    return (row["dept_code"], row["year"])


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


def build_lagged_dataset(rows: list[dict], lag_years: int, target_field: str) -> list[dict]:
    by_dept = defaultdict(list)
    for row in sorted(rows, key=sort_key):
        by_dept[row["dept_code"]].append(row)
    out = []
    for dept_rows in by_dept.values():
        for idx, row in enumerate(dept_rows):
            j = idx - lag_years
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


def analyze_relation(rows: list[dict], target_field: str, lags: tuple[int, ...], use_safe_ols: bool) -> list[dict]:
    results = []
    for lag in lags:
        dataset = build_lagged_dataset(rows, lag, target_field)
        if not dataset:
            results.append(
                {
                    "lag_years": lag,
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
        results.append(
            {
                "lag_years": lag,
                "n": len(dataset),
                "pearson": pearson(x, y),
                "spearman": spearman(x, y),
                "fe_beta_m1_lag": reg["params"]["m1_lag_dm"]["coef"] if reg else "",
                "fe_p_approx": reg["params"]["m1_lag_dm"]["p_approx"] if reg else "",
                "fe_controls": ", ".join(fields),
            }
        )
    return results


def format_num(value) -> str:
    if value == "" or value is None:
        return ""
    if isinstance(value, int):
        return f"{value}"
    if abs(value) >= 1000:
        return f"{value:,.2f}"
    return f"{value:.4f}"


def annual_totals(rows: list[dict], fields: list[str]) -> list[dict]:
    agg = defaultdict(lambda: defaultdict(float))
    obs = defaultdict(lambda: defaultdict(int))
    for row in rows:
        key = row["dept_code"] if "dept_code" in row else row["year"]
        for field in fields:
            value = row[field]
            if value is not None:
                agg[key][field] += value
                obs[key][field] += 1
    out = []
    if rows and "dept_code" in rows[0]:
        for dept in sorted(agg):
            out.append(
                {
                    "dept_code": dept,
                    "dept_name": DEPT_NAMES.get(dept, dept),
                    "m1_total_devices_2015_2024": round(agg[dept]["m1_total_devices"], 2),
                    "m2_steam_first_course_2015_2024": round(agg[dept]["m2_steam_first_course"], 2),
                    "m3_new_tech_firms_2015_2024": round(agg[dept]["m3_new_tech_firms"], 2),
                    "m1_observed_years": obs[dept]["m1_total_devices"],
                    "m2_observed_years": obs[dept]["m2_steam_first_course"],
                    "m3_observed_years": obs[dept]["m3_new_tech_firms"],
                }
            )
    else:
        for year in sorted(agg):
            out.append(
                {
                    "year": year,
                    "m1_total_devices": round(agg[year]["m1_total_devices"], 2),
                    "m2_steam_first_course": round(agg[year]["m2_steam_first_course"], 2),
                    "m3_new_tech_firms": round(agg[year]["m3_new_tech_firms"], 2),
                }
            )
    return out


def main() -> None:
    semester_rows = load_semester_panel()
    annual_rows = build_annual_panel(semester_rows)
    write_csv(
        ANNUAL_PANEL,
        annual_rows,
        [
            "dept_code",
            "dept_name",
            "year",
            "period",
            "m1_total_devices",
            "m2_steam_first_course",
            "m3_new_tech_firms",
            "internet_fixed_accesses_avg",
            "pib_const_2015_bn_cop",
            "m1_observed_semesters",
            "m2_observed_semesters",
            "m3_observed_semesters",
        ],
    )

    typed_rows = []
    for row in annual_rows:
        typed = row.copy()
        typed["year"] = int(row["year"])
        for key in [
            "m1_total_devices",
            "m2_steam_first_course",
            "m3_new_tech_firms",
            "internet_fixed_accesses_avg",
            "pib_const_2015_bn_cop",
        ]:
            typed[key] = parse_float(row[key])
        typed_rows.append(typed)

    m2_results = analyze_relation(typed_rows, "m2_steam_first_course", (1, 2, 3), use_safe_ols=False)
    m3_results = analyze_relation(typed_rows, "m3_new_tech_firms", (5, 6, 7, 8), use_safe_ols=True)
    dept_totals = annual_totals(typed_rows, ["m1_total_devices", "m2_steam_first_course", "m3_new_tech_firms"])
    national_rows = []
    by_year = defaultdict(lambda: {"m1_total_devices": 0.0, "m2_steam_first_course": 0.0, "m3_new_tech_firms": 0.0})
    for row in typed_rows:
        for field in ["m1_total_devices", "m2_steam_first_course", "m3_new_tech_firms"]:
            if row[field] is not None:
                by_year[row["year"]][field] += row[field]
    for year in sorted(by_year):
        national_rows.append(
            {
                "year": year,
                "m1_total_devices": round(by_year[year]["m1_total_devices"], 2),
                "m2_steam_first_course": round(by_year[year]["m2_steam_first_course"], 2),
                "m3_new_tech_firms": round(by_year[year]["m3_new_tech_firms"], 2),
            }
        )

    write_csv(OUT_M1_M2, m2_results, ["lag_years", "n", "pearson", "spearman", "fe_beta_m1_lag", "fe_p_approx", "fe_controls"])
    write_csv(OUT_M1_M3, m3_results, ["lag_years", "n", "pearson", "spearman", "fe_beta_m1_lag", "fe_p_approx", "fe_controls"])
    write_csv(
        OUT_DEPT,
        dept_totals,
        [
            "dept_code",
            "dept_name",
            "m1_total_devices_2015_2024",
            "m2_steam_first_course_2015_2024",
            "m3_new_tech_firms_2015_2024",
            "m1_observed_years",
            "m2_observed_years",
            "m3_observed_years",
        ],
    )
    write_csv(OUT_NATIONAL, national_rows, ["year", "m1_total_devices", "m2_steam_first_course", "m3_new_tech_firms"])

    lines = [
        "# Resultados anuales departamentales",
        "",
        "La reestimación anual agrega el panel `departamento × semestre` a `departamento × año` para alinear la inferencia con la semántica temporal real de `M1`.",
        "",
        "## Decisión metodológica",
        "",
        "- `M1` no es semestral homogéneo en toda la serie 2015-2024; por eso la inferencia principal complementaria se reestima en frecuencia anual.",
        "- `M2` se suma por año desde el panel corregido SNIES.",
        "- `M3` se suma por año desde el panel departamental vigente.",
        "- Los controles usan promedio anual de internet fijo y promedio anual de PIB replicado desde la fuente anual original.",
        "",
        "## M1 -> M2 anual",
        "",
        "| Lag años | n | Pearson | Spearman | Beta FE M1_lag | p aprox | Controles FE |",
        "|---:|---:|---:|---:|---:|---:|---|",
    ]
    for row in m2_results:
        lines.append(
            f"| {row['lag_years']} | {row['n']} | {format_num(row['pearson'])} | {format_num(row['spearman'])} | {format_num(row['fe_beta_m1_lag'])} | {format_num(row['fe_p_approx'])} | {row['fe_controls']} |"
        )
    lines += [
        "",
        "## M1 -> M3 anual",
        "",
        "| Lag años | n | Pearson | Spearman | Beta FE M1_lag | p aprox | Controles FE |",
        "|---:|---:|---:|---:|---:|---:|---|",
    ]
    for row in m3_results:
        lines.append(
            f"| {row['lag_years']} | {row['n']} | {format_num(row['pearson'])} | {format_num(row['spearman'])} | {format_num(row['fe_beta_m1_lag'])} | {format_num(row['fe_p_approx'])} | {row['fe_controls']} |"
        )
    lines += [
        "",
        "## Archivos",
        "",
        f"- Panel anual: `{ANNUAL_PANEL.relative_to(ROOT)}`",
        f"- Resultados anuales `M1 -> M2`: `{OUT_M1_M2.relative_to(ROOT)}`",
        f"- Resultados anuales `M1 -> M3`: `{OUT_M1_M3.relative_to(ROOT)}`",
        f"- Totales anuales nacionales: `{OUT_NATIONAL.relative_to(ROOT)}`",
        f"- Totales acumulados por departamento: `{OUT_DEPT.relative_to(ROOT)}`",
        "",
        "## Lectura",
        "",
        "- Esta reestimación anual es metodológicamente más coherente para `M1` que la versión semestral.",
        "- Debe leerse como una capa complementaria que corrige la falsa precisión temporal de `M1`, no como un reemplazo de toda la trazabilidad departamental previa.",
        "",
    ]
    REPORT.write_text("\n".join(lines))
    print("\n".join(lines[:28]))


if __name__ == "__main__":
    main()
