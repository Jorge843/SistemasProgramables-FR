# SafeDrop IA V4.5 — panel y arranque

La versión actual del software integra las mejoras V4.1–V4.5. Se mantiene
el prototipo en modo de validación QR sin apertura física. Los firmwares,
credenciales, tópicos MQTT y reglas de Firebase no cambian.

## Inicio en la PC del prototipo
1. Detener las cuatro ventanas Python de la versión anterior mediante Ctrl+C.
2. Actualizar safedrop-desarrollo. Mantener las ESP32 configuradas para
   la red y el broker de esta PC, el servo desconectado y la plataforma vacía
   durante la tara. Solo capturas consentidas y pases de validación.
3. Desde servidor/, abrir INICIAR_SAFEDROP_V4.cmd con doble clic.
4. Elegir 1 (normal, YOLO 640) o 2 (rápido, YOLO 416). Introducir la IP
   actual de la cámara y confirmar las condiciones del ensayo.
5. El lanzador comprueba dependencias, credenciales privadas, duplicados y
   puertos; abre monitor, captura, sincronización y dashboard. Verificar
   MQTT conectado, Firebase OK y lecturas recientes. El puerto abierto
   no confirma por sí solo el funcionamiento de hardware.
6. Abrir http://127.0.0.1:8083/. Para detener, Ctrl+C en cada una de las
   cuatro ventanas. Mosquitto permanece activo.

El menú también permite ejecutar pruebas (3) y abrir el respaldo local
de QR (4), si ya existe. Ninguna de estas opciones necesita hardware.
Los parámetros siguen admitidos, por ejemplo:
    .\INICIAR_SAFEDROP_V4.cmd -Rapido
    .\INICIAR_SAFEDROP_V4.cmd -CamaraIP IP_REAL
Con parámetros se omite el menú. No utilizar INICIAR_SAFEDROP.cmd (V3)
simultáneamente.

## Dashboard
- Inicio: sensores y dispositivos con vigencia, historial de peso,
  indicadores de las últimas diez visitas y diez depósitos disponibles.
  Autorizadas cuenta visitas, no cantidad de lecturas QR; imágenes cuenta
  fotografías conservadas en Firestore.
- Visitas y evidencias: galería, apertura y descarga JPG.
- Actividad: cronología reciente, filtro inclusivo por fechas locales,
  tipo de evento y resultado/estado; CSV de las filas filtradas. Incluye
  fecha local y UTC, peso estimado, identificador de visita y señal de
  datos parciales. No exporta tokens QR ni fotografías. Es una descarga
  local, no una exportación de todo el histórico.
- Pases QR: 30 minutos, un solo uso, validación automática sin apertura.
- Cámara QR: vista previa por imágenes solo en la PC del prototipo.
- Diagnóstico: lecturas y prueba supervisada de buzzer. No ordena mover
  servo ni encender manualmente el relé.

Se muestra una sección por vez. Los filtros y CSV trabajan con la misma
consulta reciente, sin añadir lecturas de Firestore. El panel sigue
actualizándose automáticamente. Si hay fallo de consulta, se informa que
los datos son parciales o anteriores; ausencia de datos no equivale a cero.

En la segunda PC, desde servidor/ y con sus credenciales autorizadas:
    $env:GOOGLE_APPLICATION_CREDENTIALS = "$env:USERPROFILE\SafeDrop_privado\firebase_key.json"
    .\.venv_ia\Scripts\python.exe ..\interfaz\dashboard_safedrop_v3.py
No habilitar emisión, vista ni diagnóstico activo en la PC de consulta.

## Pruebas y alcance
La opción 3 ejecuta la batería de 53 pruebas previstas; alternativa:
    .\.venv_ia\Scripts\python.exe -m unittest test_qr_v4_ensayo test_evidencias_firebase_v4 test_v4_1 test_qr_v42 test_vista_qr_v42 test_historial_v43 test_rendimiento_v44 test_actividad_v45 -v

El equipo reportó las 46 pruebas V4.4 aprobadas y nueve capturas con
tiempos totales de 4.86 a 5.88 s (sin pausa entre solicitudes).
La V4.5 requiere ejecutar las nuevas pruebas y comprobar menú, navegación,
filtros, CSV, cámara QR y diagnóstico en Windows. No se ha reactivado el
seguro; no se certifica una entrega por una autorización. El vínculo de
depósito indica coincidencia en visita activa; el cierre es una orden.
No se añadió retención automática de fotografías. Conservar credenciales,
pases, imágenes y exportaciones fuera del repositorio y de acceso público.
