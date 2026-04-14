#!/bin/bash
source venv/bin/activate
echo "=== INICIO DE PIPELINE INTEGRAL DE AUDITORÍA ===" > full_pipeline.log
date >> full_pipeline.log

# Definición de la tubería de investigación (11 scripts)
scripts=(
    "scripts/rebuild_m2_from_snies.py"
    "scripts/rebuild_m1_from_raw.py"
    "scripts/supplement_m1_mintic.py"
    "scripts/build_m3_confecamaras.py"
    "scripts/build_real_panel.py"
    "scripts/build_semester_panel.py"
    "scripts/analyze_annual_department.py"
    "scripts/analyze_m1_m2.py"
    "scripts/analyze_m1_m3.py"
    "scripts/run_strong_robustness.py"
    "scripts/audit_master.py"
)

for script in "${scripts[@]}"; do
    echo "[$(date +'%H:%M:%S')] Ejecutando $script..." >> full_pipeline.log
    python3 "$script" >> full_pipeline.log 2>&1
    if [ $? -ne 0 ]; then
        echo "!!! ERROR CRÍTICO EN $script !!!" >> full_pipeline.log
        exit 1
    fi
done

echo "=== PIPELINE FINALIZADO CON ÉXITO ===" >> full_pipeline.log
date >> full_pipeline.log
touch .pipeline_finished
