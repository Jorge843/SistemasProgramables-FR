# SafeDrop — Buzón inteligente

**Sistemas Programables · ISC TecNM León · Equipo 09 · ago-dic-2026**

| Integrante | Matrícula |
|---|---|
| Alan Medina Rivas | 23240436 |
| Victor Hugo Ojeda Cabrera | 23240390 |

## Objetivo

Desarrollar un buzón inteligente que facilite la recepción de paquetes mediante sensores, autorización QR de un solo uso, control MQTT y registro de evidencias. La detección de personas mediante YOLO complementa la llegada del repartidor. Cloud Firestore registra sensores, autorizaciones, IA y depósitos; la interfaz general de administración es la siguiente etapa.

## Estado al 27 de noviembre de 2026

El equipo reportó **6/6 pruebas de IA y 11/11 pruebas de entrega con IA aprobadas**. Se comprobó PIR → captura → YOLO → cuatro pitidos del buzzer sin mover el servo; además, vista previa, QR válido, apertura, dos pitidos de autorización, ausencia de tercera captura, proximidad a 17 cm, depósito HX711, pitido largo y rechazo de QR reutilizado. Son resultados de integración reportados por el equipo, no una certificación de seguridad ni de precisión del modelo con personas reales.

Se conserva la estructura de desarrollo; la reorganización final de HAL, Servidor e Interfaz aún está pendiente. No se modifica la rama del PR docente.

| Módulo | Versión publicada |
|---|---|
| ESP32 estándar | [safedrop_integrado.py](firmware/esp32-control/safedrop_integrado.py), V3.5 (PIR periódico, peso de referencia del depósito y bloqueo automático) |
| ESP32-S3 | [main.py](firmware/esp32s3-vision/main.py), V3.7 (QR e IA independientes, conversión BMP en RAM) |
| Servidor PC | [servidor_safedrop_ia.py](servidor/servidor_safedrop_ia.py), utiliza [puente_camara_http.py](servidor/puente_camara_http.py) |
| QR | [generar_qr_http.py](servidor/generar_qr_http.py), SQLite y pruebas unitarias |
| Firebase | [monitor_firebase_v3.py](servidor/monitor_firebase_v3.py), monitor MQTT pasivo |

### Bloqueo automático del seguro

**7/7 pruebas físicas aprobadas según el equipo.** El SG90 acciona únicamente el seguro (no mueve la puerta). Después del depósito confirmado por HX711 y del pitido largo, espera 10 s y ordena bajar el seguro. Sin depósito, permanece desbloqueado. El comando CERRAR manual cancela la espera; si se detecta error de conexión/E/S durante la espera, se cancela el bloqueo automático y se requiere CERRAR manual. El equipo confirmó que puede cerrar manualmente la puerta incluso con el seguro abajo y que queda bloqueada. Sin sensor de posición, el sistema no verifica electrónicamente que la puerta esté cerrada ni que el seguro haya encajado.

### Firebase y rendimiento de cámara

El equipo comprobó lectura/escritura Firestore y 10/10 funciones de integración V2. En V3 se comprobó una entrega con referencia 2.6 g, total 124.7 g, incremento estimado 122.1 g y fuente HX711_FIRMWARE; un mismo documento pasó de DEPOSITO_DETECTADO a BLOQUEO_ORDENADO tras aproximadamente 11 s. Se registraron autorizaciones por separado. La V3.7 de cámara redujo el tiempo de conversión/guardado de aproximadamente 5.1 s a 3.4–3.6 s en las pruebas reportadas; persisten avisos FB-SIZE y errores HTTP ocasionales. La publicación periódica PIR se agregó en V3.5; falta comprobar su vigencia durante inactividad prolongada.

## Hardware y HAL

PIR HC-SR501, LDR LM393, HC-SR04, relé de 5 V, buzzer, SG90, HX711 y celda de carga de 5 kg, ESP32 estándar y ESP32-S3 con OV3660. Consultar [tabla HAL](hardware/tabla_hal.md), [montaje](hardware/montaje_protoboard.md) y [aviso de seguridad](media/README.md). La tabla de montaje inicial y las fotos históricas no certifican el montaje definitivo.

## Arquitectura de datos

ESP32 estándar y ESP32-S3 se comunican mediante Wi-Fi con Mosquitto (PC). El servidor Python recibe la URL de una captura de autorización, descarga el BMP por HTTP, reconoce el QR, valida y consume el pase en SQLite y publica ABRIR. En paralelo, un flanco ascendente del PIR inicia, tras 3 s de espera para la iluminación, una captura IA independiente con identificador de solicitud; YOLO11n analiza la clase person y publica el resultado. Si detecta una persona, envía PERSONA al buzzer (cuatro pitidos breves). Se limita la frecuencia a una solicitud cada 30 s y se requiere un nuevo flanco PIR. La IA no autoriza ni bloquea el QR. Solo hay dos clases de captura: QR e IA; no se toma una tercera foto al abrir. La celda de carga confirma el incremento de peso con la puerta abierta. La vista previa no valida QR. Un monitor Python independiente recibe MQTT y registra datos en Firestore sin emitir órdenes a los actuadores.

## Instalación y ejecución

1. Iniciar Mosquitto en una LAN de pruebas, puerto 1883.
2. Crear config.py privado en cada placa a partir de su config.example.py, con el SSID, contraseña e IPv4 de la PC. No subir credenciales.
3. En Thonny, copiar hx711.py y ejecutar el firmware integrado de la ESP32 estándar con báscula vacía.
4. En la S3, usar MicroPython compatible con camera, ejecutar main.py y anotar la IPv4 que imprime.
5. Desde la raíz del repositorio, en PowerShell:

```powershell
cd semestres\ago-dic-2026\equipo-09-safedrop\servidor
py -3.14 -m venv .venv_ia
.\.venv_ia\Scripts\python.exe -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
.\.venv_ia\Scripts\python.exe -m pip install -r requirements_ia.txt
.\.venv_ia\Scripts\python.exe -m unittest test_qr_autorizacion_http -v
.\.venv_ia\Scripts\python.exe generar_qr_http.py
start qr_autorizado_http.png
$env:SAFEDROP_CAMARA_IP = "IP_ACTUAL_DE_LA_CAMARA"
$env:SAFEDROP_BROKER_IP = "127.0.0.1"
.\.venv_ia\Scripts\python.exe servidor_safedrop_ia.py
```

6. El PIR activa automáticamente la IA. Abrir la interfaz HTTP de la cámara, centrar el QR, pausar la vista previa y tomar una fotografía QR. Ejecutar únicamente servidor_safedrop_ia.py, no el puente QR por separado ni el servidor TCP antiguo. El modelo yolo11n.pt se descarga al primer uso. Si el modelo no carga, el QR sigue habilitado. Consultar [servidor/README.md](servidor/README.md).

## Firebase

Proyecto de pruebas `safedrop-19a51`, Firestore Standard, región México, plan Spark y reglas de producción. Usar Admin SDK desde el servidor con credenciales privadas fuera del repositorio. Consultar [servidor/README.md](servidor/README.md) para configuración y ejecución del monitor. Colecciones: sensores, estado_actual, eventos_ia, autorizaciones y entregas. El historial de sensores se registra cada 60 s; las lecturas antiguas se representan como null. Las fotos permanecen locales. Los estados del seguro representan órdenes, no confirmación física. La cola de eventos es volátil y MQTT QoS 0 no garantiza entrega. No hay correlación directa por ID entre QR y depósito.

## MQTT

Todos los tópicos tienen prefijo safedrop/.

| Tópico relativo | Contenido |
|---|---|
| sensores/pir | 0/1 al cambiar y en el ciclo periódico |
| sensores/ldr | ADC; oscuridad >= 3000, claridad <= 2500 |
| sensores/distancia | cm |
| sensores/peso_raw | Cuentas HX711 |
| sensores/peso_g | Gramos; factor provisional 385.56 |
| rele/cmd | AUTO / ON / OFF |
| estado/rele | 0/1 |
| puerta/cmd | ABRIR / CERRAR |
| estado/puerta | SIN_CALIBRAR / ABIERTA / CERRADA (orden al seguro; no posición medida de la puerta) |
| buzzer/cmd | ON / OFF / OBJETO / AUTORIZADO / RECHAZADO / PAQUETE / PERSONA |
| eventos/objeto | OBJETO_DETECTADO / ZONA_LIBRE |
| eventos/qr | SIN_QR / AUTORIZADO / RECHAZADO |
| peso/cmd | TARA (báscula vacía y puerta cerrada) |
| estado/peso | Resultado de tara |
| eventos/paquete | DEPOSITO_DETECTADO |
| eventos/paquete_datos | JSON peso_base_g y peso_total_g, previo al evento de depósito |
| camara/cmd | FOTO / IA:<identificador> |
| camara/estado | CONECTADA / DESCONECTADA |
| camara/foto | URL /foto.bmp |
| camara/ia | URL /ia/<identificador>.bmp |
| ia/resultado | JSON PERSONA_DETECTADA / SIN_PERSONA / ERROR_IA, con confianza y tiempo cuando corresponda |

Monitor general:

```powershell
& "C:\Program Files\mosquitto\mosquitto_sub.exe" -h localhost -t "safedrop/#" -v
```

## Próximas etapas

- Validar YOLO con personas reales, diferentes distancias, ángulos e iluminación; evaluar falsos positivos y negativos. El umbral provisional es 25%. Detectar una figura no autentica al repartidor ni distingue necesariamente una foto de una persona real.
- Comprobar exactitud de peso, estabilidad prolongada y rechazo físico de QR desconocidos/caducados.
- Dashboard general y montaje definitivo sin protoboard. Validar estabilidad del seguro, PIR durante inactividad, vigencia de lecturas y comportamiento ante fallos de conexión.
- Organización final, reporte técnico con roles/problemas/conclusiones individuales, fotos y video máximo seis minutos.

**Limitaciones:** prototipo de LAN controlada, sin autenticación fuerte de MQTT/HTTP. No exponer al exterior. El SG90 no tiene sensor de posición; ABIERTA/CERRADA es una orden, no una verificación física. No publicar configuraciones privadas, pases, bases de datos ni imágenes sensibles. Utilizar iluminación de bajo voltaje en demostraciones y respetar [media/README.md](media/README.md).
