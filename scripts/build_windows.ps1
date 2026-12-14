$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
Push-Location (Join-Path $root 'src-tauri')
try {
  cargo build --release
  if($LASTEXITCODE -ne 0){throw 'cargo build failed'}
  $dist=Join-Path $root 'dist'
  New-Item -ItemType Directory -Force -Path $dist | Out-Null
  Copy-Item -LiteralPath '.\target\release\mini-chat-full.exe' -Destination $dist -Force
  $runtime=Join-Path $root 'runtime'
  if(Test-Path -LiteralPath $runtime){Copy-Item -LiteralPath $runtime -Destination $dist -Recurse -Force}
  Get-FileHash (Join-Path $dist 'mini-chat-full.exe') -Algorithm SHA256
} finally {Pop-Location}
