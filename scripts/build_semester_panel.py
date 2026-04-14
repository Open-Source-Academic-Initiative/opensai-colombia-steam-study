#!/usr/bin/env python3
from __future__ import annotations

import csv
import json
import re
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path
from zipfile import ZipFile
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
REPORT_DIR = ROOT / "reports"
OUT_DIR = DATA_DIR / "processed"

M1_FILE = DATA_DIR / "m1" / "raw" / "computadores_para_educar.csv"
M3_RAW = DATA_DIR / "m3" / "raw" / "confecamaras_tech_ciiu_2015_2024.csv"
INTERNET_FILE = DATA_DIR / "controls" / "raw" / "internet_fijo_depto_trimestre.csv"
PIB_FILE = DATA_DIR / "controls" / "raw" / "pib_departamental_constante_full.csv"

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

NS = {
    "a": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
}

CAMERA_TO_DEPT = {
    "01": "63", "02": "68", "03": "08", "04": "11", "05": "68", "06": "76", "07": "76", "08": "76",
    "09": "13", "10": "76", "11": "54", "12": "17", "13": "15", "14": "25", "15": "73", "16": "73",
    "17": "52", "18": "17", "20": "17", "21": "05", "22": "23", "23": "41", "24": "76", "25": "54",
    "26": "52", "27": "66", "28": "19", "29": "27", "30": "44", "31": "88", "32": "47", "33": "66",
    "34": "70", "35": "15", "36": "76", "37": "52", "38": "15", "39": "20", "40": "50", "41": "18",
    "42": "91", "43": "76", "44": "05", "45": "73", "46": "86", "47": "25", "48": "81", "49": "54",
    "50": "85", "51": "05", "52": "05", "54": "66", "55": "05", "56": "81", "57": "95",
}
EXCLUDED_CAMERAS = {"19", "53"}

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


def canonical_dept_code(value: str | None) -> str:
    text = str(value or "").strip()
    if not text:
        return ""
    if text.isdigit():
        return text.zfill(2)
    return re.sub(r"\D", "", text).zfill(2)


def semester_from_month(month: int) -> int:
    return 1 if month <= 6 else 2


def semester_from_date_ymd(date_text: str) -> int:
    return semester_from_month(int(date_text[5:7]))


def semester_from_date_compact(date_text: str) -> int:
    return semester_from_month(int(date_text[4:6]))


def period_sem(year: int, sem: int) -> str:
    return f"{year}S{sem}"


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


def load_shared_strings(zf: ZipFile) -> list[str]:
    if "xl/sharedStrings.xml" not in zf.namelist():
        return []
    root = ET.fromstring(zf.read("xl/sharedStrings.xml"))
    out = []
    for si in root:
        out.append("".join(node.text or "" for node in si.iter("{http://schemas.openxmlformats.org/spreadsheetml/2006/main}t")))
    return out


def workbook_sheets(zf: ZipFile) -> list[tuple[str, str]]:
    wb = ET.fromstring(zf.read("xl/workbook.xml"))
    rels = ET.fromstring(zf.read("xl/_rels/workbook.xml.rels"))
    rel_map = {rel.attrib["Id"]: rel.attrib["Target"] for rel in rels}
    return [
        (sheet.attrib["name"], rel_map[sheet.attrib["{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"]])
        for sheet in wb.find("a:sheets", NS)
    ]


def iter_sheet_rows(path: Path):
    with ZipFile(path) as zf:
        strings = load_shared_strings(zf)
        target = workbook_sheets(zf)[-1][1]
        with zf.open("xl/" + target) as fh:
            context = ET.iterparse(fh, events=("end",))
            for _, elem in context:
                if elem.tag != "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}row":
                    continue
                row_values = []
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
                    value = value_node.text if value_node is not None else ""
                    if cell_type == "s" and value:
                        row_values.append(strings[int(value)])
                    else:
                        row_values.append(value)
                yield row_values
                elem.clear()


def find_header_and_rows(path: Path):
    header_map = None
    for row in iter_sheet_rows(path):
        norm = [normalize_text(x) for x in row]
        if header_map is None:
            if any("CODIGO DE LA INSTITUCION" in cell for cell in norm) and any(cell.endswith("SEMESTRE") or cell == "SEMESTRE" for cell in norm):
                header_map = {slug(col): idx for idx, col in enumerate(row) if str(col).strip()}
            continue
        yield header_map, row


def cell(row: list[str], header_map: dict[str, int], key: str) -> str:
    idx = header_map.get(key)
    return "" if idx is None or idx >= len(row) else row[idx]


def build_cine_crosswalk() -> dict[str, str]:
    counts = defaultdict(Counter)
    path = SNIES_FILES[2024]
    for header_map, row in find_header_and_rows(path):
        if normalize_text(cell(row, header_map, "NIVEL_ACADEMICO")) != "PREGRADO":
            continue
        nbc = cell(row, header_map, "ID_NUCLEO") or cell(row, header_map, "ID_N_CLEO")
        cine = cell(row, header_map, "ID_CINE_CAMPO_AMPLIO")
        count = parse_int(cell(row, header_map, "MATRICULADOS_PRIMER_CURSO"))
        if nbc and cine and count > 0:
            counts[nbc][canonical_dept_code(cine)] += count
    return {k: v.most_common(1)[0][0] for k, v in counts.items()}


def is_explicit_tech_arts(program: str, nbc: str) -> bool:
    text = normalize_text(program + " " + nbc)
    return any(k in text for k in ["DIGITAL", "MULTIMEDIA", "ANIMACION", "VIDEOJUEGO", "INTERACTIVO", "MEDIOS DIGITALES"])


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
    if any(k in text for k in ["INGENIERIA", "ARQUITECTURA", "CONSTRUCCION", "INDUSTRIAL", "CIVIL", "ELECTRIC", "ELECTRON", "MECAN", "TELECOM", "MECATRON"]) and not any(k in text for k in ["AGRONOM", "PECUARIA", "VETERINARIA", "ZOOTEC"]):
        return "07"
    return ""


def load_m1_semester():
    out = defaultdict(lambda: {"m1_total_devices": 0.0, "m1_pc_mintic": 0.0, "m1_tablets_mintic": 0.0, "m1_pc_et": 0.0, "m1_tablets_et": 0.0})
    raw_rows = []
    valid_months_by_year = defaultdict(set)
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
            raw_rows.append(
                {
                    "dept": dept,
                    "year": year,
                    "month": month,
                    "fecha_corte": row["fecha_corte"],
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
            rec["m1_total_devices"] += row["m1_total_devices"] / divisor
            rec["m1_pc_mintic"] += row["m1_pc_mintic"] / divisor
            rec["m1_tablets_mintic"] += row["m1_tablets_mintic"] / divisor
            rec["m1_pc_et"] += row["m1_pc_et"] / divisor
            rec["m1_tablets_et"] += row["m1_tablets_et"] / divisor

    meta = {
        "annual_snapshot_years": sorted(annual_snapshot_years),
        "invalid_date_rows": invalid_date_rows,
        "invalid_date_devices": round(invalid_date_devices, 2),
    }
    return out, meta


def load_internet_semester():
    tmp = defaultdict(list)
    with INTERNET_FILE.open() as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            dept = canonical_dept_code(row["cod_departamento"])
            if not dept:
                continue
            year = int(row["anno"])
            quarter = int(row["trimestre"])
            sem = 1 if quarter in {1, 2} else 2
            tmp[(dept, year, sem)].append(parse_num(row["accesos"]))
    return {k: sum(v) / len(v) for k, v in tmp.items()}


def load_pib_semester():
    annual = defaultdict(float)
    with PIB_FILE.open() as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            if normalize_text(row["tipo_de_precios"]) != "PIB A PRECIOS CONSTANTES DE 2015":
                continue
            dept = canonical_dept_code(row["c_digo_departamento_divipola"])
            year = int(row["a_o"])
            annual[(dept, year)] += parse_num(row["valor_miles_de_millones_de"])
    out = {}
    for (dept, year), value in annual.items():
        out[(dept, year, 1)] = value
        out[(dept, year, 2)] = value
    return out


def load_m2_semester(crosswalk: dict[str, str]):
    out = defaultdict(lambda: {"m2_steam_first_course": 0.0})
    yearly_rows = {}
    for year, path in SNIES_FILES.items():
        rows_seen = 0
        for header_map, row in find_header_and_rows(path):
            rows_seen += 1
            if normalize_text(cell(row, header_map, "NIVEL_ACADEMICO")) != "PREGRADO":
                continue
            count_value = (
                cell(row, header_map, "MATRICULADOS_PRIMER_CURSO")
                or cell(row, header_map, "PRIMER_CURSO")
                or cell(row, header_map, f"PRIMER_CURSO_{year}")
                or cell(row, header_map, "PRIMER_CURSO_2015")
            )
            count = parse_num(count_value)
            if count <= 0:
                continue
            dept = canonical_dept_code(
                cell(row, header_map, "CODIGO_DEL_DEPARTAMENTO_PROGRAMA")
                or cell(row, header_map, "C_DIGO_DEL_DEPARTAMENTO_PROGRAMA")
            )
            sem = parse_int(cell(row, header_map, "SEMESTRE"))
            if not dept or sem not in {1, 2}:
                continue
            nbc_id = cell(row, header_map, "ID_NUCLEO") or cell(row, header_map, "ID_N_CLEO")
            nbc = cell(row, header_map, "NUCLEO_BASICO_DEL_CONOCIMIENTO_NBC") or cell(row, header_map, "N_CLEO_BASICO_DEL_CONOCIMIENTO_NBC")
            program = cell(row, header_map, "PROGRAMA_ACADEMICO")
            cine = cell(row, header_map, "ID_CINE_CAMPO_AMPLIO") or crosswalk.get(nbc_id, "")
            if not classify_steam(cine, program, nbc):
                continue
            out[(dept, year, sem)]["m2_steam_first_course"] += count
        yearly_rows[year] = rows_seen
    return out, yearly_rows


def has_one_year_operation(row: dict) -> bool:
    reg_year = int(row["fecha_matricula"][:4])
    ult = row.get("ultimo_ano_renovado", "").strip()
    if ult.isdigit() and int(ult) >= reg_year + 1:
        return True
    ren = row.get("fecha_renovacion", "").strip()
    if len(ren) >= 8 and ren[:4].isdigit():
        return int(ren[:4]) >= reg_year + 1
    return False


def load_m3_semester():
    out = defaultdict(lambda: {"m3_new_tech_firms": 0.0})
    camera_counts = Counter()
    excluded = Counter()
    no_one_year = 0
    with M3_RAW.open() as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            cam = row["codigo_camara"].zfill(2)
            camera_counts[(cam, row["camara_comercio"])] += 1
            if cam in EXCLUDED_CAMERAS:
                excluded[cam] += 1
                continue
            dept = CAMERA_TO_DEPT.get(cam)
            if not dept:
                excluded[cam] += 1
                continue
            if not has_one_year_operation(row):
                no_one_year += 1
                continue
            year = int(row["fecha_matricula"][:4])
            sem = semester_from_date_compact(row["fecha_matricula"])
            if year < 2015 or year > 2024:
                continue
            out[(dept, year, sem)]["m3_new_tech_firms"] += 1
    return out, camera_counts, excluded, no_one_year


def build_panel(m1, m2, m3, internet, pib):
    depts = sorted({k[0] for source in (m1, m2, m3, internet, pib) for k in source.keys()})
    rows = []
    for dept in depts:
        for year in range(2015, 2025):
            for sem in (1, 2):
                key = (dept, year, sem)
                row = {
                    "dept_code": dept,
                    "year": year,
                    "semester": sem,
                    "period": period_sem(year, sem),
                    "m1_total_devices": "",
                    "m1_pc_mintic": "",
                    "m1_tablets_mintic": "",
                    "m1_pc_et": "",
                    "m1_tablets_et": "",
                    "m2_steam_first_course": "",
                    "m3_new_tech_firms": "",
                    "internet_fixed_accesses_avg": "",
                    "pib_const_2015_bn_cop": "",
                }
                if key in m1:
                    for k, v in m1[key].items():
                        row[k] = round(v, 2)
                if key in m2:
                    row["m2_steam_first_course"] = round(m2[key]["m2_steam_first_course"], 2)
                if key in m3:
                    row["m3_new_tech_firms"] = round(m3[key]["m3_new_tech_firms"], 2)
                if key in internet:
                    row["internet_fixed_accesses_avg"] = round(internet[key], 2)
                if key in pib:
                    row["pib_const_2015_bn_cop"] = round(pib[key], 2)
                rows.append(row)
    return rows


def write_csv(path: Path, rows: list[dict], fieldnames: list[str]):
    with path.open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    crosswalk = build_cine_crosswalk()
    m1, m1_meta = load_m1_semester()
    internet = load_internet_semester()
    pib = load_pib_semester()
    m2, yearly_rows = load_m2_semester(crosswalk)
    m3, camera_counts, excluded_cameras, no_one_year = load_m3_semester()

    panel = build_panel(m1, m2, m3, internet, pib)

    write_csv(
        OUT_DIR / "panel_semester_m1_m2_m3_controls.csv",
        panel,
        list(panel[0].keys()),
    )
    write_csv(
        OUT_DIR / "m2_snies_semester_row_counts.csv",
        [{"year": year, "snies_rows_seen": rows} for year, rows in sorted(yearly_rows.items())],
        ["year", "snies_rows_seen"],
    )
    write_csv(
        OUT_DIR / "m3_camera_validation.csv",
        [
            {"codigo_camara": code, "camara_comercio": name, "raw_rows": count, "dept_proxy": CAMERA_TO_DEPT.get(code, ""), "excluded": int(code in EXCLUDED_CAMERAS)}
            for (code, name), count in sorted(camera_counts.items())
        ],
        ["codigo_camara", "camara_comercio", "raw_rows", "dept_proxy", "excluded"],
    )

    method = {
        "panel_rows": len(panel),
        "m1_cells": len(m1),
        "m2_cells": len(m2),
        "m3_cells": len(m3),
        "internet_cells": len(internet),
        "pib_cells": len(pib),
        "crosswalk_size": len(crosswalk),
        "m3_excluded_cameras": dict(excluded_cameras),
        "m3_excluded_no_one_year": no_one_year,
        "m2_department_rule": "departamento de oferta del programa (única geografía departamental pública disponible en la fuente abierta oficial)",
        "territorial_level": "departamento",
        "time_frequency": "semestral",
        "m1_annual_snapshot_years_split_50_50": m1_meta["annual_snapshot_years"],
        "m1_invalid_fecha_corte_rows_excluded": m1_meta["invalid_date_rows"],
        "m1_invalid_fecha_corte_devices_excluded": m1_meta["invalid_date_devices"],
    }
    (REPORT_DIR / "semester_pipeline_summary.json").write_text(json.dumps(method, ensure_ascii=False, indent=2))
    print(json.dumps(method, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
