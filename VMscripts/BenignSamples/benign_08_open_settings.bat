@echo off
start "" ms-settings:
timeout /t 12 >nul
taskkill /IM SystemSettings.exe /F >nul 2>&1
