# SafeDrop — Servidor QR, IA, Firebase y Dashboard V5.0

## Arranque actual

Abrir `INICIAR_SAFEDROP_V4.cmd`. Opción 5: integración V5 con servo, red privada y supervisión; opción 3: batería de 66 pruebas; opciones 1/2: validación sin apertura; opción 4: evidencias privadas. Panel local en http://127.0.0.1:8083/. [Manual V5](../docs/integracion_v50.md) y [cierre V5.1](../docs/cierre_v51.md).

El lanzador inicia monitor Firebase, captura QR/YOLO, sincronizador de evidencias y dashboard. No ejecutar versiones antiguas simultáneamente.

## Referencia histórica V3

Objetivo: validar QR de un solo uso antes de ordenar apertura y detectar personas con YOLO11n de manera independiente. Integrantes: Alan Medina Rivas (23240436), Victor Hugo Ojeda Cabrera (23240390), equipo 09.

```powershell
cd "$env:USERPROFILE\SistemasProgramables\semestres\ago-dic-2026\equipo-09-safedrop\servidor"
py -3.14 -m venv .venv_ia
.\.venv_ia\Scripts\python.exe -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
.\.venv_ia\Scripts\python.exe -m pip install -r requirements_firebase.txt
.\.venv_ia\Scripts\python.exe -m unittest test_qr_autorizacion_http -v
.\.venv_ia\Scripts\python.exe generar_qr_http.py
start qr_autorizado_http.png
$env:SAFEDROP_CAMARA_IP = "IP_ACTUAL_DE_LA_CAMARA"
$env:SAFEDROP_BROKER_IP = "127.0.0.1"
.\.venv_ia\Scripts\python.exe servidor_safedrop_ia.py
```

Cerrar el visor del QR anterior antes de generar uno nuevo; si Windows impide sobrescribirlo, cerrar el visor y eliminar solamente el PNG anterior. No borrar la base SQLite. El pase tiene 30 minutos y un uso. El módulo puente_camara_http.py procesa únicamente safedrop/camara/foto y descarta mensajes retenidos; comprueba IP, ruta, tamaño BMP y dimensiones; usa ZBarSymbol.QRCODE y timeout de red de 30 s. El servidor integrado procesa QR e IA por canales separados. No se captura evidencia adicional al abrir. Valida/consume el pase y publica ABRIR y AUTORIZADO; RECHAZADO para códigos no válidos y SIN_QR cuando no se reconoce ninguno.

El equipo verificó apertura física con QR válido y rechazo de reutilizado, además de los cinco avisos sonoros, ausencia de tercera captura y depósito HX711. Pruebas unitarias de caducado, desconocido y uso único aprobadas anteriormente; las dos primeras corresponden a pruebas unitarias, no a pruebas físicas reportadas.

Limitaciones: LAN sin autenticación fuerte; URL de foto mutable, sin identificador de captura; no garantía de entrega física por confirmación MQTT. Ejecutar únicamente servidor_safedrop_ia.py, que importa el puente QR. No ejecutar otros servidores QR/IA al mismo tiempo. Firebase integrado mediante monitor separado y Dashboard V2 local. Los comandos manuales anteriores son una alternativa: no ejecutarlos además del script de arranque.

## IA independiente

Entorno probado por el equipo: Python 3.14, PyTorch 2.15.0+cpu, Ultralytics 8.4.220, pyzbar 0.1.9. YOLO11n preentrenado, clase person (0), confianza mínima provisional 0.25. El modelo se descarga al primer arranque. Nuevo movimiento PIR → espera de 3 s → captura IA identificada → descarga y validación BMP 320×240 → inferencia CPU → safedrop/ia/resultado (JSON) → PERSONA al buzzer si procede. Intervalo mínimo 30 s y espera de captura 90 s. El QR tiene prioridad en la cola, pero una transferencia en curso puede retrasarlo; no depende de la IA. Los JPG original y resultado se sobrescriben en resultados_ia_local/. No publicar fotografías, modelos descargados ni el entorno virtual. Se realizaron pruebas de detección con personas reales. YOLO reconoce la clase persona; la identidad y autorización no se determinan por IA.

## Firebase — monitor V3

Instalar en el entorno existente:

```powershell
.\.venv_ia\Scripts\python.exe -m pip install -r requirements_firebase.txt
$env:GOOGLE_APPLICATION_CREDENTIALS = "$env:USERPROFILE\SafeDrop_privado\firebase_key.json"
$env:SAFEDROP_BROKER_IP = "127.0.0.1"
Start-Process -FilePath ".\.venv_ia\Scripts\python.exe" -ArgumentList "monitor_firebase_v3.py"
```

Ejecutar desde servidor/. Crear Firestore Standard en modo producción y mantener credenciales fuera de Git. El monitor espera credenciales del proyecto de pruebas safedrop-19a51 (constante PROYECTO). Usar solo una instancia del monitor; iniciar antes de las ESP32 para recibir sus estados iniciales. El servidor IA/QR se ejecuta aparte, como antes. No guardar claves en código ni modificar las reglas para hacer pública la base.

- sensores: historial cada 60 s; estado_actual/sensores: última captura, con edad y campos null si superan 30 s. estado_actual/dispositivos: relé, seguro, cámara y conexión del monitor a MQTT.
- eventos_ia: estado, número de personas, confianza y tiempo de inferencia; autorizaciones: resultado QR, sin guardar el pase; entregas: depósito y orden de bloqueo en el mismo documento, peso total, base y estimación (HX711_FIRMWARE cuando hay detalle válido).
- El monitor no publica órdenes. Las fotografías se conservan localmente; no se usa Cloud Storage. Cola de eventos limitada y en RAM, sin garantía de recuperación tras reinicio; desconexiones pueden impedir asociar el cierre con el depósito. No se vinculan autorizaciones y entregas por un identificador común. El peso es estimado y el cierre físico no se verifica electrónicamente.

Pruebas reportadas: lectura/escritura real, V2 sensores/IA/QR autorizado y rechazado/depósito/bloqueo/dispositivos; V3 registro de entregas consecutivas con peso de referencia e incremento, actualización del mismo documento al bloquear. El alcance registrado no incluye inactividad prolongada ni estabilidad a largo plazo.

## Dashboard V2 y arranque automático

En la instalación funcional, ejecutar `INICIAR_SAFEDROP.cmd` desde servidor/ o:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\iniciar_safedrop.ps1
```

El archivo requirements_firebase.txt ya incluye requirements_ia.txt y requirements.txt, incluido qrcode[pil]. No hace falta un entorno virtual adicional. La aplicación local http://127.0.0.1:8080/ tiene resumen, cámara e IA, pases QR temporales de un uso y un historial reciente con exportación CSV. No publica MQTT ni añade capturas automáticas. El pase usa la misma base SQLite del servidor QR. La ruta /api/salud confirma el servicio HTTP, no la disponibilidad de Firestore ni el estado físico del seguro. Las imágenes IA locales se sobrescriben y no se vinculan de forma inequívoca a una entrega.

El equipo confirmó el 28 de noviembre de 2026 que el arranque en Windows, el dashboard corregido, QR, IA, apertura, detección de depósito y bloqueo automático funcionan en el prototipo. Las pruebas documentan el funcionamiento integrado del prototipo. Ver [LEEME.txt](LEEME.txt).

## Rutas tras la reorganización

El código integrado reside en `ia/servidor_safedrop_ia.py`; las entradas `servidor_safedrop_ia.py` y `mqtt_bridge.py` inician la misma aplicación, nunca ambas. La interfaz reside en `../interfaz/dashboard_safedrop_v2.py`; su entrada original permanece en servidor/. No se mueven SQLite, entorno virtual, credenciales, modelos o evidencias locales. Ejecutar desde servidor/.
