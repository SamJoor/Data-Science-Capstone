@echo off
mkdir "%USERPROFILE%\Desktop\src13" 2>nul
mkdir "%USERPROFILE%\Desktop\dst13" 2>nul
echo copy me > "%USERPROFILE%\Desktop\src13\sample.txt"
copy "%USERPROFILE%\Desktop\src13\sample.txt" "%USERPROFILE%\Desktop\dst13\sample.txt" >nul
