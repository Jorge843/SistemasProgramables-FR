# ============================================
# Proyecto:  Mano Robotica LSM
# Archivo:   main.py
# Objetivo:  codigo principal de la mano
# Equipo:    Mayra NAyelli González Hernández 23240399
# Materia:   Sistemas Programables — ISC TecNM León
# Semestre:  ago-dic-2026
# =============================================================================
# PROYECTO: Mano Robótica - Portal Wi-Fi Siempre Disponible (AP+STA) + MQTT
# Pines Servos: Pulgar (13), Índice (26), Medio (27), Anular (14), Meñique (12)
# Pines Sensores: PIR Out (5) | DHT11 Data (4)
# =============================================================================

import network
import socket
import machine
import time
import ujson
import esp
import ubinascii

esp.osdebug(None)

try:
    from umqtt.simple import MQTTClient
except ImportError:
    MQTTClient = None
    print("Aviso: Instala 'micropython-umqtt.simple' desde Herramientas -> Gestionar paquetes.")

try:
    import dht
except ImportError:
    dht = None

# -----------------------------------------------------------------------------
# 1. CONFIGURACIÓN WI-FI DUAL (AP SIEMPRE ACTIVO + CLIENTE STA GUARDADO)
# -----------------------------------------------------------------------------
AP_SSID = "Mano_Robotica_AP"
AP_PASS = "12345678"
ARCHIVO_WIFI = "wifi.json"

MQTT_BROKER = "broker.emqx.io"
MQTT_PORT = 1883
MQTT_CLIENT_ID = b"esp32_mano_" + ubinascii.hexlify(machine.unique_id())

TOPICO_ESTADO_ACT  = b"mano_itl/s3"
TOPICO_CMD_MANO_1  = b"mano_itl/a1/cmd"
TOPICO_CMD_MANO_2  = b"mano_itl/a2/cmd"

def cargar_credenciales():
    try:
        with open(ARCHIVO_WIFI, "r") as f:
            datos = ujson.load(f)
            return datos.get("ssid", "Mayra_GH"), datos.get("password", "MNGH_150805")
    except Exception:
        return "Mayra_GH", "MNGH_150805"

def guardar_credenciales(ssid, password):
    try:
        with open(ARCHIVO_WIFI, "w") as f:
            ujson.dump({"ssid": ssid, "password": password}, f)
    except Exception as e:
        print("Error guardando Wi-Fi:", e)

# Encender Punto de Acceso propio (Siempre disponible en http://192.168.4.1)
ap = network.WLAN(network.AP_IF)
ap.active(True)
ap.config(essid=AP_SSID, password=AP_PASS, authmode=network.AUTH_WPA_WPA2_PSK)

# Configurar interfaz Cliente (STA) para conectarse al router/celular elegido
wlan = network.WLAN(network.STA_IF)
wlan.active(True)

ssid_guardado, pass_guardado = cargar_credenciales()
conectando_wifi = False
inicio_conexion_wifi = 0
estado_wifi_txt = "Desconectado"

def iniciar_conexion_sta(ssid, password):
    global conectando_wifi, inicio_conexion_wifi, estado_wifi_txt, ssid_guardado, pass_guardado
    ssid_guardado = ssid
    pass_guardado = password
    try:
        if wlan.isconnected():
            wlan.disconnect()
        wlan.connect(ssid, password)
        conectando_wifi = True
        inicio_conexion_wifi = time.ticks_ms()
        estado_wifi_txt = "Conectando a {}...".format(ssid)
    except OSError:
        estado_wifi_txt = "Error al iniciar Wi-Fi"

print("--------------------------------------------------")
print("Red Propia (Siempre activa): {} | Pass: {}".format(AP_SSID, AP_PASS))
print("IP Fija Portal Web: http://{}".format(ap.ifconfig()[0]))
print("--------------------------------------------------")

iniciar_conexion_sta(ssid_guardado, pass_guardado)

# -----------------------------------------------------------------------------
# 2. CONFIGURACIÓN DE SENSORES (PIR DE MOVIMIENTO Y DHT11)
# -----------------------------------------------------------------------------
PIN_PIR = machine.Pin(5, machine.Pin.IN, machine.Pin.PULL_DOWN)
sensor_dht = dht.DHT11(machine.Pin(4)) if dht else None

movimiento_pir = False
temp_actual = 0.0
hum_actual = 0.0
dht_valido = False

estado_pir = 0
tiempo_pir = 0
bloqueo_pir = False

# -----------------------------------------------------------------------------
# 3. SERVOMOTORES CON LÍMITE DE SEGURIDAD PARA POLEA DEL PULGAR
# -----------------------------------------------------------------------------
PINES_SERVOS = [13, 26, 27, 14, 12]
LIMITES_SERVOS = [
    (0.0, 60.0),    # Pulgar: tope máximo 60°
    (0.0, 180.0),   # Índice
    (0.0, 180.0),   # Medio
    (0.0, 180.0),   # Anular
    (0.0, 180.0)    # Meñique
]

class ServoSmooth:
    def __init__(self, pin, min_angle=0.0, max_angle=180.0, min_us=500, max_us=2500):
        self.pwm = machine.PWM(machine.Pin(pin), freq=50)
        self.min_angle = min_angle
        self.max_angle = max_angle
        self.min_us = min_us
        self.max_us = max_us
        pos_ini = (min_angle + max_angle) / 2.0
        self.pos_actual = pos_ini
        self.pos_destino = pos_ini
        self.write_angle(pos_ini)

    def write_angle(self, angle):
        angle = max(self.min_angle, min(self.max_angle, angle))
        us = self.min_us + (angle / 180.0) * (self.max_us - self.min_us)
        duty = int((us / 20000.0) * 1023)
        self.pwm.duty(duty)

    def set_target(self, angle):
        self.pos_destino = max(self.min_angle, min(self.max_angle, angle))

    def update(self, speed=0.25):
        if abs(self.pos_actual - self.pos_destino) > 1.0:
            self.pos_actual += (self.pos_destino - self.pos_actual) * speed
            self.write_angle(self.pos_actual)
            return True
        else:
            self.pos_actual = self.pos_destino
            self.write_angle(self.pos_actual)
            return False

servos = [ServoSmooth(PINES_SERVOS[i], LIMITES_SERVOS[i][0], LIMITES_SERVOS[i][1]) for i in range(5)]

ABECEDARIO = {
    ' ': [10, 10, 10, 10, 10],
    'A': [10, 165, 165, 165, 165],
    'B': [55, 10, 10, 10, 10],
    'C': [30, 80, 80, 80, 80],
    'D': [50, 10, 160, 160, 160],
    'E': [55, 140, 140, 140, 140],
    'F': [50, 140, 10, 10, 10],
    'G': [10, 10, 165, 165, 165],
    'H': [55, 10, 10, 165, 165],
    'I': [55, 165, 165, 165, 10],
    'J': [55, 165, 165, 165, 10],
    'K': [30, 10, 10, 165, 165],
    'L': [10, 10, 165, 165, 165],
    'M': [55, 145, 145, 145, 165],
    'N': [55, 145, 145, 165, 165],
    'O': [35, 95, 95, 95, 95],
    'P': [30, 10, 80, 165, 165],
    'Q': [10, 80, 165, 165, 165],
    'R': [55, 10, 10, 165, 165],
    'S': [55, 165, 165, 165, 165],
    'T': [40, 140, 165, 165, 165],
    'U': [55, 10, 10, 165, 165],
    'V': [55, 10, 10, 165, 165],
    'W': [55, 10, 10, 10, 165],
    'X': [55, 90, 165, 165, 165],
    'Y': [10, 165, 165, 165, 10],
    'Z': [55, 10, 165, 165, 165]
}

letra_mostrada = "ABIERTA"
palabra_actual = ""
indice_letra = 0
estado_deletreo = 0
tiempo_pausa = 0

def aplicar_letra(letra, etiqueta_custom=None):
    global letra_mostrada
    l = letra.upper()
    if etiqueta_custom:
        letra_mostrada = etiqueta_custom
    else:
        letra_mostrada = "ABIERTA" if l == ' ' else l
    angulos = ABECEDARIO.get(l, ABECEDARIO[' '])
    for i in range(5):
        servos[i].set_target(angulos[i])

# -----------------------------------------------------------------------------
# 4. CLIENTE MQTT (SE ACTIVA AUTOMÁTICAMENTE AL CONECTARSE A UNA RED)
# -----------------------------------------------------------------------------
mqtt_client = None
mqtt_conectado = False

def callback_mqtt(topic, msg):
    global palabra_actual, indice_letra, estado_deletreo, letra_mostrada, estado_pir
    texto = msg.decode('utf-8', 'ignore').strip().upper()
    print("Cámara/MQTT [{}]: '{}'".format(topic.decode(), texto))

    if topic in (TOPICO_CMD_MANO_1, TOPICO_CMD_MANO_2):
        estado_pir = 0

        if '|' in texto:
            try:
                datos_ang, etiqueta = texto.split('|', 1)
                partes = [float(x.strip()) for x in datos_ang.split(',')]
                if len(partes) == 5:
                    palabra_actual = ""
                    estado_deletreo = 0
                    letra_mostrada = etiqueta.strip()
                    for i in range(5):
                        servos[i].set_target(partes[i])
                    return
            except ValueError:
                pass

        if ',' in texto:
            try:
                partes = [float(x.strip()) for x in texto.split(',')]
                if len(partes) == 5:
                    palabra_actual = ""
                    estado_deletreo = 0
                    letra_mostrada = "GESTO"
                    for i in range(5):
                        servos[i].set_target(partes[i])
                    return
            except ValueError:
                pass

        if texto == "" or texto == "ABRIR":
            palabra_actual = ""
            estado_deletreo = 0
            aplicar_letra(' ')
        elif len(texto) == 1:
            palabra_actual = ""
            estado_deletreo = 0
            aplicar_letra(texto)
        else:
            palabra_actual = texto
            indice_letra = 0
            aplicar_letra(palabra_actual[0])
            estado_deletreo = 1

def conectar_mqtt():
    global mqtt_client, mqtt_conectado
    if not MQTTClient or not wlan.isconnected():
        mqtt_conectado = False
        return
    try:
        client = MQTTClient(MQTT_CLIENT_ID, MQTT_BROKER, port=MQTT_PORT, keepalive=30)
        client.set_callback(callback_mqtt)
        client.connect()
        client.subscribe(TOPICO_CMD_MANO_1)
        client.subscribe(TOPICO_CMD_MANO_2)
        mqtt_client = client
        mqtt_conectado = True
        print("MQTT listo en {}".format(MQTT_BROKER))
    except Exception as e:
        mqtt_client = None
        mqtt_conectado = False
        print("Error MQTT:", e)

def url_decode(s):
    s = s.replace('+', ' ')
    partes = s.split('%')
    res = partes[0]
    for item in partes[1:]:
        if len(item) >= 2:
            try:
                res += chr(int(item[:2], 16)) + item[2:]
            except ValueError:
                res += '%' + item
        else:
            res += '%' + item
    return res

# -----------------------------------------------------------------------------
# 5. INTERFAZ WEB SIEMPRE DISPONIBLE + SELECTOR DE RED WI-FI
# -----------------------------------------------------------------------------
HTML_WEB = """<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Mano Robótica - Control & Red Wi-Fi</title>
    <style>
        body { font-family: Arial, sans-serif; background: #121212; color: #fff; text-align: center; padding: 14px; margin: 0; }
        h1 { color: #00e676; margin-bottom: 5px; font-size: 22px; }
        .card { background: #1e1e1e; border-radius: 12px; padding: 16px; margin: 12px auto; max-width: 500px; box-shadow: 0 4px 12px rgba(0,0,0,0.5); }
        .wifi-badge { background: #262626; padding: 8px; border-radius: 8px; font-size: 13px; margin-bottom: 10px; color: #81c784; border: 1px solid #333; }
        select, input[type=text], input[type=password] { padding: 10px; font-size: 14px; width: 82%; border-radius: 6px; border: 1px solid #444; margin: 5px 0; background: #2a2a2a; color: #fff; text-align: center; }
        .letra-box { font-size: 38px; font-weight: bold; color: #00e676; background: #102a1c; border: 2px solid #00e676; border-radius: 10px; padding: 10px; margin: 8px 0; letter-spacing: 2px; }
        .ang-txt { color: #aaa; font-size: 13px; margin-top: 4px; }
        .sensor-row { display: flex; justify-content: space-around; gap: 10px; margin: 10px 0; }
        .metric { background: #262626; border-radius: 8px; padding: 10px; flex: 1; }
        .metric-val { font-size: 20px; font-weight: bold; margin-top: 4px; }
        .temp-c { color: #ff7043; }
        .hum-c { color: #29b6f6; }
        .pir-ok { color: #81c784; }
        .pir-alerta { color: #ff5252; font-weight: bold; }
        canvas { width: 100%; height: 185px; background: #141414; border-radius: 8px; border: 1px solid #333; margin-top: 8px; }
        .legend { display: flex; justify-content: center; gap: 18px; font-size: 12px; margin-top: 6px; color: #ccc; }
        button { font-weight: bold; border: none; border-radius: 8px; cursor: pointer; }
        .btn-main { background: #00e676; color: #000; padding: 11px; width: 84%; font-size: 15px; margin-top: 6px; }
        .btn-blue { background: #29b6f6; color: #000; padding: 10px 14px; font-size: 14px; margin-top: 5px; }
        .btn-sm { background: #555; color: #fff; padding: 9px 12px; font-size: 13px; }
        img.cam { width: 100%; max-width: 450px; border-radius: 8px; border: 2px solid #333; margin-top: 8px; background: #000; min-height: 180px; object-fit: contain; }
        .hint { font-size: 12px; color: #999; margin-top: 6px; }
    </style>
</head>
<body>
    <h1>Mano Robótica Autónoma</h1>
    <div class="hint" style="margin-bottom:8px;">Portal Directo: <b>http://192.168.4.1</b> (Red: Mano_Robotica_AP)</div>

    <div class="card">
        <h2 style="margin-top:0; font-size:17px;">Configuración de Red Wi-Fi</h2>
        <div id="wifiEstado" class="wifi-badge">Cargando estado Wi-Fi...</div>
        <button class="btn-blue" onclick="escanearRedes()">🔍 Escanear Redes Disponibles</button>
        <br>
        <select id="listaRedes" onchange="seleccionarRed()">
            <option value="">-- Selecciona una red --</option>
        </select>
        <input type="text" id="ssidInput" placeholder="Nombre de la red (SSID)">
        <input type="password" id="passInput" placeholder="Contraseña Wi-Fi">
        <br>
        <button class="btn-main" onclick="conectarWifi()">Conectar y Guardar Red</button>
    </div>

    <div class="card">
        <h2 style="margin-top:0; font-size:17px;">Letra / Acción en Tiempo Real</h2>
        <div id="letraActual" class="letra-box">ABIERTA</div>
        <div id="angulosTxt" class="ang-txt">Servos: 10°, 10°, 10°, 10°, 10°</div>
    </div>

    <div class="card">
        <h2 style="margin-top:0; font-size:17px;">Sensores Ambientales y Movimiento (PIR)</h2>
        <div class="sensor-row">
            <div class="metric">
                <div style="font-size:12px; color:#bbb;">Temperatura</div>
                <div id="tempVal" class="metric-val temp-c">-- °C</div>
            </div>
            <div class="metric">
                <div style="font-size:12px; color:#bbb;">Humedad</div>
                <div id="humVal" class="metric-val hum-c">-- %</div>
            </div>
            <div class="metric">
                <div style="font-size:12px; color:#bbb;">Sensor PIR</div>
                <div id="pirVal" class="metric-val pir-ok">Sin mov.</div>
            </div>
        </div>
        <canvas id="graficaDHT" width="460" height="185"></canvas>
        <div class="legend">
            <span><b style="color:#ff7043;">&#9632;</b> Temperatura (°C)</span>
            <span><b style="color:#29b6f6;">&#9632;</b> Humedad (%)</span>
        </div>
    </div>

    <div class="card">
        <h2 style="margin-top:0; font-size:17px;">Cámara del Celular</h2>
        <img id="camStream" class="cam" src="http://10.127.212.237:8080/video" onerror="activarModoFoto()" alt="Cargando video del celular...">
        <div style="margin-top:10px;">
            <input type="text" id="ipCamBox" value="http://10.127.212.237:8080/video" style="width:62%; font-size:13px; padding:8px;">
            <button class="btn-sm" onclick="actualizarCamara()">Actualizar IP</button>
        </div>
        <div id="estadoCam" class="hint">Transmitiendo desde IP Webcam</div>
    </div>

    <div class="card">
        <h2 style="margin-top:0; font-size:17px;">Deletrear Palabra</h2>
        <input type="text" id="palabraBox" placeholder="Escribe una palabra (ej: HOLA)">
        <br>
        <button class="btn-main" onclick="enviarPalabra()">Deletrear</button>
    </div>

    <script>
        var timerFoto = null;
        var histTemp = [];
        var histHum = [];
        var maxPuntos = 25;
        var ultimoPuntoGrafica = 0;

        function escanearRedes() {
            var sel = document.getElementById('listaRedes');
            sel.innerHTML = '<option value="">Escaneando redes cercanas...</option>';
            fetch('/scan')
                .then(function(r) { return r.json(); })
                .then(function(redes) {
                    sel.innerHTML = '<option value="">-- Elige una red (' + redes.length + ' encontradas) --</option>';
                    redes.forEach(function(red) {
                        var opt = document.createElement('option');
                        opt.value = red.ssid;
                        opt.text = red.ssid + ' (' + red.rssi + ' dBm)';
                        sel.appendChild(opt);
                    });
                })
                .catch(function() {
                    sel.innerHTML = '<option value="">Error al escanear, intenta de nuevo</option>';
                });
        }

        function seleccionarRed() {
            var val = document.getElementById('listaRedes').value;
            if (val) document.getElementById('ssidInput').value = val;
        }

        function conectarWifi() {
            var ssid = document.getElementById('ssidInput').value.trim();
            var pass = document.getElementById('passInput').value;
            if (!ssid) { alert("Selecciona o escribe el nombre de una red Wi-Fi."); return; }
            document.getElementById('wifiEstado').innerText = "Conectando a " + ssid + "...";
            fetch('/wifi?ssid=' + encodeURIComponent(ssid) + '&pass=' + encodeURIComponent(pass));
        }

        function enviarPalabra() {
            var texto = document.getElementById('palabraBox').value;
            if(texto.length > 0) fetch('/palabra?texto=' + encodeURIComponent(texto));
        }

        function activarModoFoto() {
            if (timerFoto) return;
            var baseUrl = document.getElementById('ipCamBox').value.trim().replace('/video', '/shot.jpg');
            document.getElementById('estadoCam').innerText = "Modo compatibilidad activo (/shot.jpg)";
            timerFoto = setInterval(function() {
                document.getElementById('camStream').src = baseUrl + '?t=' + new Date().getTime();
            }, 220);
        }

        function actualizarCamara() {
            if (timerFoto) {
                clearInterval(timerFoto);
                timerFoto = null;
            }
            var url = document.getElementById('ipCamBox').value.trim();
            var img = document.getElementById('camStream');
            document.getElementById('estadoCam').innerText = "Conectando a cámara...";
            img.src = "";
            setTimeout(function() {
                img.src = url + (url.indexOf('?') !== -1 ? '&' : '?') + 't=' + new Date().getTime();
            }, 150);
        }

        function dibujarGrafica() {
            var c = document.getElementById('graficaDHT');
            var ctx = c.getContext('2d');
            var w = c.width, h = c.height;
            var padL = 34, padR = 14, padT = 16, padB = 20;
            var gw = w - padL - padR, gh = h - padT - padB;

            ctx.clearRect(0, 0, w, h);
            ctx.strokeStyle = '#2c2c2c';
            ctx.fillStyle = '#888';
            ctx.font = '11px Arial';
            ctx.lineWidth = 1;
            for (var v = 0; v <= 100; v += 25) {
                var y = padT + gh - (v / 100) * gh;
                ctx.beginPath();
                ctx.moveTo(padL, y);
                ctx.lineTo(w - padR, y);
                ctx.stroke();
                ctx.fillText(v, 6, y + 4);
            }

            if (histTemp.length < 1) return;

            function trazarSerie(datos, color) {
                ctx.strokeStyle = color;
                ctx.fillStyle = color;
                ctx.lineWidth = 2.5;
                ctx.beginPath();
                for (var i = 0; i < datos.length; i++) {
                    var x = padL + (datos.length === 1 ? gw / 2 : (i / (maxPuntos - 1)) * gw);
                    var val = Math.max(0, Math.min(100, datos[i]));
                    var y = padT + gh - (val / 100) * gh;
                    if (i === 0) ctx.moveTo(x, y);
                    else ctx.lineTo(x, y);
                }
                ctx.stroke();

                for (var i = 0; i < datos.length; i++) {
                    var x = padL + (datos.length === 1 ? gw / 2 : (i / (maxPuntos - 1)) * gw);
                    var val = Math.max(0, Math.min(100, datos[i]));
                    var y = padT + gh - (val / 100) * gh;
                    ctx.beginPath();
                    ctx.arc(x, y, 3.2, 0, Math.PI * 2);
                    ctx.fill();
                }
            }

            trazarSerie(histTemp, '#ff7043');
            trazarSerie(histHum, '#29b6f6');
        }

        setInterval(function() {
            fetch('/estado')
                .then(function(r) { return r.json(); })
                .then(function(d) {
                    document.getElementById('wifiEstado').innerText = d.wifi;
                    document.getElementById('letraActual').innerText = d.letra;
                    document.getElementById('angulosTxt').innerText = 'Servos: ' + d.angulos.join('°, ') + '°';

                    var elPir = document.getElementById('pirVal');
                    if (d.pir) {
                        elPir.innerText = '¡Detectado!';
                        elPir.className = 'metric-val pir-alerta';
                    } else {
                        elPir.innerText = 'Sin mov.';
                        elPir.className = 'metric-val pir-ok';
                    }

                    if (d.dht_ok) {
                        document.getElementById('tempVal').innerText = d.temp + ' °C';
                        document.getElementById('humVal').innerText = d.hum + ' %';

                        var ahora = Date.now();
                        if (ahora - ultimoPuntoGrafica >= 2000) {
                            ultimoPuntoGrafica = ahora;
                            histTemp.push(d.temp);
                            histHum.push(d.hum);
                            if (histTemp.length > maxPuntos) {
                                histTemp.shift();
                                histHum.shift();
                            }
                            dibujarGrafica();
                        }
                    }
                })
                .catch(function() {});
        }, 400);
    </script>
</body>
</html>
"""

HTML_BYTES = HTML_WEB.encode('utf-8')

# -----------------------------------------------------------------------------
# 6. SERVIDOR HTTP NO BLOQUEANTE Y BUCLE PRINCIPAL
# -----------------------------------------------------------------------------
server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server.bind(('0.0.0.0', 80))
server.listen(5)
server.settimeout(0.05)

ultimo_intento_mqtt = 0
ultimo_reporte_mqtt = 0
ultima_lectura_dht = 0

aplicar_letra(' ')

while True:
    ahora = time.ticks_ms()

    # A. Supervisar estado de conexión Wi-Fi (STA)
    if wlan.isconnected():
        if conectando_wifi:
            conectando_wifi = False
            guardar_credenciales(ssid_guardado, pass_guardado)
            print("Conectado a {} -> IP Router: {}".format(ssid_guardado, wlan.ifconfig()[0]))
        estado_wifi_txt = "Conectado a {} | IP: {} | MQTT: {}".format(
            ssid_guardado, wlan.ifconfig()[0], "OK" if mqtt_conectado else "Conectando..."
        )
    elif conectando_wifi:
        if time.ticks_diff(ahora, inicio_conexion_wifi) > 12000:
            conectando_wifi = False
            estado_wifi_txt = "No se pudo conectar a {} (Revisa clave o 2.4GHz)".format(ssid_guardado)
    else:
        estado_wifi_txt = "Modo Local (Sin red externa conectada)"

    # B. Revisar comandos MQTT entrantes
    if wlan.isconnected():
        if mqtt_conectado and mqtt_client:
            try:
                mqtt_client.check_msg()
            except Exception:
                mqtt_conectado = False
        elif time.ticks_diff(ahora, ultimo_intento_mqtt) > 4000:
            ultimo_intento_mqtt = ahora
            conectar_mqtt()

    # C. Leer sensor PIR de movimiento (GPIO 5)
    movimiento_pir = (PIN_PIR.value() == 1)
    if not movimiento_pir:
        bloqueo_pir = False
    elif movimiento_pir and not bloqueo_pir and estado_pir == 0 and palabra_actual == "":
        bloqueo_pir = True
        estado_pir = 1
        aplicar_letra('S', "PUÑO (PIR)")

    # D. Leer temperatura y humedad (DHT11) cada 2.5 segundos
    if sensor_dht and time.ticks_diff(ahora, ultima_lectura_dht) > 2500:
        ultima_lectura_dht = ahora
        try:
            sensor_dht.measure()
            temp_actual = sensor_dht.temperature()
            hum_actual = sensor_dht.humidity()
            dht_valido = True
        except OSError:
            pass

    # E. Publicar estado actual por MQTT cada 1 segundo
    if mqtt_conectado and mqtt_client and time.ticks_diff(ahora, ultimo_reporte_mqtt) > 1000:
        ultimo_reporte_mqtt = ahora
        try:
            mqtt_client.publish(TOPICO_ESTADO_ACT, letra_mostrada.encode())
        except Exception:
            mqtt_conectado = False

    # F. Atender peticiones de la página Web
    try:
        client, addr = server.accept()
        client.settimeout(0.5)
        raw_req = client.recv(1024)
        request = raw_req.decode('utf-8', 'ignore')

        if 'GET /scan' in request:
            redes_unicas = {}
            try:
                for r in wlan.scan():
                    nombre = r[0].decode('utf-8', 'ignore').strip()
                    rssi = r[3]
                    if nombre and (nombre not in redes_unicas or rssi > redes_unicas[nombre]):
                        redes_unicas[nombre] = rssi
            except Exception:
                pass
            lista = [{"ssid": k, "rssi": v} for k, v in redes_unicas.items()]
            lista.sort(key=lambda x: x["rssi"], reverse=True)
            payload = ujson.dumps(lista)
            client.sendall(("HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nConnection: close\r\n\r\n" + payload).encode())

        elif 'GET /wifi?' in request:
            query = request.split('GET /wifi?')[1].split(' ')[0]
            nuevo_ssid = ""
            nueva_pass = ""
            for param in query.split('&'):
                if param.startswith('ssid='):
                    nuevo_ssid = url_decode(param[5:])
                elif param.startswith('pass='):
                    nueva_pass = url_decode(param[5:])
            if nuevo_ssid:
                iniciar_conexion_sta(nuevo_ssid, nueva_pass)
            client.sendall("HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\nConnection: close\r\n\r\nOK".encode())

        elif '/palabra' in request:
            texto = url_decode(request.split('texto=')[1].split(' ')[0].split('&')[0])
            palabra_actual = texto.upper()
            indice_letra = 0
            estado_pir = 0
            if len(palabra_actual) > 0:
                aplicar_letra(palabra_actual[0])
                estado_deletreo = 1
            client.sendall("HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\nConnection: close\r\n\r\nOK".encode())

        elif '/estado' in request:
            angs = [int(s.pos_destino) for s in servos]
            payload = ujson.dumps({
                "wifi": estado_wifi_txt,
                "letra": letra_mostrada,
                "angulos": angs,
                "pir": movimiento_pir,
                "temp": temp_actual,
                "hum": hum_actual,
                "dht_ok": dht_valido
            })
            client.sendall(("HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nConnection: close\r\n\r\n" + payload).encode())

        else:
            header = "HTTP/1.1 200 OK\r\nContent-Type: text/html; charset=utf-8\r\nContent-Length: {}\r\nConnection: close\r\n\r\n".format(len(HTML_BYTES))
            client.sendall(header.encode('utf-8') + HTML_BYTES)
        client.close()
    except OSError:
        pass

    # G. Actualizar movimiento suave de los 5 servomotores
    moviendo = False
    for s in servos:
        if s.update():
            moviendo = True

    # H. Máquina de estados para cerrar y abrir el puño por sensor PIR
    if estado_pir == 1 and not moviendo:
        estado_pir = 2
        tiempo_pir = ahora
    elif estado_pir == 2 and time.ticks_diff(ahora, tiempo_pir) > 850:
        aplicar_letra(' ', "ABIERTA")
        estado_pir = 3
    elif estado_pir == 3 and not moviendo:
        estado_pir = 0

    # I. Máquina de estados para deletrear palabras completas
    if palabra_actual != "":
        if estado_deletreo == 1 and not moviendo:
            estado_deletreo = 2
            tiempo_pausa = ahora
        elif estado_deletreo == 2 and time.ticks_diff(ahora, tiempo_pausa) > 1200:
            indice_letra += 1
            if indice_letra < len(palabra_actual):
                aplicar_letra(palabra_actual[indice_letra])
                estado_deletreo = 1
            else:
                palabra_actual = ""
                estado_deletreo = 0
                aplicar_letra(' ')

    time.sleep_ms(20)


