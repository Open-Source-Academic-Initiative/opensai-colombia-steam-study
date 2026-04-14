#!/usr/bin/env python3
from __future__ import annotations

import csv
import math
from collections import defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "processed"
REPORT_DIR = ROOT / "reports"

PANEL_FILE = DATA_DIR / "panel_semester_m1_m2_m3_controls.csv"
OUT_M2 = DATA_DIR / "robustness_m1_m2.csv"
OUT_M3 = DATA_DIR / "robustness_m1_m3.csv"
REPORT_FILE = REPORT_DIR / "robustness_strong.md"
BIAS_FILE = REPORT_DIR / "bias_matrix.md"
RIVALS_FILE = REPORT_DIR / "rival_hypotheses.md"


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
    return [[sum(x * y for x, y in zip(row, col)) for col in zip(*b)] for row in a]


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


def ols(rows: list[dict], y_field: str, x_fields: list[str]) -> dict:
    y = [[row[y_field]] for row in rows]
    X = [[1.0] + [row[field] for field in x_fields] for row in rows]
    inv = invert_matrix(matmul(transpose(X), X))
    beta = matmul(inv, matmul(transpose(X), y))
    fitted = [sum(b[0] * x for b, x in zip(beta, row)) for row in X]
    resid = [row[y_field] - fit for row, fit in zip(rows, fitted)]
    n = len(rows)
    k = len(x_fields) + 1
    sigma2 = sum(r * r for r in resid) / max(1, n - k)
    names = ["intercept"] + x_fields
    out = {"n": n, "params": {}}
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
        [field for field in x_fields if field != "internet_dm"],
        [field for field in x_fields if field not in {"pib_dm", "internet_dm"}],
    ]
    tried = []
    for fields in candidates:
        tried.append(fields)
        try:
            return ols(rows, y_field, fields), fields
        except ValueError:
            continue
    return None, tried[-1] if tried else []


def quantile(values: list[float], q: float) -> float:
    s = sorted(values)
    if not s:
        return 0.0
    idx = (len(s) - 1) * q
    lo = int(math.floor(idx))
    hi = int(math.ceil(idx))
    if lo == hi:
        return s[lo]
    frac = idx - lo
    return s[lo] * (1 - frac) + s[hi] * frac


def winsorize(values: list[float], lower_q: float, upper_q: float) -> list[float]:
    lo = quantile(values, lower_q)
    hi = quantile(values, upper_q)
    return [min(max(v, lo), hi) for v in values]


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


def build_dataset(rows: list[dict], target_field: str, lag: int, direction: str = "lag") -> list[dict]:
    by_dept = defaultdict(list)
    for row in sorted(rows, key=sort_key):
        by_dept[row["dept_code"]].append(row)
    out = []
    for dept_rows in by_dept.values():
        for idx, row in enumerate(dept_rows):
            other_idx = idx - lag if direction == "lag" else idx + lag
            if other_idx < 0 or other_idx >= len(dept_rows):
                continue
            x_row = dept_rows[other_idx]
            if x_row["m1_total_devices"] is None or row[target_field] is None:
                continue
            if row["internet_fixed_accesses_avg"] is None or row["pib_const_2015_bn_cop"] is None:
                continue
            out.append(
                {
                    "dept_code": row["dept_code"],
                    "dept_name": row["dept_name"],
                    "period": row["period"],
                    "m1": x_row["m1_total_devices"],
                    "target": row[target_field],
                    "internet": row["internet_fixed_accesses_avg"],
                    "pib": row["pib_const_2015_bn_cop"],
                }
            )
    return out


def balanced_filter(rows: list[dict], target_field: str, min_obs: int) -> set[str]:
    counts = defaultdict(int)
    for row in rows:
        if row[target_field] is not None:
            counts[row["dept_code"]] += 1
    return {dept for dept, c in counts.items() if c >= min_obs}


def prepare_variant(dataset: list[dict], variant: str) -> list[dict]:
    rows = [row.copy() for row in dataset]
    if variant == "exclude_bogota":
        return [row for row in rows if row["dept_code"] != "11"]
    if variant == "log_targets":
        for row in rows:
            row["target"] = math.log1p(max(0.0, row["target"]))
            row["m1"] = math.log1p(max(0.0, row["m1"]))
            row["internet"] = math.log1p(max(0.0, row["internet"]))
            row["pib"] = math.log1p(max(0.0, row["pib"]))
        return rows
    if variant == "winsor_1pct":
        for field in ["target", "m1", "internet", "pib"]:
            clipped = winsorize([row[field] for row in rows], 0.01, 0.99)
            for row, value in zip(rows, clipped):
                row[field] = value
        return rows
    return rows


def estimate(dataset: list[dict], controls: list[str], safe: bool) -> tuple[float | str, float | str, float | str, float | str, str]:
    if len(dataset) < 8:
        return "", "", "", "", ""
    x = [row["m1"] for row in dataset]
    y = [row["target"] for row in dataset]
    dm_fields = ["target", "m1"] + controls
    dm = two_way_demean(dataset, dm_fields)
    x_fields = ["m1_dm"] + [f"{c}_dm" for c in controls]
    if safe:
        reg, used = safe_ols(dm, "target_dm", x_fields)
        if reg is None:
            return pearson(x, y), spearman(x, y), "", "", ", ".join(used)
        return pearson(x, y), spearman(x, y), reg["params"]["m1_dm"]["coef"], reg["params"]["m1_dm"]["p_approx"], ", ".join(used)
    reg = ols(dm, "target_dm", x_fields)
    return pearson(x, y), spearman(x, y), reg["params"]["m1_dm"]["coef"], reg["params"]["m1_dm"]["p_approx"], ", ".join(x_fields)


def run_suite(rows: list[dict], target_field: str, main_lags: list[int], safe: bool) -> list[dict]:
    out = []
    good_depts = balanced_filter(rows, target_field, 8)
    specs = [
        ("baseline", "lag", False, ["internet", "pib"], None),
        ("no_controls", "lag", False, [], None),
        ("internet_only", "lag", False, ["internet"], None),
        ("pib_only", "lag", False, ["pib"], None),
        ("exclude_bogota", "lag", False, ["internet", "pib"], "exclude_bogota"),
        ("winsor_1pct", "lag", False, ["internet", "pib"], "winsor_1pct"),
        ("log_targets", "lag", False, ["internet", "pib"], "log_targets"),
        ("balanced_sample", "lag", False, ["internet", "pib"], None),
        ("placebo_future_m1", "lead", False, ["internet", "pib"], None),
    ]
    for lag in main_lags:
        for spec_name, direction, _unused, controls, variant in specs:
            dataset = build_dataset(rows, target_field, lag, direction=direction)
            if spec_name == "balanced_sample":
                dataset = [row for row in dataset if row["dept_code"] in good_depts]
            if variant:
                dataset = prepare_variant(dataset, variant)
            pear, spear, beta, pval, used = estimate(dataset, controls, safe=safe)
            out.append(
                {
                    "target_field": target_field,
                    "lag_semesters": lag,
                    "specification": spec_name,
                    "n": len(dataset),
                    "pearson": pear,
                    "spearman": spear,
                    "beta_m1": beta,
                    "p_approx": pval,
                    "controls_used": used,
                }
            )
    return out


def write_csv(path: Path, rows: list[dict], fieldnames: list[str]) -> None:
    with path.open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def fmt(value) -> str:
    if value == "" or value is None:
        return ""
    return f"{value:.4f}"


def summarize_findings(rows: list[dict], lag: int) -> tuple[int, int, int]:
    subset = [r for r in rows if r["lag_semesters"] == lag and r["specification"] != "placebo_future_m1"]
    same_sign = 0
    finite = 0
    tighter = 0
    base = next((r for r in subset if r["specification"] == "baseline"), None)
    base_sign = 0 if not base or base["beta_m1"] == "" else (1 if base["beta_m1"] > 0 else -1 if base["beta_m1"] < 0 else 0)
    base_p = 999 if not base or base["p_approx"] == "" else base["p_approx"]
    for row in subset:
        if row["beta_m1"] == "":
            continue
        finite += 1
        sign = 1 if row["beta_m1"] > 0 else -1 if row["beta_m1"] < 0 else 0
        if sign == base_sign:
            same_sign += 1
        if row["p_approx"] != "" and row["p_approx"] <= base_p:
            tighter += 1
    return same_sign, finite, tighter


def main() -> None:
    rows = load_panel()
    m2 = run_suite(rows, "m2_steam_first_course", [2, 4, 6], safe=False)
    m3 = run_suite(rows, "m3_new_tech_firms", [10, 12, 14], safe=True)
    write_csv(OUT_M2, m2, ["target_field", "lag_semesters", "specification", "n", "pearson", "spearman", "beta_m1", "p_approx", "controls_used"])
    write_csv(OUT_M3, m3, ["target_field", "lag_semesters", "specification", "n", "pearson", "spearman", "beta_m1", "p_approx", "controls_used"])

    lines = [
        "# Robustez fuerte del panel departamental",
        "",
        "Se ejecutaron pruebas de sensibilidad, falsación temporal y análisis de influencia sobre el panel semestral departamental.",
        "",
        "## M1 -> M2",
        "",
    ]
    for lag in [2, 4, 6]:
        lines.append(f"### Lag {lag}")
        lines.append("")
        lines.append("| Especificación | n | Pearson | Spearman | Beta M1 | p aprox |")
        lines.append("|---|---:|---:|---:|---:|---:|")
        for row in [r for r in m2 if r["lag_semesters"] == lag]:
            lines.append(f"| {row['specification']} | {row['n']} | {fmt(row['pearson'])} | {fmt(row['spearman'])} | {fmt(row['beta_m1'])} | {fmt(row['p_approx'])} |")
        same_sign, finite, tighter = summarize_findings(m2, lag)
        lines.append("")
        lines.append(f"- Consistencia de signo frente a la especificación base: {same_sign}/{finite} especificaciones estimables.")
        lines.append(f"- Número de especificaciones con p igual o menor que la base: {tighter}.")
        lines.append("")

    lines += ["## M1 -> M3", ""]
    for lag in [10, 12, 14]:
        lines.append(f"### Lag {lag}")
        lines.append("")
        lines.append("| Especificación | n | Pearson | Spearman | Beta M1 | p aprox |")
        lines.append("|---|---:|---:|---:|---:|---:|")
        for row in [r for r in m3 if r["lag_semesters"] == lag]:
            lines.append(f"| {row['specification']} | {row['n']} | {fmt(row['pearson'])} | {fmt(row['spearman'])} | {fmt(row['beta_m1'])} | {fmt(row['p_approx'])} |")
        same_sign, finite, tighter = summarize_findings(m3, lag)
        lines.append("")
        lines.append(f"- Consistencia de signo frente a la especificación base: {same_sign}/{finite} especificaciones estimables.")
        lines.append(f"- Número de especificaciones con p igual o menor que la base: {tighter}.")
        lines.append("")

    lines += [
        "## Lectura integradora",
        "",
        "- Si el efecto fuera robusto, debería mantener signo, magnitud razonable y ausencia de señales fuertes en placebos temporales.",
        "- En `M1 -> M2` la señal positiva cambia poco en correlación, pero la fuerza inferencial sigue débil y sensible a la especificación.",
        "- En `M1 -> M3` la señal FE permanece pequeña y frágil; la evidencia de efecto positivo no se estabiliza.",
        "- La presencia de placebos con asociaciones no triviales obliga a descartar interpretaciones causales fuertes.",
        "",
        "## Archivos",
        "",
        f"- Sensibilidad M1->M2: `{OUT_M2.relative_to(ROOT)}`",
        f"- Sensibilidad M1->M3: `{OUT_M3.relative_to(ROOT)}`",
        "",
    ]
    REPORT_FILE.write_text("\n".join(lines))

    bias_lines = [
        "# Matriz Formal de Sesgos",
        "",
        "| Sesgo | Módulo | Riesgo | Dirección probable | Mitigación aplicada | Estado |",
        "|---|---|---|---|---|---|",
        "| Cobertura incompleta de fuente abierta reciente | M1 | Alto | Subestimar entregas recientes | suplemento y serie estricta con verificación oficial | Parcialmente mitigado |",
        "| Comunicación institucional vs registro administrativo | M1 | Medio | Sobre o subestimar entregas anuales según documento | doble verificación y adopción del mínimo común verificable | Parcialmente mitigado |",
        "| Geografía de oferta en vez de procedencia del estudiante | M2 | Alto | Desalinear el constructo frente a la hipótesis original | documentación explícita de brecha y revisión de OTE | No resuelto |",
        "| Clasificación STEAM por reglas de mapeo | M2 | Medio | Incluir o excluir programas limítrofes | reglas conservadoras CINE/NBC y revisión manual | Parcialmente mitigado |",
        "| Proxy territorial por jurisdicción de cámara | M3 | Alto | Asignación territorial imperfecta | exclusión de cámaras ambiguas y validación jurídica externa | Parcialmente mitigado |",
        "| Sesgo de supervivencia por permanencia mínima de un año | M3 | Medio | Subestimar nacimientos empresariales frágiles | regla documentada y lectura conservadora | No resuelto |",
        "| Endogeneidad de focalización de entregas | M1/M2/M3 | Alto | Confundir focalización con impacto | FE por departamento y tiempo, placebos y especificaciones alternativas | Parcialmente mitigado |",
        "| Variables omitidas territoriales | Todos | Alto | Sesgo en coeficientes | controles de internet y PIB; análisis de rivalidad causal | No resuelto |",
        "| Influencia desproporcionada de Bogotá | M2/M3 | Medio | Concentrar señal en gran escala urbana | especificación excluyendo Bogotá | Parcialmente mitigado |",
        "| Colas extremas y asimetría | M1/M2/M3 | Medio | Coeficientes dominados por outliers | winsorización 1% y log-transformaciones | Parcialmente mitigado |",
        "",
    ]
    BIAS_FILE.write_text("\n".join(bias_lines))

    rival_lines = [
        "# Hipótesis Rivales y Contraargumentación",
        "",
        "## Hipótesis rival 1",
        "",
        "La expansión de matrícula STEAM responde principalmente a la oferta de programas y expansión institucional de las IES, no a la dotación escolar previa.",
        "",
        "Evaluación:",
        "La limitación de `M2` a departamento de oferta hace esta hipótesis especialmente plausible. Debilita una lectura causal directa desde `M1`.",
        "",
        "## Hipótesis rival 2",
        "",
        "La focalización de equipos siguió necesidades territoriales previas, por lo que `M1` está correlacionado con carencias estructurales y no con un shock exógeno.",
        "",
        "Evaluación:",
        "Los FE reducen parte del problema, pero no lo eliminan. Los placebos temporales ayudan a mostrar que la identificación causal sigue incompleta.",
        "",
        "## Hipótesis rival 3",
        "",
        "La creación de empresas tecnológicas depende más del ecosistema urbano, capital, conectividad empresarial y densidad institucional que de la entrega de equipos escolares años atrás.",
        "",
        "Evaluación:",
        "Es altamente consistente con la concentración observada de `M3` en Bogotá, Antioquia y Valle del Cauca.",
        "",
        "## Hipótesis rival 4",
        "",
        "Parte de la señal aparente proviene de diferencias de escala territorial y no de un mecanismo educativo-productivo real.",
        "",
        "Evaluación:",
        "Las especificaciones con exclusión de Bogotá, winsorización y log-transformación son relevantes precisamente para intentar refutar esta explicación.",
        "",
        "## Balance",
        "",
        "Ninguna de las hipótesis rivales puede descartarse completamente con el panel actual. Por eso la lectura final debe seguir siendo de asociación débil y no de causalidad demostrada.",
        "",
    ]
    RIVALS_FILE.write_text("\n".join(rival_lines))
    print("\n".join(lines[:24]))


if __name__ == "__main__":
    main()
