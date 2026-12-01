@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
 echo Ejecute Iniciar.bat primero.
 pause
 exit /b 1
)
.venv\Scripts\python.exe -m pip install pyinstaller
if errorlevel 1 goto error
.venv\Scripts\python.exe -m PyInstaller --noconfirm --onefile --windowed --collect-submodules bleak --name MX10_Printer mx10.py
:error
pause
