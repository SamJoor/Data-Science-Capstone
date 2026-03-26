$LabRoot = 'C:\LabSamples\23_dns_heavy_script'
New-Item -ItemType Directory -Path $LabRoot -Force | Out-Null
$names = @('localhost','example.com','microsoft.com','openai.com')
for ($round = 1; $round -le 18; $round++) {
    foreach ($n in $names) {
        try {
            Resolve-DnsName -Name $n -ErrorAction Stop | Out-String | Add-Content -Path (Join-Path $LabRoot 'dns.log')
        } catch {
            nslookup $n | Out-String | Add-Content -Path (Join-Path $LabRoot 'dns.log')
        }
    }
    Start-Sleep -Seconds 6
}
