[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$EvidenceRoot,
    [Parameter(Mandatory)][string]$Request,
    [ValidateSet('PhysicalCPU','PhysicalFull')][string]$Profile='PhysicalFull'
)
$ErrorActionPreference='Stop'
$root=Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
python (Join-Path $root 'tools/certification/campaign.py') --profile $Profile --request $Request --out $EvidenceRoot --phase preflight --initialize
exit $LASTEXITCODE
