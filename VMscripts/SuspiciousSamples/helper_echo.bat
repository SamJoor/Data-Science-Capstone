@echo off
setlocal
set msg=%~1
if "%msg%"=="" set msg=helper_echo
echo [%date% %time%] %msg%
endlocal
