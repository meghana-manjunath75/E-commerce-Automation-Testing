<#
.SYNOPSIS
    Starts the Demo Registration App (port 3000) and AI Web Testing Agent (port 8000),
    polls both HTTP endpoints until ready, and opens both URLs in Google Chrome.
#>

$ErrorActionPreference = "Stop"

$ProjectRoot = $PSScriptRoot
$PythonExe = Join-Path $ProjectRoot "venv\Scripts\python.exe"
$LogsDir = Join-Path $ProjectRoot "reports\server_logs"

$DemoHost = "127.0.0.1"
$DemoPort = 3000
$DemoUrl = "http://${DemoHost}:${DemoPort}/register"

$AgentHost = "127.0.0.1"
$AgentPort = 8000
$AgentUrl = "http://${AgentHost}:${AgentPort}"

if (-not (Test-Path $PythonExe)) {
    Write-Host "[ERROR] Virtual environment Python not found at: $PythonExe" -ForegroundColor Red
    Write-Host "Create it first with: python -m venv venv; .\venv\Scripts\pip install -r requirements.txt"
    exit 1
}

New-Item -ItemType Directory -Path $LogsDir -Force | Out-Null

function Stop-ExistingPortListener {
    param([int]$Port)
    $conns = Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue
    foreach ($c in $conns) {
        if ($c.OwningProcess -and $c.OwningProcess -ne 0) {
            Write-Host "[INFO] Stopping existing process (PID $($c.OwningProcess)) on port $Port to avoid duplicates..." -ForegroundColor Yellow
            Stop-Process -Id $c.OwningProcess -Force -ErrorAction SilentlyContinue
        }
    }
}

foreach ($port in @($DemoPort, $AgentPort)) {
    Stop-ExistingPortListener -Port $port
}
Start-Sleep -Milliseconds 500

function Wait-ForHttpReady {
    param(
        [string]$Url,
        [System.Diagnostics.Process]$Process,
        [string]$Name,
        [int]$TimeoutSeconds = 25
    )

    $deadline = (Get-Date).AddSeconds($TimeoutSeconds)
    Write-Host "[INFO] Waiting for $Name at $Url ..." -ForegroundColor Cyan

    while ((Get-Date) -lt $deadline) {
        if ($Process.HasExited) {
            Write-Host "[ERROR] $Name exited unexpectedly with code $($Process.ExitCode)." -ForegroundColor Red
            return $false
        }
        try {
            $resp = Invoke-WebRequest -Uri $Url -UseBasicParsing -TimeoutSec 2
            if ($resp.StatusCode -eq 200) {
                Write-Host "[OK] $Name responded HTTP $($resp.StatusCode) at $Url" -ForegroundColor Green
                return $true
            }
        } catch {
            # Server not ready yet; keep polling
        }
        Start-Sleep -Milliseconds 500
    }

    Write-Host "[ERROR] Timed out after ${TimeoutSeconds}s waiting for $Name at $Url" -ForegroundColor Red
    return $false
}

function Open-InChrome {
    param([string]$Url)
    $chromePaths = @(
        "C:\Program Files\Google\Chrome\Application\chrome.exe",
        "C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"
    )
    $chromeExe = $chromePaths | Where-Object { Test-Path $_ } | Select-Object -First 1

    if ($chromeExe) {
        Start-Process -FilePath $chromeExe -ArgumentList $Url | Out-Null
        Write-Host "[OK] Opened $Url in Google Chrome." -ForegroundColor Green
    } else {
        & $PythonExe -c "import webbrowser; webbrowser.open('$Url')"
        Write-Host "[OK] Opened $Url via Python webbrowser." -ForegroundColor Green
    }
}

# Ports cleaned above to prevent duplicate server processes

$demoProc = $null
$agentProc = $null

try {
    Write-Host "[INFO] Starting Demo Registration App (demo_app.server:app) on port $DemoPort ..." -ForegroundColor Cyan
    $demoOut = Join-Path $LogsDir "demo_app.out.log"
    $demoErr = Join-Path $LogsDir "demo_app.err.log"
    $demoProc = Start-Process -FilePath $PythonExe `
        -ArgumentList "-m", "uvicorn", "demo_app.server:app", "--host", $DemoHost, "--port", "$DemoPort" `
        -WorkingDirectory $ProjectRoot `
        -RedirectStandardOutput $demoOut `
        -RedirectStandardError $demoErr `
        -PassThru -NoNewWindow

    if (-not (Wait-ForHttpReady -Url $DemoUrl -Process $demoProc -Name "Demo Registration App")) {
        if (Test-Path $demoErr) { Get-Content $demoErr | Write-Host -ForegroundColor Red }
        exit 1
    }
    Write-Host "[INFO] Demo Registration App is running in the background (Selenium will open it during test execution)." -ForegroundColor Cyan

    Write-Host "[INFO] Starting AI Web Testing Agent (dashboard.app:app) on port $AgentPort ..." -ForegroundColor Cyan
    $agentOut = Join-Path $LogsDir "agent_server.out.log"
    $agentErr = Join-Path $LogsDir "agent_server.err.log"
    $agentProc = Start-Process -FilePath $PythonExe `
        -ArgumentList "-m", "uvicorn", "dashboard.app:app", "--host", $AgentHost, "--port", "$AgentPort" `
        -WorkingDirectory $ProjectRoot `
        -RedirectStandardOutput $agentOut `
        -RedirectStandardError $agentErr `
        -PassThru -NoNewWindow

    if (-not (Wait-ForHttpReady -Url $AgentUrl -Process $agentProc -Name "AI Web Testing Agent")) {
        if (Test-Path $agentErr) { Get-Content $agentErr | Write-Host -ForegroundColor Red }
        exit 1
    }
    Open-InChrome -Url $AgentUrl

    Write-Host ""
    Write-Host "============================================================" -ForegroundColor Green
    Write-Host " Both servers are running!" -ForegroundColor Green
    Write-Host "   Demo Registration App : $DemoUrl (PID $($demoProc.Id))"
    Write-Host "   AI Web Testing Agent  : $AgentUrl (PID $($agentProc.Id))"
    Write-Host " Press Ctrl+C in this terminal to stop both servers."
    Write-Host "============================================================" -ForegroundColor Green

    while (-not $demoProc.HasExited -and -not $agentProc.HasExited) {
        Start-Sleep -Seconds 2
    }

    Write-Host "[WARN] One of the servers exited unexpectedly." -ForegroundColor Yellow
}
finally {
    Write-Host "[INFO] Shutting down servers..." -ForegroundColor Yellow
    if ($demoProc -and -not $demoProc.HasExited) { Stop-Process -Id $demoProc.Id -Force -ErrorAction SilentlyContinue }
    if ($agentProc -and -not $agentProc.HasExited) { Stop-Process -Id $agentProc.Id -Force -ErrorAction SilentlyContinue }
}
