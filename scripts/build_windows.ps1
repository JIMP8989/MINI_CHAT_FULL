param([Parameter(Mandatory)][string]$OutputZip,[switch]$IncludeGpu,[switch]$AllowUnpinnedCandidate)
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
$revision=git -C $root rev-parse HEAD
if($LASTEXITCODE -ne 0){throw 'No se pudo determinar revision'}
$dirty=git -C $root status --porcelain --untracked-files=normal
if($LASTEXITCODE -ne 0 -or $dirty){throw 'Se exige fuente limpia; preservar modificaciones'}
Push-Location (Join-Path $root 'src-tauri')
try{
 $lock=Test-Path -LiteralPath 'Cargo.lock'
 if(-not $lock -and -not $AllowUnpinnedCandidate){throw 'Falta Cargo.lock; no se permite build de distribucion sin lock'}
 if($lock){cargo build --release --locked}else{cargo build --release}
 if($LASTEXITCODE -ne 0){throw 'cargo build failed'}
 $params=@((Join-Path $root 'tools/package_release.py'),'--exe',(Join-Path $root 'src-tauri/target/release/mini-chat-full.exe'),'--cpu',(Join-Path $root 'runtime/cpu'),'--out',$OutputZip,'--revision',$revision)
 if($IncludeGpu){$params+=@('--gpu',(Join-Path $root 'runtime/gpu'))}
 python @params
 if($LASTEXITCODE -ne 0){throw 'Packaging failed'}
}finally{Pop-Location}
