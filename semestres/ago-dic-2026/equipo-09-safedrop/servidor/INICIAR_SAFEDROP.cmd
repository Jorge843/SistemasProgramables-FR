@echo off
setlocal
cd /d "%~dp0"
if not "%~1"=="" goto directo
:menu
cls
echo ========================================
echo SAFEDROP IA - PROYECTO FINAL - EQUIPO 09
echo ========================================
echo [1] Validacion sin apertura (640 px)
echo [2] Validacion sin apertura (416 px)
echo [3] Ejecutar pruebas automatizadas
echo [4] Abrir evidencias QR locales
echo [5] Iniciar SafeDrop (recepcion automatica, supervision)
echo [0] Salir
choice /c 123450 /n /m "Selecciona una opcion: "
if errorlevel 255 exit /b 1
if errorlevel 6 exit /b 0
if errorlevel 5 goto integrado
if errorlevel 4 goto evidencias
if errorlevel 3 goto pruebas
if errorlevel 2 goto rapido
if errorlevel 1 goto normal
exit /b 1
:normal
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0iniciar_safedrop.ps1"
goto fin
:rapido
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0iniciar_safedrop.ps1" -Rapido
goto fin
:integrado
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0iniciar_safedrop.ps1" -Integrado
goto fin
:directo
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0iniciar_safedrop.ps1" %*
goto fin
:pruebas
if not exist ".venv_ia\Scripts\python.exe" goto sinpython
".venv_ia\Scripts\python.exe" -m unittest pruebas.test_pases_ensayo pruebas.test_evidencias pruebas.test_dashboard pruebas.test_pases_validacion pruebas.test_vista_qr pruebas.test_historial pruebas.test_rendimiento pruebas.test_actividad pruebas.test_seguro -v
set "RC=%ERRORLEVEL%"
echo Codigo de salida: %RC%
pause
goto menu
:sinpython
echo No se encontro el entorno .venv_ia.
pause
goto menu
:evidencias
if not exist "%USERPROFILE%\SafeDrop_privado\evidencias_qr_local\" goto sinevidencias
explorer "%USERPROFILE%\SafeDrop_privado\evidencias_qr_local"
goto menu
:sinevidencias
echo Aun no hay fotografias de autorizacion guardadas localmente.
pause
goto menu
:fin
set "RC=%ERRORLEVEL%"
if not "%RC%"=="0" echo SafeDrop termino con codigo %RC%.
pause
exit /b %RC%
