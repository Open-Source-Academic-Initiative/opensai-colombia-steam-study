#!/usr/bin/env python3
from __future__ import annotations

import csv
import math
from collections import defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PANEL_FILE = ROOT / "data" / "processed" / "panel_m1_m2_controls.csv"
REPORT_FILE = ROOT / "reports" / "m1_m2_real_analysis.md"


def parse_float(value: str) -> float | None:
    if value == "":
        return None
    return float(value)


def load_panel() -> list[dict]:
    rows = []
    with PANEL_FILE.open() as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            row["year"] = int(row["year"])
            row["quarter"] = int(row["quarter"])
            for key in [
                "m1_total_devices",
                "m2_steam_first_course",
                "internet_fixed_accesses",
                "pib_const_2015_bn_cop",
            ]:
                row[key] = parse_float(row[key])
            rows.append(row)
    return rows


def sort_key(row: dict) -> tuple:
    return (row["dept_code"], row["year"], row["quarter"])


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
        out_row = []
        for col in zip(*b):
            out_row.append(sum(x * y for x, y in zip(row, col)))
        out.append(out_row)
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
        dept = row["dept_code"]
        period = row["period"]
        for field in fields:
            value = row[field]
            dept_means[field][dept].append(value)
            period_means[field][period].append(value)
            overall[field].append(value)

    dept_avg = {field: {k: sum(v) / len(v) for k, v in d.items()} for field, d in dept_means.items()}
    period_avg = {field: {k: sum(v) / len(v) for k, v in d.items()} for field, d in period_means.items()}
    overall_avg = {field: sum(v) / len(v) for field, v in overall.items()}

    out = []
    for row in rows:
        dept = row["dept_code"]
        period = row["period"]
        new_row = row.copy()
        for field in fields:
            new_row[field + "_dm"] = (
                row[field] - dept_avg[field][dept] - period_avg[field][period] + overall_avg[field]
            )
        out.append(new_row)
    return out


def ols(rows: list[dict], y_field: str, x_fields: list[str]) -> dict:
    y = [[row[y_field]] for row in rows]
    X = [[1.0] + [row[field] for field in x_fields] for row in rows]
    Xt = transpose(X)
    XtX = matmul(Xt, X)
    XtX_inv = invert_matrix(XtX)
    XtY = matmul(Xt, y)
    beta = matmul(XtX_inv, XtY)
    fitted = [sum(b[0] * x for b, x in zip(beta, row)) for row in X]
    resid = [row[y_field] - fit for row, fit in zip(rows, fitted)]
    n = len(rows)
    k = len(x_fields) + 1
    sigma2 = sum(r * r for r in resid) / max(1, n - k)
    se = [math.sqrt(max(0.0, sigma2 * XtX_inv[i][i])) for i in range(k)]
    out = {"n": n, "params": {}}
    names = ["intercept"] + x_fields
    for i, name in enumerate(names):
        coef = beta[i][0]
        stderr = se[i]
        t = coef / stderr if stderr > 0 else float("nan")
        out["params"][name] = {
            "coef": coef,
            "stderr": stderr,
            "t": t,
            "p_approx": normal_pvalue_from_t(t) if math.isfinite(t) else float("nan"),
        }
    return out


def build_lagged_dataset(rows: list[dict], lag: int) -> list[dict]:
    by_dept = defaultdict(list)
    for row in sorted(rows, key=sort_key):
        by_dept[row["dept_code"]].append(row)

    out = []
    for dept_rows in by_dept.values():
        for idx, row in enumerate(dept_rows):
            j = idx - lag
            if j < 0:
                continue
            x_row = dept_rows[j]
            if x_row["m1_total_devices"] is None or row["m2_steam_first_course"] is None:
                continue
            if row["internet_fixed_accesses"] is None or row["pib_const_2015_bn_cop"] is None:
                continue
            out.append(
                {
                    "dept_code": row["dept_code"],
                    "period": row["period"],
                    "m2": row["m2_steam_first_course"],
                    "m1_lag": x_row["m1_total_devices"],
                    "internet": row["internet_fixed_accesses"],
                    "pib": row["pib_const_2015_bn_cop"],
                }
            )
    return out


def run() -> dict:
    panel = load_panel()
    results = {}
    for lag in (4, 8, 12):
        dataset = build_lagged_dataset(panel, lag)
        x = [r["m1_lag"] for r in dataset]
        y = [r["m2"] for r in dataset]
        pw = pearson(x, y)
        sw = spearman(x, y)
        dm_rows = two_way_demean(dataset, ["m2", "m1_lag", "internet", "pib"])
        reg = ols(dm_rows, "m2_dm", ["m1_lag_dm", "internet_dm", "pib_dm"])
        results[lag] = {
            "n": len(dataset),
            "pearson": pw,
            "spearman": sw,
            "fe_ols": reg,
        }
    return results


def render(results: dict) -> str:
    lines = [
        "# Análisis real M1 vs M2",
        "",
        "Resultados sobre el panel real construido con fuentes oficiales abiertas de MinTIC, MEN y datos.gov.co.",
        "",
        "| Lag | n | Pearson | Spearman | Beta FE M1_lag | p aprox |",
        "|---:|---:|---:|---:|---:|---:|",
    ]
    for lag, res in results.items():
        beta = res["fe_ols"]["params"]["m1_lag_dm"]["coef"]
        p = res["fe_ols"]["params"]["m1_lag_dm"]["p_approx"]
        lines.append(
            f"| {lag} | {res['n']} | {res['pearson']:.4f} | {res['spearman']:.4f} | {beta:.6f} | {p:.4f} |"
        )
    lines += [
        "",
        "## Notas",
        "- Correlaciones calculadas sobre observaciones con `M1` rezagado disponible y `M2` observado.",
        "- La regresión FE usa de-mean de dos vías por departamento y periodo, con controles de internet fijo y PIB anual replicado por trimestre.",
        "- El p-valor es aproximado con cola normal, no t exacta, debido a la ausencia de SciPy.",
        "- M3 no se estimó porque no se obtuvo una serie pública nacional trimestral departamental verificable desde RUES/Confecámaras con CIIU tecnológico en acceso abierto.",
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    results = run()
    REPORT_FILE.write_text(render(results))
    print(render(results))


if __name__ == "__main__":
    main()
