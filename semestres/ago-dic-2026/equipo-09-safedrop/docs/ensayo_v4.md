# SafeDrop IA V4 — ensayo de visitas autónomas

La versión V3.6/V3.7 presentada permanece intacta. Este ensayo independiente reutiliza el comando `IA:<id>` de la cámara. No publica órdenes de actuadores, no genera ni consume pases QR, ni modifica Firebase. No ejecutar simultáneamente el servidor QR/IA habitual y este ensayo: ambos solicitarían fotografías de la misma cámara.

## Prueba 1: secuencias sin pulsar botones

1. Mantener ambas ESP32 conectadas y Mosquitto activo. Detener solo el servidor QR/IA habitual; el monitor Firebase V3 y el dashboard pueden mantenerse abiertos, pero sus imágenes corresponden a V3.
2. Desde `servidor/`, ejecutar en PowerShell (sustituir IP por la actual de Thonny):

```powershell
.\.venv_ia\Scripts\python.exe .\prueba_visitas_v4.py --camara IP_ACTUAL_CAMARA
```

3. En otra ventana desde servidor/:

```powershell
.\.venv_ia\Scripts\python.exe -m http.server 8081 --bind 127.0.0.1 --directory resultados_visitas_v4_local
```

4. Abrir http://127.0.0.1:8081/ en la PC. Esperar PIR=0, pasar frente al sensor, acercarse y retirarse. Probar con integrantes que consientan la captura y únicamente QR de ejemplo sin autorización. La cámara debe mantener su firmware V3.7. Cerrar sus pestañas de vista previa para evitar solicitudes concurrentes.
5. Verificar varias fotos en una visita, marcas de tiempo y detección QR sin apertura. El intervalo mínimo es 2 s después de terminar cada captura; la velocidad real depende de red, cámara e inferencia. Máximo 5 solicitudes, 100 s por sesión, fin después de dos resultados sin persona tras una detección, y 10 sesiones por ejecución. Se conserva una imagen anotada por captura salvo QR reconocido. La galería se actualiza cada 3 s.
6. Detener las dos ventanas del ensayo con Ctrl+C. Reiniciar el servidor habitual para recuperar la operación QR. No instalar este archivo en las placas.

Los JPG y JSON son privados, se guardan en resultados_visitas_v4_local y no se deben subir a Git. Borrar las evidencias de ensayo cuando terminen las pruebas. Se excluyen capturas con QR reconocido, pero no se garantiza que todo QR visible sea detectado; no usar pases válidos durante el ensayo.

## Diseño siguiente

- QR automático: analizar la misma imagen completa con el lector QR, conservar un pase preemitido de un solo uso y vigencia limitada, verificar sesión, distancia y estado del seguro, confirmar disponibilidad de referencia HX711, impedir una segunda apertura en la visita y distinguir consumo de pase de confirmación de orden. No conceder acceso por detectar una persona ni emitir pases para desconocidos.
- Evidencias: elegir Firestore con JPEG pequeños para el prototipo Spark o Cloud Storage si el equipo acepta Blaze. Galería privada en dashboard, actualización automática, asociación por ID de visita, límites y retención. No publicar tokens o QR ni abrir reglas.
- Interfaz: resumen automático de estado, últimas visitas y pases. Operación normal sin abrir la vista previa ni pulsar capturar. Una acción explícita para crear un pase previamente autorizado; no emitir pases automáticamente para cada PIR.
- Validar primero la secuencia sin abrir, después el reconocimiento QR, almacenamiento y galería. La activación del seguro autónomo requiere pruebas supervisadas de pases válidos, caducados, reutilizados y fallos de red/peso.

Este código es un ensayo nuevo, no una versión validada en hardware. No cambia el arranque habitual, firmware, dashboard ni la rama docente.

## Actualizacion

La opcion `--qr-ensayo` permite consumir pases de una base independiente sin accionar el seguro. Ver `dashboard_v3_ensayo.md`. El capturador sigue siendo local, y la sincronizacion opcional es un proceso separado.
