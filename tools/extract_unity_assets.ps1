$ErrorActionPreference = 'Stop'
param([Parameter(Mandatory = $true, Position = 0)][string]$UnityArchive)
$ProjectRoot = Split-Path -Parent $PSScriptRoot
python -m pip install -r (Join-Path $PSScriptRoot 'requirements-extractor.txt')
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
python (Join-Path $PSScriptRoot 'extract_unity_assets.py') $UnityArchive
exit $LASTEXITCODE
