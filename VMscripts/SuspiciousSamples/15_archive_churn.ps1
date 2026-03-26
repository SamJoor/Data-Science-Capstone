$LabRoot = 'C:\LabSamples\15_archive_churn'
$SeedDir = Join-Path $LabRoot 'seed'
New-Item -ItemType Directory -Path $SeedDir -Force | Out-Null
1..30 | ForEach-Object {
    "archive seed $_" | Set-Content -Path (Join-Path $SeedDir ("doc_{0}.txt" -f $_))
}
for ($round = 1; $round -le 10; $round++) {
    $zip = Join-Path $LabRoot ("archive_{0}.zip" -f $round)
    Compress-Archive -Path (Join-Path $SeedDir '*') -DestinationPath $zip -Force
    Start-Sleep -Seconds 4
    Remove-Item $zip -Force -ErrorAction SilentlyContinue
    Start-Sleep -Seconds 6
}
