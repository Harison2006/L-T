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
  Write-Host "Expected location: $($env:USERPROFILE)\miniforge3" -ForegroundColor Yellow
  exit 1
}

$envName = 'aarush-occt'

Write-Host "== Creating/Updating conda env: $envName ==" -ForegroundColor Cyan

# Create env if missing
$envList = & $conda env list | Out-String
if ($envList -notmatch "\b$envName\b") {
  & $conda create -n $envName python=3.10 -y
}

Write-Host "== Installing OpenCascade bindings (pythonocc-core) ==" -ForegroundColor Cyan
& $conda install -n $envName -c conda-forge pythonocc-core -y

Write-Host "== Installing backend pip requirements ==" -ForegroundColor Cyan
# Use `conda run` so we don't rely on shell activation.
& $conda run -n $envName python -m pip install --upgrade pip
& $conda run -n $envName python -m pip install -r backend\requirements.txt

Write-Host "== Done ==" -ForegroundColor Green
Write-Host "Next: powershell -ExecutionPolicy Bypass -File .\scripts\run-backend-occt.ps1" -ForegroundColor Green
