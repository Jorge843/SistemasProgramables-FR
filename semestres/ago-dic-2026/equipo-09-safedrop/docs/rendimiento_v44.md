# SafeDrop V4.4 — rendimiento

## Arranque
Mismo INICIAR_SAFEDROP_V4.cmd. El modo normal mantiene YOLO a imgsz=640,
la cámara a 320x240 y el umbral 0.25. Opcional, desde servidor/:
    .\INICIAR_SAFEDROP_V4.cmd -Rapido
Este modo usa imgsz=416 en YOLO (no modifica resolución de cámara ni QR).
Comparar detecciones de personas y tiempos antes de adoptarlo. No asumir
una mejora de precisión o velocidad sin medición. El servo sigue deshabilitado.

## Cambios
- Se mantiene una sola captura pendiente, cinco intentos y espera inicial
  de 3 s. Tras éxito, pausa mínima de 0.75 s y al menos 2 s entre inicios.
  Si falla una captura, esperar 2 s. No acelerar las solicitudes simultáneamente.
- QR conserva intentos original y ampliado; si ambos fallan, prueba contraste
  local en gris. No se cambia la validación de pases.
- Consola muestra espera de cámara, descarga, QR+YOLO y tiempo total.
- Las fotos normales se codifican a calidad 75 y solo se reduce la calidad
  si exceden 100 KiB. Si no cabe, registrar el evento sin imagen.
  El respaldo privado de autorización conserva calidad 90.
- Sincronizador escribe únicamente JPG nuevos/modificados y el documento de
  visita. Solo memoriza escrituras tras commit confirmado. Al reiniciar se
  reenvían documentos de esa sesión si se vuelve a sincronizar; IDs estables.
  No borra documentos ni imágenes históricas. No añade consultas de Firestore.
- Menos reconstrucciones de galería por depósitos no asociados a visitas visibles.
- Si queda menos de 100 MiB en alguna unidad de evidencias, el capturador
  no inicia o se detiene antes de la siguiente solicitud. Otros servicios siguen
  ejecutándose. No hay borrado automático ni política de retención todavía.
  Revisar manualmente el espacio y eliminar solo evidencias cuya conservación
  ya no sea necesaria. No borrar sesiones pendientes de sincronizar.
- Se mantiene el caché de consultas y fotos ya existente. El ahorro es de
  escrituras repetidas, no de lecturas garantizadas.

## Pruebas
    .\.venv_ia\Scripts\python.exe -m unittest test_qr_v4_ensayo test_evidencias_firebase_v4 test_v4_1 test_qr_v42 test_vista_qr_v42 test_historial_v43 test_rendimiento_v44 -v

Después comprobar al menos cinco capturas de una visita, anotar tiempos,
validar un QR nuevo y otro reutilizado en visitas distintas, verificar respaldo
local y sincronización. Comparar modo normal y rápido con escenas similares.
La red, el firmware y el tiempo de captura pueden seguir siendo el cuello
de botella. No modificar firmware, actuadores ni credenciales.
