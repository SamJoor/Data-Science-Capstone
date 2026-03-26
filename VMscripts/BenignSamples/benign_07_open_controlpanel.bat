@echo off
start "" control.exe
timeout /t 10 >nul
taskkill /IM control.exe /F >nul 2>&1
