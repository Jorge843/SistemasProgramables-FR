# SafeDrop IA V4.2 — autorizaciones y arranque

## PC del prototipo
Actualizar safedrop-desarrollo. Detener los procesos Python anteriores con
Ctrl+C; mantener Mosquitto local y ambas ESP32 encendidas. Servo desconectado.
Plataforma vacía durante la tara. No ejecutar a la vez el servidor QR/IA V3.
La credencial safedrop-19a51 debe estar en %USERPROFILE%\SafeDrop_privado\firebase_key.json.
Desde servidor/, abrir INICIAR_SAFEDROP_V4.cmd, introducir IP actual de la
cámara y confirmar consentimiento de captura y servo desconectado.
Se comprueban dependencias, modelo, puertos, credenciales y procesos duplicados.
Se abren cuatro ventanas: monitor, captura continua, sincronización Firebase y
dashboard. La sesión se asigna automáticamente. El navegador abre 127.0.0.1:8083.
Comprobar las cuatro consolas. El arranque HTTP no prueba el hardware.
Para detener: Ctrl+C en cada ventana. No se matan procesos automáticamente.
El diagnóstico del buzzer puede deshabilitarse con -SinDiagnostico.
La segunda PC de consulta sigue usando dashboard_safedrop_v3.py sin parámetros.

## QR
Pases temporales de 30 min en qr_autorizados_v42.sqlite3 (ignorada por Git).
Se guarda SHA-256, no el código original. Base y prefijo separados de V3 y V4.1.
Consumo atómico, vigencia, formato y reutilización comprobados. Una autorización
por visita. Resultado AUTORIZADO_V42_SIN_APERTURA; no se ordena abrir ni cerrar.
No se aceptan ni consumen pases V3 reales; estos pases tampoco abren el seguro.
Firestore registra modo_qr, qr_autorizado_v42, actuacion DESHABILITADA y
resultado_qr_v42 por captura. No se registran tokens en los documentos.
Una imagen con QR reconocido no se conserva; uno no reconocido podría quedar
visible, por lo que se deben usar exclusivamente pases de prueba.

## Pruebas
Desde servidor/:
    .\.venv_ia\Scripts\python.exe -m unittest test_qr_autorizacion_http test_qr_v4_ensayo test_evidencias_firebase_v4 test_v4_1 test_qr_v42 -v

Pruebas sin placas ni servicios reales. Luego probar arranque en Windows, pase
nuevo, reutilización en otra visita, caducidad y ausencia de QR. Verificar
Firestore y galería. Modo continuo supervisado; sin retención automática aún.
Pendiente: pruebas físicas, unificación de entregas, calibración de peso,
optimización y mecanismo del seguro. No se cambia firmware ni configuración MQTT.
