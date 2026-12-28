Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$root = Resolve-Path (Join-Path $PSScriptRoot '..')
Set-Location $root

npm run build
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
