$ErrorActionPreference = 'Stop'

function Get-CondaCommand {
  $cmd = Get-Command conda -ErrorAction SilentlyContinue
  if ($cmd) { return $cmd.Source }

  $default = Join-Path $env:USERPROFILE 'miniforge3\Scripts\conda.exe'
  if (Test-Path $default) { return $default }

  $alt = Join-Path $env:USERPROFILE 'Miniforge3\Scripts\conda.exe'
  if (Test-Path $alt) { return $alt }

  return $null
}

$conda = Get-CondaCommand
if (-not $conda) {
  Write-Host "Conda not found." -ForegroundColor Red
  Write-Host "Install Miniforge, then re-run this script." -ForegroundColor Yellow
  exit 1
}

$envName = 'aarush-occt'

$port = $env:BACKEND_PORT
if (-not $port) { $port = '8000' }

Write-Host "== Starting backend in conda env: $envName ==" -ForegroundColor Cyan

& $conda run -n $envName uvicorn app.main:app --reload --port $port --app-dir backend
