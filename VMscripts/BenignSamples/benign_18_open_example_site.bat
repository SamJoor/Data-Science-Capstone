@echo off
start "" msedge.exe https://example.com
timeout /t 15 >nul
taskkill /IM msedge.exe /F >nul 2>&1
