$ErrorActionPreference = 'Stop'
$ProjectRoot = Split-Path -Parent $PSScriptRoot
$EncodedPack = Join-Path $ProjectRoot 'tools\source_pack.zip.b64'
$ZipPack = Join-Path $ProjectRoot 'tools\source_pack.zip'
$Validator = Join-Path $ProjectRoot 'tools\source_pack_check.py'

if (-not (Test-Path -LiteralPath $EncodedPack -PathType Leaf)) {
    throw "Missing source archive: $EncodedPack"
}
if (-not (Test-Path -LiteralPath $Validator -PathType Leaf)) {
    throw "Missing source-pack validator: $Validator"
}

$Python = Get-Command python -ErrorAction SilentlyContinue
if (-not $Python) {
    throw "Python 3 is required to validate the embedded source archive."
}

# Validate the complete Base64 and ZIP before writing or extracting anything.
& $Python.Source $Validator $EncodedPack
if ($LASTEXITCODE -ne 0) {
    throw "Source archive failed integrity validation; no files were restored."
}

$encoded = (Get-Content -Raw -Path $EncodedPack) -replace '\s', ''
[System.IO.File]::WriteAllBytes($ZipPack, [Convert]::FromBase64String($encoded))
Expand-Archive -LiteralPath $ZipPack -DestinationPath $ProjectRoot -Force
Write-Host "Restored scripts/main.gd and the asset tools."
Write-Host "Next: python tools\generate_replacement_assets.py"
