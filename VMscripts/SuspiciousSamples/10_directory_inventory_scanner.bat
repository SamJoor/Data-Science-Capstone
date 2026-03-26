@echo off
setlocal
set LABROOT=C:\LabSamples
if not exist "%LABROOT%\10_directory_inventory_scanner" mkdir "%LABROOT%\10_directory_inventory_scanner"
if not exist "%LABROOT%\inventory_seed" mkdir "%LABROOT%\inventory_seed"
echo seed> "%LABROOT%\inventory_seed\seed.txt"
for /L %%i in (1,1,20) do (
  dir /s "%LABROOT%" > "%LABROOT%\10_directory_inventory_scanner\inventory_%%i.txt"
  timeout /t 5 /nobreak >nul
)
endlocal
