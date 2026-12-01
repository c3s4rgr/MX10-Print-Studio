@echo off
setlocal
cd /d "%~dp0"
set "PY=.venv-release\Scripts\python.exe"
if /i "%~1"=="--reuse" goto reuse
if exist "%PY%" (
 echo Use --reuse to package an existing environment, or remove .venv-release for a clean build.
 exit /b 1
)
py -3.15 -m venv .venv-release
if errorlevel 1 goto error
"%PY%" -m pip install -r requirements-build-snapshot.txt
if errorlevel 1 goto error
:reuse
if not exist "%PY%" goto error
"%PY%" -m pip check
if errorlevel 1 goto error
"%PY%" -m pip freeze > build-environment.txt
"%PY%" -m PyInstaller --noconfirm --clean MX10_Print_Studio.spec
if errorlevel 1 goto error
set "ISCC=%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"
if not exist "%ISCC%" set "ISCC=%ProgramFiles%\Inno Setup 6\ISCC.exe"
if not exist "%ISCC%" set "ISCC=%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe"
if not exist "%ISCC%" goto error
"%ISCC%" MX10.iss
if errorlevel 1 goto error
echo Build complete.
exit /b 0
:error
echo Build failed. Review the messages above.
exit /b 1
