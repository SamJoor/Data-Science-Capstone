@echo off
setlocal
set LABROOT=C:\LabSamples
echo grandchild %date% %time%>> "%LABROOT%\03_deep_process_tree\tree.log"
whoami >> "%LABROOT%\03_deep_process_tree\tree.log"
hostname >> "%LABROOT%\03_deep_process_tree\tree.log"
endlocal
