@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe py -3 -m venv .venv
if errorlevel 1 goto error
.venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 goto error
powershell -NoProfile -Command "$w=New-Object -ComObject WScript.Shell; $s=$w.CreateShortcut((Join-Path ([Environment]::GetFolderPath('Startup')) 'MX10 Printer.lnk')); $s.TargetPath=(Join-Path (Get-Location) '.venv\Scripts\pythonw.exe'); $s.Arguments=([char]34+(Join-Path (Get-Location) 'residente.py')+[char]34); $s.WorkingDirectory=(Get-Location).Path; $s.Save()"
if errorlevel 1 goto error
start "" ".venv\Scripts\pythonw.exe" "%~dp0residente.py"
echo Inicio automatico configurado. Busque el icono junto al reloj.
pause
exit /b 0
:error
echo Error de instalacion.
pause
