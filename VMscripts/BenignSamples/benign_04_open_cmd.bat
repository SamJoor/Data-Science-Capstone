@echo off
start "" C:\Windows\System32\cmd.exe /c "timeout /t 8 >nul"
timeout /t 10 >nul
taskkill /IM cmd.exe /F >nul 2>&1
