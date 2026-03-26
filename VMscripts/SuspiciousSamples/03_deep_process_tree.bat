@echo off
setlocal
set LABROOT=C:\LabSamples\03_deep_process_tree
if not exist "%LABROOT%" mkdir "%LABROOT%"
echo parent %date% %time%> "%LABROOT%\tree.log"
for /L %%i in (1,1,20) do (
  call "%~dp0\03_tree_child.bat"
  timeout /t 4 /nobreak >nul
)
echo parent done %date% %time%>> "%LABROOT%\tree.log"
endlocal
