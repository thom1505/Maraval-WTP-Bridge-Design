$ErrorActionPreference = "Stop"
$generator = Join-Path $PSScriptRoot "build_projects.py"
$stamp = Get-Date -Format "yyyyMMdd-HHmmss"
$out = Join-Path $HOME "Maraval-R58D-$stamp"

python $generator --out $out --cases B01 B02
if ($LASTEXITCODE -ne 0) { throw "Project generation failed." }

Write-Host "Draft projects: $out" -ForegroundColor Green
Write-Host "Open B01\\Maraval_B01.prj in HEC-RAS and compute a steady-flow plan."
$ras = "C:\Program Files (x86)\HEC\HEC-RAS\7.0.2\Ras.exe"
if (Test-Path -LiteralPath $ras) {
    Start-Process -FilePath $ras
} else {
    Write-Warning "HEC-RAS executable not found at the previously reported location. Open HEC-RAS manually."
}
Start-Process explorer.exe -ArgumentList ('"' + $out + '"')
