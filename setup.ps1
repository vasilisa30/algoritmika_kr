$ErrorActionPreference = "Stop"
$Root = $PSScriptRoot
Write-Host "==> Fix UTF-8 encoding" -ForegroundColor Cyan
node "$Root\tools\utf8-fix.mjs"
$req = @"
Django>=5.0,<6
djangorestframework>=3.15
django-cors-headers>=4.3
mssql-django>=1.5
pyodbc>=5.0
python-dotenv>=1.0
"@
[System.IO.File]::WriteAllText("$Root\backend\requirements.txt", $req, (New-Object System.Text.UTF8Encoding $false))
Write-Host "==> Backend" -ForegroundColor Cyan
$py = "$Root\backend\.venv\Scripts\python.exe"
if (-not (Test-Path $py)) { python -m venv "$Root\backend\.venv" }
& $py -m pip install -q --upgrade pip
& $py -m pip install -q -r "$Root\backend\requirements.txt"
if (-not (Test-Path "$Root\backend\.env")) {
  Copy-Item "$Root\backend\.env.example" "$Root\backend\.env"
  Write-Host "Created backend\.env - set DB_PASSWORD!" -ForegroundColor Yellow
}
Write-Host "==> Frontend" -ForegroundColor Cyan
Push-Location "$Root\frontend"; npm install; Pop-Location
Write-Host "Done. Edit backend\.env then run: .\start.ps1" -ForegroundColor Green