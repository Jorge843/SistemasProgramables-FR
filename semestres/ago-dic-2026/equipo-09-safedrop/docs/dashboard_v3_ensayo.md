# SafeDrop IA V4 — Dashboard V3 y QR automatico de ensayo

No sustituye V2 ni acciona el servo. Las autorizaciones de ensayo usan
una SQLite independiente (qr_autorizados_v4_ensayo.sqlite3, ignorada por Git).
Los pases de produccion no se aceptan en este ensayo. No usar QR reales
en las capturas; solo personas que acepten ser fotografiadas.

## PC con prototipo

Actualizar repositorio. Desde servidor/:

    .\.venv_ia\Scripts\python.exe -m unittest test_qr_v4_ensayo test_evidencias_firebase_v4 -v

Detener el servidor QR/IA V3, cerrar vistas previas, mantener Mosquitto,
monitor Firebase y las placas. Ejecutar en terminal separada:

    .\.venv_ia\Scripts\python.exe .\prueba_visitas_v4.py --camara IP_REAL --qr-ensayo

Seguir evidencias_firebase_v4.md para iniciar sincronizador con la sesion
nueva. En otra terminal desde servidor/:

    .\.venv_ia\Scripts\python.exe ..\interfaz\dashboard_safedrop_v3.py --pases-ensayo

Abrir http://127.0.0.1:8083/. Generar un QR de ensayo, mostrarlo ante la
camara tras activar PIR. No se pulsa captura. Si se reconoce y es vigente,
el capturador muestra AUTORIZADO_ENSAYO y lo consume en la base de ensayo.
El resultado aparece en la visita sincronizada. Probar otro acercamiento
despues de finalizar la visita y esperar el enfriamiento; el QR anterior
debe indicar YA_UTILIZADO. Probar caducado, desconocido y varios QR.
No se guardan fotos con QR reconocido y no se publica ninguna orden de
apertura. Si la lectura no se logra, revisar campo visual y latencia.

## PC sin prototipo

Desde servidor/, con credencial propia del proyecto:

    .\.venv_ia\Scripts\python.exe ..\interfaz\dashboard_safedrop_v3.py

Abrir http://127.0.0.1:8083/. Solo consulta, no emite pases. Las tarjetas
muestran reportes recientes del monitor V3; no confirman posicion fisica.
El historial de peso y entregas conserva datos de V3. Las visitas son las
de Firestore V4, no se mezclan con entregas reales. Se consultan hasta diez
visitas; actualizacion cada 20 s con pestaña visible. Las fotos se mantienen
en memoria hasta que se cierre el servidor o se desplace la entrada de cache.
Cerrar el panel al terminar para evitar consumir cuota.

## Pendientes de integracion

Validar pruebas unitarias y hardware, latencia, lectura de QR y subida.
Antes de habilitar apertura real: comprobar broker autenticado y restringido,
estado y antiguedad de lecturas, peso previo valido, pase real de un uso,
ausencia de otra entrega y confirmacion de orden. No asumir cierre fisico
sin sensor de posicion. Mantener V2 y el arranque habitual como respaldo.
