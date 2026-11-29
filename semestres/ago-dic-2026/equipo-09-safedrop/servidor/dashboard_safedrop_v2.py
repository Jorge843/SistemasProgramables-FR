# ============================================
# Proyecto: SafeDrop IA
# Archivo: dashboard_safedrop_v2.py
# Objetivo: Iniciar Dashboard V2 desde su ruta compatible.
# Equipo: 09 - Alan Medina Rivas (23240436); Victor Hugo Ojeda Cabrera (23240390)
# Materia: Sistemas Programables - ISC TecNM Leon
# Semestre: ago-dic-2026
# ============================================

from pathlib import Path
import runpy

if __name__ == '__main__':
    runpy.run_path(str(Path(__file__).resolve().parents[1] / 'interfaz' / 'dashboard_safedrop_v2.py'), run_name='__main__')
