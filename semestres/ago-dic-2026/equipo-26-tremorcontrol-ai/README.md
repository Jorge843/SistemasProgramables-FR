# Cuchara estabilizadora — Equipo 26 (antes TremorControl AI)

![Estado](https://img.shields.io/badge/estado-Sprint%203-blue)
![Semestre](https://img.shields.io/badge/semestre-ago--dic--2026-blue)

**Materia:** Sistemas Programables — ISC TecNM León

| Nombre | Matrícula | Rol | GitHub |
|---|---|---|---|
| Jorge Juan Antonio Flores Rodríguez | 23241113 | Firmware, integración y hardware | @Jorge843 |
| Brandon Imanol Ramírez López | 23241111 | Desarrollo e integración | Pendiente |

## Descripción general

Cuchara estabilizadora es un prototipo mecatrónico asistivo orientado a personas con Parkinson o temblor esencial. Detecta la inclinación del mango mediante un MPU-6050 y controla dos servomotores para compensar movimientos en X/Y. Integra identificación facial, autorización manual, monitoreo web y registro de datos en Firebase. No es un dispositivo médico validado clínicamente.

## Arquitectura del sistema

![Arquitectura del Sprint 3](hardware/arquitectura_sprint3.svg)

La ESP32-CAM adquiere las lecturas del MPU y las transmite a la ESP32 DevKit por UART a 115200 baudios. La DevKit ejecuta el control local y comunica la telemetría al servidor Python por USB serial. La cámara entrega imágenes RGB565 convertidas a JPEG por HTTP sobre Wi-Fi; se cierra antes de habilitar la estabilización. El servidor ejecuta OpenCV, sirve el tablero web y guarda datos en Firebase Realtime Database.

### MQTT y Mosquitto

No se utiliza MQTT Dash ni Mosquitto en la implementación reportada. La ruta crítica de estabilización usa UART y no requiere un broker. El monitoreo, la cámara y el histórico se atienden mediante USB serial, HTTP y Firebase. Véase la [justificación técnica](docs/JUSTIFICACION_UART.md). Esta decisión se documenta como desviación del stack general del curso; no se presenta MQTT como implementado.

## Hardware y HAL

| Componente | Placa | GPIO / interfaz | Cantidad |
|---|---|---|---|
| ESP32 DevKit V1 | Control | USB / UART2 | 1 |
| ESP32-CAM | Adquisición y cámara | Wi-Fi / UART | 1 |
| MPU-6050 | ESP32-CAM | SDA 13 / SCL 14; I2C 0x68 | 1 |
| UART2 | ESP32 DevKit | RX 16 / TX 17, 115200 baudios | 1 |
| SG90 X | ESP32 DevKit | PWM GPIO14 | 1 |
| SG90 Y | ESP32 DevKit | PWM GPIO13 | 1 |
| HC-SR04 | ESP32 DevKit | TRIG 27 / ECHO 26 | 1 |
| PIR | ESP32 DevKit | GPIO25 | 1 |
| Buzzer | ESP32 DevKit | PWM GPIO23 | 1 |
| LED rojo / verde | ESP32 DevKit | GPIO18 / GPIO19 | 2 señales |

No se usa el indicador azul en el Sprint 3. Los parámetros de control y conexiones corresponden a la configuración reportada; mantener la alimentación y límites mecánicos probados. El esquema eléctrico exportado y el costo final están pendientes de incorporar.

## Software y firmware

- [Sprint 1: prueba X/Y](firmware/prueba_estabilizacion_xy.py).
- [Sprint 2: integración de placas](docs/SPRINT_2.md).
- [Sprint 3: integración funcional](docs/SPRINT_3.md).

Firmware Sprint 3 entregado por el equipo: [ESP32 DevKit](firmware/sprint_3/esp32_control.py) y [ESP32-CAM](firmware/sprint_3/esp32_cam.py). Se conservaron sus instrucciones y parámetros; únicamente se agregaron encabezados y se sustituyeron credenciales de Wi-Fi de la copia pública. La [interfaz web](interfaz/index.html) entregada por el equipo también está incorporada; se actualizó solo el nombre visible del proyecto. El servidor Python se incorporará desde la copia funcional del equipo. No sustituir los programas probados por versiones previas. Configurar localmente las credenciales y los puertos, sin publicarlas.

### Puesta en marcha

1. Instalar las dependencias de `servidor/requirements.txt` en un entorno virtual de Python.
2. Cargar el firmware correspondiente en cada placa como `main.py` y calibrar el mango nivelado.
3. Crear `servidor/config.json` a partir del ejemplo; configurar URL y token de cámara, contraseña de administrador y credenciales mediante `GOOGLE_APPLICATION_CREDENTIALS`.
4. Ejecutar el servidor desde `servidor/` con `python -u main.py` (o `python -u firebase_tiempo_real.py` si se usa el lanzador de registro de un segundo).
5. Abrir `http://127.0.0.1:8000`. No mantener otro programa abierto sobre COM6. Probar en banco, sin alimentos ni personas cerca de los servos.

## Inteligencia artificial

OpenCV con YuNet para detectar rostros y SFace para generar y comparar representaciones faciales. La aplicación solicita consentimiento antes del registro y guardado de fotografías en Firebase. La coincidencia facial permite autorizar una sesión; el usuario también puede autorizar manualmente desde el tablero. El umbral de similitud se configura en el servidor; no equivale a un porcentaje de certeza ni garantiza seguridad biométrica frente a suplantaciones.

## Firebase Realtime Database

Bajo `tremorcontrol/equipo26/` se organizan `estado_actual`, `lecturas`, `usuarios`, `capturas`, `eventos` e `historial_usuarios`. Se registra telemetría, autorización, estados y, con consentimiento, fotografías JPEG codificadas en Base64 e historial por persona. Los datos biométricos, fotografías de usuarios y claves privadas no se distribuyen con el repositorio.

## Demostración

El equipo reportó pruebas funcionales de estabilización, cámara, inteligencia artificial y Firebase el 9 de diciembre de 2026. El enlace de video y evidencias propias del prototipo se agregarán en el Sprint 4.

## Retos técnicos

- Interferencia temporal de captura de imágenes con la lectura inercial: se limita la cámara a la identificación previa a la sesión.
- Saturación y respuesta de los servos: se conservan los parámetros que el equipo validó.
- Puerto COM ocupado y telemetría ausente: conexión exclusiva del servidor y validación de mensajes seriales.
- Persistencia remota: separación de la escritura en nube del bucle de control; no se garantiza escritura en tiempo real sin conexión.

## Avance por sprints

- [x] Sprint 1: HAL y firmware básico.
- [x] Sprint 2: integración de placas y comunicación UART.
- [x] Sprint 3: funcionamiento de IA y Firebase reportado por el equipo, con estabilización y tablero web.
- [x] Incorporar los dos firmwares del Sprint 3 entregados por el equipo.
- [x] Incorporar la interfaz web del Sprint 3.
- [ ] Incorporar el servidor Python exacto del Sprint 3.
- [ ] Sprint 4: evidencias, esquemático exportado, reporte PDF y video final.

*Sistemas Programables · ISC TecNM León · ago-dic-2026*
