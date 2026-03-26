$LabRoot = 'C:\LabSamples\04_mixed_interpreter_runner'
New-Item -ItemType Directory -Path $LabRoot -Force | Out-Null
"[{0}] powershell helper ran" -f (Get-Date -Format s) | Add-Content -Path (Join-Path $LabRoot 'mixed.log')
Get-ChildItem Env: | Select-Object -First 5 | Out-String | Add-Content -Path (Join-Path $LabRoot 'mixed.log')
