$ErrorActionPreference = "Stop"
$generator = Join-Path $PSScriptRoot "build_projects.py"
$validator = Join-Path $PSScriptRoot "validate_projects.py"
$out = Join-Path $HOME ("Maraval-R58E-" + (Get-Date -Format "yyyyMMdd-HHmmss"))

python $generator --out $out --cases B01 B02
if ($LASTEXITCODE -ne 0) { throw "Draft generation failed." }
python $validator --root $out --cases B01 B02
if ($LASTEXITCODE -ne 0) { throw "Static input checks failed. Do not compute." }

$project = Join-Path $out "B01\Maraval_B01.prj"
if (-not (Test-Path -LiteralPath $project)) { throw "B01 project not found." }
Set-Clipboard -Value $project
Write-Host "B01 project path copied: $project" -ForegroundColor Green
Write-Host "In HEC-RAS choose File > Open Project and paste the path."
Write-Host "Inspect inputs, create a subcritical steady plan, save and compute."
Write-Host "B02 project: $(Join-Path $out 'B02\Maraval_B02.prj')"
Write-Host "No HEC-RAS computation has been run by this script."

$ras = "C:\Program Files (x86)\HEC\HEC-RAS\7.0.2\Ras.exe"
if (Test-Path -LiteralPath $ras) {
    Write-Host "HEC-RAS executable found. Use your existing window or open it manually."
} else {
    Write-Warning "Open HEC-RAS manually."
}
