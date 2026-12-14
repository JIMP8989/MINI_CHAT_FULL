# Runs one explicit phase of an existing physical LAB run. Never installs prerequisites.
[CmdletBinding()]
param([Parameter(Mandatory)][string]$EvidenceRoot)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
python (Join-Path $root 'tools/certification/campaign.py') --out $EvidenceRoot --phase rollback
exit $LASTEXITCODE
