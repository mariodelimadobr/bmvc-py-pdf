param(
    [Parameter(Mandatory=$true)]
    [string]$ScriptPath
)

$VenvPython = Join-Path $PSScriptRoot "venv\Scripts\python.exe"

if (-Not (Test-Path $VenvPython)) {
    Write-Host "[!] Ambiente virtual (venv) nao encontrado em: $VenvPython" -ForegroundColor Red
    Write-Host "    Execute: python -m venv venv" -ForegroundColor Yellow
    exit 1
}

& $VenvPython $ScriptPath
