@echo off
powershell -NoProfile -Command "if (-not (Test-NetConnection 127.0.0.1 -Port 8631 -InformationLevel Quiet)) { throw 'Abra Iniciar_IPP.bat primero' }; Add-Printer -Name 'MX10 Printer' -IppURL 'ipp://127.0.0.1:8631/ipp/print' -ErrorAction Stop; Get-Printer -Name 'MX10 Printer'"
pause
