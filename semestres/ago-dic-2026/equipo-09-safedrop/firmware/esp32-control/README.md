# SafeDrop — ESP32 estándar (Equipo 09)

Objetivo: integrar los sensores y actuadores por MQTT. Integrantes: Alan Medina Rivas (23240436), Victor Hugo Ojeda Cabrera (23240390).

Ejecutar solo safedrop_integrado.py (V3.3), con hx711.py actualizado y config.py privado en la placa. Báscula vacía al arrancar. Ver [tabla HAL](../../hardware/tabla_hal.md) para GPIO y [aviso de seguridad](../../media/README.md).

- PIR GPIO27; LDR AO GPIO34; HC-SR04 TRIG GPIO18 / ECHO GPIO19 con divisor; relé activo bajo GPIO26; buzzer GPIO25; SG90 GPIO23; HX711 DT GPIO32 / SCK GPIO33.
- AUTO: oscuridad >=3000 y movimiento reciente (30 s); claridad <=2500 apaga sin esperar. Orientar LDR fuera de luz directa del foco.
- Proximidad <=17 cm tras dos lecturas, liberación >=18 cm. Ajuste probado según el equipo; la zona libre debe alcanzar 18 cm para rearmar el pitido.
- Servo PWM 50 Hz, cierre 1500 us, apertura 2200 us. No mover automáticamente al iniciar el integrado. La orden ABRIR no solicita ninguna fotografía; el cierre sigue siendo manual.
- Buzzer OBJETO 500 ms; AUTORIZADO dos de 150 ms; RECHAZADO tres de 150 ms; PAQUETE 1000 ms; PERSONA cuatro de 80 ms (aviso IA independiente). SIN_QR no emite alarma. ON/OFF para pruebas.
- HX711 factor provisional 385.56, mediana de 5 muestras con al menos 3 válidas, tara manual TARA con puerta cerrada y plataforma vacía. Depósito: incremento >=20 g y dos lecturas estables (tolerancia 5 g), una vez por apertura.
- MQTT keepalive 60 s, PING cada 20 s y reconexión.

El equipo reportó 6/6 pruebas PIR → IA → buzzer y 11/11 pruebas de entrega con IA, incluido el umbral de 17 cm y ausencia de captura al abrir. Mantener GND común de baja tensión, fuente de 5 V adecuada para el servo y no conectar ECHO de 5 V directamente al GPIO. El estado de puerta indica posición ordenada, no medición. Ver [tópicos y comandos](../../README.md).

Las pruebas individuales (servo_mqtt.py, hx711_mqtt_prueba.py y las de otros componentes) se ejecutan por separado, no junto al integrado.
