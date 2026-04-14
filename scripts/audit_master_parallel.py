import subprocess
import os
import multiprocessing
from datetime import datetime

REPORT_DIR = "/home/andres/Estudio/reports/audit_history"
SCRIPTS = [
    "rebuild_m1_from_raw.py",
    "rebuild_m2_from_snies.py",
    "build_m3_confecamaras.py"
]

def run_script(script):
    # Ajuste de timeout a 600 segundos (10 minutos)
    cmd = ["python3", os.path.join("/home/andres/Estudio/scripts", script)]
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
        status = "ÉXITO" if res.returncode == 0 else f"FALLO (Código {res.returncode})"
    except subprocess.TimeoutExpired:
        status = "FALLO (Timeout 10m)"
    return f"Script: {script} | Status: {status}"

def run_iteration(iter_num):
    print(f"--- Iniciando Iteración {iter_num} en paralelo ---")
    with multiprocessing.Pool(processes=multiprocessing.cpu_count()) as pool:
        results = pool.map(run_script, SCRIPTS)
    
    log = f"Reporte Auditoría - Iteración {iter_num}\nTimestamp: {datetime.now()}\n\n"
    log += "\n".join(results)
    
    with open(os.path.join(REPORT_DIR, f"audit_report_{iter_num}.md"), "w") as f:
        f.write(log)
    print(f"--- Iteración {iter_num} completada ---")

if __name__ == "__main__":
    for i in range(1, 5):
        run_iteration(i)
