# SafeDrop IA — Buzón inteligente

**Sistemas Programables · ISC TecNM León · Equipo 09 · ago-dic-2026**

| Integrante | Matrícula | Rol principal | Aportes |
|---|---|---|---|
| Alan Medina Rivas | 23240436 | Desarrollo de software e integración IoT | Programación y ajustes del firmware de control; comunicación Wi-Fi/MQTT; procesamiento QR y YOLO11n en Python; integración de Firestore, desarrollo y corrección del dashboard; arranque automático, diagnóstico de conectividad, lógica de depósito y bloqueo, pruebas integrales y organización de GitHub. |
| Víctor Hugo Ojeda Cabrera | 23240390 | Diseño de la propuesta, hardware e integración electrónica | Idea inicial del buzón inteligente; selección y obtención de materiales, sensores y cables; montaje y soldadura de los circuitos, incluido HX711; puesta en funcionamiento de la ESP32-S3 CAM y del sistema de iluminación; pruebas de calibración, comunicación y actuadores; apoyo en la integración y validación física. |

Ambos integrantes colaboraron en las pruebas, resolución de problemas y puesta en marcha del sistema. La división de responsabilidades es complementaria: el desarrollo de software depende del montaje electrónico funcional, y el hardware depende de la lógica de control y comunicación.

## Proyecto final

SafeDrop IA es un buzón inteligente que permite recibir paquetes mediante pases QR temporales de un solo uso, registra visitas con YOLO y conserva el historial de entregas en Cloud Firestore. Integra ESP32, ESP32-S3 con OV3660, sensores PIR, LDR, HC-SR04 y HX711, relé, buzzer y seguro SG90.

**Resultados del 3 de diciembre de 2026:** 66 pruebas automatizadas aprobadas (2.863 s, salida 0) y diez ciclos de recepción exitosos reportados por el equipo. El seguro abre con QR válido y se bloquea automáticamente después del depósito estable; la puerta se cierra manualmente. La galería y el respaldo local fueron comprobados. [Resultados y evidencias](docs/resultados.md).

## Arranque

1. Consultar el [manual de instalación](docs/manual_instalacion.md) y mantener las credenciales privadas fuera del repositorio.
2. Encender ambas ESP32 con la plataforma vacía para la tara.
3. Abrir **`servidor/INICIAR_SAFEDROP.cmd`**. Opción 5: recepción automática supervisada; opción 3: pruebas; opciones 1/2: validación sin apertura; opción 4: evidencias privadas.
4. Introducir la IP de la cámara. Abrir http://127.0.0.1:8083/.

Usar red privada de prueba y supervisión presencial. El estado del seguro corresponde a la orden emitida, no a medición física. No publicar credenciales ni fotografías privadas.

## Organización

| Carpeta | Contenido |
|---|---|
| [firmware](firmware/README.md) | Programa definitivo ESP32, cámara, HAL y pruebas individuales |
| [servidor](servidor/README.md) | Arranque, MQTT, visión artificial, QR, sincronización y pruebas automatizadas |
| [interfaz](interfaz/README.md) | Centro de monitoreo |
| [firebase](firebase/esquema.md) | Estructura y reglas de datos |
| [hardware](hardware/diagrama_electrico.md) | Esquema electrónico y [tabla HAL](hardware/tabla_hal.md) |
| [docs](docs/README.md) | Reporte, instalación, manual de usuario y resultados |
| [media](media/README.md) | Fotografías del proceso y [evidencias finales](media/evidencias_finales/README.md) |

## Documentación

- [Reporte final](docs/reporte_final.md)
- [Manual de instalación](docs/manual_instalacion.md)
- [Manual de usuario](docs/manual_usuario.md)
- [Arquitectura y resultados](docs/resultados.md)
- [Guion de exposición](docs/guion_video.md)

Los nombres internos de protocolo, archivos auxiliares, claves, colecciones y bases locales mantienen su compatibilidad con el sistema probado. Las revisiones anteriores se conservan en el historial de Git.
