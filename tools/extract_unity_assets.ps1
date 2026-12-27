param(
    [Parameter(Mandatory = $true, Position = 0)]
    [ValidateNotNullOrEmpty()]
    [string]$UnityArchive
)

$ErrorActionPreference = 'Stop'
$ProjectRoot = Split-Path -Parent $PSScriptRoot
$SourcePath = (Resolve-Path -LiteralPath $UnityArchive -ErrorAction Stop).Path
$Extractor = Join-Path $PSScriptRoot 'extract_unity_assets.py'
$Requirements = Join-Path $PSScriptRoot 'requirements-extractor.txt'

if (-not (Test-Path -LiteralPath $Extractor -PathType Leaf)) {
    throw "Unity asset extractor is missing: $Extractor"
}
if (-not (Test-Path -LiteralPath $Requirements -PathType Leaf)) {
    throw "Extractor requirements file is missing: $Requirements"
}

# Validate the archive before installing anything, so a typo does not trigger
# an unnecessary network/package operation.
if (-not (Test-Path -LiteralPath $SourcePath -PathType Leaf) -and
    -not (Test-Path -LiteralPath $SourcePath -PathType Container)) {
    throw "Unity source does not exist: $SourcePath"
}

python -m pip install -r $Requirements
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

python $Extractor $SourcePath
exit $LASTEXITCODE
