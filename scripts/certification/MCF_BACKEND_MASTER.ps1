# Single entry point. LocalR3 is explicitly authorized synthetic inference, not certification.
[CmdletBinding()]
param(
    [ValidateSet('Plan','CI','Readiness','LocalR3','Mega','PhysicalCPU','PhysicalFull')][string]$Profile='Plan',
    [string]$Request,
    [string]$EvidenceRoot,
    [string]$ExpectedHead,
    [string]$Models,
    [string]$Receipt,
    [string]$DiagnosticParent,
    [string]$Python,
    [string]$DesktopZip,
    [string]$DesktopSha256,
    [switch]$AcquireArtifacts,
    [switch]$AcquireFixtures,
    [switch]$BuildDesktopIfNeeded,
    [ValidateRange(180,900)][int]$NearTimeoutSeconds=600,
    [ValidateRange(0,300)][int]$MemoryWaitSeconds=180,
    [switch]$Quick,
    [switch]$GpuOnly,
    [switch]$Tune,
    [switch]$CacheReuse
)
$ErrorActionPreference='Stop'
$root=Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
function Test-McfPython([string]$Path) {
    if (-not $Path -or -not [IO.Path]::IsPathFullyQualified($Path) -or
        $Path -match '\\WindowsApps\\' -or -not (Test-Path -LiteralPath $Path -PathType Leaf)) {
        return $false
    }
    try {
        & $Path -I -B -c 'import sys,struct; sys.exit(0 if sys.version_info >= (3,11) and struct.calcsize("P")==8 else 2)' | Out-Null
        return ($LASTEXITCODE -eq 0)
    } catch { return $false }
}
if (-not $Python) {
    $Options = @(Get-Command python.exe -CommandType Application -All -ErrorAction SilentlyContinue |
        Select-Object -ExpandProperty Source -Unique)
    foreach ($Option in $Options) {
        if (Test-McfPython $Option) { $Python = $Option; break }
    }
}
if (-not (Test-McfPython $Python)) { throw 'Select one concrete Python 3.11+ x64 application (not WindowsApps)' }
Write-Host "Python: $Python"
if ($Profile -in @('Readiness','LocalR3','Mega')) {
    if ($ExpectedHead -notmatch '^(?:[0-9a-f]{40}|[0-9a-f]{64})$') { throw 'Reviewed full HEAD required' }
    if ($Quick -and $Tune) { throw 'Quick and Tune are mutually exclusive' }
    if ($EvidenceRoot) { throw 'Use DiagnosticParent here, not formal EvidenceRoot' }
    $argsList=@((Join-Path $root 'tools/certification/operator_start.py'),
        '--profile',$Profile,'--expected-head',$ExpectedHead,
        '--near-timeout-seconds',"$NearTimeoutSeconds",'--memory-wait-seconds',"$MemoryWaitSeconds")
    if ($Profile -ne 'Mega' -and ($DesktopZip -or $DesktopSha256 -or $AcquireArtifacts -or $AcquireFixtures -or $BuildDesktopIfNeeded)) { throw 'Artifact options require Mega' }
    if ($DesktopZip) { $argsList+=@('--desktop-zip',$DesktopZip) }
    if ($DesktopSha256) { $argsList+=@('--desktop-sha256',$DesktopSha256) }
    if ($AcquireArtifacts) { $argsList+=@('--acquire-artifacts') }
    if ($AcquireFixtures) { $argsList+=@('--acquire-fixtures') }
    if ($BuildDesktopIfNeeded) { $argsList+=@('--build-desktop-if-needed') }
    if ($Request) { $argsList+=@('--request',$Request) }
    if ($Models) { $argsList+=@('--models',$Models) }
    if ($Receipt) { $argsList+=@('--receipt',$Receipt) }
    if ($DiagnosticParent) { $argsList+=@('--diagnostic-parent',$DiagnosticParent) }
    if ($Quick) { $argsList+=@('--quick') }
    if ($GpuOnly) { $argsList+=@('--gpu-only') }
    if ($Tune) { $argsList+=@('--tune') }
    if ($CacheReuse) { $argsList+=@('--cache-reuse') }
} else {
    if ($Profile -in @('PhysicalCPU','PhysicalFull')) {
        if (-not $Request -or -not $EvidenceRoot) { throw 'Physical profile requires explicit Request and new external EvidenceRoot' }
        if ($ExpectedHead) {
            $Git=(Get-Command git.exe -CommandType Application -ErrorAction Stop | Select-Object -First 1).Source
            $actual=& $Git -C $root rev-parse HEAD
            if ($LASTEXITCODE -ne 0 -or $actual -ne $ExpectedHead) { throw 'Physical HEAD mismatch' }
        }
    }
    if ($Models -or $Receipt -or $DiagnosticParent -or $Quick -or $GpuOnly -or $Tune -or $CacheReuse -or $DesktopZip -or $DesktopSha256 -or $AcquireArtifacts -or $AcquireFixtures -or $BuildDesktopIfNeeded) {
        throw 'Local R3 options only apply to Readiness/LocalR3'
    }
    $argsList=@((Join-Path $root 'tools/certification/campaign.py'),'--profile',$Profile)
    if ($Request) {$argsList+=@('--request',$Request)}
    if ($EvidenceRoot) {$argsList+=@('--out',$EvidenceRoot)}
}
& $Python -I -B @argsList
exit $LASTEXITCODE
