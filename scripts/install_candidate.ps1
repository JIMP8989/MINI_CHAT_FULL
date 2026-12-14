param([Parameter(Mandatory)][string]$ZipPath,[Parameter(Mandatory)][string]$ExpectedSha256,[Parameter(Mandatory)][string]$NewDirectory)
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
python (Join-Path $root 'tools/install_candidate.py') $ZipPath $NewDirectory --sha256 $ExpectedSha256
if($LASTEXITCODE -ne 0){throw 'No se instaló el candidato'}
Write-Host 'Versión nueva preparada. Cierre la aplicación anterior antes de abrir la nueva. No se activa ni elimina ninguna versión.'
