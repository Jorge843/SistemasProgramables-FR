# ============================================
# Proyecto: SafeDrop IA
# Archivo: servidor_safedrop_ia.py
# Objetivo: Procesar QR e IA independientes via MQTT y HTTP.
# Equipo: 09 - Alan Medina Rivas (23240436); Victor Hugo Ojeda Cabrera (23240390)
# Materia: Sistemas Programables - ISC TecNM Leon
# Semestre: ago-dic-2026
# ============================================

# Proyecto: SafeDrop | Equipo 09 | Sistemas Programables
# Objetivo: detectar personas por PIR + YOLO sin cambiar autorizacion QR.
# Usa el puente QR ya validado; no ejecutar otro servidor QR/IA a la vez.
import os
import queue
import secrets
import time
import json
from pathlib import Path

import cv2
import numpy as np
import requests
import paho.mqtt.client as mqtt
from ultralytics import YOLO
import puente_camara_http as qr

PIR = 'safedrop/sensores/pir'
CAMARA_CMD = 'safedrop/camara/cmd'
CAMARA_IA = 'safedrop/camara/ia'
RESULTADO = 'safedrop/ia/resultado'
BUZZER = 'safedrop/buzzer/cmd'
CONFIANZA = 0.25  # Umbral provisional de pruebas, no autenticacion.
ESPERA_LUZ = 3.0  # Permitir actualizacion LDR/rele antes de pedir foto.
PAUSA_IA = 30.0  # Evitar capturas repetidas por movimiento continuo.
ESPERA_FOTO = 90.0
CARPETA = Path(__file__).resolve().parents[1] / 'resultados_ia_local'


def analizar(modelo, url, esperada):
    if url != esperada:
        raise ValueError('URL IA no corresponde a la solicitud')
    with requests.Session() as sesion:
        sesion.trust_env = False
        with sesion.get(url, timeout=(5, 30), stream=True,
                        allow_redirects=False) as respuesta:
            if respuesta.status_code != 200:
                raise RuntimeError(f'HTTP {respuesta.status_code}')
            datos = bytearray()
            inicio = time.monotonic()
            for bloque in respuesta.iter_content(8192):
                datos.extend(bloque)
                if len(datos) > 230454 or time.monotonic() - inicio > 90:
                    raise ValueError('Transferencia fuera de limite')
    if (len(datos) != 230454 or datos[:2] != b'BM'
            or int.from_bytes(datos[2:6], 'little') != len(datos)):
        raise ValueError('BMP incompleto o invalido')
    imagen = cv2.imdecode(np.frombuffer(datos, dtype=np.uint8), cv2.IMREAD_COLOR)
    if imagen is None or imagen.shape[:2] != (240, 320):
        raise ValueError('Se esperaba una imagen 320 x 240')
    inicio = time.perf_counter()
    r = modelo.predict(source=imagen, classes=[0], conf=CONFIANZA,
                       imgsz=640, device='cpu', verbose=False)[0]
    confianzas = [round(float(c.conf.item()) * 100, 2) for c in r.boxes]
    resultado = {'estado': 'PERSONA_DETECTADA' if confianzas else 'SIN_PERSONA',
                 'personas': len(confianzas), 'confianzas_pct': confianzas,
                 'tiempo_ia_s': round(time.perf_counter() - inicio, 3)}
    try:
        CARPETA.mkdir(exist_ok=True)
        for nombre, img in [('original.jpg', imagen), ('resultado.jpg', r.plot())]:
            if not cv2.imwrite(str(CARPETA / nombre), img):
                print('No se pudo guardar:', nombre)
    except Exception as exc:
        print('No se pudo guardar imagen local:', exc)
    return resultado


def avisar(cliente, resultado):
    print('IA:', json.dumps(resultado, ensure_ascii=False), flush=True)
    cliente.publish(RESULTADO, json.dumps(resultado), qos=0, retain=False)
    if resultado['estado'] == 'PERSONA_DETECTADA':
        cliente.publish(BUZZER, 'PERSONA', qos=0, retain=False)
        print('Aviso IA: cuatro pitidos breves; no se ordena ABRIR.', flush=True)


def main():
    if not qr.CAMERA_IP:
        raise SystemExit('Configura SAFEDROP_CAMARA_IP con la IPv4 de la camara')
    print('=== SAFEDROP - QR + IA INDEPENDIENTE ===', flush=True)
    try:
        modelo = YOLO('yolo11n.pt')
    except Exception as exc:
        modelo = None
        print('IA no disponible; QR sigue habilitado:', exc, flush=True)
    eventos = queue.Queue(maxsize=100)
    cliente = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2,
                          client_id='safedrop_servidor_ia')

    def on_connect(c, u, flags, reason_code, properties):
        if reason_code.is_failure:
            print('Error MQTT:', reason_code, flush=True)
        else:
            c.subscribe([(qr.TOPICO_FOTO, 0), (PIR, 0), (CAMARA_IA, 0)])

    def on_subscribe(c, u, mid, reason_codes, properties):
        if any(x.is_failure for x in reason_codes):
            print('Error de suscripcion MQTT', flush=True)
        else:
            print('MQTT conectado. Esperando PIR o fotografia QR...', flush=True)

    def on_message(c, u, mensaje):
        if mensaje.retain:
            return
        if mensaje.topic == qr.TOPICO_FOTO:
            qr.on_message(c, u, mensaje)  # Misma validacion y cola QR original.
            return
        if mensaje.topic in (PIR, CAMARA_IA):
            try:
                eventos.put_nowait((time.monotonic(), mensaje.topic,
                                    mensaje.payload.decode('utf-8').strip()))
            except (queue.Full, UnicodeError):
                pass

    cliente.on_connect = on_connect
    cliente.on_subscribe = on_subscribe
    cliente.on_message = on_message
    cliente.connect(qr.BROKER, 1883, keepalive=60)
    cliente.loop_start()
    pir_anterior = 0
    programada = None
    solicitud = None  # (URL esperada, hora de envio)
    ultima = -float('inf')
    try:
        while True:
            # QR tiene prioridad en la cola. No depende del resultado IA.
            try:
                url = qr.pendientes.get_nowait()
            except queue.Empty:
                pass
            else:
                try:
                    qr.procesar(url, cliente)
                except Exception as exc:
                    print('Error QR:', exc, flush=True)
                continue

            ahora = time.monotonic()
            if solicitud and ahora - solicitud[1] > ESPERA_FOTO:
                solicitud = None
                avisar(cliente, {'estado': 'ERROR_IA', 'motivo': 'timeout_captura'})
            if programada is not None and ahora >= programada:
                programada = None
                if cliente.is_connected() and modelo is not None:
                    identificador = secrets.token_hex(6)
                    url = f'http://{qr.CAMERA_IP}/ia/{identificador}.bmp'
                    info = cliente.publish(CAMARA_CMD, 'IA:' + identificador,
                                           qos=0, retain=False)
                    ultima = ahora
                    if info.rc == mqtt.MQTT_ERR_SUCCESS:
                        solicitud = (url, ahora)
                        print('PIR: solicitando fotografia IA...', flush=True)
                    else:
                        avisar(cliente, {'estado': 'ERROR_IA', 'motivo': 'mqtt'})
            try:
                marca, topico, valor = eventos.get(timeout=0.1)
            except queue.Empty:
                continue
            if topico == PIR and valor in ('0', '1'):
                pir = int(valor)
                if (pir and not pir_anterior and modelo is not None
                        and solicitud is None and programada is None
                        and marca >= ultima + PAUSA_IA
                        and time.monotonic() - marca <= 5):
                    programada = time.monotonic() + ESPERA_LUZ
                    print('PIR: movimiento; esperando iluminacion...', flush=True)
                pir_anterior = pir
            elif topico == CAMARA_IA and solicitud:
                if valor != solicitud[0] or marca < solicitud[1]:
                    continue  # Ignorar respuestas atrasadas o ajenas.
                esperada = solicitud[0]
                solicitud = None
                try:
                    print('Fotografia IA recibida. Analizando...', flush=True)
                    resultado = analizar(modelo, valor, esperada)
                except Exception as exc:
                    print('Error IA:', exc, flush=True)
                    resultado = {'estado': 'ERROR_IA', 'motivo': 'captura_o_analisis'}
                avisar(cliente, resultado)
                print('Esperando movimiento nuevo o QR...', flush=True)
    except KeyboardInterrupt:
        print('\nServidor detenido')
    finally:
        cliente.disconnect()
        cliente.loop_stop()


if __name__ == '__main__':
    main()
