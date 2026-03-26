$LabRoot = 'C:\LabSamples\24_upload_simulator'
New-Item -ItemType Directory -Path $LabRoot -Force | Out-Null
$body = "capstone upload simulator"
for ($round = 1; $round -le 16; $round++) {
    try {
        Invoke-WebRequest -Uri 'http://127.0.0.1:8080/upload' -Method Post -Body $body -UseBasicParsing -TimeoutSec 3 | Out-Null
        "post_ok $(Get-Date -Format s)" | Add-Content -Path (Join-Path $LabRoot 'upload.log')
    } catch {
        "post_attempt_no_listener $(Get-Date -Format s)" | Add-Content -Path (Join-Path $LabRoot 'upload.log')
    }
    Start-Sleep -Seconds 7
}
