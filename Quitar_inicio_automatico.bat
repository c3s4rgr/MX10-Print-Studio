@echo off
powershell -NoProfile -Command "Remove-Item (Join-Path ([Environment]::GetFolderPath('Startup')) 'MX10 Printer.lnk') -ErrorAction SilentlyContinue"
echo Inicio automatico desactivado. Cierre el icono MX10 si desea detener el servidor.
pause
