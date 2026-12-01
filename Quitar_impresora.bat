@echo off
powershell -NoProfile -Command "Remove-Printer -Name 'MX10 Printer' -ErrorAction Stop"
pause
