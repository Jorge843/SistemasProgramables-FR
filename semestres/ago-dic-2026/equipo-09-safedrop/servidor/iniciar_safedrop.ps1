# SafeDrop | Equipo 09 | Windows PowerShell 5.1
# Run from the servidor folder. No installation or firmware changes.
[CmdletBinding()]
param(
    [string]$CamaraIP = '192.168.1.26',
    [string]$BrokerIP = '127.0.0.1',
    [string]$Credenciales = (Join-Path $env:USERPROFILE 'SafeDrop_privado\firebase_key.json'),
    [ValidateSet('monitor_firebase_v3.py','servidor_safedrop_ia.py','dashboard_safedrop_v2.py')]
    [string]$Proceso,
    [switch]$SinNavegador
)
$ErrorActionPreference = 'Stop'
$base = $PSScriptRoot
$python = Join-Path $base '.venv_ia\Scripts\python.exe'
$programas = @('monitor_firebase_v3.py','servidor_safedrop_ia.py','dashboard_safedrop_v2.py')

# Each worker has its own console. Ctrl+C stops Python, not the other workers.
if ($Proceso) {
    Set-Location -LiteralPath $base
    $Host.UI.RawUI.WindowTitle = "SafeDrop - $Proceso"
    & $python -u (Join-Path $base $Proceso)
    Write-Host "Proceso terminado (codigo $LASTEXITCODE). Cierra esta ventana." -ForegroundColor Yellow
    return
}

function Test-Puerto([string]$Direccion, [int]$Puerto) {
    $tcp = New-Object System.Net.Sockets.TcpClient
    try {
        $async = $tcp.BeginConnect($Direccion, $Puerto, $null, $null)
        if (-not $async.AsyncWaitHandle.WaitOne(1500)) { return $false }
        $tcp.EndConnect($async)
        return $true
    } catch { return $false } finally { $tcp.Close() }
}
function Get-SafeDropProcesos {
    $patron = '(?i)(?:^|[\\/\s"])(?:monitor_firebase(?:_v\d+)?|servidor_safedrop_ia|mqtt_bridge|servidor_ia_qr|puente_camara_http|dashboard_safedrop(?:_v\d+)?)[.]py(?:[\s"]|$)'
    Get-CimInstance Win32_Process -Filter "Name='python.exe' OR Name='pythonw.exe' OR Name='py.exe'" |
        Where-Object { $_.CommandLine -and $_.CommandLine -match $patron }
}
function Test-IPv4([string]$Valor) {
    $ip = $null
    return ($Valor -match '^\d{1,3}(\.\d{1,3}){3}$' -and [Net.IPAddress]::TryParse($Valor,[ref]$ip) -and $ip.AddressFamily -eq [Net.Sockets.AddressFamily]::InterNetwork)
}
$mutex = New-Object System.Threading.Mutex($false, 'Local\SafeDropInicioEquipo09')
$tomado = $false
$ventanas = @()
try {
    try { $tomado = $mutex.WaitOne(0) } catch [System.Threading.AbandonedMutexException] { $tomado = $true }
    if (-not $tomado) { throw 'Ya hay otro arranque de SafeDrop en curso.' }
    Write-Host '=== SAFEDROP IA | EQUIPO 09 ===' -ForegroundColor Cyan
    if (-not (Test-IPv4 $CamaraIP) -or -not (Test-IPv4 $BrokerIP)) { throw 'Usa direcciones IPv4 validas.' }
    foreach ($archivo in @('.venv_ia\Scripts\python.exe','monitor_firebase_v3.py','servidor_safedrop_ia.py','dashboard_safedrop_v2.py','puente_camara_http.py','qr_autorizacion_http.py')) {
        if (-not (Test-Path -LiteralPath (Join-Path $base $archivo) -PathType Leaf)) { throw "Falta $archivo en $base" }
    }
    if (-not (Test-Path -LiteralPath $Credenciales -PathType Leaf)) { throw 'No se encontro firebase_key.json. Usa -Credenciales para indicar su ruta.' }
    $Credenciales = (Resolve-Path -LiteralPath $Credenciales).Path
    $proyecto = (Get-Content -LiteralPath $Credenciales -Raw | ConvertFrom-Json).project_id
    if ($proyecto -ne 'safedrop-19a51') { throw 'La credencial no pertenece al proyecto safedrop-19a51.' }
    $existentes = @(Get-SafeDropProcesos)
    if ($existentes.Count -gt 0) {
        $existentes | Select-Object ProcessId,Name,CommandLine | Format-Table -Wrap | Out-Host
        throw 'Ya hay programas SafeDrop activos. Detenlos con Ctrl+C en sus ventanas antes de iniciar.'
    }
    if (Test-Puerto '127.0.0.1' 8080) { throw 'El puerto 8080 ya esta ocupado. Cierra el dashboard anterior u otro servicio.' }
    if ($BrokerIP -eq '127.0.0.1') {
        $servicio = Get-Service -Name mosquitto -ErrorAction SilentlyContinue
        if ($servicio -and $servicio.Status -ne 'Running') {
            Write-Host 'Iniciando Mosquitto...' -ForegroundColor Yellow
            try { Start-Service -Name mosquitto; (Get-Service mosquitto).WaitForStatus('Running',[TimeSpan]::FromSeconds(10)) }
            catch { throw 'Mosquitto esta detenido. Abre PowerShell como administrador, ejecuta Start-Service mosquitto y vuelve a intentar.' }
        }
    }
    if (-not (Test-Puerto $BrokerIP 1883)) { throw "MQTT no responde en ${BrokerIP}:1883. Revisa Mosquitto." }
    Write-Host '[OK] Puerto MQTT disponible.' -ForegroundColor Green
    $env:GOOGLE_APPLICATION_CREDENTIALS = $Credenciales
    $env:SAFEDROP_CAMARA_IP = $CamaraIP
    $env:SAFEDROP_BROKER_IP = $BrokerIP
    $env:PYTHONUNBUFFERED = '1'
    Set-Location -LiteralPath $base
    & $python -c "import importlib.util as u; m=[x for x in ('firebase_admin','paho','qrcode','PIL','cv2','numpy','requests','pyzbar','ultralytics') if u.find_spec(x) is None]; print('Dependencias faltantes: '+', '.join(m) if m else 'Dependencias localizadas'); raise SystemExit(bool(m))"
    if ($LASTEXITCODE -ne 0) { throw 'Revisa las dependencias del entorno .venv_ia.' }
    & $python -c "from pyzbar.pyzbar import decode; from qr_autorizacion_http import crear_pase, validar_y_consumir; import paho.mqtt.client as m; assert hasattr(m, 'CallbackAPIVersion')"
    if ($LASTEXITCODE -ne 0) { throw 'No se pudo importar el lector QR, el modulo de autorizacion o Paho MQTT 2.x.' }
    if (-not (Test-Path -LiteralPath (Join-Path $base 'yolo11n.pt'))) { Write-Warning 'No se encontro yolo11n.pt en servidor. YOLO podria intentar descargarlo al iniciar.' }
    if (-not (Test-Puerto $CamaraIP 80)) { Write-Warning "Camara no responde ahora en ${CamaraIP}:80. Comprueba que este encendida y su IP. El arranque continuara." }
    else { Write-Host "[OK] Puerto HTTP de la camara: $CamaraIP" -ForegroundColor Green }
    if ($BrokerIP -eq '127.0.0.1') {
        $ips = @(Get-NetIPAddress -AddressFamily IPv4 -ErrorAction SilentlyContinue | Select-Object -ExpandProperty IPAddress)
        if ($ips -notcontains '192.168.1.25') { Write-Warning 'La PC ya no parece tener 192.168.1.25. Verifica la IP del broker configurada en ambas ESP32.' }
    }
    Write-Host 'Mantener vacia la plataforma durante la tara inicial. No se enviaran ordenes al servo.' -ForegroundColor Yellow
    $shell = Join-Path $PSHOME 'powershell.exe'
    foreach ($nombre in $programas) {
        $argsWorker = '-NoProfile -NoExit -ExecutionPolicy Bypass -File "{0}" -Proceso {1}' -f $PSCommandPath,$nombre
        $ventanas += Start-Process -FilePath $shell -ArgumentList $argsWorker -WorkingDirectory $base -PassThru
        Write-Host "[INICIADO] $nombre (consulta su ventana)"
        Start-Sleep -Milliseconds 1000
    }
    $listo = $false
    for ($i=0; $i -lt 20; $i++) {
        try {
            $salud = Invoke-RestMethod -Uri 'http://127.0.0.1:8080/api/salud' -TimeoutSec 2
            if ($salud.servicio -eq 'safedrop-dashboard-v2') { $listo = $true; break }
        } catch { }
        Start-Sleep -Seconds 1
    }
    if ($listo) {
        Write-Host '[OK] Dashboard HTTP activo: http://127.0.0.1:8080/' -ForegroundColor Green
        if (-not $SinNavegador) { Start-Process 'http://127.0.0.1:8080/' }
    } else { Write-Warning 'No se confirmo el dashboard. Revisa su ventana y las credenciales; no se lanzaran duplicados.' }
    Write-Host 'Verifica MQTT conectado en monitor y servidor IA, y datos recientes en el panel.'
    Write-Host 'Para detener SafeDrop: Ctrl+C en cada una de las tres ventanas y luego cierralas.'
} catch {
    Write-Host "ERROR: $($_.Exception.Message)" -ForegroundColor Red
    if ($ventanas.Count -gt 0) { Write-Warning 'Algunas ventanas pudieron iniciarse. Revisalas y detenlas con Ctrl+C antes de reintentar.' }
    exit 1
} finally {
    if ($tomado) { $mutex.ReleaseMutex() }
    $mutex.Dispose()
}
