@echo off
start "" explorer.exe "%USERPROFILE%\Desktop"
timeout /t 10 >nul
taskkill /IM explorer.exe /F >nul 2>&1
start "" explorer.exe
