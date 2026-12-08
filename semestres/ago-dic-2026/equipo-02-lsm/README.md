# LSM — Interpretacion en tiempo real 

# Mano Robótica Autónoma para Lengua de Señas Mexicana (LSM)

**Equipo 02** | Sistemas Programables — Instituto Tecnológico de León (ITL)

## Descripción del Proyecto
Es un sistema ciberfísico autónomo diseñado para traducir gestos y texto a Lengua de Señas Mexicana (LSM) en tiempo real. El sistema combina visión artificial en el borde (MediaPipe Hand Landmarker + OpenCV), comunicación inalámbrica asíncrona mediante el protocolo MQTT y un controlador embebido en ESP32 con interfaz web local y telemetría ambiental.

### Capacidades Principales
* **Traducción por Visión Artificial:** Captura video desde un teléfono inteligente (IP Webcam), extrae 21 puntos clave (*landmarks*) de la mano y envía los vectores angulares vía MQTT.
* **Arquitectura de Red Dual (AP + STA):** La ESP32 mantiene siempre activo un portal web local (`192.168.4.1`) mientras se enlaza simultáneamente a una red Wi-Fi externa con persistencia en `wifi.json`.
* **Control Web y Deletreo:** Permite escribir palabras desde cualquier navegador para que la mano las deletree letra por letra mediante una máquina de estados no bloqueante.
* **Telemetría y Automatización:** Monitorea temperatura y humedad en vivo y ejecuta una rutina de cierre preventivo al detectar proximidad mediante sensor PIR.

---

## Hardware, Sensores y Actuadores (HAL)

El prototipo opera de manera inalámbrica mediante una fuente de alimentación dedicada de 5V para los actuadores.

| Componente | Tipo | Pin ESP32 | Rango / Parámetros | Función en el Sistema |
| :--- | :--- | :--- | :--- | :--- |
| **Servo Pulgar** | Actuador PWM | `GPIO 13` | `0° – 60°` (Límite mecánico) | Flexión/extensión del pulgar con tope de seguridad |
| **Servo Índice** | Actuador PWM | `GPIO 26` | `0° – 180°` | Flexión/extensión del dedo índice |
| **Servo Medio** | Actuador PWM | `GPIO 27` | `0° – 180°` | Flexión/extensión del dedo medio |
| **Servo Anular** | Actuador PWM | `GPIO 14` | `0° – 180°` | Flexión/extensión del dedo anular |
| **Servo Meñique** | Actuador PWM | `GPIO 12` | `0° – 180°` | Flexión/extensión del dedo meñique |
| **Sensor PIR** | Sensor Digital | `GPIO 5` | `HIGH` (3.3V) al detectar | Detección de movimiento para activar postura de puño |
| **Sensor DHT11** | Sensor Digital | `GPIO 4` | `0–50 °C` / `20–90 % HR` | Lectura de temperatura y humedad ambiental |

---

## Estructura del Repositorio

```text
equipo-02-lsm/
├── .gitignore
├── README.md
├── firmware/
│   ├── config_ejemplo.py    # Plantilla de credenciales y tópicos MQTT
│   ├── hal.py               # Capa de Abstracción de Hardware (Servos, PIR, DHT11)
│   └── main.py              # Lógica principal, servidor web AP+STA y cliente MQTT
└── servidor/
    ├── camara_mano.py       # Procesamiento de visión artificial con MediaPipe y OpenCV
    └── requirements.txt     # Dependencias de Python para el servidor
