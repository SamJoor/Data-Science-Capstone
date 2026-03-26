@echo off
schtasks /create /tn BenignTask24 /tr "notepad.exe" /sc once /st 23:59 /f
schtasks /delete /tn BenignTask24 /f
