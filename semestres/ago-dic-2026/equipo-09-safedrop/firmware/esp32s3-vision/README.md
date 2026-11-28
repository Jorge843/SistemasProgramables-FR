# SafeDrop — ESP32-S3 OV3660 V3.6

Objetivo: proporcionar vista previa, capturas QR e IA independientes. Integrantes: Alan Medina Rivas (23240436), Victor Hugo Ojeda Cabrera (23240390), equipo 09.

1. Mantener MicroPython compatible con camera (Camera, PixelFormat, FrameSize).
2. Copiar config.example.py como config.py privado con Wi-Fi, IP del broker y MQTT_USER/MQTT_PASS.
3. Ejecutar main.py en Thonny. Abrir la IP impresa por la cámara.

Vista previa HTTP /vista.bmp a 96x72 RGB888 (20790 bytes), sin publicar autorización. Foto QR 320x240 RGB565 convertida a BMP 24 bits (230454 bytes), ruta /foto.bmp. FOTO o botón Tomar fotografía QR publica safedrop/camara/foto. IA:<identificador> guarda ultima_ia.bmp a 320x240 y publica safedrop/camara/ia con URL /ia/<identificador>.bmp. La foto IA no sobrescribe la foto QR ni consume pases. Se eliminó la tercera captura de apertura. Cada archivo conserva únicamente la última imagen de su tipo. La página permite pausar la vista previa antes de tomar QR. PING cada 20 s, reconexión MQTT y ahorro de energía Wi-Fi desactivado.

Prueba física de integración reportada aprobada. La vista previa no es video fluido; transmisión HTTP variable y estabilidad prolongada pendientes. LAN de pruebas sin autenticación; no exponer a Internet. No guardar credenciales ni fotos privadas en Git.
