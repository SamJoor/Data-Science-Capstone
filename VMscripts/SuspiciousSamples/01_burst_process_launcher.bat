@echo off
setlocal enabledelayedexpansion
set LABROOT=C:\LabSamples\01_burst_process_launcher
if not exist "%LABROOT%" mkdir "%LABROOT%"
echo [%date% %time%] start> "%LABROOT%\run.log"
for /L %%i in (1,1,25) do (
  start "" /b cmd /c "echo burst %%i>> \"%LABROOT%\run.log\""
  start "" /b cmd /c "whoami>> \"%LABROOT%\whoami.log\""
  start "" /b cmd /c "hostname>> \"%LABROOT%\hostname.log\""
  timeout /t 3 /nobreak >nul
)
echo [%date% %time%] end>> "%LABROOT%\run.log"
endlocal
