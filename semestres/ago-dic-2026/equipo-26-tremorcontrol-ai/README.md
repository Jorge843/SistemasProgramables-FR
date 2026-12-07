# TremorControl AI — Cubierto estabilizador para Parkinson

![Estado](https://img.shields.io/badge/estado-en--desarrollo-yellow)
![Semestre](https://img.shields.io/badge/semestre-ago--dic--2026-blue)
![Materia](https://img.shields.io/badge/materia-Sistemas%20Programables-orange)

> **Semestre:** ago-dic-2026  
> **Materia:** Sistemas Programables — ISC TecNM León

| Nombre | Matrícula | Rol | GitHub |
|--------|-----------|-----|--------|
| Jorge Juan Antonio Flores Rodríguez | 23241113 | Firmware, integración y hardware | @Jorge843 |
| Brandon Imanol Ramírez López | 23241111 | Desarrollo e integración del proyecto | Pendiente |

---

## 📌 Descripción General

TremorControl AI es un cubierto mecatrónico asistivo orientado a personas con Parkinson o temblor esencial. El prototipo detecta la inclinación y el movimiento de la cuchara mediante un MPU-6050 y utiliza servomotores SG90 para generar una compensación mecánica que ayude a mantener el utensilio estable durante la alimentación.

---

## 🏗️ Arquitectura del Sistema

- **Sprint 1:** prueba básica del MPU-6050 y compensación X/Y con una placa.
- **Sprint 2:** adquisición del MPU-6050 en la ESP32-CAM y control de actuadores y sensores en una ESP32 normal, comunicadas mediante UART a 115200 baudios.

El prototipo distribuye la lectura inercial y el control de la cuchara entre dos microcontroladores. La ESP32-CAM funciona como nodo de adquisición; la captura de imágenes no está habilitada en este firmware.

### Tópicos MQTT

MQTT no está implementado en el firmware integrado de este sprint. La comunicación actual entre placas usa UART.

---

## 🛠️ Hardware

| # | Componente | Tipo | Cantidad | Estado |
|---|------------|------|----------|--------|
| 1 | ESP32 normal | Microcontrolador de control | 1 | Integrado |
| 2 | ESP32-CAM | Nodo de adquisición | 1 | Integrado (MPU, sin captura) |
| 3 | MPU-6050 | Sensor inercial | 1 | Integrado |
| 4 | Servo SG90 Eje X | Actuador | 1 | Integrado |
| 5 | Servo SG90 Eje Y | Actuador | 1 | Integrado |
| 6 | HC-SR04 | Sensor ultrasónico | 1 | Integrado |
| 7 | PIR | Sensor de movimiento | 1 | Integrado |
| 8 | Buzzer | Alerta sonora | 1 | Integrado |
| 9 | LED RGB | Indicador visual | 1 | Integrado |

No se utiliza motor vibrador. El esquemático y la imagen de arquitectura definitiva están pendientes en `hardware/`.

---

## 💻 Software y Firmware

### Sprint 2 — Firmware integrado

| Archivo | Función |
|---|---|
| [esp32_cam.py](firmware/sprint_2/esp32_cam.py) | Lectura, calibración y filtrado del MPU-6050; emisión serial de datos |
| [esp32_control.py](firmware/sprint_2/esp32_control.py) | Recepción UART; estabilización X/Y; HC-SR04, PIR, RGB y buzzer |

[Documentación del Sprint 2](docs/SPRINT_2.md): HAL, protocolo UART, parámetros, estados, procedimiento de arranque y pendientes.

Los dos programas corresponden a la versión funcional reportada por el equipo. Se conservan los pines, signos, ganancias y tiempos del código entregado. Para ejecutar, guardar cada archivo como `main.py` en la placa correspondiente desde Thonny con MicroPython.

### Sprint 1 — Firmware histórico

[prueba_estabilizacion_xy.py](firmware/prueba_estabilizacion_xy.py)

Se conserva como evidencia de la prueba inicial de detección del sensor, cálculo de roll/pitch, calibración, filtrado y compensación X/Y. El eje X presentaba un desplazamiento inicial en esta etapa; el nuevo firmware incorpora la configuración integrada y progresiva de los dos ejes.

### Dependencias

El firmware emplea módulos de MicroPython: `machine`, `time`, `math` y `struct`. Los archivos de este sprint no requieren un servidor Python externo.

---

## 🧠 Inteligencia Artificial

El sistema actual usa cálculos geométricos, un filtro de lectura, umbrales y reglas de control. No es un modelo entrenado de IA. La integración de un modelo y el procesamiento de imágenes se documentarán cuando estén verificados dentro del sistema final.

---

## 🎥 Demostración

Video de YouTube y fotografías finales del prototipo: pendientes de incorporar en `media/` y en este README.

---

## 📋 HAL — Hardware Abstraction Layer (Sprint 2)

| Componente | Placa | Señal | GPIO |
|---|---|---|---|
| MPU-6050 | ESP32-CAM | SDA / SCL | 13 / 14 |
| UART | ESP32-CAM | TX de consola | Según placa y firmware de consola |
| UART2 | ESP32 normal | RX / TX | 16 / 17 |
| Servo X | ESP32 normal | PWM | 14 |
| Servo Y | ESP32 normal | PWM | 13 |
| HC-SR04 | ESP32 normal | TRIG / ECHO | 27 / 26 |
| PIR | ESP32 normal | OUT | 25 |
| Buzzer | ESP32 normal | PWM | 23 |
| LED RGB | ESP32 normal | R / G / B | 18 / 19 / 21 |

Los pines pertenecen a placas distintas. Consultar la [documentación del Sprint 2](docs/SPRINT_2.md) para parámetros, conexión serial y consideraciones de prueba.

---

## 🔥 Esquema Firebase

No está integrado en los dos programas de este sprint; pendiente de verificación en el prototipo final.

---

## ⚠️ Retos técnicos encontrados

1. Ajuste de orientación y compensación de ejes X/Y para el montaje físico.
2. Separación de adquisición y control en dos ESP32 para integrar los periféricos.
3. Ajuste de tiempos de lectura y pasos de corrección para mejorar la respuesta de los servos.
4. Validación de paquetes UART, recuperación del MPU-6050 tras error y corte de PWM al perder datos.
5. Diferenciación de agarre, alerta, espera y reposo mediante sensor ultrasónico, PIR y movimiento inercial.

---

## ✅ Sprint 1 — HAL + firmware básico

- [x] Tabla HAL inicial.
- [x] Lectura del MPU-6050 y cálculo de ángulos.
- [x] Calibración, filtrado y prueba básica de ambos servos.
- [x] Firmware de prueba conjunta X/Y conservado.
- [x] Ajustes de ambos ejes incorporados en el firmware del Sprint 2 (funcionamiento reportado por el equipo).

## ✅ Sprint 2 — Integración de hardware y comunicación

- [x] ESP32-CAM incorporada como nodo del MPU-6050.
- [x] Comunicación UART entre dos placas.
- [x] Compensación progresiva X/Y, con mejora de respuesta reportada.
- [x] HC-SR04, PIR, LED RGB y buzzer integrados.
- [x] Estados de operación, validación de tramas y recuperación de I2C implementados.
- [x] Código y HAL actualizados en el repositorio.
- [ ] Captura de imágenes e IA integradas y verificadas en esta arquitectura.

## Próximos pasos

- [ ] Verificar integración definitiva de IA y servicios de comunicación.
- [ ] Registrar pruebas de funcionamiento y situaciones de falla.
- [ ] Completar esquemático exportado, carcasa, reporte PDF y video final.

---

*Sistemas Programables · ISC TecNM León · ago-dic-2026*
