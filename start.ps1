$Root = $PSScriptRoot
$py = "$Root\backend\.venv\Scripts\python.exe"
if (-not (Test-Path $py)) { Write-Host "Run .\setup.ps1 first" -ForegroundColor Red; exit 1 }
Start-Process powershell -ArgumentList "-NoExit","-Command","Set-Location '$Root\backend'; & '$py' manage.py runserver"
Start-Sleep -Seconds 2
Start-Process powershell -ArgumentList "-NoExit","-Command","Set-Location '$Root\frontend'; npm run dev"
Write-Host "Open http://localhost:5173" -ForegroundColor Green