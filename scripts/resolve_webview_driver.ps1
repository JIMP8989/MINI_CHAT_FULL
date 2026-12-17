# Hosted CI only: choose a Microsoft-signed EdgeDriver matching WebView2, not Edge browser.
# No global PATH, runtime, registry, system policy, or owner-machine changes.
param([Parameter(Mandatory)][string]$LabRoot)
$ErrorActionPreference = 'Stop'
if ($env:GITHUB_ACTIONS -ne 'true' -or -not $env:RUNNER_TEMP) { throw 'Driver acquisition is restricted to the disposable GitHub LAB' }
$parent = [IO.Path]::GetFullPath($env:RUNNER_TEMP).TrimEnd('\') + '\'
$destination = [IO.Path]::GetFullPath($LabRoot)
if (-not $destination.StartsWith($parent, [StringComparison]::OrdinalIgnoreCase) -or (Test-Path -LiteralPath $destination)) { throw 'Require a new directory under RUNNER_TEMP' }
$roots = @(
    (Join-Path ${env:ProgramFiles(x86)} 'Microsoft\EdgeWebView\Application'),
    (Join-Path $env:LOCALAPPDATA 'Microsoft\EdgeWebView\Application')
)
$versions = @(
    foreach ($root in $roots) {
        if (Test-Path -LiteralPath $root) {
            foreach ($entry in Get-ChildItem -LiteralPath $root -Directory) {
                if ($entry.Name -match '^[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+$' -and (Test-Path -LiteralPath (Join-Path $entry.FullName 'msedgewebview2.exe') -PathType Leaf)) { $entry.Name }
            }
        }
    }
)
$versions = @($versions | Sort-Object -Unique)
$client = '{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}'
$registered = @(('HKCU:\SOFTWARE\Microsoft\EdgeUpdate\Clients\'+$client), ('HKLM:\SOFTWARE\WOW6432Node\Microsoft\EdgeUpdate\Clients\'+$client), ('HKLM:\SOFTWARE\Microsoft\EdgeUpdate\Clients\'+$client))
$version = $null
foreach ($key in $registered) {
    $value = Get-ItemPropertyValue -LiteralPath $key -Name pv -ErrorAction SilentlyContinue
    if ($value -and $value -in $versions) { $version = [string]$value; break }
}
if (-not $version -and @($versions).Count -eq 1) { $version = [string]$versions[0] }
if (-not $version -or $version -notmatch '^[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+$') { throw 'Cannot identify a unique active WebView2 runtime' }
Write-Host "Observed WebView2 runtime: $version; installed versions: $($versions -join ', ')"
function Assert-SignedDriver([string]$Path) {
    $signature = Get-AuthenticodeSignature -FilePath $Path
    if ($signature.Status -ne 'Valid' -or $null -eq $signature.SignerCertificate -or $signature.SignerCertificate.Subject -notmatch '(?i)(^|,\s*)O=Microsoft Corporation(,|$)') { throw 'EdgeDriver Microsoft signature not verified' }
    $reported = (& $Path --version | Out-String)
    if ($LASTEXITCODE -ne 0 -or $reported -notmatch "\b$([regex]::Escape($version))\b") { throw 'EdgeDriver version does not match observed WebView2' }
    Write-Host "Microsoft signature and exact version verified: $version; SHA256=$((Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLowerInvariant())"
}
$installed = Get-Command msedgedriver.exe -CommandType Application -ErrorAction SilentlyContinue
if ($installed -and (Get-Item -LiteralPath $installed.Source).VersionInfo.ProductVersion -eq $version) {
    Assert-SignedDriver $installed.Source
    return $installed.Source
}
New-Item -ItemType Directory -Path $destination -ErrorAction Stop | Out-Null
$archive = Join-Path $destination 'edgedriver_win64.zip'
$url = "https://msedgedriver.microsoft.com/$version/edgedriver_win64.zip"
# Retry only acquisition, never version/signature verification or actual E2E.
# Hosted runner connections can abort mid-transfer (curl 55/56). Fresh output
# on each retry avoids treating a truncated ZIP as successfully downloaded.
$downloaded = $false
for ($attempt = 1; $attempt -le 3; $attempt++) {
    if (Test-Path -LiteralPath $archive) { Remove-Item -LiteralPath $archive -Force -ErrorAction Stop }
    & curl.exe --fail --silent --show-error --location --proto '=https' --proto-redir '=https' --connect-timeout 20 --max-time 120 --max-filesize 50000000 --output $archive $url
    $code = $LASTEXITCODE
    if ($code -eq 0 -and (Test-Path -LiteralPath $archive -PathType Leaf) -and (Get-Item -LiteralPath $archive).Length -gt 0) {
        $downloaded = $true; break
    }
    Write-Warning "Microsoft EdgeDriver acquisition attempt $attempt/3 failed (curl=$code)"
    # Do not retry permanent HTTP errors or size-limit violations.
    if ($code -notin @(0,5,6,7,18,28,35,52,55,56,92)) { break }
    if ($attempt -lt 3) { Start-Sleep -Seconds (3 * $attempt) }
}
if (-not $downloaded) { throw 'Microsoft EdgeDriver download failed; E2E not executed' }
# Extract only the one expected executable, not arbitrary archive paths.
Add-Type -AssemblyName System.IO.Compression.FileSystem
$zip = [IO.Compression.ZipFile]::OpenRead($archive)
$driver = Join-Path $destination 'msedgedriver.exe'
try {
    $members = @($zip.Entries | Where-Object FullName -CEQ 'msedgedriver.exe')
    if ($members.Count -ne 1 -or $members[0].Length -le 0 -or $members[0].Length -gt 100000000) { throw 'Unexpected EdgeDriver archive layout' }
    [IO.Compression.ZipFileExtensions]::ExtractToFile($members[0], $driver, $false)
} finally { $zip.Dispose() }
Assert-SignedDriver $driver
return $driver
