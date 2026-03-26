@echo off
setlocal
set LABROOT=C:\LabSamples\09_user_group_enumerator
if not exist "%LABROOT%" mkdir "%LABROOT%"
for /L %%i in (1,1,15) do (
  echo ===== cycle %%i =====>> "%LABROOT%\accounts.txt"
  net user >> "%LABROOT%\accounts.txt"
  net localgroup >> "%LABROOT%\accounts.txt"
  whoami /all >> "%LABROOT%\accounts.txt"
  timeout /t 8 /nobreak >nul
)
endlocal
