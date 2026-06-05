# Krishi Mitra - start the Expo mobile app for PHONE testing.
# Run from a normal PowerShell window:  .\start-mobile.ps1
#
# What it does:
#   1. Detects your current Wi-Fi/hotspot LAN IP.
#   2. Writes that IP into mobile/app.json (extra.apiBaseUrl) so the
#      phone's API calls reach this laptop's backend.
#   3. Sets REACT_NATIVE_PACKAGER_HOSTNAME so the QR/bundle URL uses the
#      LAN IP (not 127.0.0.1) - this was the bug that blocked phone loads.
#   4. Starts the Expo dev server (QR code appears in this window).
#
# Prereq: backend already running (.\start-backend.ps1) and your phone on
# the SAME Wi-Fi/hotspot. For browser-only testing use:  npm run web

$ErrorActionPreference = "Stop"
$nodePath = "C:\Program Files\nodejs"
if (Test-Path $nodePath) { $env:Path = "$nodePath;$env:Path" }

# 1. Detect LAN IP (skip loopback, link-local, and virtual adapters).
$ip = (Get-NetIPAddress -AddressFamily IPv4 |
    Where-Object {
        $_.IPAddress -notmatch '^127\.|^169\.254' -and
        $_.InterfaceAlias -notmatch 'vEthernet|WSL|Loopback|Default'
    } | Select-Object -First 1).IPAddress

if (-not $ip) { Write-Host "Could not detect a LAN IP. Are you on Wi-Fi/hotspot?" -ForegroundColor Red; exit 1 }
Write-Host "Detected LAN IP: $ip" -ForegroundColor Green

# 2. Sync the IP into mobile/app.json (targeted regex - preserves formatting).
$appJson = Join-Path $PSScriptRoot "mobile\app.json"
$content = Get-Content $appJson -Raw
$newUrl = "http://${ip}:8000/api/v1"
# Build the replacement with single-quoted literals + concatenation to
# avoid escaped-quote parsing issues.
$replacement = '"apiBaseUrl": "' + $newUrl + '"'
$content = $content -replace '"apiBaseUrl":\s*"[^"]*"', $replacement
# Write UTF-8 WITHOUT a BOM (a BOM would break Expo's JSON parser).
[System.IO.File]::WriteAllText($appJson, $content)
Write-Host "app.json apiBaseUrl -> $newUrl" -ForegroundColor Green

# 3. Force the packager hostname to the LAN IP (fixes 127.0.0.1 bundle error).
$env:REACT_NATIVE_PACKAGER_HOSTNAME = $ip

# 4. Verify backend is reachable on that IP before starting.
try {
    $r = Invoke-WebRequest "http://${ip}:8000/api/v1/health" -TimeoutSec 5 -UseBasicParsing
    Write-Host "Backend reachable on LAN: $($r.Content)" -ForegroundColor Green
} catch {
    Write-Host "WARNING: backend not reachable on ${ip}:8000 - run .\start-backend.ps1 first, and make sure the phone is on this network." -ForegroundColor Yellow
}

# 5. Start Expo (QR appears here; scan with Expo Go).
Set-Location (Join-Path $PSScriptRoot "mobile")
Write-Host "Starting Expo... scan the QR with Expo Go (SDK 51 build)." -ForegroundColor Cyan
& "$nodePath\npx.cmd" expo start
