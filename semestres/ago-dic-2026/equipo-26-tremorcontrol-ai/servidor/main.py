# Proyecto: Cuchara estabilizadora | Equipo 26
# Integrantes: Jorge Juan Antonio Flores Rodríguez (23241113); Brandon Imanol Ramírez López (23241111)
# Objetivo: Servidor web, puente serial, autorización facial y registro Firebase.

import base64
import hmac
import json
import math
import queue
import threading
import time
import uuid
import urllib.request
import urllib.error

from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from rostros import Rostros

BASE = Path(__file__).resolve().parent

CONFIG = BASE / "config.json"

PRIVADO = BASE / "privado"

WEB = BASE.parent / "interfaz" / "index.html"


class Bridge:

    def __init__(self, config):

        self.c = config

        self.lock = threading.RLock()

        self.operation_lock = threading.Lock()

        self.capture_lock = threading.Lock()

        self.log_lock = threading.Lock()

        self.serial = None

        self.serial_ok = False

        self.latest = {}

        self.last = 0

        self.events = []

        self.firebase = None

        self.firebase_ok = False

        self.demo = bool(config["demo"])

        self.pending = None

        self.camera_touched = False

        self.camera_http = urllib.request.build_opener(
            urllib.request.ProxyHandler({})
        )

        self.cloud_queue = queue.Queue(maxsize=300)

        self.last_cloud = 0

        self.face = Rostros(
            BASE,
            config["camera"],
            float(config["face_threshold"]),
            self.request_image
        )

    # ==========================================
    # ESTADO DEL SISTEMA
    # ==========================================

    def snapshot(self):

        with self.lock:

            return {
                "telemetria": self.latest.copy(),
                "en_linea": (
                    time.monotonic() - self.last < 3
                ),
                "serial": self.serial_ok,
                "firebase": self.firebase_ok,
                "demo": self.demo,
                "eventos": list(self.events[-20:])
            }

    def enqueue(self, path, value):

        try:

            self.cloud_queue.put_nowait(
                (path, value)
            )

        except queue.Full:

            pass

    def event(self, event, **values):

        doc = {
            "id": uuid.uuid4().hex,
            "tipo": event,
            "timestamp": int(time.time() * 1000),
            **values
        }

        with self.lock:

            self.events.append(doc)

            self.events = self.events[-100:]

        with self.log_lock:

            with (PRIVADO / "eventos.jsonl").open(
                "a",
                encoding="utf-8"
            ) as f:

                f.write(
                    json.dumps(
                        doc,
                        ensure_ascii=False, default=lambda v: v.item() if isinstance(v, __import__('numpy').generic) else json.JSONEncoder().default(v)
                    ) + "\n"
                )

        if not self.demo:

            self.enqueue(
                "eventos/" + doc["id"],
                doc
            )

    # ==========================================
    # TELEMETRIA
    # ==========================================

    def telemetry(self, t):

        required = [
            "x",
            "y",
            "movimiento",
            "servo_x",
            "servo_y",
            "distancia",
            "estado",
            "comunicacion",
            "autorizado",
            "sesion",
            "pir",
            "mano"
        ]

        if not all(k in t for k in required):

            return

        for k in [
            "x",
            "y",
            "movimiento",
            "servo_x",
            "servo_y",
            "distancia"
        ]:

            if not isinstance(t[k], (int, float)):

                return

            if not math.isfinite(t[k]):

                return

        t = {
            k: t[k]
            for k in required + ["alarma", "pulso_x", "pulso_y", "servos_activos", "duty_x", "duty_y", "frecuencia_x", "frecuencia_y"]
            if k in t
        }

        t["timestamp"] = int(time.time() * 1000)

        with self.lock:

            old = self.latest

            self.latest = t

            self.last = time.monotonic()

            due = (
                self.last - self.last_cloud >= 5
                or old.get("estado") != t["estado"]
            )

            if due:

                self.last_cloud = self.last

        if not self.demo and due:

            self.enqueue("estado_actual", t)

            self.enqueue(
                "lecturas/" + uuid.uuid4().hex,
                t
            )

        if (
            old.get("estado") != t["estado"]
            or old.get("sesion") != t["sesion"]
        ):

            self.event(
                "estado",
                estado=t["estado"],
                sesion=t["sesion"],
                autorizado=t["autorizado"]
            )

    # ==========================================
    # COMANDOS ESP32
    # ==========================================

    def command(self, cmd, uid=None):

        if cmd not in ("ARM", "END"):

            raise ValueError("Comando invalido")

        if cmd == "ARM" and not self.demo:

            self.close_camera()

            deadline = time.monotonic() + 4

            while time.monotonic() < deadline:

                with self.lock:

                    if (
                        self.latest.get("comunicacion")
                        and time.monotonic() - self.last < 1
                    ):

                        break

                time.sleep(0.05)

        with self.lock:

            if self.demo:

                self.pending = cmd

            else:

                if self.capture_lock.locked():

                    raise RuntimeError("Captura en curso")

                if (
                    not self.serial_ok
                    or not self.serial
                    or time.monotonic() - self.last >= 3
                ):

                    raise RuntimeError(
                        "ESP32 sin telemetria reciente"
                    )

                if (
                    cmd == "ARM"
                    and not self.latest.get("comunicacion")
                ):

                    raise RuntimeError(
                        "MPU sin comunicacion"
                    )

                self.serial.write(
                    ("TC," + cmd + "\n").encode()
                )

                print("Comando enviado:", cmd)

        self.event(
            "solicitud_" + cmd.lower(),
            usuario_id=uid
        )

        return {
            "mensaje": (
                "Solicitud enviada. "
                "Verifica el estado de la ESP32."
            )
        }

    # ==========================================
    # VERIFICAR ESTADO ANTES DE USAR CAMARA
    # ==========================================

    def require_idle(self):

        with self.lock:

            if self.demo:

                raise RuntimeError(
                    "Desactiva el modo DEMO"
                )

            if (
                not self.serial_ok
                or not self.latest
                or time.monotonic() - self.last >= 3
            ):

                raise RuntimeError(
                    "ESP32 sin telemetria reciente"
                )

            if (
                self.latest.get("autorizado")
                or self.latest.get("sesion")
            ):

                raise RuntimeError(
                    "Finaliza la sesion antes de abrir camara"
                )

    # ==========================================
    # COMUNICACION WIFI CON CAMARA
    # ==========================================

    def camera_get(self, route, timeout=25):

        url = str(
            self.c.get("camera_url", "")
        ).rstrip("/")

        token = str(
            self.c.get("camera_token", "")
        )

        if not url.startswith("http://") or not token:

            raise RuntimeError(
                "Configura camera_url y camera_token"
            )

        req = urllib.request.Request(
            url + route,
            headers={
                "X-TC-Camera": token
            }
        )

        try:

            with self.camera_http.open(
                req,
                timeout=timeout
            ) as rsp:

                data = rsp.read(120001)

                if len(data) > 120000:

                    raise RuntimeError(
                        "Imagen demasiado grande"
                    )

                return data

        except urllib.error.HTTPError as e:

            message = e.read(300).decode(
                "utf-8",
                errors="replace"
            )

            raise RuntimeError(
                "ESP32-CAM: "
                + str(e.code)
                + " "
                + message
            )

        except (OSError, urllib.error.URLError) as e:

            raise RuntimeError(
                "Error de conexion WiFi con CAM: "
                + str(e)
            )

    def close_camera(self):

        if not self.camera_touched:

            return

        try:

            self.camera_get(
                "/close",
                timeout=3
            )

        except Exception as e:

            print("Cierre de camara:", e)

            time.sleep(2.2)

        finally:

            self.camera_touched = False

    def request_image(self):

        with self.capture_lock:

            self.require_idle()

            deadline = time.monotonic() + 2

            while (
                not self.latest.get("comunicacion")
                and time.monotonic() < deadline
            ):

                time.sleep(0.05)

            if not self.latest.get("comunicacion"):

                raise RuntimeError(
                    "MPU sin comunicacion"
                )

            self.camera_touched = True

            # TC_CAPTURA_UNICA
            try:
                data = self.camera_get("/frame")
            finally:
                self.close_camera()

            if (
                not data.startswith(b"\xff\xd8")
                or not data.endswith(b"\xff\xd9")
            ):

                raise RuntimeError(
                    "JPEG incompleto"
                )

            return data

    # ==========================================
    # GUARDAR FOTOGRAFIA EN FIREBASE
    # ==========================================

    def save_photo_cloud(
        self,
        uid,
        name,
        photo_id,
        kind
    ):

        if self.firebase is None or self.demo:

            return False

        if kind == "registro":

            path = (
                PRIVADO / "rostros" / uid / "rostro.jpg"
            )

            remote = "usuarios/" + uid

        else:

            path = (
                PRIVADO / "capturas" / (photo_id + ".jpg")
            )

            remote = "capturas/" + photo_id

        try:

            doc = {
                "usuario_id": uid,
                "nombre": name,
                "tipo": kind,
                "timestamp": int(time.time() * 1000),
                "mime": "image/jpeg",
                "foto_base64": base64.b64encode(
                    path.read_bytes()
                ).decode("ascii")
            }

            self.firebase.child(remote).set(doc)

            self.firebase_ok = True

            print("Fotografia guardada en Firebase")

            return True

        except Exception as e:

            self.firebase_ok = False

            print("Error Firebase:", e)

            return False

    # ==========================================
    # SERIAL COM6
    # ==========================================


    def run_serial(self):

        import serial

        while True:

            try:

                port = serial.Serial(
                    port=None,
                    baudrate=int(self.c["serial_baud"]),
                    timeout=0.25,
                    write_timeout=0.4,
                    dsrdtr=False,
                    rtscts=False
                )

                port.dtr = False
                port.rts = False
                port.port = self.c["serial_port"]

                port.open()

                with port:

                    with self.lock:
                        self.serial = port
                        self.serial_ok = True

                    print("==============================")
                    print("ESP32 CONECTADA")
                    print("Puerto:", port.port)
                    print("Baudios:", port.baudrate)
                    print("==============================")

                    buffer = b""
                    bytes_total = 0
                    validas = 0
                    invalidas = 0

                    informe = time.monotonic()

                    while True:

                        chunk = port.read(
                            max(1, min(port.in_waiting, 8192))
                        )

                        if chunk:

                            if bytes_total == 0:
                                print(
                                    "Primeros bytes:",
                                    repr(chunk[:100]),
                                    flush=True
                                )

                            bytes_total += len(chunk)

                            buffer += chunk

                            while b"\n" in buffer:

                                raw, buffer = buffer.split(
                                    b"\n", 1
                                )

                                indice = raw.find(b"TC_DATA,")

                                if indice < 0:
                                    continue

                                try:

                                    datos = json.loads(
                                        raw[indice + 8:]
                                    )

                                    if not isinstance(datos, dict):
                                        raise ValueError(
                                            "JSON invalido"
                                        )

                                    anterior = self.last

                                    self.telemetry(datos)

                                    if self.last == anterior:
                                        raise ValueError(
                                            "Telemetria rechazada"
                                        )

                                    validas += 1

                                    if validas == 1:
                                        print(
                                            "PRIMERA TELEMETRIA VALIDA:",
                                            datos,
                                            flush=True
                                        )

                                except Exception as e:

                                    invalidas += 1

                                    if invalidas <= 3:
                                        print(
                                            "ERROR TC_DATA:",
                                            repr(e),
                                            flush=True
                                        )

                            if len(buffer) > 16384:
                                buffer = b""

                        ahora = time.monotonic()

                        if ahora - informe >= 5:

                            print(
                                "SERIAL:",
                                port.port,
                                "bytes=", bytes_total,
                                "validas=", validas,
                                "rechazadas=", invalidas,
                                flush=True
                            )

                            informe = ahora

            except Exception as e:

                print(
                    "ERROR SERIAL:",
                    repr(e),
                    flush=True
                )

                with self.lock:
                    self.serial_ok = False
                    self.serial = None

                time.sleep(2)


    # ==========================================
    # FIREBASE
    # ==========================================

    def run_firebase(self):

        if not self.c.get("firebase_url"):

            return

        try:

            import firebase_admin

            from firebase_admin import db

            firebase_admin.initialize_app(
                options={
                    "databaseURL": self.c["firebase_url"],
                    "httpTimeout": 10
                }
            )

            self.firebase = db.reference(
                "tremorcontrol/equipo26"
            )

            print("Firebase configurado")

        except Exception as e:

            print("Firebase no configurado:", e)

            return

        while True:

            path, value = self.cloud_queue.get()

            try:

                self.firebase.child(path).set(value)

                self.firebase_ok = True

            except Exception as e:

                self.firebase_ok = False

                print("Firebase:", e)

                time.sleep(2)

    # ==========================================
    # DEMOSTRACION
    # ==========================================

    def run_demo(self):

        t = 0

        armed = False

        while True:

            with self.lock:

                cmd = self.pending

                self.pending = None

            if cmd == "ARM":

                armed = True

            elif cmd == "END":

                armed = False

            t += 0.5

            x = round(12 * math.sin(t), 2)

            y = round(7 * math.cos(t), 2)

            self.telemetry({
                "x": x,
                "y": y,
                "movimiento": abs(x) * 2,
                "servo_x": 90-y,
                "servo_y": 90+x,
                "distancia": 5 if armed else 20,
                "estado": "ACTIVO" if armed else "ESPERA",
                "comunicacion": True,
                "autorizado": armed,
                "sesion": armed,
                "pir": int(armed),
                "mano": armed
            })

            time.sleep(0.5)

    def start(self):

        PRIVADO.mkdir(exist_ok=True)

        target = (
            self.run_demo
            if self.demo
            else self.run_serial
        )

        threading.Thread(
            target=target,
            daemon=True
        ).start()

        if not self.demo:

            threading.Thread(
                target=self.run_firebase,
                daemon=True
            ).start()


# ======================================================
# TC_HISTORIAL_V2
# HISTORIAL PERSONALIZADO DE MOVIMIENTOS
# ======================================================

from historial import HistorialMovimientos


class BridgeHistorial(Bridge):

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.historial_movimientos = HistorialMovimientos(
            BASE / "privado" / "historial",
            self.enqueue
        )

        print("HISTORIAL PERSONALIZADO DISPONIBLE")


    def command(
        self,
        cmd,
        uid=None,
        guardar_movimiento=False
    ):

        preparada = False

        with self.lock:

            if cmd == "ARM":

                if not self.latest.get("sesion"):

                    if not self.latest.get("autorizado"):

                        self.historial_movimientos.arm(
                            uid,
                            guardar_movimiento
                        )

                        preparada = True

                    elif uid is None:

                        self.historial_movimientos.cancelar_pendiente()

            elif cmd == "END":

                self.historial_movimientos.cancelar_pendiente()

        try:

            return super().command(cmd, uid)

        except Exception:

            if preparada:

                with self.lock:

                    self.historial_movimientos.cancelar_pendiente()

            raise


    def telemetry(self, t):

        with self.lock:

            anterior = self.last

        respuesta = super().telemetry(t)

        with self.lock:

            if (
                not self.demo
                and self.last != anterior
                and self.latest
            ):

                self.historial_movimientos.sample(
                    dict(self.latest)
                )

        return respuesta


Bridge = BridgeHistorial



# ==========================================
# SERVIDOR WEB
# ==========================================

def serve(bridge):

    class Handler(BaseHTTPRequestHandler):

        def log_message(self, *args):

            pass

        def authorized(self):

            expected = "Basic " + base64.b64encode(
                (
                    "admin:"
                    + bridge.c["admin_password"]
                ).encode()
            ).decode()

            if hmac.compare_digest(
                self.headers.get("Authorization", ""),
                expected
            ):

                return True

            self.send_response(401)

            self.send_header(
                "WWW-Authenticate",
                'Basic realm="Cuchara estabilizadora local"'
            )

            self.end_headers()

            return False

        def respond(self, obj, status=200):

            data = json.dumps(
                obj,
                ensure_ascii=False, default=lambda v: v.item() if isinstance(v, __import__('numpy').generic) else json.JSONEncoder().default(v)
            ).encode()

            self.send_response(status)

            self.send_header(
                "Content-Type",
                "application/json; charset=utf-8"
            )

            self.send_header(
                "Cache-Control",
                "no-store"
            )

            self.end_headers()

            self.wfile.write(data)

        def send_file(self, path, content_type):

            self.send_response(200)

            self.send_header(
                "Content-Type",
                content_type
            )

            self.send_header(
                "Cache-Control",
                "no-store"
            )

            self.end_headers()

            self.wfile.write(path.read_bytes())

        # ==================================
        # GET
        # ==================================

        def do_GET(self):

            if not self.authorized():

                return

            if self.path == "/":

                self.send_file(
                    WEB,
                    "text/html; charset=utf-8"
                )

            elif self.path == "/api/estado":

                self.respond(
                    bridge.snapshot()
                )

            elif self.path.startswith("/api/foto/"):

                nid = self.path.split("/")[-1]

                if (
                    len(nid) != 32
                    or any(
                        c not in "0123456789abcdef"
                        for c in nid
                    )
                ):

                    return self.respond(
                        {"error": "No encontrado"},
                        404
                    )

                photo = (
                    PRIVADO / "capturas" / (nid + ".jpg")
                )

                if not photo.is_file():

                    photo = (
                        PRIVADO / "rostros" / nid / "rostro.jpg"
                    )

                if not photo.is_file():

                    return self.respond(
                        {"error": "No encontrado"},
                        404
                    )

                self.send_file(
                    photo,
                    "image/jpeg"
                )

            else:

                self.respond(
                    {"error": "No encontrado"},
                    404
                )

        # ==================================
        # POST
        # ==================================

        def do_POST(self):

            if not self.authorized():

                return

            if (
                self.headers.get("X-TC") != "local"
                or self.headers.get(
                    "Content-Type", ""
                ).split(";")[0] != "application/json"
            ):

                return self.respond(
                    {"error": "Solicitud invalida"},
                    403
                )

            try:

                n = int(
                    self.headers.get("Content-Length", "0")
                )

                if n < 0 or n > 4096:

                    raise ValueError(
                        "Solicitud demasiado grande"
                    )

                data = json.loads(
                    self.rfile.read(n)
                )

                with bridge.operation_lock:

                    # ABRIR CAMARA

                    if self.path == "/api/camara/preview":

                        bridge.require_idle()

                        result = bridge.face.preview()

                    # CERRAR CAMARA

                    elif self.path == "/api/camara/cerrar":

                        bridge.close_camera()

                        bridge.face.clear_preview()

                        result = {
                            "mensaje": "Camara cerrada"
                        }

                    # REGISTRAR ROSTRO

                    elif self.path == "/api/registrar":

                        if data.get("consentimiento") is not True:

                            raise ValueError(
                                "Se requiere consentimiento"
                            )

                        bridge.require_idle()

                        nombre = str(
                            data.get("nombre", "")
                        ).strip()

                        uid = bridge.face.registrar(
                            nombre,
                            data.get("frame_id")
                        )

                        bridge.close_camera()

                        cloud = data.get("firebase") is True

                        saved = (
                            bridge.save_photo_cloud(
                                uid,
                                nombre,
                                uid,
                                "registro"
                            )
                            if cloud
                            else False
                        )

                        msg = "Rostro registrado localmente"

                        if saved:

                            msg += " y guardado en Firebase"

                        elif cloud:

                            msg += "; fallo Firebase"

                        result = {
                            "mensaje": msg,
                            "id": uid,
                            "foto_id": uid,
                            "firebase_guardado": saved
                        }

                        bridge.event(
                            "registro_rostro",
                            usuario_id=uid,
                            firebase_guardado=saved
                        )

                    # RECONOCER Y AUTORIZAR

                    elif self.path == "/api/reconocer":

                        if data.get("consentimiento") is not True:
                            raise ValueError("Se requiere consentimiento")
                        bridge.require_idle()

                        result = bridge.face.reconocer(
                            guardar=data.get("guardar") is True,
                            frame_id=data.get("frame_id")
                        )

                        bridge.close_camera()

                        if result["match"]:

                            result.update(
                                bridge.command(
                                    "ARM",
                                    result["id"], guardar_movimiento=data.get("guardar_movimiento") is True
                                )
                            )

                            if (
                                result.get("foto_id")
                                and data.get("firebase") is True
                            ):

                                result["firebase_guardado"] = (
                                    bridge.save_photo_cloud(
                                        result["id"],
                                        result["nombre"],
                                        result["foto_id"],
                                        "sesion"
                                    )
                                )

                        bridge.face.clear_preview()

                        bridge.event(
                            "reconocimiento",
                            coincidencia=result["match"],
                            usuario_id=result.get("id"),
                            foto_id=result.get("foto_id")
                        )

                    # AUTORIZACION MANUAL

                    elif self.path == "/api/manual":

                        result = bridge.command("ARM")

                        bridge.face.clear_preview()

                    # FINALIZAR SESION

                    elif self.path == "/api/terminar":

                        result = bridge.command("END")

                        bridge.face.clear_preview()

                    else:

                        return self.respond(
                            {"error": "No encontrado"},
                            404
                        )

                self.respond(result)

            except Exception as e:

                self.respond(
                    {"error": str(e)},
                    400
                )

    httpd = ThreadingHTTPServer(
        ("127.0.0.1", 8000),
        Handler
    )

    print("==============================")
    print("     CUCHARA ESTABILIZADORA")
    print("          SPRINT 3")
    print("==============================")
    print("SERVIDOR WEB ACTIVO")
    print("http://127.0.0.1:8000")
    print("==============================")

    try:

        httpd.serve_forever()

    except KeyboardInterrupt:

        print("Servidor detenido")

    finally:

        httpd.server_close()


if __name__ == "__main__":

    config = json.loads(
        CONFIG.read_text(
            encoding="utf-8-sig"
        )
    )

    if (
        config["admin_password"] == "CAMBIAR"
        or len(config["admin_password"]) < 10
    ):

        raise SystemExit(
            "Configura una clave de administrador valida"
        )

    bridge = Bridge(config)

    bridge.start()

    serve(bridge)