@echo off
ipconfig /all > "%USERPROFILE%\Desktop\netinfo16.txt"
netstat -ano >> "%USERPROFILE%\Desktop\netinfo16.txt"
