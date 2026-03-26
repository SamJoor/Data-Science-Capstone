$LabRoot = 'C:\LabSamples\12_rename_storm'
New-Item -ItemType Directory -Path $LabRoot -Force | Out-Null
1..40 | ForEach-Object {
    "rename seed $_" | Set-Content -Path (Join-Path $LabRoot ("seed_{0}.txt" -f $_))
}
for ($round = 1; $round -le 10; $round++) {
    Get-ChildItem $LabRoot -Filter *.txt | ForEach-Object {
        Rename-Item $_.FullName ($_.BaseName + '.tmp') -Force
    }
    Start-Sleep -Seconds 5
    Get-ChildItem $LabRoot -Filter *.tmp | ForEach-Object {
        Rename-Item $_.FullName ($_.BaseName + '.txt') -Force
    }
    Start-Sleep -Seconds 5
}
