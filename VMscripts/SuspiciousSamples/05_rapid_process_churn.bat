@echo off
setlocal
set LABROOT=C:\LabSamples\05_rapid_process_churn
if not exist "%LABROOT%" mkdir "%LABROOT%"
echo [%date% %time%] churn start> "%LABROOT%\churn.log"
for /L %%i in (1,1,20) do (
  start "" /b cmd /c "timeout /t 20 >nul"
  tasklist > "%LABROOT%\tasklist_%%i.txt"
  ipconfig > "%LABROOT%\ipconfig_%%i.txt"
  taskkill /f /im timeout.exe >nul 2>nul
  timeout /t 4 /nobreak >nul
)
echo [%date% %time%] churn end>> "%LABROOT%\churn.log"
endlocal
