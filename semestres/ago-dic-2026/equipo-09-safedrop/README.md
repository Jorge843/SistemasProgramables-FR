# SafeDrop — Buzón inteligente

**Sistemas Programables · ISC TecNM León · Equipo 09 · ago-dic-2026**

| Integrante | Matrícula | Rol principal | Aportes |
|---|---|---|---|
| Alan Medina Rivas | 23240436 | Desarrollo de software e integración IoT | Programación y ajustes del firmware de control; comunicación Wi-Fi/MQTT; procesamiento QR y YOLO11n en Python; integración de Firestore, desarrollo y corrección del Dashboard V2; arranque automático, diagnóstico de conectividad, lógica de depósito y bloqueo, pruebas integrales y organización de GitHub. |
| Víctor Hugo Ojeda Cabrera | 23240390 | Diseño de la propuesta, hardware e integración electrónica | Idea inicial del buzón inteligente; selección y obtención de materiales, sensores y cables; montaje y soldadura de los circuitos, incluido HX711; puesta en funcionamiento de la ESP32-S3 CAM y del sistema de iluminación; pruebas de calibración, comunicación y actuadores; apoyo en la integración y validación física. |

Ambos integrantes colaboraron en las pruebas, resolución de problemas y puesta en marcha del sistema. La división de responsabilidades es complementaria: el desarrollo de software depende del montaje electrónico funcional, y el hardware depende de la lógica de control y comunicación.

## Descripción general

Desarrollar un buzón inteligente que facilite la recepción de paquetes mediante sensores, autorización QR de un solo uso, control MQTT y registro de evidencias. La detección de personas mediante YOLO complementa la llegada del repartidor. Cloud Firestore registra sensores, autorizaciones, IA y depósitos; el Dashboard V2 permite consultar el estado, generar pases QR y revisar el historial.

## Estado al 28 de noviembre de 2026

El equipo confirmó el montaje funcional con tres cargadores independientes, arranque de ambas placas mediante `main.py` y prueba integral de seis funciones: dashboard corregido, generación y validación QR, detección IA, apertura del seguro, depósito y bloqueo automático. El equipo confirmó el montaje sin protoboard. El esquema de control está documentado; quedan verificaciones puntuales, acabado estético y evidencias finales de entrega. Las [fotografías de construcción y montaje](media/evidencias_montaje/README.md) documentan el proceso, no certifican el aislamiento eléctrico.

El equipo reportó **6/6 pruebas de IA y 11/11 pruebas de entrega con IA aprobadas**. Se comprobó PIR → captura → YOLO → cuatro pitidos del buzzer sin mover el servo; además, vista previa, QR válido, apertura, dos pitidos de autorización, ausencia de tercera captura, proximidad a 17 cm, depósito HX711, pitido largo y rechazo de QR reutilizado. Son resultados de integración reportados por el equipo, no una certificación de seguridad ni de precisión del modelo con personas reales.

Repositorio organizado en firmware/hal, firmware/cam, servidor/ia, interfaz, firebase, hardware, media y docs. Las rutas de arranque en servidor/ se conservan mediante puntos de entrada compatibles. No se modifica la rama del PR docente.

| Módulo | Versión publicada |
|---|---|
| ESP32 estándar | [main.py](firmware/main.py), V3.6 (referencia reciente y estable de peso, rechazo de apertura sin referencia válida y bloqueo automático) |
| ESP32-S3 | [main.py](firmware/cam/main.py), V3.7 (QR e IA independientes, conversión BMP en RAM) |
| Servidor PC | [servidor_safedrop_ia.py](servidor/servidor_safedrop_ia.py), utiliza [puente_camara_http.py](servidor/puente_camara_http.py) |
| QR | [generar_qr_http.py](servidor/generar_qr_http.py), SQLite y pruebas unitarias |
| Firebase | [monitor_firebase_v3.py](servidor/monitor_firebase_v3.py), monitor MQTT pasivo |
| Interfaz | [dashboard_safedrop_v2.py](servidor/dashboard_safedrop_v2.py), Dashboard V2 corregido |
| Arranque | [INICIAR_SAFEDROP.cmd](servidor/INICIAR_SAFEDROP.cmd) y [iniciar_safedrop.ps1](servidor/iniciar_safedrop.ps1) |

### Bloqueo automático del seguro

**7/7 pruebas físicas aprobadas según el equipo.** El SG90 acciona únicamente el seguro (no mueve la puerta). Después del depósito confirmado por HX711 y del pitido largo, espera 10 s y ordena bajar el seguro. Sin depósito, permanece desbloqueado. El comando CERRAR manual cancela la espera; si se detecta error de conexión/E/S durante la espera, se cancela el bloqueo automático y se requiere CERRAR manual. El equipo confirmó que puede cerrar manualmente la puerta incluso con el seguro abajo y que queda bloqueada. Sin sensor de posición, el sistema no verifica electrónicamente que la puerta esté cerrada ni que el seguro haya encajado.

### Esquema Firebase y rendimiento de cámara

El equipo comprobó lectura/escritura Firestore y 10/10 funciones de integración V2. En V3 se comprobó una entrega con referencia 2.6 g, total 124.7 g, incremento estimado 122.1 g y fuente HX711_FIRMWARE; un mismo documento pasó de DEPOSITO_DETECTADO a BLOQUEO_ORDENADO tras aproximadamente 11 s. Se registraron autorizaciones por separado. La V3.7 de cámara redujo el tiempo de conversión/guardado de aproximadamente 5.1 s a 3.4–3.6 s en las pruebas reportadas; persisten avisos FB-SIZE y errores HTTP ocasionales. La publicación periódica PIR se agregó en V3.5; falta comprobar su vigencia durante inactividad prolongada.

## Hardware y HAL

[Presupuesto aproximado y roles del equipo](docs/borrador_reporte_final.md). Total de referencia: $1,183 MXN, no gasto real.

PIR HC-SR501, LDR LM393, HC-SR04, relé de 5 V, buzzer, SG90, HX711 y celda de carga de 5 kg, ESP32 estándar y ESP32-S3 con OV3660. Consultar [diagrama eléctrico y de comunicación](hardware/diagrama_electrico.md) (montaje confirmado por el equipo, con verificaciones puntuales pendientes), [tabla HAL](hardware/tabla_hal.md), [montaje](hardware/montaje_protoboard.md) y [aviso de seguridad](media/README.md). La tabla de montaje inicial y las fotos históricas no certifican el montaje definitivo.

[Esquema vectorial de conexiones de control](hardware/esquematico_control.svg) (no exportado desde Fritzing).

## Arquitectura del sistema

![Arquitectura de SafeDrop](hardware/arquitectura.svg)


ESP32 estándar y ESP32-S3 se comunican mediante Wi-Fi con Mosquitto (PC). El servidor Python recibe la URL de una captura de autorización, descarga el BMP por HTTP, reconoce el QR, valida y consume el pase en SQLite y publica ABRIR. En paralelo, un flanco ascendente del PIR inicia, tras 3 s de espera para la iluminación, una captura IA independiente con identificador de solicitud; YOLO11n analiza la clase person y publica el resultado. Si detecta una persona, envía PERSONA al buzzer (cuatro pitidos breves). Se limita la frecuencia a una solicitud cada 30 s y se requiere un nuevo flanco PIR. La IA no autoriza ni bloquea el QR. Solo hay dos clases de captura: QR e IA; no se toma una tercera foto al abrir. La celda de carga confirma el incremento de peso con la puerta abierta. La vista previa no valida QR. Un monitor Python independiente recibe MQTT y registra datos en Firestore sin emitir órdenes a los actuadores.

## Software y firmware — instalación y ejecución

1. Iniciar Mosquitto en una LAN de pruebas, puerto 1883.
2. Crear config.py privado en cada placa a partir de `firmware/hal/config.example.py` o `firmware/cam/config.example.py` según corresponda, con el SSID, contraseña e IPv4 de la PC. No subir credenciales.
3. En Thonny, copiar `firmware/hal/hx711.py`, las dependencias MQTT y `firmware/main.py` V3.6 como `main.py` en la ESP32 estándar. Encender con báscula vacía.
4. En la S3, usar MicroPython compatible con `camera`, guardar `main.py` V3.7 y anotar su IPv4. Conservar la configuración y las librerías privadas de cada placa.
5. Para una instalación nueva, desde la raíz del repositorio en PowerShell:

```powershell
cd semestres\ago-dic-2026\equipo-09-safedrop\servidor
py -3.14 -m venv .venv_ia
.\.venv_ia\Scripts\python.exe -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
.\.venv_ia\Scripts\python.exe -m pip install -r requirements_firebase.txt
.\.venv_ia\Scripts\python.exe -m unittest test_qr_autorizacion_http -v
```

6. Colocar las credenciales privadas de Firebase fuera del repositorio (por defecto `%USERPROFILE%\SafeDrop_privado\firebase_key.json`). En una instalación ya funcional no es necesario reinstalar dependencias.
7. Ejecutar `INICIAR_SAFEDROP.cmd` o el siguiente comando desde servidor/:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\iniciar_safedrop.ps1
```

El script inicia el monitor Firebase, el servidor IA/QR y el dashboard local en http://127.0.0.1:8080/. Si cambia la IPv4 de la cámara, usar el parámetro `-CamaraIP`. Si cambia la IPv4 LAN de la PC, actualizar el broker en las dos placas. Consultar [LEEME.txt](servidor/LEEME.txt) y [servidor/README.md](servidor/README.md).

8. Generar un pase QR desde el dashboard. Abrir la interfaz HTTP de la cámara, centrar el QR, pausar la vista previa y capturar la fotografía QR. El PIR activa la IA independientemente. No ejecutar el puente QR ni servidores antiguos al mismo tiempo que el servidor integrado. Para detener, Ctrl+C en cada una de las tres ventanas Python. Mosquitto permanece activo.

## Firebase

Proyecto de pruebas `safedrop-19a51`, Firestore Standard, región México, plan Spark y reglas de producción. Usar Admin SDK desde el servidor con credenciales privadas fuera del repositorio. Consultar [servidor/README.md](servidor/README.md) para configuración y ejecución del monitor. Colecciones: sensores, estado_actual, eventos_ia, autorizaciones y entregas. El historial de sensores se registra cada 60 s; las lecturas antiguas se representan como null. Las fotos permanecen locales. Los estados del seguro representan órdenes, no confirmación física. La cola de eventos es volátil y MQTT QoS 0 no garantiza entrega. No hay correlación directa por ID entre QR y depósito.

## Tópicos MQTT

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

## Inteligencia artificial

YOLO11n preentrenado, clase person (0), confianza mínima provisional 25%. Ante detección publica PERSONA al buzzer (cuatro pitidos); no autoriza la apertura. Código en [servidor/ia](servidor/ia/README.md).

## Demostración

[Galería del montaje funcional](media/evidencias_montaje/README.md). Video YouTube no listado y fotografías con acabado final pendientes.

![Vista frontal del montaje funcional](media/evidencias_montaje/montaje/06-vista-frontal.jpg)

## Organización y entrega

- [Firmware y HAL](firmware/README.md), [tabla HAL](hardware/tabla_hal.md).
- [Servidor](servidor/README.md), [interfaz](interfaz/README.md), [esquema Firebase](firebase/esquema.md).
- [Lista de verificación de entrega](docs/README.md): Reporte en revisión, esquema vectorial disponible, exportación Fritzing y video pendientes.

## Retos técnicos encontrados y próximas etapas

- Validar YOLO con personas reales, diferentes distancias, ángulos e iluminación; evaluar falsos positivos y negativos. El umbral provisional es 25%. Detectar una figura no autentica al repartidor ni distingue necesariamente una foto de una persona real.
- Comprobar exactitud de peso, estabilidad prolongada y rechazo físico de QR desconocidos/caducados.
- Completar el acabado estético y documentar el montaje final sin protoboard. Validar estabilidad prolongada del seguro, PIR durante inactividad y comportamiento ante fallos de conexión.
- Reporte técnico con roles/problemas/conclusiones individuales, fotos y video máximo seis minutos.

**Limitaciones:** prototipo de LAN controlada, sin autenticación fuerte de MQTT/HTTP. No exponer al exterior. El SG90 no tiene sensor de posición; ABIERTA/CERRADA es una orden, no una verificación física. No publicar configuraciones privadas, pases, bases de datos ni imágenes sensibles. Utilizar iluminación de bajo voltaje en demostraciones y respetar [media/README.md](media/README.md).
