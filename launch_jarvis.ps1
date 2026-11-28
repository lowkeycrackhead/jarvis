$ErrorActionPreference = "Continue"
$dir = $PSScriptRoot
Set-Location -LiteralPath $dir

# Support running from either root folder or mega-project--jarvis subfolder
$serverScript = Join-Path $dir "server.py"
if (-not (Test-Path $serverScript)) {
    $sub = Join-Path $dir "mega-project--jarvis\server.py"
    if (Test-Path $sub) {
        $dir = Split-Path $sub -Parent
        $serverScript = $sub
        Set-Location -LiteralPath $dir
    }
}

$logFile = Join-Path $dir "jarvis_launch.log"

function Test-JarvisUp {
    try {
        $r = Invoke-WebRequest -Uri "http://127.0.0.1:5000/api/health" -TimeoutSec 1 -UseBasicParsing
        return ($r.StatusCode -eq 200)
    } catch {
        return $false
    }
}

function Open-JarvisBrowser {
    $url = "http://127.0.0.1:5000"
    $chromes = @(
        (Join-Path $env:ProgramFiles "Google\Chrome\Application\chrome.exe"),
        (Join-Path ${env:ProgramFiles(x86)} "Google\Chrome\Application\chrome.exe"),
        (Join-Path $env:LOCALAPPDATA "Google\Chrome\Application\chrome.exe")
    )
    foreach ($c in $chromes) {
        if ($c -and (Test-Path $c)) {
            Start-Process -FilePath $c -ArgumentList $url
            return
        }
    }
    Start-Process $url
}

# 1. Already running? Just open Chrome immediately
if (Test-JarvisUp) {
    Open-JarvisBrowser
    exit 0
}

# 2. Find Python 3.12 (or whichever Python actually has flask installed)
$candidates = @(
    @{ exe = "py"; args = @("-3.12") },
    @{ exe = (Join-Path $env:LOCALAPPDATA "Programs\Python\Python312\python.exe"); args = @() },
    @{ exe = "C:\Python312\python.exe"; args = @() },
    @{ exe = "C:\Program Files\Python312\python.exe"; args = @() },
    @{ exe = (Join-Path $dir ".venv\Scripts\python.exe"); args = @() },
    @{ exe = "py"; args = @("-3.11") },
    @{ exe = "python"; args = @() }
)

$picked = $null
foreach ($cand in $candidates) {
    $exe = $cand.exe
    $a = $cand.args
    $exists = if ($exe -like "*\*") { Test-Path $exe } else { [bool](Get-Command $exe -ErrorAction SilentlyContinue) }
    if (-not $exists) { continue }
    try {
        & $exe @a -c "import flask" 2>$null
        if ($LASTEXITCODE -eq 0) {
            $picked = $cand
            break
        }
    } catch {}
}

if (-not $picked) {
    "ERROR: Could not find Python 3.12 (or any Python with Flask installed)." | Out-File $logFile -Encoding utf8
    Add-Type -AssemblyName PresentationFramework
    [System.Windows.MessageBox]::Show("Could not find Python 3.12 with Flask installed. Run 'py -3.12 -m pip install -r requirements.txt' once in VS Code.", "J.A.R.V.I.S. Launcher") | Out-Null
    exit 1
}

# 3. Launch server.py cleanly in background with JARVIS_NO_AUTO_OPEN=1
$env:JARVIS_NO_AUTO_OPEN = "1"
$allArgs = @()
$allArgs += $picked.args
$allArgs += "server.py"

"Launching with: $($picked.exe) $($allArgs -join ' ')" | Out-File $logFile -Encoding utf8
$errLog = Join-Path $dir "jarvis_launch_err.log"
Start-Process -FilePath $picked.exe -ArgumentList $allArgs -WorkingDirectory $dir -WindowStyle Hidden -RedirectStandardOutput $logFile -RedirectStandardError $errLog

# 4. Wait up to 25 seconds until Flask responds 200 OK, then open Chrome
$ready = $false
for ($i = 0; $i -lt 50; $i++) {
    Start-Sleep -Milliseconds 500
    if (Test-JarvisUp) {
        $ready = $true
        break
    }
}

if ($ready) {
    Open-JarvisBrowser
} else {
    $errTxt = ""
    if (Test-Path $errLog) { $errTxt = (Get-Content $errLog -Raw -ErrorAction SilentlyContinue) }
    Add-Type -AssemblyName PresentationFramework
    [System.Windows.MessageBox]::Show("J.A.R.V.I.S. did not respond on port 5000.`n`nDetails:`n$errTxt", "J.A.R.V.I.S. Launcher") | Out-Null
}
