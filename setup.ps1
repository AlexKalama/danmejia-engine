# DanMejia engine - one-time setup on a Windows PC. Run from this folder:
#   powershell -ExecutionPolicy Bypass -File .\setup.ps1
# Idempotent: run it again any time; it only installs what is missing.
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

function Have($cmd) { [bool](Get-Command $cmd -ErrorAction SilentlyContinue) }
$reopen = $false

if (-not (Have "py") -and -not (Have "python")) {
    winget install -e --id Python.Python.3.13 --accept-source-agreements --accept-package-agreements
    $reopen = $true
}
foreach ($t in @(@("ffmpeg", "Gyan.FFmpeg"), @("node", "OpenJS.NodeJS.LTS"), @("git", "Git.Git"))) {
    if (-not (Have $t[0])) {
        Write-Host "Installing $($t[0]) ..."
        winget install -e --id $t[1] --accept-source-agreements --accept-package-agreements
        $reopen = $true
    }
}
if ($reopen) {
    Write-Host "`nTools were installed. Close this window, open a NEW PowerShell here, and run setup.ps1 again." -ForegroundColor Yellow
    exit 0
}

$py = if (Have "py") { "py" } else { "python" }

# NextWork's installer: hashed, pinned venv (faster-whisper, OpenCV, OCR, yt-dlp), the Whisper
# model (sha256-checked) and the Remotion renderer, all under ~/.ai-video-editor. ~1.5 GB once.
Write-Host "`n[1/3] ai-editor toolchain (venv, transcription model, renderer) ..."
& $py "vendor\ai-video-editor\plugins\ai-editor\skills\setup\scripts\setup.py" bootstrap
if ($LASTEXITCODE -ne 0) { Write-Host "bootstrap reported a problem - see the FIX lines above, fix, re-run setup.ps1" -ForegroundColor Red; exit 1 }

# instaloader (Instagram profile download) goes into the same venv engine.py runs in
$editorHome = if ($env:AI_EDITOR_HOME) { $env:AI_EDITOR_HOME } else { Join-Path $env:USERPROFILE ".ai-video-editor" }
$vpy = Join-Path $editorHome "venv\Scripts\python.exe"
& $vpy -m pip install -q --disable-pip-version-check instaloader

Write-Host "`n[2/3] folders and source lists ..."
foreach ($d in @("inbox", "inbox_long", "inbox_broll", "sources", "data", "out")) { New-Item -ItemType Directory -Force $d | Out-Null }
if (-not (Test-Path ".env")) { Copy-Item ".env.example" ".env" }
& $py engine.py selfcheck
if ($LASTEXITCODE -ne 0) { Write-Host "selfcheck failed - see above" -ForegroundColor Red; exit 1 }

Write-Host "`n[3/3] doctor ..."
& $py engine.py doctor
Write-Host "`nSetup done. Next:" -ForegroundColor Green
Write-Host "  1. Gemini key (free, aistudio.google.com/apikey):  py `"$PSScriptRoot\engine.py`" setkey gemini"
Write-Host "  2. cd `"$PSScriptRoot`"   then   claude   and say: continue the danmejia engine"
