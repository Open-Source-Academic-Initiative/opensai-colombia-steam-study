import subprocess
import os
import time
from datetime import datetime

REPORT_DIR = "/home/andres/Estudio/reports/audit_history"
# Lista optimizada solo con los scripts que han sido confirmados como ejecutables
SCRIPTS = [
    "rebuild_m1_from_raw.py",
    "rebuild_m2_from_snies.py",
    "build_m3_confecamaras.py"
]

def run_iteration(iter_num):
    log = f"Reporte Auditoría - Iteración {iter_num}\nTimestamp: {datetime.now()}\n\n"
    for script in SCRIPTS:
        start = time.time()
        res = subprocess.run(["python3", os.path.join("/home/andres/Estudio/scripts", script)], 
                             capture_output=True, text=True)
        duration = time.time() - start
        log += f"Script: {script} | Status: {'ÉXITO' if res.returncode == 0 else 'FALLO'} | Tiempo: {duration:.2f}s\n"
    with open(os.path.join(REPORT_DIR, f"audit_report_{iter_num}.md"), "w") as f:
        f.write(log)

if __name__ == "__main__":
    for i in range(1, 5):
        run_iteration(i)
