# SafeDrop — ESP32-S3 OV3660 V3.4

Objetivo: proporcionar vista previa, capturas QR y evidencia separada. Integrantes: Alan Medina Rivas (23240436), Victor Hugo Ojeda Cabrera (23240390), equipo 09.

1. Mantener MicroPython compatible con camera (Camera, PixelFormat, FrameSize).
2. Copiar config.example.py como config.py privado con Wi-Fi, IP del broker y MQTT_USER/MQTT_PASS.
3. Ejecutar main.py en Thonny. Abrir la IP impresa por la cámara.

Vista previa HTTP /vista.bmp a 96x72 RGB888 (20790 bytes), sin publicar autorización. Foto QR 320x240 RGB565 convertida a BMP 24 bits (230454 bytes), ruta /foto.bmp. Evidencia /evidencia.bmp separada. FOTO o botón Tomar fotografía QR publica safedrop/camara/foto; EVIDENCIA publica safedrop/camara/evidencia. La página permite pausar la vista previa antes de tomar QR. PING cada 20 s, reconexión MQTT y ahorro de energía Wi-Fi desactivado.

Prueba física de integración reportada aprobada. La vista previa no es video fluido; transmisión HTTP variable y estabilidad prolongada pendientes. LAN de pruebas sin autenticación; no exponer a Internet. No guardar credenciales ni fotos privadas en Git.
