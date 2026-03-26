@echo off
setlocal enabledelayedexpansion
set LABROOT=C:\LabSamples\16_long_commandline_runner
if not exist "%LABROOT%" mkdir "%LABROOT%"
set PAD=AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
for /L %%i in (1,1,18) do (
  cmd /c echo run=%%i !PAD!!PAD!!PAD!>> "%LABROOT%\long_args.log"
  timeout /t 6 /nobreak >nul
)
endlocal
