$ErrorActionPreference = "Stop"

$frontendRoot = Resolve-Path -LiteralPath (Join-Path $PSScriptRoot "..")
$projectRoot = Resolve-Path -LiteralPath (Join-Path $frontendRoot "..")
$webPath = Join-Path $projectRoot "runtime\frontend-web"

New-Item -ItemType Directory -Force -Path $webPath | Out-Null
New-Item -ItemType Directory -Force -Path (Join-Path $webPath "static") | Out-Null
