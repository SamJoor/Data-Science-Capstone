@echo off
start "" msedge.exe https://www.wikipedia.org
timeout /t 15 >nul
taskkill /IM msedge.exe /F >nul 2>&1
