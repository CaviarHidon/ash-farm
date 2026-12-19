@echo off
setlocal
set "ASHFARM_EXPEDITION=1"
set "ASHFARM_CALDERA=1"
set "ASHFARM_TIDE=4"
"%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe" -NoLogo -NoProfile -ExecutionPolicy RemoteSigned -File "%~dp0Tools\M04\Warehouse\LaunchPreview.ps1"
exit /b %errorlevel%
