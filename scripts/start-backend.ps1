[Console]::Title = "BACKEND (dev mode) - leave open, do not type here"
Set-Location C:\ResolveIQ-AI
docker compose stop backend frontend
Get-NetTCPConnection -State Listen -LocalPort 8000 -ErrorAction SilentlyContinue | ForEach-Object {
    $p = Get-Process -Id $_.OwningProcess -ErrorAction SilentlyContinue
    if ($p -and $p.ProcessName -in @("python", "node")) { Stop-Process -Id $p.Id -Force }
}
.\.venv\Scripts\Activate.ps1
docker compose up -d db
python -m uvicorn app.main:app
