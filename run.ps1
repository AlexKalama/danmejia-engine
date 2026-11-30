# Run the whole learning pipeline (resumable). Extra args pass through, e.g.:
#   .\run.ps1                       everything
#   .\run.ps1 --only danfreemind --limit 20   a quick first proof on 20 Shorts
Set-Location $PSScriptRoot
$py = if (Get-Command py -ErrorAction SilentlyContinue) { "py" } else { "python" }
& $py engine.py all @args
