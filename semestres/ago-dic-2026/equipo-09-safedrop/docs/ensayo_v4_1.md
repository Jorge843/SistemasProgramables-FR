# SafeDrop IA V4.1 — continuidad y diagnóstico

Primera iteración de la V4.1. Se conserva el modo ensayo: no se abre el seguro,
no se usan pases reales, no se cambian los firmwares ni el arranque V3.
El panel sigue siendo local (127.0.0.1:8083). Solo capturas consentidas.

## PC del prototipo

Detener los procesos de captura, sincronización y Dashboard V3 anteriores con
Ctrl+C. No ejecutar simultáneamente el servidor QR/IA V3. Mantener Mosquitto,
monitor Firebase V3 y placas. Cerrar la vista previa de la cámara.

Desde servidor/ (sustituir IP_REAL):

    .\.venv_ia\Scripts\python.exe .\prueba_visitas_v4.py --camara IP_REAL --qr-ensayo --continuo

Anotar el nombre exacto impreso en SESION. En otra ventana desde servidor/:

    .\.venv_ia\Scripts\python.exe .\evidencias_firebase_v4.py subir --sesion NOMBRE_DE_SESION --consentimiento

En otra ventana:

    .\.venv_ia\Scripts\python.exe ..\interfaz\dashboard_safedrop_v3.py --pases-ensayo --diagnostico-local

Abrir http://127.0.0.1:8083/. El buzzer se habilita solo con el parámetro
explícito y exclusivamente en la PC del prototipo con Mosquitto local.
No usarlo si no hay una persona presente. El broker confirma recepción, no
la activación física. El relé y servo no se accionan desde el panel.
El firmware existente limita el pitido ON a 1000 ms. La prueba no simula
una autorización ni registra una entrega. No cambiar reglas ni firewall.

## PC de consulta

    .\.venv_ia\Scripts\python.exe ..\interfaz\dashboard_safedrop_v3.py

No habilitar pases ni diagnóstico activo en la PC remota. La consulta sigue
siendo de Firestore. Se puede abrir una imagen en otra pestaña o descargarla.

## Aceptación de esta iteración

- Pasar de 10 a 11 visitas en la misma ejecución (esperar fin de sesión,
  PIR en cero y enfriamiento de 15 s entre visitas).
- Verificar los once documentos en Firestore; el panel muestra solo diez
  ordenados por fecha de inicio. La galería local limita su memoria a diez.
- Confirmar que los nuevos documentos e imágenes aparecen sin refrescar.
- Pulsar una imagen y comprobar la descarga JPG.
- Diagnóstico: observar lecturas recientes y comprobar un pitido de 1 s
  con una persona presente. No confundir la recepción MQTT con prueba física.
- Comprobar que ningún pase de ensayo abre el seguro.

La sincronización revisa todos los JSON de la sesión, omite los que no
cambiaron durante esa ejecución y no borra archivos. El reinicio del
sincronizador puede volver a escribir documentos con IDs deterministas.
El modo continuo aumenta disco, lecturas y escrituras: usar en sesiones
supervisadas, vigilar cuotas Spark y limpiar evidencias según autorización.
No se ha establecido aún retención automática. Los QR reconocidos no se
conservan en fotos, pero una detección fallida puede dejar un QR visible:
usar exclusivamente pases de ensayo.

Pendientes: pruebas físicas, optimización de transferencia, política de
retención, autorización real con actuación deshabilitada, correlación de
entregas y visitas, arranque unificado y seguridad MQTT. No activar
producción ni cambiar el servo en esta iteración.

## Pruebas automatizadas

Desde servidor/:

    .\.venv_ia\Scripts\python.exe -m unittest test_qr_v4_ensayo test_evidencias_firebase_v4 test_v4_1 -v

Las pruebas nuevas simulan Firestore y publicación MQTT; no mueven hardware.
