$ErrorActionPreference = "Stop"
$projectDir = $PSScriptRoot
$desktopDir = [Environment]::GetFolderPath("Desktop")
$shortcutPath = Join-Path $desktopDir "J.A.R.V.I.S.lnk"
$launcherPath = Join-Path $projectDir "launch_jarvis.vbs"
$iconPath = Join-Path $projectDir "jarvis.ico"

if (-not (Test-Path $launcherPath)) {
    Write-Host "ERROR: launch_jarvis.vbs not found in $projectDir" -ForegroundColor Red
    exit 1
}

$wsh = New-Object -ComObject WScript.Shell
$sc = $wsh.CreateShortcut($shortcutPath)
$sc.TargetPath = "$env:SystemRoot\System32\wscript.exe"
$sc.Arguments = "`"$launcherPath`""
$sc.WorkingDirectory = $projectDir
$sc.Description = "Launch J.A.R.V.I.S. Personal AI Command HUD"
if (Test-Path $iconPath) {
    $sc.IconLocation = "$iconPath,0"
}
$sc.Save()

Write-Host ""
Write-Host "  OK! Desktop icon created at:" -ForegroundColor Green
Write-Host "  $shortcutPath" -ForegroundColor Cyan
Write-Host ""
Write-Host "  Double-click 'J.A.R.V.I.S' on your Desktop anytime to launch!" -ForegroundColor White
