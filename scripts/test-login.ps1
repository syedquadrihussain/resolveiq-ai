$base = "http://127.0.0.1:8000"

function Login($name) {
    $secure = Read-Host "Password for $name (hidden)" -AsSecureString
    $plain = [System.Net.NetworkCredential]::new("", $secure).Password
    $r = Invoke-RestMethod -Method Post -Uri "$base/auth/login" -Body @{ username = $name; password = $plain }
    return @{ Authorization = "Bearer $($r.access_token)" }
}

function Call($uri, $headers, $json) {
    try {
        $r = Invoke-WebRequest -UseBasicParsing -Method Post -Uri $uri -Headers $headers -ContentType "application/json" -Body $json
        return @{ Code = [int]$r.StatusCode; Body = ($r.Content | ConvertFrom-Json) }
    } catch {
        return @{ Code = [int]$_.Exception.Response.StatusCode; Body = $null }
    }
}

function Show($step, $expected, $actual) {
    $ok = if ($actual -eq $expected) { "PASS" } else { "FAIL" }
    Write-Host ("{0} {1,-50} expected {2}, got {3}" -f $ok, $step, $expected, $actual)
}

try {
    $asha = Login "asha"
    $ravi = Login "ravi"
} catch {
    Write-Host "Login failed. Check the username and password, and that the backend is running."
    return
}

$created = Call "$base/actions" $asha '{"request": "Unlock account for user ravi"}'
Show "asha creates a request" 201 $created.Code
if ($created.Code -ne 201) { return }
$id = $created.Body.id

$d1 = Call "$base/actions/$id/decision" $asha '{"decision": "approve"}'
Show "asha (analyst) tries to approve" 403 $d1.Code

$d2 = Call "$base/actions/$id/decision" $ravi '{"decision": "approve"}'
Show "ravi (reviewer) approves" 200 $d2.Code
