# SafeDrop — Servidor QR MQTT/HTTP

Objetivo: validar QR de un solo uso antes de ordenar apertura. Integrantes: Alan Medina Rivas (23240436), Victor Hugo Ojeda Cabrera (23240390), equipo 09.

```powershell
cd "$env:USERPROFILE\SistemasProgramables\semestres\ago-dic-2026\equipo-09-safedrop\servidor"
py -m pip install -r requirements.txt
py -m unittest test_qr_autorizacion_http -v
py generar_qr_http.py
start qr_autorizado_http.png
$env:SAFEDROP_CAMARA_IP = "IP_ACTUAL_DE_LA_CAMARA"
$env:SAFEDROP_BROKER_IP = "127.0.0.1"
py puente_camara_http.py
```

Cerrar el visor del QR anterior antes de generar uno nuevo; si Windows impide sobrescribirlo, cerrar el visor y eliminar solamente el PNG anterior. No borrar la base SQLite. El pase tiene 30 minutos y un uso. El servidor se suscribe exclusivamente a safedrop/camara/foto y descarta mensajes retenidos; comprueba IP, ruta, tamaño BMP y dimensiones; usa ZBarSymbol.QRCODE y timeout de red de 30 s. No procesa el tópico de evidencia. Valida/consume el pase y publica ABRIR y AUTORIZADO; RECHAZADO para códigos no válidos y SIN_QR cuando no se reconoce ninguno.

El equipo verificó apertura física con QR válido y rechazo de reutilizado, además de evidencia separada y avisos sonoros. Pruebas unitarias de caducado, desconocido y uso único aprobadas anteriormente; faltan las dos primeras en hardware.

Limitaciones: LAN sin autenticación fuerte; URL de foto mutable, sin identificador de captura; no garantía de entrega física por confirmación MQTT. No ejecutar servidor TCP main.py junto al puente. IA/Firebase/dashboard aún no integrados.
