# ============================================
# Proyecto: SafeDrop IA
# Archivo: generar_qr_http.py
# Objetivo: Generar un pase QR temporal de un solo uso.
# Equipo: 09 - Alan Medina Rivas (23240436); Victor Hugo Ojeda Cabrera (23240390)
# Materia: Sistemas Programables - ISC TecNM Leon
# Semestre: ago-dic-2026
# ============================================

# Proyecto: SafeDrop | Equipo 09
# Objetivo: Generar pases QR temporales de un uso.
# Integrantes: Alan Medina Rivas - 23240436; Victor Hugo Ojeda Cabrera - 23240390
# Sistemas Programables - ISC TecNM Leon | ago-dic-2026
"""Genera un QR temporal local. Requiere qrcode[pil]."""
from datetime import datetime
from pathlib import Path
import qrcode
from qr_autorizacion_http import crear_pase

codigo, vence = crear_pase(minutos=30)
archivo = Path(__file__).resolve().parent / "qr_autorizado_http.png"
qrcode.make(codigo).save(archivo)
print("QR de demostracion creado:", archivo)
print("Vigente hasta:", datetime.fromtimestamp(vence).isoformat(timespec="seconds"))
print("Un uso; no publicar esta imagen ni su contenido.")
