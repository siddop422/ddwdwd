$ErrorActionPreference = 'Stop'
$sourcePath = Join-Path $PSScriptRoot 'main.gd.gz'
$targetPath = Join-Path $PSScriptRoot 'main.gd'
if (-not (Test-Path $sourcePath)) { throw "Missing compressed source: $sourcePath" }
$inputStream = [System.IO.File]::OpenRead($sourcePath)
$gzipStream = [System.IO.Compression.GZipStream]::new($inputStream, [System.IO.Compression.CompressionMode]::Decompress)
$outputStream = [System.IO.File]::Create($targetPath)
try { $gzipStream.CopyTo($outputStream) }
finally { $outputStream.Dispose(); $gzipStream.Dispose(); $inputStream.Dispose() }
Write-Host "Restored $targetPath"
