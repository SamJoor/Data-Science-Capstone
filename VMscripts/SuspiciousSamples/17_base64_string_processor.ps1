$LabRoot = 'C:\LabSamples\17_base64_string_processor'
New-Item -ItemType Directory -Path $LabRoot -Force | Out-Null
for ($round = 1; $round -le 18; $round++) {
    $text = "base64 round $round $(Get-Date -Format s)"
    $bytes = [System.Text.Encoding]::UTF8.GetBytes($text)
    $enc = [Convert]::ToBase64String($bytes)
    $dec = [System.Text.Encoding]::UTF8.GetString([Convert]::FromBase64String($enc))
    "ENC=$enc" | Add-Content -Path (Join-Path $LabRoot 'base64.log')
    "DEC=$dec" | Add-Content -Path (Join-Path $LabRoot 'base64.log')
    Start-Sleep -Seconds 6
}
