# SafeDrop V4 — evidencias privadas en Firebase (ensayo)

No modifica los firmwares, servidor V3, reglas desplegadas ni dashboard V2.
Solo usar con integrantes que consientan las capturas y QR de ejemplo que no
autoricen acceso. La captura V4 no publica comandos del seguro. Un QR no
reconocido puede aparecer en una imagen: no usar pases reales en este ensayo.
No subir imagenes de terceros ni credenciales a GitHub.

## En la computadora con el prototipo

Desde servidor/, con el broker y placas activos, detener servidor QR/IA V3
y cerrar vistas previas. Ejecutar primero las pruebas locales:

    .\.venv_ia\Scripts\python.exe -m unittest test_evidencias_firebase_v4 -v

Iniciar prueba_visitas_v4.py --camara IP_REAL como se indica en ensayo_v4.md.
En otra ventana PowerShell desde servidor/ identificar la sesion nueva:

    Get-ChildItem .\resultados_visitas_v4_local -Directory | Sort-Object LastWriteTime -Descending | Select-Object Name,LastWriteTime

Comprobar el nombre de la carpeta de esta ejecucion. No elegir sesiones
anteriores ni iniciar dos sincronizadores de la misma sesion. Sustituir
NOMBRE_SESION por ese nombre exacto:

    .\.venv_ia\Scripts\python.exe .\evidencias_firebase_v4.py subir --sesion NOMBRE_SESION --consentimiento

Cada cinco segundos se comprueban los JSON de hasta diez visitas de esa
sesion, se suben JPEG de hasta 100 KiB (cinco por visita) y metadatos.
Los identificadores deterministas evitan crear duplicados al reintentar.
Cada cambio se confirma atomicamente en un lote; no se marcan cambios como
enviados si Firestore falla. No borra datos existentes. Si cambia la sesion
hay que detener y volver a arrancar el sincronizador con el nuevo nombre.
Las capturas locales no se bloquean por fallos de la nube.

## En cualquiera de las dos computadoras

Con las dependencias existentes y credencial propia del proyecto en
SafeDrop_privado/firebase_key.json (o GOOGLE_APPLICATION_CREDENTIALS):

    .\.venv_ia\Scripts\python.exe .\evidencias_firebase_v4.py galeria

Abrir http://127.0.0.1:8082/ en su navegador. La galeria lee Firestore, no
la carpeta local de la otra computadora. Muestra hasta diez visitas,
actualiza cada 20 segundos y no requiere abrir el puerto en el firewall.
Solo accesible en localhost. No es una aplicacion remota autenticada.
Cerrar la galeria cuando no se use: las consultas automaticas consumen cuota.

Colecciones independientes: visitas_v4_ensayo (metadatos) y
evidencias_v4_ensayo (JPEG binario, fecha, visita, bytes).
Aparecen al confirmar la primera subida. Firestore muestra el campo binario
en consola, no una galeria visual. No requiere Storage ni cambiar reglas.
El administrador debe borrar documentos de ambas colecciones de ensayo
al acabar las pruebas y eliminar los JPG/JSON locales que ya no se necesiten.
No se ha implementado limpieza automatica; no habilitar TTL ni facturacion
para este ensayo. No se usa QR real hasta implementar redaccion y autorizacion.

## Verificacion

- Captura PIR produce varias imagenes y JSON.
- Sincronizador muestra Firebase OK con cantidad de imagenes.
- Ambas computadoras visualizan las mismas fotos sin pulsar actualizar.
- No hay duplicados por reinicio ni imagen para QR reconocido.
- El servo no recibe ordenes desde estos programas.
- Ctrl+C detiene cada proceso. Para recuperar V3, detener tambien el
  capturador experimental y arrancar el sistema habitual.

Codigo experimental: requiere ejecutar pruebas unitarias, probar Firestore
con credenciales reales y verificar el hardware antes de integrarlo a V3.
