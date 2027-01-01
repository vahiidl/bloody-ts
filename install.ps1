# Install the current x64 release for this account, without elevation.
[CmdletBinding()]
param([string]$PackageDirectory, [switch]$Quiet)
$ErrorActionPreference = 'Stop'
if ($env:OS -ne 'Windows_NT' -or ($env:PROCESSOR_ARCHITEW6432 -ne 'AMD64' -and $env:PROCESSOR_ARCHITECTURE -ne 'AMD64')) {
    throw 'Bloody TS requires Windows x64.'
}
$repo = if ($env:BLOODY_TS_REPO) { $env:BLOODY_TS_REPO } else { 'vahiidl/bloody-ts' }
$work = Join-Path ([IO.Path]::GetTempPath()) ([Guid]::NewGuid().ToString())
$null = New-Item -ItemType Directory -Path $work
try {
    $package = 'Bloody-TS-Setup-x64.exe'
    foreach ($asset in 'SHA256SUMS', $package) {
        $dest = Join-Path $work $asset
        if ($PackageDirectory) {
            Copy-Item -LiteralPath (Join-Path $PackageDirectory $asset) -Destination $dest
        } else {
            Invoke-WebRequest -UseBasicParsing -Uri "https://github.com/$repo/releases/latest/download/$asset" -OutFile $dest
        }
    }
    $installer = Join-Path $work $package
    $digest = (Get-FileHash -LiteralPath $installer -Algorithm SHA256).Hash
    $expected = @(Get-Content -LiteralPath (Join-Path $work 'SHA256SUMS') |
        Where-Object { $_ -match '^[a-f0-9]{64}\s+Bloody-TS-Setup-x64\.exe$' })
    if ($expected.Count -ne 1 -or $expected[0].Substring(0,64) -ne $digest) { throw 'Checksum mismatch.' }
    $options = @('/CURRENTUSER', '/NORESTART')
    if ($Quiet) { $options += '/VERYSILENT', '/SUPPRESSMSGBOXES' }
    $result = Start-Process -FilePath $installer -ArgumentList $options -Wait -PassThru
    if ($result.ExitCode -ne 0) { throw "Setup exited with code $($result.ExitCode)." }
} finally {
    Remove-Item -LiteralPath $work -Recurse -Force
}
