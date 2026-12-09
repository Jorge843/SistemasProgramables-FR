# Servidor Python — Cuchara estabilizadora

Proyecto del Equipo 26: Jorge Juan Antonio Flores Rodríguez (23241113) y Brandon Imanol Ramírez López (23241111). Objetivo: servir el tablero, comunicar la ESP32 por USB serial, identificar rostros y persistir telemetría con consentimiento.

## Instalación

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe configurar_modelos.py
Copy-Item config.example.json config.json
```

Editar únicamente `config.json` local: puerto de la ESP32 normal, URL y token de ESP32-CAM, URL Firebase, contraseña administrativa. Configurar la ruta local de la cuenta de servicio por `GOOGLE_APPLICATION_CREDENTIALS`. No subir claves, config.json, modelos ni datos privados. El servidor se inicia con `.\.venv\Scripts\python.exe -u main.py` y se abre `http://127.0.0.1:8000`.

`main.py` recibe `TC_DATA,{JSON}` y envía `TC,ARM` y `TC,END` por pyserial. `rostros.py` utiliza YuNet y SFace, `historial.py` registra muestras asociadas al usuario con consentimiento, y `configurar_modelos.py` descarga los modelos. `database.rules.json` es una propuesta de reglas restrictivas para clientes directos; no implica que se hayan aplicado a la base de datos activa.

**Estado de la copia:** recuperada del código completo compartido por el equipo el 9 de diciembre, conservando el flujo de autorización y registro y añadiendo los campos PWM que ya emite el firmware del Sprint 3. Se comprobó sintaxis, HTTP local con demo, rechazo sin autorización, ARM/END simulados, consentimiento y el historial por sesión. No se dispone de las placas ni de la configuración privada para verificar cámara, Firebase y movimiento físico desde esta copia; cotejar con la versión instalada antes de reemplazarla.
