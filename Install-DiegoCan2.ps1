$ErrorActionPreference = "Stop"

$sourceDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$installDir = Join-Path $env:LOCALAPPDATA "Programs\DiegoCan2"
$desktop = [Environment]::GetFolderPath("Desktop")
$startMenu = Join-Path $env:APPDATA "Microsoft\Windows\Start Menu\Programs\DiegoCan2"

Write-Host ""
Write-Host "DiegoCan2 installer" -ForegroundColor Cyan
Write-Host "===================" -ForegroundColor Cyan
Write-Host ""

if (-not (Get-Command py -ErrorAction SilentlyContinue)) {
    Write-Host "Python was not found. Install Python 3.10 or newer, then run this installer again." -ForegroundColor Yellow
    Start-Process "https://www.python.org/downloads/"
    Read-Host "Press Enter to close"
    exit 1
}

$pythonCheck = & py -3 -c "import sys; raise SystemExit(0 if sys.version_info >= (3, 10) else 1)" 2>$null
if ($LASTEXITCODE -ne 0) {
    Write-Host "Python 3.10 or newer was not found. Install a current Python 3 release, then run this installer again." -ForegroundColor Yellow
    Start-Process "https://www.python.org/downloads/"
    Read-Host "Press Enter to close"
    exit 1
}

if (-not (Test-Path (Join-Path $sourceDir "gui.py")) -or -not (Test-Path (Join-Path $sourceDir "app.py"))) {
    throw "The installer could not find gui.py and app.py. Extract the complete DiegoCan2 ZIP before running this file."
}

New-Item -ItemType Directory -Path $installDir -Force | Out-Null

# Avoid copying a folder onto itself when the installer is run from its installed location.
if ([IO.Path]::GetFullPath($sourceDir).TrimEnd('\') -ne [IO.Path]::GetFullPath($installDir).TrimEnd('\')) {
    Get-ChildItem -LiteralPath $sourceDir -Force |
        Where-Object { $_.Name -notin @(".git", "__pycache__") } |
        ForEach-Object {
            Copy-Item -LiteralPath $_.FullName -Destination $installDir -Recurse -Force
        }
}

$launcher = Join-Path $installDir "Start-DiegoCan2.bat"
if (-not (Test-Path $launcher)) {
    throw "The launcher was not found after installation."
}

$wsh = New-Object -ComObject WScript.Shell
$desktopShortcut = $wsh.CreateShortcut((Join-Path $desktop "DiegoCan2.lnk"))
$desktopShortcut.TargetPath = $launcher
$desktopShortcut.WorkingDirectory = $installDir
$desktopShortcut.Description = "Start your local DiegoCan2 AI assistant"
$desktopShortcut.Save()

New-Item -ItemType Directory -Path $startMenu -Force | Out-Null
$menuShortcut = $wsh.CreateShortcut((Join-Path $startMenu "DiegoCan2.lnk"))
$menuShortcut.TargetPath = $launcher
$menuShortcut.WorkingDirectory = $installDir
$menuShortcut.Description = "Start your local DiegoCan2 AI assistant"
$menuShortcut.Save()

Write-Host "DiegoCan2 was installed to:" -ForegroundColor Green
Write-Host $installDir
Write-Host ""
Write-Host "Desktop and Start Menu shortcuts were created." -ForegroundColor Green

if (-not (Get-Command ollama -ErrorAction SilentlyContinue)) {
    Write-Host "Ollama was not found on PATH. Install it from https://ollama.com/download and then open DiegoCan2." -ForegroundColor Yellow
    Start-Process "https://ollama.com/download"
} else {
    Write-Host "Ollama command found. Make sure Ollama is running and at least one model is installed." -ForegroundColor Green
}

$answer = Read-Host "Start DiegoCan2 now? (Y/N)"
if ($answer -match "^[Yy]") {
    Start-Process -FilePath $launcher -WorkingDirectory $installDir
}
Write-Host ""
Read-Host "Installation complete. Press Enter to close"
