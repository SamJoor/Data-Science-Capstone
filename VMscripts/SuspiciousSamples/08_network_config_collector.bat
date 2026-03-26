@echo off
setlocal
set LABROOT=C:\LabSamples\08_network_config_collector
if not exist "%LABROOT%" mkdir "%LABROOT%"
for /L %%i in (1,1,10) do (
  echo ===== cycle %%i =====>> "%LABROOT%\network_bundle.txt"
  ipconfig /all >> "%LABROOT%\network_bundle.txt"
  arp -a >> "%LABROOT%\network_bundle.txt"
  route print >> "%LABROOT%\network_bundle.txt"
  netstat -ano >> "%LABROOT%\network_bundle.txt"
  timeout /t 10 /nobreak >nul
)
endlocal
