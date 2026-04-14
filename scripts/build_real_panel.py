#!/usr/bin/env python3
from __future__ import annotations

import csv
import json
import math
import re
import unicodedata
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, Iterator, List, Tuple
from zipfile import ZipFile
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
OUT_DIR = DATA_DIR / "processed"
REPORT_DIR = ROOT / "reports"

NS = {
    "a": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
}

SNIES_FILES = {
    2015: DATA_DIR / "snies" / "raw" / "primer_curso_2015.xlsx",
    2016: DATA_DIR / "snies" / "raw" / "primer_curso_2016.xlsx",
    2017: DATA_DIR / "snies" / "raw" / "primer_curso_2017.xlsx",
    2018: DATA_DIR / "snies" / "raw" / "primer_curso_2018.xlsx",
    2019: DATA_DIR / "snies" / "raw" / "primer_curso_2019.xlsx",
    2020: DATA_DIR / "snies" / "raw" / "primer_curso_2020.xlsx",
    2021: DATA_DIR / "snies" / "raw" / "primer_curso_2021.xlsx",
    2022: DATA_DIR / "snies" / "raw" / "primer_curso_2022.xlsx",
    2023: DATA_DIR / "snies" / "raw" / "primer_curso_2023.xlsx",
    2024: DATA_DIR / "snies" / "raw" / "primer_curso_2024.xlsx",
}

M1_FILE = DATA_DIR / "m1" / "raw" / "computadores_para_educar.csv"
INTERNET_FILE = DATA_DIR / "controls" / "raw" / "internet_fijo_depto_trimestre.csv"
PIB_FILE = DATA_DIR / "controls" / "raw" / "pib_departamental_constante_full.csv"


def ensure_dirs() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_DIR.mkdir(parents=True, exist_ok=True)


def normalize_text(value: str | None) -> str:
    if value is None:
        return ""
    text = unicodedata.normalize("NFKD", str(value))
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    return re.sub(r"\s+", " ", text).strip().upper()


def slug(value: str | None) -> str:
    return re.sub(r"[^A-Z0-9]+", "_", normalize_text(value)).strip("_")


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


def parse_int(value: str | None) -> int:
    return int(round(parse_num(value)))


def quarter_from_date(date_text: str) -> int:
    month = int(date_text[5:7])
    return ((month - 1) // 3) + 1


def qkey(year: int, quarter: int) -> str:
    return f"{year}Q{quarter}"


def semester_to_quarters(semester: int) -> Tuple[int, int]:
    if semester == 1:
        return (1, 2)
    if semester == 2:
        return (3, 4)
    raise ValueError(f"Semestre inválido: {semester}")


def canonical_dept_code(value: str | None) -> str:
    text = str(value or "").strip()
    if not text:
        return ""
    if text.isdigit():
        return text.zfill(2)
    return re.sub(r"\D", "", text).zfill(2)


def load_shared_strings(zf: ZipFile) -> List[str]:
    if "xl/sharedStrings.xml" not in zf.namelist():
        return []
    root = ET.fromstring(zf.read("xl/sharedStrings.xml"))
    values: List[str] = []
    for si in root:
        parts = []
        for node in si.iter("{http://schemas.openxmlformats.org/spreadsheetml/2006/main}t"):
            parts.append(node.text or "")
        values.append("".join(parts))
    return values


def workbook_sheets(zf: ZipFile) -> List[Tuple[str, str]]:
    wb = ET.fromstring(zf.read("xl/workbook.xml"))
    rels = ET.fromstring(zf.read("xl/_rels/workbook.xml.rels"))
    rel_map = {rel.attrib["Id"]: rel.attrib["Target"] for rel in rels}
    sheets = []
    for sheet in wb.find("a:sheets", NS):
        rid = sheet.attrib["{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"]
        sheets.append((sheet.attrib["name"], rel_map[rid]))
    return sheets


def iter_sheet_rows(path: Path) -> Iterator[List[str]]:
    with ZipFile(path) as zf:
        strings = load_shared_strings(zf)
        sheets = workbook_sheets(zf)
        target = sheets[-1][1]
        with zf.open("xl/" + target) as fh:
            context = ET.iterparse(fh, events=("end",))
            for _, elem in context:
                if elem.tag != "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}row":
                    continue
                row_values: List[str] = []
                last_idx = -1
                for cell in elem:
                    ref = cell.attrib.get("r", "")
                    letters = "".join(ch for ch in ref if ch.isalpha())
                    idx = 0
                    for ch in letters:
                        idx = idx * 26 + (ord(ch.upper()) - 64)
                    idx -= 1
                    while len(row_values) < idx:
                        row_values.append("")
                    cell_type = cell.attrib.get("t")
                    value_node = cell.find("a:v", NS)
                    if cell_type == "inlineStr":
                        is_node = cell.find("a:is", NS)
                        text_parts = []
                        if is_node is not None:
                            for node in is_node.iter("{http://schemas.openxmlformats.org/spreadsheetml/2006/main}t"):
                                text_parts.append(node.text or "")
                        row_values.append("".join(text_parts))
                    else:
                        value = value_node.text if value_node is not None else ""
                        if cell_type == "s" and value:
                            row_values.append(strings[int(value)])
                        else:
                            row_values.append(value)
                    last_idx = idx
                yield row_values
                elem.clear()


def find_header_and_rows(path: Path) -> Iterator[Tuple[Dict[str, str], List[str]]]:
    header_map: Dict[str, int] | None = None
    raw_headers: List[str] = []
    for row in iter_sheet_rows(path):
        norm = [normalize_text(x) for x in row]
        if header_map is None:
            if any("CODIGO DE LA INSTITUCION" in cell for cell in norm) and any(
                "SEMESTRE" == cell or cell.endswith("SEMESTRE") for cell in norm
            ):
                raw_headers = row
                header_map = {slug(col): idx for idx, col in enumerate(row) if str(col).strip()}
            continue
        yield header_map, row


def cell(row: List[str], header_map: Dict[str, int], key: str) -> str:
    idx = header_map.get(key)
    if idx is None or idx >= len(row):
        return ""
    return row[idx]


def build_cine_crosswalk(path: Path) -> Dict[str, str]:
    counts: Dict[str, Counter[str]] = defaultdict(Counter)
    for header_map, row in find_header_and_rows(path):
        level = normalize_text(cell(row, header_map, "NIVEL_ACADEMICO"))
        if level and level != "PREGRADO":
            continue
        nbc_id = cell(row, header_map, "ID_NUCLEO") or cell(row, header_map, "ID_N_CLEO")
        cine = cell(row, header_map, "ID_CINE_CAMPO_AMPLIO")
        if not nbc_id or not cine:
            continue
        counts[nbc_id.strip()][canonical_dept_code(cine)] += parse_int(
            cell(row, header_map, "MATRICULADOS_PRIMER_CURSO")
        )
    crosswalk = {}
    for nbc_id, counter in counts.items():
        crosswalk[nbc_id] = counter.most_common(1)[0][0]
    return crosswalk


def is_explicit_tech_arts(program: str, nbc: str) -> bool:
    text = normalize_text(program + " " + nbc)
    keywords = [
        "DIGITAL",
        "MULTIMEDIA",
        "ANIMACION",
        "VIDEOJUEGO",
        "VIDEOJUEGOS",
        "INTERACTIVO",
        "AUDIOVISUAL DIGITAL",
        "MEDIOS DIGITALES",
    ]
    return any(keyword in text for keyword in keywords)


def classify_steam(cine: str, program: str, nbc: str) -> str:
    cine = canonical_dept_code(cine)
    if cine in {"05", "06", "07"}:
        return cine
    if cine == "02" and is_explicit_tech_arts(program, nbc):
        return cine

    text = normalize_text(program + " " + nbc)
    if any(k in text for k in ["SISTEMAS", "TELEMAT", "SOFTWARE", "INFORMATIC", "COMPUTAC", "TIC"]):
        return "06"
    if any(k in text for k in ["MATEMAT", "ESTAD", "FISIC", "QUIMIC", "BIOLOG", "GEOLOG", "CIENCIAS NATURALES"]):
        return "05"
    if any(
        k in text
        for k in [
            "INGENIERIA ",
            "INGENIERIA",
            "ARQUITECTURA",
            "CONSTRUCCION",
            "INDUSTRIAL",
            "CIVIL",
            "ELECTRIC",
            "ELECTRON",
            "MECAN",
            "TELECOM",
            "MECATRON",
        ]
    ) and not any(k in text for k in ["AGRONOM", "PECUARIA", "VETERINARIA", "ZOOTEC"]):
        return "07"
    return ""


@dataclass
class ValidationBook:
    source_checks: Dict[str, dict]
    schema_checks: List[str]
    content_checks: List[str]
    analysis_checks: List[str]


def load_m1() -> Dict[Tuple[str, int, int], dict]:
    out: Dict[Tuple[str, int, int], dict] = defaultdict(lambda: {
        "m1_total_devices": 0.0,
        "m1_pc_mintic": 0.0,
        "m1_tablets_mintic": 0.0,
        "m1_pc_et": 0.0,
        "m1_tablets_et": 0.0,
        "m1_rows": 0,
    })
    with M1_FILE.open() as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            year = int(row["anio"])
            if year < 2015 or year > 2022:
                continue
            dept_code = canonical_dept_code((row.get("coddane") or "")[:2])
            if not dept_code:
                continue
            quarter = quarter_from_date(row["fecha_corte"])
            pc_mintic = parse_num(row["pc_entregados_mintic"]) + parse_num(row["pc_mintic_docentes"])
            tablets_mintic = parse_num(row["tabletas_mintic_estudiantes"]) + parse_num(row["tabletas_mintic_docentes"])
            pc_et = parse_num(row["pc_aportados_por_et"])
            tablets_et = parse_num(row["tabletas_aportadas_por_et"])
            rec = out[(dept_code, year, quarter)]
            rec["m1_total_devices"] += pc_mintic + tablets_mintic + pc_et + tablets_et
            rec["m1_pc_mintic"] += pc_mintic
            rec["m1_tablets_mintic"] += tablets_mintic
            rec["m1_pc_et"] += pc_et
            rec["m1_tablets_et"] += tablets_et
            rec["m1_rows"] += 1
    return out


def load_internet() -> Dict[Tuple[str, int, int], float]:
    out: Dict[Tuple[str, int, int], float] = {}
    with INTERNET_FILE.open() as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            dept_code = canonical_dept_code(row["cod_departamento"])
            if not dept_code:
                continue
            year = int(row["anno"])
            quarter = int(row["trimestre"])
            out[(dept_code, year, quarter)] = parse_num(row["accesos"])
    return out


def load_pib() -> Dict[Tuple[str, int], float]:
    out: Dict[Tuple[str, int], float] = defaultdict(float)
    with PIB_FILE.open() as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            if normalize_text(row["tipo_de_precios"]) != "PIB A PRECIOS CONSTANTES DE 2015":
                continue
            dept_code = canonical_dept_code(row["c_digo_departamento_divipola"])
            year = int(row["a_o"])
            out[(dept_code, year)] += parse_num(row["valor_miles_de_millones_de"])
    return out


def load_m2(crosswalk: Dict[str, str]) -> Tuple[Dict[Tuple[str, int, int], dict], Dict[int, int]]:
    out: Dict[Tuple[str, int, int], dict] = defaultdict(lambda: {
        "m2_steam_first_course": 0.0,
        "m2_rows": 0,
    })
    yearly_row_counts: Dict[int, int] = {}
    for year, path in SNIES_FILES.items():
        count_rows = 0
        for header_map, row in find_header_and_rows(path):
            count_rows += 1
            level = normalize_text(cell(row, header_map, "NIVEL_ACADEMICO"))
            if level and level != "PREGRADO":
                continue
            count_value = (
                cell(row, header_map, "MATRICULADOS_PRIMER_CURSO")
                or cell(row, header_map, f"PRIMER_CURSO_{year}")
                or cell(row, header_map, "PRIMER_CURSO_2015")
            )
            count_num = parse_num(count_value)
            if count_num <= 0:
                continue
            dept_code = canonical_dept_code(
                cell(row, header_map, "CODIGO_DEL_DEPARTAMENTO_PROGRAMA")
                or cell(row, header_map, "C_DIGO_DEL_DEPARTAMENTO_PROGRAMA")
                or cell(row, header_map, "CÓDIGO_DEL_DEPARTAMENTO_PROGRAMA")
            )
            if not dept_code:
                continue
            semester = parse_int(cell(row, header_map, "SEMESTRE"))
            if semester not in {1, 2}:
                continue
            nbc_id = cell(row, header_map, "ID_NUCLEO") or cell(row, header_map, "ID_N_CLEO")
            nbc = cell(row, header_map, "NUCLEO_BASICO_DEL_CONOCIMIENTO_NBC") or cell(
                row, header_map, "N_CLEO_BASICO_DEL_CONOCIMIENTO_NBC"
            )
            program = cell(row, header_map, "PROGRAMA_ACADEMICO")
            cine = cell(row, header_map, "ID_CINE_CAMPO_AMPLIO")
            if not cine and nbc_id:
                cine = crosswalk.get(nbc_id.strip(), "")
            steam_class = classify_steam(cine, program, nbc)
            if not steam_class:
                continue
            q1, q2 = semester_to_quarters(semester)
            per_quarter = count_num / 2.0
            for quarter in (q1, q2):
                rec = out[(dept_code, year, quarter)]
                rec["m2_steam_first_course"] += per_quarter
                rec["m2_rows"] += 1
        yearly_row_counts[year] = count_rows
    return out, yearly_row_counts


def build_panel(
    m1: Dict[Tuple[str, int, int], dict],
    m2: Dict[Tuple[str, int, int], dict],
    internet: Dict[Tuple[str, int, int], float],
    pib: Dict[Tuple[str, int], float],
) -> List[dict]:
    depts = sorted(
        {
            key[0]
            for source in (m1, m2, internet)
            for key in source.keys()
            if isinstance(key, tuple) and key and key[0]
        }
    )
    years = range(2015, 2025)
    panel: List[dict] = []
    for dept in depts:
        for year in years:
            for quarter in range(1, 5):
                key = (dept, year, quarter)
                rec = {
                    "dept_code": dept,
                    "year": year,
                    "quarter": quarter,
                    "period": qkey(year, quarter),
                    "m1_total_devices": "",
                    "m1_pc_mintic": "",
                    "m1_tablets_mintic": "",
                    "m1_pc_et": "",
                    "m1_tablets_et": "",
                    "m2_steam_first_course": "",
                    "internet_fixed_accesses": "",
                    "pib_const_2015_bn_cop": "",
                }
                if key in m1:
                    rec.update({k: round(v, 2) if isinstance(v, float) else v for k, v in m1[key].items() if k != "m1_rows"})
                if key in m2:
                    rec.update({k: round(v, 2) if isinstance(v, float) else v for k, v in m2[key].items() if k != "m2_rows"})
                if key in internet:
                    rec["internet_fixed_accesses"] = round(internet[key], 2)
                if (dept, year) in pib:
                    rec["pib_const_2015_bn_cop"] = round(pib[(dept, year)], 2)
                panel.append(rec)
    return panel


def write_csv(path: Path, rows: Iterable[dict], fieldnames: List[str]) -> None:
    with path.open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def build_gap_rows(panel: List[dict]) -> List[dict]:
    rows = []
    for row in panel:
        rows.append(
            {
                "dept_code": row["dept_code"],
                "period": row["period"],
                "missing_m1": int(row["m1_total_devices"] == ""),
                "missing_m2": int(row["m2_steam_first_course"] == ""),
                "missing_internet": int(row["internet_fixed_accesses"] == ""),
                "missing_pib": int(row["pib_const_2015_bn_cop"] == ""),
            }
        )
    return rows


def source_checks() -> Dict[str, dict]:
    checks = {
        "m1_raw": {"path": str(M1_FILE), "exists": M1_FILE.exists(), "bytes": M1_FILE.stat().st_size if M1_FILE.exists() else 0},
        "internet_raw": {"path": str(INTERNET_FILE), "exists": INTERNET_FILE.exists(), "bytes": INTERNET_FILE.stat().st_size if INTERNET_FILE.exists() else 0},
        "pib_raw": {"path": str(PIB_FILE), "exists": PIB_FILE.exists(), "bytes": PIB_FILE.stat().st_size if PIB_FILE.exists() else 0},
    }
    checks["snies_raw"] = {
        "files": {str(year): {"exists": path.exists(), "bytes": path.stat().st_size if path.exists() else 0} for year, path in SNIES_FILES.items()}
    }
    return checks


def validation_report(book: ValidationBook) -> str:
    return "\n".join(
        [
            "# Validación en cuatro revisiones",
            "",
            "## Revisión 1. Trazabilidad de fuentes",
            *[f"- `{name}`: {json.dumps(meta, ensure_ascii=False)}" for name, meta in book.source_checks.items()],
            "",
            "## Revisión 2. Esquema y estructura",
            *[f"- {line}" for line in book.schema_checks],
            "",
            "## Revisión 3. Consistencia de contenido",
            *[f"- {line}" for line in book.content_checks],
            "",
            "## Revisión 4. Coherencia analítica",
            *[f"- {line}" for line in book.analysis_checks],
            "",
        ]
    )


def main() -> None:
    ensure_dirs()
    checks = source_checks()

    crosswalk = build_cine_crosswalk(SNIES_FILES[2024])
    m1 = load_m1()
    internet = load_internet()
    pib = load_pib()
    m2, yearly_counts = load_m2(crosswalk)
    panel = build_panel(m1, m2, internet, pib)
    gaps = build_gap_rows(panel)

    write_csv(
        OUT_DIR / "panel_m1_m2_controls.csv",
        panel,
        [
            "dept_code",
            "year",
            "quarter",
            "period",
            "m1_total_devices",
            "m1_pc_mintic",
            "m1_tablets_mintic",
            "m1_pc_et",
            "m1_tablets_et",
            "m2_steam_first_course",
            "internet_fixed_accesses",
            "pib_const_2015_bn_cop",
        ],
    )
    write_csv(
        OUT_DIR / "data_gaps_panel.csv",
        gaps,
        ["dept_code", "period", "missing_m1", "missing_m2", "missing_internet", "missing_pib"],
    )

    m2_summary_rows = [
        {
            "year": year,
            "snies_rows_seen": yearly_counts.get(year, 0),
        }
        for year in sorted(yearly_counts)
    ]
    write_csv(OUT_DIR / "m2_snies_yearly_row_counts.csv", m2_summary_rows, ["year", "snies_rows_seen"])

    schema_checks = [
        f"Cruzamiento CINE por NBC construido con {len(crosswalk)} códigos NBC desde 2024.",
        f"M1 agregado en {len(m1)} celdas departamento×trimestre.",
        f"M2 agregado en {len(m2)} celdas departamento×trimestre.",
        f"Internet agregado en {len(internet)} celdas departamento×trimestre.",
        f"PIB agregado en {len(pib)} celdas departamento×año.",
    ]

    sample_m1 = m1.get(("05", 2021, 4), {})
    sample_m2 = m2.get(("11", 2024, 1), {})
    content_checks = [
        f"M1 muestra Antioquia/Bogotá según datos disponibles: ejemplo depto 05 2021Q4 = {sample_m1.get('m1_total_devices', 'NA')} dispositivos.",
        f"M2 ejemplo depto 11 2024Q1 = {sample_m2.get('m2_steam_first_course', 'NA')} estudiantes equivalentes trimestrales.",
        "El dataset de M1 no incluye un campo público de conectividad asociada por institución; queda documentado como brecha de fuente primaria.",
        "No se encontró en las fuentes abiertas cargadas una serie nacional pública RUES con creación trimestral departamental por CIIU tecnológico; M3 queda como brecha empírica pendiente.",
    ]

    panel_rows = len(panel)
    filled_m1 = sum(1 for row in panel if row["m1_total_devices"] != "")
    filled_m2 = sum(1 for row in panel if row["m2_steam_first_course"] != "")
    analysis_checks = [
        f"Panel final generado con {panel_rows} filas departamento×trimestre.",
        f"Cobertura observada: M1 en {filled_m1} filas; M2 en {filled_m2} filas.",
        "Conversión semestre→trimestre para M2: distribución 50/50 del flujo semestral entre los dos trimestres del semestre, documentada como supuesto de desagregación temporal.",
        "Clasificación STEAM: inclusión conservadora de campos CINE 05, 06 y 07; campo 02 solo si hay componente tecnológico explícito en nombre del programa o NBC.",
    ]

    validation = ValidationBook(checks, schema_checks, content_checks, analysis_checks)
    (REPORT_DIR / "validation_four_passes.md").write_text(validation_report(validation))
    (REPORT_DIR / "crosswalk_nbc_to_cine.json").write_text(
        json.dumps(crosswalk, ensure_ascii=False, indent=2, sort_keys=True)
    )

    summary = {
        "panel_rows": panel_rows,
        "m1_cells": len(m1),
        "m2_cells": len(m2),
        "internet_cells": len(internet),
        "pib_cells": len(pib),
        "crosswalk_nbc_cine_size": len(crosswalk),
    }
    (REPORT_DIR / "build_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2))
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
