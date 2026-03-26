$LabRoot = 'C:\LabSamples\11_mass_file_creator'
New-Item -ItemType Directory -Path $LabRoot -Force | Out-Null
for ($round = 1; $round -le 12; $round++) {
    $roundDir = Join-Path $LabRoot ("round_{0}" -f $round)
    New-Item -ItemType Directory -Path $roundDir -Force | Out-Null
    1..25 | ForEach-Object {
        $sub = Join-Path $roundDir ("sub_{0}" -f $_)
        New-Item -ItemType Directory -Path $sub -Force | Out-Null
        1..4 | ForEach-Object {
            $file = Join-Path $sub ("file_{0}_{1}.txt" -f $round, $_)
            "sample $round $_ $(Get-Date -Format s)" | Set-Content -Path $file
        }
    }
    Start-Sleep -Seconds 8
}
