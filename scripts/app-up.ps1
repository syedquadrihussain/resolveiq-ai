Set-Location C:\ResolveIQ-AI
foreach ($port in 8000, 5173) {
    Get-NetTCPConnection -State Listen -LocalPort $port -ErrorAction SilentlyContinue | ForEach-Object {
        $p = Get-Process -Id $_.OwningProcess -ErrorAction SilentlyContinue
        if ($p -and $p.ProcessName -in @("python", "node")) { Stop-Process -Id $p.Id -Force }
    }
}
docker compose up -d --build
docker compose ps
Write-Host ""
Write-Host "Open http://localhost:5173/ . The first start can take about 2 minutes."
