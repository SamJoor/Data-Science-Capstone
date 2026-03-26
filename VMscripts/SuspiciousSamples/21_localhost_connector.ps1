$LabRoot = 'C:\LabSamples\21_localhost_connector'
New-Item -ItemType Directory -Path $LabRoot -Force | Out-Null
for ($round = 1; $round -le 24; $round++) {
    try {
        $client = New-Object System.Net.Sockets.TcpClient
        $iar = $client.BeginConnect('127.0.0.1', 9001, $null, $null)
        $wait = $iar.AsyncWaitHandle.WaitOne(1500, $false)
        if ($wait -and $client.Connected) {
            "connected $(Get-Date -Format s)" | Add-Content -Path (Join-Path $LabRoot 'localhost.log')
        } else {
            "attempted_no_listener $(Get-Date -Format s)" | Add-Content -Path (Join-Path $LabRoot 'localhost.log')
        }
        $client.Close()
    } catch {
        "connect_error $(Get-Date -Format s)" | Add-Content -Path (Join-Path $LabRoot 'localhost.log')
    }
    Start-Sleep -Seconds 5
}
