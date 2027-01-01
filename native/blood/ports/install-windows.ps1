$ErrorActionPreference = 'Stop'
$app = Join-Path $env:LOCALAPPDATA 'Programs\Bloody TS'
if (Test-Path -LiteralPath $app) { throw 'Expected an empty installation directory' }
$check = 'dist/SHA256SUMS'
'' | Set-Content -Encoding ascii $check
try {
    & ./install.ps1 -PackageDirectory dist -Quiet
    throw 'Missing checksum accepted'
} catch {
    if ($_.Exception.Message -ne 'Checksum mismatch.') { throw }
}
Get-FileHash -Algorithm SHA256 -Path 'dist/*.exe','dist/*.zip' |
    ForEach-Object { "$($_.Hash.ToLowerInvariant())  $(Split-Path -Leaf $_.Path)" } |
    Set-Content -Encoding ascii $check
function Test-PreviewWindow([string]$Folder) {
    python native/blood/ports/smoke.py "$Folder/bloody-ts.exe" "$env:RUNNER_TEMP/installed.png" --installed
    if ($LASTEXITCODE) { throw 'Installed app failed to start' }
}
& ./install.ps1 -PackageDirectory dist -Quiet
try {
    $key = 'HKCU:\Software\BloodyTS\Capabilities\URLAssociations'
    if ((Get-ItemPropertyValue $key ts3server) -ne 'BloodyTS.Invite') { throw 'Protocol registration missing' }
    Test-PreviewWindow $app
} finally {
    $result = Start-Process -FilePath "$app/unins000.exe" -ArgumentList '/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART' -PassThru -Wait
    if (Test-Path $key) { throw 'Protocol registration remained' }
    if ($result.ExitCode -or (Test-Path -LiteralPath "$app/bloody-ts.exe")) { throw 'Uninstall failed' }
}
$portable = Join-Path $env:RUNNER_TEMP 'Portable Test'
Expand-Archive -Path 'dist/Bloody-TS-windows-x64.zip' -DestinationPath $portable
Test-PreviewWindow $portable
Remove-Item -LiteralPath $portable -Recurse -Force
