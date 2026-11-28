# SafeDrop — Buzón inteligente

**Sistemas Programables · ISC TecNM León · Equipo 09 · ago-dic-2026**

| Integrante | Matrícula |
|---|---|
| Alan Medina Rivas | 23240436 |
| Victor Hugo Ojeda Cabrera | 23240390 |

## Objetivo

Desarrollar un buzón inteligente que facilite la recepción de paquetes mediante sensores, autorización QR de un solo uso, control MQTT y registro de evidencias. La IA, Firebase y la interfaz general de administración son las siguientes etapas.

## Estado al 27 de noviembre de 2026

El equipo reportó **11/11 pruebas de integración aprobadas**: PIR, LDR/foco, cuatro patrones de buzzer, vista previa, proximidad, autorización QR, apertura SG90, evidencia separada, detección de depósito HX711, confirmación sonora y rechazo de QR reutilizado. La calibración de proximidad se actualiza a 17 cm con liberación a 18 cm; falta comprobar ese último ajuste en el montaje.

Se conserva la estructura de desarrollo; la reorganización final de HAL, Servidor e Interfaz aún está pendiente. No se modifica la rama del PR docente.

| Módulo | Versión publicada |
|---|---|
| ESP32 estándar | [safedrop_integrado.py](firmware/esp32-control/safedrop_integrado.py), V3.1 con ajuste 17/18 cm |
| ESP32-S3 | [main.py](firmware/esp32s3-vision/main.py), V3.4 |
| Servidor PC | [puente_camara_http.py](servidor/puente_camara_http.py) |
| QR | [generar_qr_http.py](servidor/generar_qr_http.py), SQLite y pruebas unitarias |

## Hardware y HAL

PIR HC-SR501, LDR LM393, HC-SR04, relé de 5 V, buzzer, SG90, HX711 y celda de carga de 5 kg, ESP32 estándar y ESP32-S3 con OV3660. Consultar [tabla HAL](hardware/tabla_hal.md), [montaje](hardware/montaje_protoboard.md) y [aviso de seguridad](media/README.md). La tabla de montaje inicial y las fotos históricas no certifican el montaje definitivo.

## Arquitectura de datos

ESP32 estándar y ESP32-S3 se comunican mediante Wi-Fi con Mosquitto (PC). El servidor Python recibe la URL de una captura de autorización, descarga el BMP por HTTP, reconoce el QR, valida y consume el pase en SQLite y publica ABRIR. La apertura solicita una fotografía de evidencia independiente. La celda de carga confirma el incremento de peso con la puerta abierta. La vista previa no valida QR.

## Instalación y ejecución

1. Iniciar Mosquitto en una LAN de pruebas, puerto 1883.
2. Crear config.py privado en cada placa a partir de su config.example.py, con el SSID, contraseña e IPv4 de la PC. No subir credenciales.
3. En Thonny, copiar hx711.py y ejecutar el firmware integrado de la ESP32 estándar con báscula vacía.
4. En la S3, usar MicroPython compatible con camera, ejecutar main.py y anotar la IPv4 que imprime.
5. Desde la raíz del repositorio, en PowerShell:

```powershell
cd semestres\ago-dic-2026\equipo-09-safedrop\servidor
py -m pip install -r requirements.txt
py -m unittest test_qr_autorizacion_http -v
py generar_qr_http.py
start qr_autorizado_http.png
$env:SAFEDROP_CAMARA_IP = "IP_ACTUAL_DE_LA_CAMARA"
$env:SAFEDROP_BROKER_IP = "127.0.0.1"
py puente_camara_http.py
```

6. Abrir la interfaz HTTP de la cámara, centrar el QR, pausar la vista previa y tomar una fotografía QR. El servidor TCP antiguo (servidor/main.py) no se ejecuta para esta integración.

## MQTT

Todos los tópicos tienen prefijo safedrop/.

| Tópico relativo | Contenido |
|---|---|
| sensores/pir | 0/1 |
| sensores/ldr | ADC; oscuridad >= 3000, claridad <= 2500 |
| sensores/distancia | cm |
| sensores/peso_raw | Cuentas HX711 |
| sensores/peso_g | Gramos; factor provisional 385.56 |
| rele/cmd | AUTO / ON / OFF |
| estado/rele | 0/1 |
| puerta/cmd | ABRIR / CERRAR |
| estado/puerta | SIN_CALIBRAR / ABIERTA / CERRADA (posición ordenada) |
| buzzer/cmd | ON / OFF / OBJETO / AUTORIZADO / RECHAZADO / PAQUETE |
| eventos/objeto | OBJETO_DETECTADO / ZONA_LIBRE |
| eventos/qr | SIN_QR / AUTORIZADO / RECHAZADO |
| peso/cmd | TARA (báscula vacía y puerta cerrada) |
| estado/peso | Resultado de tara |
| eventos/paquete | DEPOSITO_DETECTADO |
| camara/cmd | FOTO / EVIDENCIA |
| camara/estado | CONECTADA / DESCONECTADA |
| camara/foto | URL /foto.bmp |
| camara/evidencia | URL /evidencia.bmp |

Monitor general:

```powershell
& "C:\Program Files\mosquitto\mosquitto_sub.exe" -h localhost -t "safedrop/#" -v
```

## Próximas etapas

- Comprobar umbral nuevo, exactitud de peso, estabilidad prolongada y rechazo físico de QR desconocidos/caducados.
- IA YOLO y flujo Sensor → IA → Actuador (el lector QR por sí solo no constituye IA).
- Cierre automático seguro, Firebase, dashboard general y montaje definitivo sin protoboard.
- Organización final, reporte técnico con roles/problemas/conclusiones individuales, fotos y video máximo seis minutos.

**Limitaciones:** prototipo de LAN controlada, sin autenticación fuerte de MQTT/HTTP. No exponer al exterior. El SG90 no tiene sensor de posición; ABIERTA/CERRADA es una orden, no una verificación física. No publicar configuraciones privadas, pases, bases de datos ni imágenes sensibles. Utilizar iluminación de bajo voltaje en demostraciones y respetar [media/README.md](media/README.md).
