@echo off
setlocal
set LABROOT=C:\LabSamples\20_helper_drop_simulation
set TEMPROOT=%TEMP%\capstone_helper_drop
if not exist "%LABROOT%" mkdir "%LABROOT%"
if not exist "%TEMPROOT%" mkdir "%TEMPROOT%"
for /L %%i in (1,1,15) do (
  copy /y "%~dp0helper_echo.bat" "%TEMPROOT%\helper_%%i.bat" >nul
  call "%TEMPROOT%\helper_%%i.bat" dropped_helper_%%i >> "%LABROOT%\drop.log"
  del /f /q "%TEMPROOT%\helper_%%i.bat" >nul 2>nul
  timeout /t 7 /nobreak >nul
)
endlocal
