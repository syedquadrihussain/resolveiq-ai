[Console]::Title = "FRONTEND - leave open, do not type here"
Get-NetTCPConnection -State Listen -LocalPort 5173 -ErrorAction SilentlyContinue |
    ForEach-Object { Stop-Process -Id $_.OwningProcess -Force }
Set-Location C:\ResolveIQ-AI\frontend
npm.cmd run dev
