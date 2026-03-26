New-Item -Path "HKCU:\Software\BenignTest23" -Force | Out-Null
New-ItemProperty -Path "HKCU:\Software\BenignTest23" -Name "Value1" -Value "Hello" -PropertyType String -Force | Out-Null
