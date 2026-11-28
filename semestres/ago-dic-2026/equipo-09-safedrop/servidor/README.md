# SafeDrop — Servidor QR + IA MQTT/HTTP

Objetivo: validar QR de un solo uso antes de ordenar apertura y detectar personas con YOLO11n de manera independiente. Integrantes: Alan Medina Rivas (23240436), Victor Hugo Ojeda Cabrera (23240390), equipo 09.

```powershell
cd "$env:USERPROFILE\SistemasProgramables\semestres\ago-dic-2026\equipo-09-safedrop\servidor"
py -3.14 -m venv .venv_ia
.\.venv_ia\Scripts\python.exe -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
.\.venv_ia\Scripts\python.exe -m pip install -r requirements_ia.txt
.\.venv_ia\Scripts\python.exe -m unittest test_qr_autorizacion_http -v
.\.venv_ia\Scripts\python.exe generar_qr_http.py
start qr_autorizado_http.png
$env:SAFEDROP_CAMARA_IP = "IP_ACTUAL_DE_LA_CAMARA"
$env:SAFEDROP_BROKER_IP = "127.0.0.1"
.\.venv_ia\Scripts\python.exe servidor_safedrop_ia.py
```

Cerrar el visor del QR anterior antes de generar uno nuevo; si Windows impide sobrescribirlo, cerrar el visor y eliminar solamente el PNG anterior. No borrar la base SQLite. El pase tiene 30 minutos y un uso. El módulo puente_camara_http.py procesa únicamente safedrop/camara/foto y descarta mensajes retenidos; comprueba IP, ruta, tamaño BMP y dimensiones; usa ZBarSymbol.QRCODE y timeout de red de 30 s. El servidor integrado procesa QR e IA por canales separados. No se captura evidencia adicional al abrir. Valida/consume el pase y publica ABRIR y AUTORIZADO; RECHAZADO para códigos no válidos y SIN_QR cuando no se reconoce ninguno.

El equipo verificó apertura física con QR válido y rechazo de reutilizado, además de los cinco avisos sonoros, ausencia de tercera captura y depósito HX711. Pruebas unitarias de caducado, desconocido y uso único aprobadas anteriormente; faltan las dos primeras en hardware.

Limitaciones: LAN sin autenticación fuerte; URL de foto mutable, sin identificador de captura; no garantía de entrega física por confirmación MQTT. Ejecutar únicamente servidor_safedrop_ia.py, que importa el puente QR. No ejecutar otros servidores QR/IA al mismo tiempo. Firebase y dashboard pendientes.

## IA independiente

Entorno probado por el equipo: Python 3.14, PyTorch 2.15.0+cpu, Ultralytics 8.4.220, pyzbar 0.1.9. YOLO11n preentrenado, clase person (0), confianza mínima provisional 0.25. El modelo se descarga al primer arranque. Nuevo movimiento PIR → espera de 3 s → captura IA identificada → descarga y validación BMP 320×240 → inferencia CPU → safedrop/ia/resultado (JSON) → PERSONA al buzzer si procede. Intervalo mínimo 30 s y espera de captura 90 s. El QR tiene prioridad en la cola, pero una transferencia en curso puede retrasarlo; no depende de la IA. Los JPG original y resultado se sobrescriben en resultados_ia_local/. No publicar fotografías, modelos descargados ni el entorno virtual. La detección no demuestra identidad, presencia real ni entrega; validación física de personas en distintas condiciones pendiente.
