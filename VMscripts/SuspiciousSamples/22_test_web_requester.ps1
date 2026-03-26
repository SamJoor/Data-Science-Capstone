$LabRoot = 'C:\LabSamples\22_test_web_requester'
New-Item -ItemType Directory -Path $LabRoot -Force | Out-Null
$targets = @('http://127.0.0.1:8080/', 'http://localhost:8080/')
for ($round = 1; $round -le 18; $round++) {
    foreach ($t in $targets) {
        try {
            $r = Invoke-WebRequest -Uri $t -UseBasicParsing -TimeoutSec 3
            "ok $t $($r.StatusCode) $(Get-Date -Format s)" | Add-Content -Path (Join-Path $LabRoot 'web.log')
        } catch {
            "attempt $t failed $(Get-Date -Format s)" | Add-Content -Path (Join-Path $LabRoot 'web.log')
        }
    }
    Start-Sleep -Seconds 6
}
