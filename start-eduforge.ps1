param(
    [int]$BackendPort = 8000,
    [int]$FrontendPort = 5173,
    [switch]$SkipCleanup,
    [switch]$OpenBrowser,
    [switch]$CheckOnly
)

$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$BackendDir = Join-Path $Root "backend\src"
$FrontendDir = Join-Path $Root "frontend"
$LogDir = Join-Path $Root "logs"

function Write-Step($Message) {
    Write-Host "[EduForge] $Message" -ForegroundColor Cyan
}

function Resolve-Python {
    $candidates = @()
    if ($env:EDUFORGE_PYTHON) {
        $candidates += $env:EDUFORGE_PYTHON
    }
    $candidates += "C:\Users\31247\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
    $candidates += (Join-Path $Root ".venv\Scripts\python.exe")
    $candidates += (Join-Path $Root "backend\.venv\Scripts\python.exe")

    foreach ($candidate in $candidates) {
        if ($candidate -and (Test-Path -LiteralPath $candidate)) {
            return (Resolve-Path -LiteralPath $candidate).Path
        }
    }

    $command = Get-Command python.exe -ErrorAction SilentlyContinue
    if ($command -and ($command.Source -notmatch "\\WindowsApps\\python\.exe$")) {
        return $command.Source
    }

    throw "Python executable was not found. Install Python or set EDUFORGE_PYTHON to python.exe."
}

function Resolve-Npm {
    $npm = Get-Command npm.cmd -ErrorAction SilentlyContinue
    if ($npm) {
        return $npm.Source
    }
    $npm = Get-Command npm -ErrorAction SilentlyContinue
    if ($npm) {
        return $npm.Source
    }
    throw "npm was not found. Install Node.js first."
}

function Stop-PortProcess([int]$Port) {
    $connections = Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue
    $processIds = @($connections | Select-Object -ExpandProperty OwningProcess -Unique)
    foreach ($processId in $processIds) {
        if (-not $processId -or $processId -eq $PID) {
            continue
        }
        $process = Get-Process -Id $processId -ErrorAction SilentlyContinue
        if ($process) {
            Write-Step "Stopping process on port $Port PID=$processId ($($process.ProcessName))"
            Stop-Process -Id $processId -Force -ErrorAction SilentlyContinue
        }
    }
}

function Wait-PortClear([int]$Port, [int]$TimeoutSeconds = 8) {
    $deadline = (Get-Date).AddSeconds($TimeoutSeconds)
    while ((Get-Date) -lt $deadline) {
        $active = @(Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue)
        if ($active.Count -eq 0) {
            return $true
        }
        Start-Sleep -Milliseconds 500
    }
    return $false
}

function Show-PortOwners([int]$Port) {
    $connections = @(Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue)
    foreach ($connection in $connections) {
        $process = Get-Process -Id $connection.OwningProcess -ErrorAction SilentlyContinue
        $name = if ($process) { $process.ProcessName } else { "unknown/stale" }
        Write-Host "Port $Port -> PID=$($connection.OwningProcess) $name"
    }
}

function Wait-HttpOk([string]$Url, [int]$TimeoutSeconds = 30) {
    $deadline = (Get-Date).AddSeconds($TimeoutSeconds)
    while ((Get-Date) -lt $deadline) {
        try {
            $response = Invoke-WebRequest -Uri $Url -UseBasicParsing -TimeoutSec 3
            if ($response.StatusCode -ge 200 -and $response.StatusCode -lt 500) {
                return $true
            }
        } catch {
            Start-Sleep -Milliseconds 600
        }
    }
    return $false
}

if (-not (Test-Path -LiteralPath $BackendDir)) {
    throw "Backend directory does not exist: $BackendDir"
}
if (-not (Test-Path -LiteralPath $FrontendDir)) {
    throw "Frontend directory does not exist: $FrontendDir"
}

$Python = Resolve-Python
$Npm = Resolve-Npm
$BackendEnv = Join-Path $Root "backend\.env"

Write-Step "Project root: $Root"
Write-Step "Python: $Python"
Write-Step "npm: $Npm"
if (Test-Path -LiteralPath $BackendEnv) {
    Write-Step "Backend env file: $BackendEnv"
} else {
    Write-Host "[EduForge] Warning: backend\.env was not found. Backend will use mock/default config." -ForegroundColor Yellow
}

if ($CheckOnly) {
    Write-Step "Check complete. Services were not started."
    exit 0
}

New-Item -ItemType Directory -Force -Path $LogDir | Out-Null

if (-not $SkipCleanup) {
    Stop-PortProcess $BackendPort
    Stop-PortProcess $FrontendPort
    [void](Wait-PortClear $BackendPort)
    [void](Wait-PortClear $FrontendPort)
    Start-Sleep -Seconds 1
}

$backendOut = Join-Path $LogDir "backend.out.log"
$backendErr = Join-Path $LogDir "backend.err.log"
$frontendOut = Join-Path $LogDir "frontend.out.log"
$frontendErr = Join-Path $LogDir "frontend.err.log"

Write-Step "Starting backend: http://127.0.0.1:$BackendPort"
Start-Process `
    -FilePath $Python `
    -ArgumentList @("-m", "uvicorn", "app.main:app", "--reload", "--host", "127.0.0.1", "--port", "$BackendPort") `
    -WorkingDirectory $BackendDir `
    -WindowStyle Hidden `
    -RedirectStandardOutput $backendOut `
    -RedirectStandardError $backendErr

Write-Step "Starting frontend: http://127.0.0.1:$FrontendPort"
Start-Process `
    -FilePath $Npm `
    -ArgumentList @("run", "dev", "--", "--host", "127.0.0.1", "--port", "$FrontendPort") `
    -WorkingDirectory $FrontendDir `
    -WindowStyle Hidden `
    -RedirectStandardOutput $frontendOut `
    -RedirectStandardError $frontendErr

$backendReady = Wait-HttpOk "http://127.0.0.1:$BackendPort/openapi.json" 40
$frontendReady = Wait-HttpOk "http://127.0.0.1:$FrontendPort" 40

Write-Host ""
Write-Step "Startup result"
Write-Host "Backend:  $(if ($backendReady) { 'OK' } else { 'Not confirmed; check logs/backend.err.log' })  http://127.0.0.1:$BackendPort"
Write-Host "Frontend: $(if ($frontendReady) { 'OK' } else { 'Not confirmed; check logs/frontend.err.log' })  http://127.0.0.1:$FrontendPort"
Write-Host "Logs: $LogDir"
Write-Host ""
Write-Step "Port owners"
Show-PortOwners $BackendPort
Show-PortOwners $FrontendPort

if ($OpenBrowser -and $frontendReady) {
    Start-Process "http://127.0.0.1:$FrontendPort"
}
