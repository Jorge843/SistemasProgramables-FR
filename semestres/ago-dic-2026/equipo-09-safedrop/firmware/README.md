# Firmware SafeDrop IA — V5.0

- [main_v50.py](main_v50.py): copiar como `main.py` en la ESP32 de control.
- [seguro_v50.py](seguro_v50.py): copiar con el mismo nombre a la raíz de esa placa.
- Conservar `config.py` privado con SERVO_KEY_HEX y el driver HX711 y umqtt. La clave se configura una vez en la PC del prototipo.
- [cam/main.py](cam/main.py): firmware V3.7 de la ESP32-S3; no requiere cambios para V5.
- [hal/](hal/): driver, configuración de ejemplo y pruebas individuales.

GPIO23, PWM 50 Hz, 1600 µs apertura, 1400 µs cierre, 700 ms; PWM a cero. Consultar [manual V5](../docs/integracion_v50.md). Desalimentar el servo al actualizar.

[main.py](main.py) del repositorio es V3.6 **histórico**, con pulsos diferentes; no instalarlo en el mecanismo final. No ejecutar pruebas individuales con el firmware integrado en marcha.
