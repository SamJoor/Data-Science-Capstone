@echo off
setlocal enabledelayedexpansion
set LABROOT=C:\LabSamples\18_env_variable_heavy
if not exist "%LABROOT%" mkdir "%LABROOT%"
for /L %%i in (1,1,20) do (
  set TEMPVAR_A_%%i=value_%%i
  set TEMPVAR_B_%%i=%RANDOM%
  set TEMPVAR_C_%%i=%COMPUTERNAME%_%%i
  echo %%i !TEMPVAR_A_%%i! !TEMPVAR_B_%%i! !TEMPVAR_C_%%i!>> "%LABROOT%\env.log"
  set TEMPVAR_A_%%i=
  set TEMPVAR_B_%%i=
  set TEMPVAR_C_%%i=
  timeout /t 5 /nobreak >nul
)
endlocal
