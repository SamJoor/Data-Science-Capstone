@echo off
mkdir "%USERPROFILE%\Desktop\benign12\sub1" 2>nul
mkdir "%USERPROFILE%\Desktop\benign12\sub2" 2>nul
echo test > "%USERPROFILE%\Desktop\benign12\sub1\a.txt"
echo test > "%USERPROFILE%\Desktop\benign12\sub2\b.txt"
