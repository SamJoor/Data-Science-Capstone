@echo off
echo hello from benign test 09 > "%USERPROFILE%\Desktop\benign09.txt"
start "" C:\Windows\System32\notepad.exe "%USERPROFILE%\Desktop\benign09.txt"
timeout /t 10 >nul
taskkill /IM notepad.exe /F >nul 2>&1
