@echo off
setlocal
cd /d "%~dp0"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0iniciar_safedrop_v4.ps1" %*
set "RC=%ERRORLEVEL%"
if not "%RC%"=="0" echo SafeDrop termino con codigo %RC%.
pause
exit /b %RC%
