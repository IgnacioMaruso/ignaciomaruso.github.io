$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $PSScriptRoot
Set-Location $projectRoot

if (-Not (Test-Path ".venv")) {
  python -m venv .venv
}

& "$projectRoot\.venv\Scripts\Activate.ps1"
python -m pip install -r requirements.txt

if (-Not (Test-Path ".env")) {
  Copy-Item ".env.example" ".env"
  Write-Host "Creé .env desde .env.example. Completá credenciales y relanzá." -ForegroundColor Yellow
  exit 1
}

$logDir = Join-Path $projectRoot "logs"
if (-Not (Test-Path $logDir)) {
  New-Item -Path $logDir -ItemType Directory | Out-Null
}

$stamp = Get-Date -Format "yyyyMMdd_HHmmss"
$logFile = Join-Path $logDir "run_$stamp.log"

python -m app.main *>> $logFile
Write-Host "Ejecución completada. Log: $logFile"
