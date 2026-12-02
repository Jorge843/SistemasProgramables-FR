# SafeDrop IA V4.3 — respaldo local y actividad

El CMD existente inicia la actualización. Detener los cuatro servicios anteriores,
actualizar la rama safedrop-desarrollo y ejecutar las pruebas antes de arrancar.
No se modifica firmware ni se activa el servo.

## Fotografía de autorización
Solo para AUTORIZADO_V42_SIN_APERTURA se guarda la captura original JPEG en
%USERPROFILE%\SafeDrop_privado\evidencias_qr_local\<sesion>\<visita>_01.jpg
(el número corresponde al intento). No se guarda la ruta en Firestore, ni se
ofrece la fotografía por HTTP. La galería de Firebase conserva exactamente el
comportamiento anterior. No se recuperan imágenes descartadas de visitas pasadas.
Solo pruebas consentidas y pases V4.2 de validación. El JPEG contiene el QR ya
consumido; restringir acceso a la carpeta y eliminarlo cuando deje de ser necesario.
No se añadió retención automática; las otras fotos con QR no decodificado aún
podrían mostrarlo, por lo que no deben usarse credenciales reales.

## Actividad y vínculo
El capturador y monitor reciben del CMD la misma sesión. El capturador publica
un marcador local de visita con intervalo monotónico limitado a 100 s y lo
retira al finalizar. Cuando el monitor recibe DEPOSITO_DETECTADO consulta ese
contexto; registra visita_id y asociacion_visita en la colección entregas
existente. No se crean entregas simuladas ni se confunde un QR válido con un
depósito. Un vínculo temporal no acredita identidad o causalidad; un cierre
ordenado no verifica físicamente el seguro. Si no hay contexto válido, no
se asigna visita; si el capturador termina abruptamente el contexto puede
persistir hasta su caducidad. No se vinculan retrospectivamente los registros
históricos ni se altera el firmware. Sin evento MQTT real no aparece depósito.
Actividad muestra las diez visitas y diez depósitos más recientes, con sus
decisiones QR y órdenes de bloqueo si existen, sin añadir consultas Firestore.
La consulta de entregas conserva su intervalo de 120 s.

## Pruebas
Desde servidor:
    .\.venv_ia\Scripts\python.exe -m unittest test_qr_v4_ensayo test_evidencias_firebase_v4 test_v4_1 test_qr_v42 test_vista_qr_v42 test_historial_v43 -v

Después arrancar INICIAR_SAFEDROP_V4.cmd, generar un QR de prueba nuevo,
validarlo, comprobar JPEG local y ausencia de esa foto en Firebase. Revisar
Actividad. El vínculo físico queda por probar cuando exista un evento de
depósito real del firmware; no forzar el servo ni publicar eventos falsos
en el broker del prototipo.
