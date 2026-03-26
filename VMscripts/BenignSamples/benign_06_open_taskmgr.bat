@echo off
start "" C:\Windows\System32\Taskmgr.exe
timeout /t 10 >nul
taskkill /IM Taskmgr.exe /F >nul 2>&1
