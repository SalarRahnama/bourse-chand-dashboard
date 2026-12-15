[CmdletBinding()]
param([ValidateRange(1,65535)][int]$Port=8000, [switch]$Build)
$ErrorActionPreference = 'Stop'
$env:PYTHONUTF8 = '1'
Push-Location $PSScriptRoot
try {
    $python = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
    if (!(Test-Path -LiteralPath $python)) { throw 'Create .venv and install the pinned requirements first. See README.md.' }
    & $python -m pip check
    if ($LASTEXITCODE -ne 0) { throw 'Python dependency check failed.' }
    & $python -c "import fastapi, uvicorn, pydantic"
    if ($LASTEXITCODE -ne 0) { throw 'Install requirements.txt before starting the dashboard.' }
    & $python -m backend.services
    if ($LASTEXITCODE -ne 0) { throw 'Missing or invalid CP04 files. Restore the original snapshot. No data will be downloaded.' }
    if ($Build -or !(Test-Path -LiteralPath 'frontend\dist\index.html')) {
        if (!(Test-Path -LiteralPath 'frontend\node_modules\.bin\vite.cmd')) { throw 'Run npm.cmd --prefix frontend ci once to install frontend dependencies.' }
        & npm.cmd --prefix frontend run build
        if ($LASTEXITCODE -ne 0) { throw 'Dashboard build failed.' }
    }
    Write-Host "Bourse Chand    http://127.0.0.1:$Port    (Ctrl+C to stop)"
    & $python -m uvicorn backend.main:app --host 127.0.0.1 --port $Port --no-access-log
    if ($LASTEXITCODE -ne 0) { throw 'Uvicorn exited with an error.' }
} finally {
    Pop-Location
}
