# SafeDrop — ESP32 estándar (Equipo 09)

Objetivo: integrar los sensores y actuadores por MQTT. Integrantes: Alan Medina Rivas (23240436), Victor Hugo Ojeda Cabrera (23240390).

Copiar [main.py](../main.py) V3.6 y [hx711.py](hx711.py) a la raíz de la ESP32 de control, con config.py privado. Báscula vacía al arrancar. Ver [tabla HAL](../../hardware/tabla_hal.md) para GPIO y [evidencias del proyecto](../../media/README.md).

- PIR GPIO27; LDR AO GPIO34; HC-SR04 TRIG GPIO18 / ECHO GPIO19 con divisor; relé activo bajo GPIO26; buzzer GPIO25; SG90 GPIO23; HX711 DT GPIO32 / SCK GPIO33.
- AUTO: oscuridad >=3000 y movimiento reciente (30 s); claridad <=2500 apaga sin esperar. Orientar LDR fuera de luz directa del foco.
- Proximidad <=17 cm tras dos lecturas, liberación >=18 cm. Ajuste probado según el equipo; la zona libre debe alcanzar 18 cm para rearmar el pitido.
- Servo PWM 50 Hz, cierre 1500 us, apertura 2200 us. No mover automáticamente al iniciar el integrado. La orden ABRIR no solicita ninguna fotografía. El seguro baja automáticamente tras un depósito confirmado y una espera de 10 s; la puerta se mueve manualmente.
- Buzzer OBJETO 500 ms; AUTORIZADO dos de 150 ms; RECHAZADO tres de 150 ms; PAQUETE 1000 ms; PERSONA cuatro de 80 ms (aviso IA independiente). SIN_QR no emite alarma. ON/OFF para pruebas.
- HX711 factor provisional 385.56, mediana de 5 muestras con al menos 3 válidas, tara manual TARA con puerta cerrada y plataforma vacía. Depósito: incremento >=20 g y dos lecturas estables (tolerancia 5 g), una vez por apertura.
- MQTT keepalive 60 s, PING cada 20 s y reconexión.

El equipo reportó 6/6 pruebas PIR → IA → buzzer y 11/11 pruebas de entrega con IA, incluido el umbral de 17 cm y ausencia de captura al abrir. Mantener GND común de baja tensión, fuente de 5 V adecuada para el servo y no conectar ECHO de 5 V directamente al GPIO. El estado de puerta indica posición ordenada, no medición. Ver [tópicos y comandos](../../README.md).

Las [pruebas individuales](pruebas/) (servo_mqtt.py, hx711_mqtt_prueba.py y las de otros componentes) se ejecutan por separado, no junto al integrado.

## Bloqueo automático — V3.4

El SG90 acciona únicamente el seguro (no mueve la puerta). Después del depósito confirmado por HX711 y del pitido largo, espera 10 s y ordena bajar el seguro. Sin depósito, permanece desbloqueado. El comando CERRAR manual cancela la espera; si se detecta error de conexión/E/S durante la espera, se cancela el bloqueo automático y se requiere CERRAR manual. El equipo confirmó que puede cerrar manualmente la puerta incluso con el seguro abajo y que queda bloqueada. Sin sensor de posición, el sistema no verifica electrónicamente que la puerta esté cerrada ni que el seguro haya encajado.

`TIEMPO_BLOQUEO_MS = 10000`. Temporizador mediante ticks_ms/ticks_diff, sin sleep de 10 s. El evento de depósito conserva el comportamiento anterior. Si se recibe ABRIR durante una espera activa, se reinicia la cuenta. Pruebas de apertura, permanencia sin depósito, detección de peso, pitido, bloqueo tras la espera, cierre manual con seguro abajo y bloqueo efectivo: 7/7 reportadas. Mantener manos alejadas del mecanismo durante las pruebas; no se verificó la detección de obstáculos.

## Telemetría V3.5

Publica el PIR al conectar, al cambiar de estado y en cada ciclo nominal de 2 s. Conserva la detección IA por flanco ascendente. Antes de DEPOSITO_DETECTADO publica en safedrop/eventos/paquete_datos el JSON con peso_base_g y peso_total_g calculados por el firmware. No cambia los umbrales ni el temporizador del seguro. El equipo comprobó el depósito y bloqueo, incluido el peso estimado en Firestore. La calibración es provisional y las pruebas no cubren la inactividad prolongada del PIR.

## Referencia de peso V3.6

Tolerancia provisional -15 g; dos lecturas recientes y estables (6 s, 5 g) antes de ABRIR. Rechazo de apertura sin referencia válida. El incremento mínimo sigue en 20 g y el bloqueo en 10 s. No modificar los firmwares instalados solo por reorganizar el repositorio.
