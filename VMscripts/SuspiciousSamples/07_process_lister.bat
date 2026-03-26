@echo off
setlocal
set LABROOT=C:\LabSamples\07_process_lister
if not exist "%LABROOT%" mkdir "%LABROOT%"
for /L %%i in (1,1,24) do (
  tasklist > "%LABROOT%\tasklist_%%i.txt"
  timeout /t 5 /nobreak >nul
)
endlocal
