@echo off
cd /d "%~dp0"
echo 1. Compatible (original)
echo 2. Normal (v0.3)
echo 3. Rapido (v0.3)
echo 4. Turbo (v0.3)
echo 5. Adaptativo (MTU real, sin compresion)
echo 6. Comprimido (RLE experimental)
echo 7. Directo (244 bytes, sin pausa)
choice /c 1234567 /n /m "Seleccione perfil: "
if errorlevel 7 (set "perfil=directo") else if errorlevel 6 (set "perfil=comprimido") else if errorlevel 5 (set "perfil=adaptativo") else if errorlevel 4 (set "perfil=turbo") else if errorlevel 3 (set "perfil=rapido") else if errorlevel 2 (set "perfil=normal") else (set "perfil=compatible")
> velocidad.json echo {"perfil":"%perfil%"}
echo Perfil guardado: %perfil%. Se aplica al siguiente trabajo.
pause
