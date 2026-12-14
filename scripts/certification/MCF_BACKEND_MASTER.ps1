# Plan is read-only. Physical profiles require an explicitly reviewed request and fresh LAB account.
[CmdletBinding()]
param(
    [ValidateSet('Plan','CI','PhysicalCPU','PhysicalFull')][string]$Profile='Plan',
    [string]$Request,
    [string]$EvidenceRoot
)
$ErrorActionPreference='Stop'
$root=Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$argsList=@((Join-Path $root 'tools/certification/campaign.py'),'--profile',$Profile)
if($Request){$argsList+=@('--request',$Request)}
if($EvidenceRoot){$argsList+=@('--out',$EvidenceRoot)}
& python @argsList
exit $LASTEXITCODE
