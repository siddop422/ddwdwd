$ErrorActionPreference = 'Stop'
$ProjectRoot = Split-Path -Parent $PSScriptRoot
$EncodedPack = Join-Path $ProjectRoot 'tools\source_pack.zip.b64'
$ZipPack = Join-Path $ProjectRoot 'tools\source_pack.zip'
if (-not (Test-Path $EncodedPack)) { throw "Missing source archive: $EncodedPack" }
$encoded = (Get-Content -Raw -Path $EncodedPack) -replace '\s', ''
[System.IO.File]::WriteAllBytes($ZipPack, [Convert]::FromBase64String($encoded))
Expand-Archive -LiteralPath $ZipPack -DestinationPath $ProjectRoot -Force
Write-Host "Restored scripts/main.gd and the asset tools."
Write-Host "Next: python tools\generate_replacement_assets.py"
