$ErrorActionPreference = 'Stop'
$ProjectRoot = Split-Path -Parent $PSScriptRoot
$Godot = Get-Command godot -ErrorAction SilentlyContinue
if (-not $Godot) { $Godot = Get-Command godot4 -ErrorAction SilentlyContinue }
if (-not $Godot) { throw 'Godot 4 was not found on PATH. Install Godot 4.3+ and try again.' }
python (Join-Path $PSScriptRoot 'validate_project.py')
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $Godot.Source --headless --editor --path $ProjectRoot --quit
exit $LASTEXITCODE
