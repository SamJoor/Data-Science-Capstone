@echo off
setlocal
set LABROOT=C:\LabSamples\04_mixed_interpreter_runner
if not exist "%LABROOT%" mkdir "%LABROOT%"
echo [%date% %time%] mixed runner start> "%LABROOT%\mixed.log"
for /L %%i in (1,1,12) do (
  call "%~dp0helper_echo.bat" mixed_batch_%%i >> "%LABROOT%\mixed.log"
  powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0\04_mixed_helper.ps1"
  where py >nul 2>nul && py "%~dp0\04_mixed_python.py"
  where python >nul 2>nul && python "%~dp0\04_mixed_python.py"
  timeout /t 8 /nobreak >nul
)
echo [%date% %time%] mixed runner end>> "%LABROOT%\mixed.log"
endlocal
