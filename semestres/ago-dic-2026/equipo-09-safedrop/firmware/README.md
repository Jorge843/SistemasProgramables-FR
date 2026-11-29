# Firmware SafeDrop IA

- [main.py](main.py): V3.6, copiar a la raíz de la ESP32 estándar como `main.py`.
- [hal/](hal/): driver HX711, configuración de ejemplo y pruebas individuales. Copiar `hal/hx711.py` como `hx711.py` en la raíz de la placa, y crear `config.py` privado a partir de `hal/config.example.py`.
- [cam/](cam/): V3.7, copiar su `main.py` y crear su propio `config.py` privado en la ESP32-S3.
- Las pruebas de `hal/pruebas/` son históricas o individuales; no ejecutarlas simultáneamente con el firmware integrado. No reemplazar el driver actual con el respaldo histórico.

No se requiere reprogramar las placas ya funcionales por este cambio de rutas en Git.
