foreach ($port in 8000, 5173) {
    Get-NetTCPConnection -State Listen -LocalPort $port -ErrorAction SilentlyContinue | ForEach-Object {
        $p = Get-Process -Id $_.OwningProcess -ErrorAction SilentlyContinue
        if ($p -and $p.ProcessName -in @("python", "node")) { Stop-Process -Id $p.Id -Force }
    }
}
Write-Host "Dev servers stopped (if they were running)."
