# Creates LMS-share.zip on Desktop — excludes heavy/regenerated folders
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$desktop = [Environment]::GetFolderPath("Desktop")
$zipPath = Join-Path $desktop "LMS-share.zip"
$temp = Join-Path $env:TEMP "LMS-share-pack"

if (Test-Path $temp) { Remove-Item $temp -Recurse -Force }
New-Item -ItemType Directory -Path $temp | Out-Null

$exclude = @(
    "node_modules", "__pycache__", ".pytest_cache", ".git",
    "dist", "*.pyc", "db.sqlite3", "test.db", ".env"
)

Write-Host "Copying LMS to temp folder..."
robocopy $root $temp /E /XD node_modules __pycache__ .pytest_cache .git dist .venv venv `
    /XF db.sqlite3 test.db *.pyc .env `
    /NFL /NDL /NJH /NJS | Out-Null

# Ensure .env.example is included (friend copies to .env)
Copy-Item (Join-Path $root ".env.example") (Join-Path $temp ".env.example") -Force

if (Test-Path $zipPath) { Remove-Item $zipPath -Force }
Compress-Archive -Path (Join-Path $temp "*") -DestinationPath $zipPath -Force
Remove-Item $temp -Recurse -Force

Write-Host ""
Write-Host "Done! Send this file to your friend:" -ForegroundColor Green
Write-Host $zipPath
Write-Host ""
Write-Host "Also send SHARE_WITH_FRIEND.md (included in zip) for instructions."
