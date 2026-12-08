[Console]::Title = "FRONTEND (dev mode) - leave open, do not type here"
Set-Location C:\ResolveIQ-AI
docker compose stop frontend
Get-NetTCPConnection -State Listen -LocalPort 5173 -ErrorAction SilentlyContinue | ForEach-Object {
    $p = Get-Process -Id $_.OwningProcess -ErrorAction SilentlyContinue
    if ($p -and $p.ProcessName -in @("python", "node")) { Stop-Process -Id $p.Id -Force }
}
Set-Location C:\ResolveIQ-AI\frontend
npm.cmd run dev
