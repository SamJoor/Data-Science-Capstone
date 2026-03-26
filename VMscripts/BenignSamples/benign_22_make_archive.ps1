$src = "$env:USERPROFILE\Desktop\archive22"
New-Item -ItemType Directory -Force -Path $src | Out-Null
1..5 | ForEach-Object { "file $_" | Out-File "$src\file$_.txt" }
Compress-Archive -Path "$src\*" -DestinationPath "$env:USERPROFILE\Desktop\archive22.zip" -Force
