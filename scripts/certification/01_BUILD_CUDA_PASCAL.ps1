# Build preparation uses the canonical lock; static validation is a distinct phase.
[CmdletBinding(DefaultParameterSetName='Inspect')]
param(
    [Parameter(Mandatory,ParameterSetName='Inspect')][string]$EvidenceRoot,
    [Parameter(Mandatory,ParameterSetName='Compile')][switch]$Compile
)
$ErrorActionPreference='Stop'
$root=Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
if($Compile){
    $lock=Get-Content -LiteralPath (Join-Path $root 'config/runtime.lock.json') -Raw | ConvertFrom-Json
    $hostExe=(Get-Process -Id $PID).Path
    & $hostExe -NoProfile -NonInteractive -File (Join-Path $root 'scripts/build_engine.ps1') -Revision $lock.target_commit -Profile gpu
    if($LASTEXITCODE -ne 0){exit $LASTEXITCODE}
    Write-Host 'Build completed; inspect exact output and independently review/stage runtime before certification. No GPU gate closed.'
    exit 0
}
python (Join-Path $root 'tools/certification/campaign.py') --out $EvidenceRoot --phase build_cuda
exit $LASTEXITCODE
