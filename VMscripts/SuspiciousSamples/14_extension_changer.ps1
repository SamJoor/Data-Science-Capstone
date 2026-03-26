$LabRoot = 'C:\LabSamples\14_extension_changer'
New-Item -ItemType Directory -Path $LabRoot -Force | Out-Null
1..60 | ForEach-Object {
    "extension seed $_" | Set-Content -Path (Join-Path $LabRoot ("item_{0}.txt" -f $_))
}
$targets = @('.tmp', '.dat', '.bin', '.log')
for ($round = 1; $round -le 10; $round++) {
    $ext = $targets[($round - 1) % $targets.Count]
    Get-ChildItem $LabRoot | ForEach-Object {
        Rename-Item $_.FullName ($_.BaseName + $ext) -Force
    }
    Start-Sleep -Seconds 5
}
