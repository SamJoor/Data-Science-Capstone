$LabRoot = 'C:\LabSamples\19_looping_powershell_utility'
New-Item -ItemType Directory -Path $LabRoot -Force | Out-Null
for ($round = 1; $round -le 18; $round++) {
    $report = Join-Path $LabRoot ("report_{0}.txt" -f $round)
    "Round: $round" | Set-Content -Path $report
    Get-ChildItem 'C:\LabSamples' -ErrorAction SilentlyContinue | Select-Object Name,Length,LastWriteTime | Out-String | Add-Content -Path $report
    Get-Date | Add-Content -Path $report
    Start-Sleep -Seconds 6
}
