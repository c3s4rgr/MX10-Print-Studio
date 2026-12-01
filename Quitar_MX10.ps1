$ErrorActionPreference='Stop'
if (Get-Printer -Name 'MX10 Printer' -ErrorAction SilentlyContinue) { Remove-Printer -Name 'MX10 Printer' }
