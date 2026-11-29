# Interfaz de administración SafeDrop V2

Código: [dashboard_safedrop_v2.py](dashboard_safedrop_v2.py). Desde `servidor/`, usar `INICIAR_SAFEDROP.cmd` o ejecutar `python dashboard_safedrop_v2.py` con el entorno y credenciales configurados. La ruta de entrada original se conserva. Panel local en http://127.0.0.1:8080/: estado, cámara e IA, pases QR, historial y CSV. Firestore solo lectura; SQLite local para QR. No envía órdenes MQTT ni solicita fotos automáticamente.
