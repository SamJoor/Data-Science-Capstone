@echo off
setlocal
set LABROOT=C:\LabSamples
if not exist "%LABROOT%\03_deep_process_tree" mkdir "%LABROOT%\03_deep_process_tree"
echo child %date% %time%>> "%LABROOT%\03_deep_process_tree\tree.log"
call "%~dp0\03_tree_grandchild.bat"
endlocal
