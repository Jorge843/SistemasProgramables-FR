@echo off
cd /d "%~dp0"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0iniciar_safedrop.ps1"
if errorlevel 1 echo Revisa el mensaje de error anterior.
echo.
pause
