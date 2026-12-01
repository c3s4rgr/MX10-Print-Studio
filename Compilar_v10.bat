@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe py -3 -m venv .venv
if errorlevel 1 goto error
.venv\Scripts\python.exe -m pip install -r requirements.txt pyinstaller
if errorlevel 1 goto error
.venv\Scripts\python.exe -m PyInstaller --noconfirm --clean --onefile --windowed --icon mx10.ico --collect-submodules bleak --hidden-import pystray._win32 --name MX10_Print_Studio studio.py
if errorlevel 1 goto error
set "ISCC=%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"
if not exist "%ISCC%" set "ISCC=%ProgramFiles%\Inno Setup 6\ISCC.exe"
if not exist "%ISCC%" (
 echo EXE listo en dist. Instale Inno Setup 6 para generar Setup.exe.
 pause
 exit /b 0
)
"%ISCC%" MX10.iss
if errorlevel 1 goto error
echo Instalador listo en Output.
pause
exit /b 0
:error
echo Error de compilacion.
pause
exit /b 1
