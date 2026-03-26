$LabRoot = 'C:\LabSamples\25_beacon_style_timer'
New-Item -ItemType Directory -Path $LabRoot -Force | Out-Null
for ($round = 1; $round -le 20; $round++) {
    "beacon $round $(Get-Date -Format s)" | Add-Content -Path (Join-Path $LabRoot 'beacon.log')
    try {
        Invoke-WebRequest -Uri 'http://127.0.0.1:8080/ping' -UseBasicParsing -TimeoutSec 2 | Out-Null
        "ping_ok $(Get-Date -Format s)" | Add-Content -Path (Join-Path $LabRoot 'beacon.log')
    } catch {
        "ping_attempt $(Get-Date -Format s)" | Add-Content -Path (Join-Path $LabRoot 'beacon.log')
    }
    Start-Sleep -Seconds 5
}
