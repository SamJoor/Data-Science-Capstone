@echo off
setlocal
set LABROOT=C:\LabSamples\02_repeated_shell_wrapper
if not exist "%LABROOT%" mkdir "%LABROOT%"
echo [%date% %time%] wrapper start> "%LABROOT%\wrapper.log"
for /L %%i in (1,1,20) do (
  call "%~dp0helper_echo.bat" wrapper_call_%%i >> "%LABROOT%\wrapper.log"
  timeout /t 5 /nobreak >nul
)
echo [%date% %time%] wrapper end>> "%LABROOT%\wrapper.log"
endlocal
