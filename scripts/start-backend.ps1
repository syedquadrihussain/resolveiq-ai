[Console]::Title = "BACKEND - leave open, do not type here"
Set-Location C:\ResolveIQ-AI
Get-NetTCPConnection -State Listen -LocalPort 8000 -ErrorAction SilentlyContinue |
    ForEach-Object { Stop-Process -Id $_.OwningProcess -Force }
.\.venv\Scripts\Activate.ps1
docker compose up -d
python -m uvicorn app.main:app
