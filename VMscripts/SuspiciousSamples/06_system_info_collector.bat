@echo off
setlocal
set LABROOT=C:\LabSamples\06_system_info_collector
if not exist "%LABROOT%" mkdir "%LABROOT%"
for /L %%i in (1,1,8) do (
  echo ===== run %%i =====>> "%LABROOT%\systeminfo_bundle.txt"
  systeminfo >> "%LABROOT%\systeminfo_bundle.txt"
  whoami >> "%LABROOT%\systeminfo_bundle.txt"
  hostname >> "%LABROOT%\systeminfo_bundle.txt"
  ver >> "%LABROOT%\systeminfo_bundle.txt"
  timeout /t 12 /nobreak >nul
)
endlocal
