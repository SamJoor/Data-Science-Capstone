@echo off
start "" C:\Windows\System32\mspaint.exe
timeout /t 10 >nul
taskkill /IM mspaint.exe /F >nul 2>&1
