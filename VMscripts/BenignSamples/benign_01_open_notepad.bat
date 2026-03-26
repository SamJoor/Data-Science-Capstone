@echo off
start "" C:\Windows\System32\notepad.exe
timeout /t 10 >nul
taskkill /IM notepad.exe /F >nul 2>&1
