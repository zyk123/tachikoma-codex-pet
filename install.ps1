$ErrorActionPreference = 'Stop'

$sourceDirectory = Split-Path -Parent $MyInvocation.MyCommand.Path
$targetDirectory = Join-Path $env:USERPROFILE '.codex\pets\tachikoma'
$requiredFiles = @('pet.json', 'spritesheet.png')

foreach ($file in $requiredFiles) {
    $sourceFile = Join-Path $sourceDirectory $file
    if (-not (Test-Path -LiteralPath $sourceFile -PathType Leaf)) {
        throw "Missing installation file: $sourceFile"
    }
}

New-Item -ItemType Directory -Force -Path $targetDirectory | Out-Null
foreach ($file in $requiredFiles) {
    Copy-Item -LiteralPath (Join-Path $sourceDirectory $file) -Destination (Join-Path $targetDirectory $file) -Force
}

Write-Host "Installed to: $targetDirectory" -ForegroundColor Cyan
Write-Host 'In Codex, open Settings > Personalization > Pets, click Refresh, select Tachikoma, and then wake the pet.'
