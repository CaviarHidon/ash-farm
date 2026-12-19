@echo off
setlocal
set "ASHFARM_EXPEDITION=1"
set "ASHFARM_CALDERA=1"
chcp 65001 >nul
echo.
echo     灰烬农场    /    旧盆地领地
echo.
echo     蚀日圣所      [1] 潮汐净水院     [2] 回声钟楼
echo     铜穹观测宫    [3] 折光仪室       [4] 星潮哨台
echo     螺旋高炉      [5] 淬火锻坊       [6] 灰烬风箱塔
echo.
echo     环形盆地      [7] 圣所北门       [8] 外域雕像
echo.
choice /C 12345678Q /N /M "按数字进入，按 Q 退出 "
if errorlevel 9 exit /b 0
if not errorlevel 1 exit /b 0
set /a "ASHFARM_TIDE=5+%errorlevel%" >nul
if "%ASHFARM_TIDE%"=="13" set "ASHFARM_TIDE=0"
"%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe" -NoLogo -NoProfile -ExecutionPolicy RemoteSigned -File "%~dp0Tools\M04\Warehouse\LaunchPreview.ps1"
exit /b %errorlevel%
