param([switch]$Full)
Set-Location C:\ResolveIQ-AI
$py = ".\.venv\Scripts\python.exe"
$log = Join-Path $env:TEMP "resolveiq-check-all.log"
"check-all started" | Out-File $log
$rows = New-Object System.Collections.Generic.List[object]
$fixes = New-Object System.Collections.Generic.List[string]
$cmp = @()
$code = "from app.rag import get_store, load_chunks; print('IDX', get_store()._collection.count(), len(load_chunks()))"

function Short($s) {
    $s = ([string]$s).Trim()
    if ($s.Length -gt 90) { return $s.Substring(0, 90) }
    return $s
}
function Row($name, $ok, $detail) {
    if ($ok -eq $true) { $r = "PASS" } elseif ($ok -eq $false) { $r = "FAIL" } else { $r = "INFO" }
    $rows.Add([pscustomobject]@{ Check = $name; Result = $r; Detail = (Short $detail) })
}
function IndexCounts($m) {
    if (-not $m) { return $null }
    $p = $m.Line -split ' '
    return @([int]$p[1], [int]$p[2])
}

Write-Host "... Docker engine"
docker info 2>&1 | Out-Null
if ($LASTEXITCODE -ne 0) {
    $exe = "C:\Program Files\Docker\Docker\Docker Desktop.exe"
    if (Test-Path $exe) {
        Start-Process $exe
        $fixes.Add("Started Docker Desktop")
        for ($i = 0; $i -lt 50; $i++) {
            Start-Sleep -Seconds 3
            docker info 2>&1 | Out-Null
            if ($LASTEXITCODE -eq 0) { break }
        }
    }
}
docker info 2>&1 | Out-Null
$dockerOk = ($LASTEXITCODE -eq 0)
Row "Docker engine" $dockerOk $(if ($dockerOk) { "running" } else { "not running: open Docker Desktop, wait 2 minutes, run again" })

$dbOk = $false
if ($dockerOk) {
    Write-Host "... Containers"
    $before = @(docker compose ps --status running -q).Count
    docker compose up -d 2>&1 | Out-File $log -Append
    $h = ""
    for ($i = 0; $i -lt 30; $i++) {
        $h = (docker inspect -f '{{.State.Health.Status}}' resolveiq-ai-db-1 2>$null)
        if ($h -eq "healthy") { break }
        Start-Sleep -Seconds 3
    }
    $n = @(docker compose ps --status running -q).Count
    if ($before -lt $n) { $fixes.Add("Started containers (were running: $before of 3)") }
    Row "Containers" (($h -eq "healthy") -and ($n -ge 3)) "db=$h, running services=$n of 3"

    Write-Host "... Host database connection"
    $o = & $py -c "from app.database import check_db; print('HOST DB OK:', check_db())" 2>&1
    $dbOk = [bool]($o | Select-String -Pattern 'HOST DB OK: True')
    Row "Host DB connection" $dbOk $(if ($dbOk) { "reachable on 127.0.0.1:5433" } else { ($o | Select-Object -Last 1) })

    if ($dbOk) {
        Write-Host "... Tables"
        $o = & $py -m app.init_db 2>&1
        $ok = [bool]($o | Select-String -Pattern 'Tables created')
        Row "Database tables" $ok $(if ($ok) { "present (init_db is safe to repeat)" } else { ($o | Select-Object -Last 1) })
    }
}

Write-Host "... Search index (local)"
$o = & $py -c $code 2>&1 | Select-String -Pattern '^IDX'
$c = IndexCounts $o
if ($c -and $c[0] -ne $c[1]) {
    & $py -m app.ingest 2>&1 | Out-File $log -Append
    $fixes.Add("Rebuilt the local search index (had $($c[0]), expected $($c[1]))")
    $o = & $py -c $code 2>&1 | Select-String -Pattern '^IDX'
    $c = IndexCounts $o
}
Row "Local search index" ($c -and ($c[0] -eq $c[1])) $(if ($c) { "index $($c[0]) entries, documents make $($c[1])" } else { "could not read the index" })

if ($dockerOk) {
    Write-Host "... Search index (Docker)"
    $o = docker compose exec -T backend python -c $code 2>&1 | Select-String -Pattern '^IDX'
    $c = IndexCounts $o
    if ($c -and $c[0] -ne $c[1]) {
        docker compose restart backend 2>&1 | Out-File $log -Append
        Start-Sleep -Seconds 50
        $fixes.Add("Restarted backend to rebuild its search index (had $($c[0]), expected $($c[1]))")
        $o = docker compose exec -T backend python -c $code 2>&1 | Select-String -Pattern '^IDX'
        $c = IndexCounts $o
    }
    Row "Docker search index" ($c -and ($c[0] -eq $c[1])) $(if ($c) { "index $($c[0]) entries, documents make $($c[1])" } else { "backend not answering" })

    Write-Host "... Backend health"
    $health = "no answer"
    $ok = $false
    for ($i = 0; $i -lt 12; $i++) {
        try {
            $a = (Invoke-RestMethod http://localhost:8000/health).status
            $b = (Invoke-RestMethod http://localhost:8000/health/db).database
            $health = "health=$a, database=$b"
            $ok = ($a -eq "ok") -and ($b -eq "ok")
            break
        } catch { Start-Sleep -Seconds 5 }
    }
    Row "Backend health" $ok $health
}

Write-Host "... Tests"
$t = & $py -m pytest -q 2>&1
$line = ($t | Select-String -Pattern 'passed|failed|error' | Select-Object -Last 1)
$ok = [bool]$line -and ($line.Line -match 'passed') -and -not ($line.Line -match 'failed|error')
Row "Tests" $ok $(if ($line) { $line.Line } else { "no result" })

Write-Host "... Tickets helper"
$tk = & $py -c "import app.supervisor as s; print('TICKETS:', s.fetch_tickets({}))" 2>&1 | Select-String -Pattern '^TICKETS:'
$ok = [bool]$tk -and -not ($tk.Line -match 'not available')
Row "Tickets helper (read-only)" $ok $(if ($tk) { $tk.Line } else { "no answer" })

$dirty = @(git status --short).Count
$ahead = @(git log origin/main..HEAD --oneline).Count
Row "Git" "INFO" "uncommitted files: $dirty, unpushed commits: $ahead"
try {
    $r = (Invoke-RestMethod "https://api.github.com/repos/syedquadrihussain/resolveiq-ai/actions/runs?per_page=1").workflow_runs[0]
    $detail = "run $($r.run_number) $($r.status) $($r.conclusion) $($r.head_sha.Substring(0,7))"
    if ($r.status -eq "completed") { Row "CI (latest run)" ($r.conclusion -eq "success") $detail } else { Row "CI (latest run)" "INFO" $detail }
} catch { Row "CI (latest run)" "INFO" "could not reach GitHub" }

if ($Full -and $dbOk) {
    Write-Host "... Ticket questions comparison (about 5 minutes)"
    $cmp = & $py -m app.compare_supervisor 5 17 18 19 20 2>&1 | Select-String -Pattern '^C:'
    $cmp | ForEach-Object { $_.Line } | Out-File $log -Append
}

Write-Host ""
$rows | Format-Table -AutoSize -Wrap | Out-String -Width 200 | Write-Host
if ($fixes.Count -gt 0) {
    Write-Host "FIXES APPLIED:"
    $fixes | ForEach-Object { Write-Host " - $_" }
}
if ($cmp) {
    Write-Host ""
    $cmp | ForEach-Object { Write-Host $_.Line }
}
$bad = @($rows | Where-Object { $_.Result -eq "FAIL" }).Count
Write-Host ""
Write-Host "SUMMARY: $bad check(s) failed. Log file: $log"
exit $(if ($bad -gt 0) { 1 } else { 0 })