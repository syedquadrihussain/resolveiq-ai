$items = @(
    @(8000, "Backend (FastAPI)"),
    @(5173, "Frontend (React)"),
    @(5433, "Database (Docker)")
)
foreach ($item in $items) {
    $up = Get-NetTCPConnection -State Listen -LocalPort $item[0] -ErrorAction SilentlyContinue
    $state = if ($up) { "RUNNING" } else { "not running" }
    Write-Host ("{0,-20} port {1}: {2}" -f $item[1], $item[0], $state)
}
