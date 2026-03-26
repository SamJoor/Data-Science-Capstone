@echo off
mkdir "%USERPROFILE%\Desktop\move14" 2>nul
mkdir "%USERPROFILE%\Documents\move14dst" 2>nul
echo move me > "%USERPROFILE%\Desktop\move14\sample.txt"
move "%USERPROFILE%\Desktop\move14\sample.txt" "%USERPROFILE%\Documents\move14dst\sample.txt" >nul
