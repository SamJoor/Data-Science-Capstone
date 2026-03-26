@echo off
mkdir "%USERPROFILE%\Desktop\benign25" 2>nul
echo mixed activity > "%USERPROFILE%\Desktop\benign25\start.txt"
ipconfig > "%USERPROFILE%\Desktop\benign25\net.txt"
start "" msedge.exe https://example.com
timeout /t 10 >nul
taskkill /IM msedge.exe /F >nul 2>&1
echo done >> "%USERPROFILE%\Desktop\benign25\start.txt"
