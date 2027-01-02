$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
function Invoke-MaravalPython {
    param([string]$Script)
    & $script:Python $Script
    if ($LASTEXITCODE -ne 0) { throw "$Script failed with exit code $LASTEXITCODE" }
}
if (-not (Test-Path '.venv\Scripts\python.exe')) {
    & py -3.11 -m venv .venv
    if ($LASTEXITCODE -ne 0) { throw 'Python 3.11 environment creation failed.' }
}
$script:Python = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
& $script:Python -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) { throw 'Dependency installation failed.' }
foreach ($step in @('reproduce_nominal.py','nominal.py','transfer.py','energy_audit.py',
                     'reconcile.py','make_figures.py','make_maps.py','build_manuscript.py')) {
    Invoke-MaravalPython $step
}
Write-Host 'R61 analysis, figures, maps and manuscript rebuilt.' -ForegroundColor Green
