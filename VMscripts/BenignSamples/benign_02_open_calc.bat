@echo off
start "" C:\Windows\System32\calc.exe
timeout /t 10 >nul
taskkill /IM CalculatorApp.exe /F >nul 2>&1
taskkill /IM calc.exe /F >nul 2>&1
