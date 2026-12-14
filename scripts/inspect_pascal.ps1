# Inspect a reviewed GPU runtime without executing llama-server or loading a GGUF.
param([Parameter(Mandatory)][string]$Directory)
$ErrorActionPreference='Stop'
$root=(Resolve-Path -LiteralPath $Directory).Path
$tool=Get-Command cuobjdump -CommandType Application -ErrorAction Stop
$nvcc=Get-Command nvcc -CommandType Application -ErrorAction Stop
$version=& $nvcc.Source --version | Out-String
if($LASTEXITCODE -ne 0 -or $version -notmatch 'release 12\.[0-9]+'){throw 'Use CUDA Toolkit 12.x for Pascal inspection'}
$found=@()
foreach($file in Get-ChildItem -LiteralPath $root -File){
 if($file.Extension -notin @('.dll','.exe')){continue}
 $out=& $tool.Source --list-elf $file.FullName 2>$null | Out-String
 if($LASTEXITCODE -eq 0 -and $out -match 'sm_61([^0-9]|$)'){
  $found += [ordered]@{name=$file.Name;sha256=(Get-FileHash -LiteralPath $file.FullName -Algorithm SHA256).Hash.ToLowerInvariant()}
 }
}
[ordered]@{schema=1;sm61_objects_found=$found;status=if($found.Count -gt 0){'SM61_OBJECT_PRESENT'}else{'NOT_CONFIRMED'};scope='Static evidence only; no physical inference or compatibility certification'}|ConvertTo-Json -Depth 5
if($found.Count -eq 0){exit 2}
