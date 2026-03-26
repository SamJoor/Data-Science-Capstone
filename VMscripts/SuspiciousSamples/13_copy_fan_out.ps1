$LabRoot = 'C:\LabSamples\13_copy_fan_out'
New-Item -ItemType Directory -Path $LabRoot -Force | Out-Null
$seed = Join-Path $LabRoot 'seed.txt'
"fanout seed $(Get-Date -Format s)" | Set-Content -Path $seed
for ($round = 1; $round -le 12; $round++) {
    1..10 | ForEach-Object {
        $dir = Join-Path $LabRoot ("copyset_{0}_{1}" -f $round, $_)
        New-Item -ItemType Directory -Path $dir -Force | Out-Null
        1..5 | ForEach-Object {
            Copy-Item $seed (Join-Path $dir ("copy_{0}_{1}.txt" -f $round, $_)) -Force
        }
    }
    Start-Sleep -Seconds 8
}
