# Passive hardware inventory. Does not load a model, install drivers or change system settings.
[CmdletBinding()]
param()
$ErrorActionPreference='Stop'
$os=Get-CimInstance -ClassName Win32_OperatingSystem
$cpu=Get-CimInstance -ClassName Win32_Processor
$gpu=@()
$notes=@()
# Search only fixed vendor/system locations, not PATH or the working directory.
$roots=@()
if($env:SystemRoot){$roots+=Join-Path $env:SystemRoot 'System32\nvidia-smi.exe'}
if($env:ProgramFiles){$roots+=Join-Path $env:ProgramFiles 'NVIDIA Corporation\NVSMI\nvidia-smi.exe'}
$smi=$roots|Where-Object {Test-Path -LiteralPath $_ -PathType Leaf}|Select-Object -First 1
if($smi){
    $sig=Get-AuthenticodeSignature -LiteralPath $smi
    if($sig.Status -eq 'Valid' -and $sig.SignerCertificate.Subject -match 'NVIDIA'){
        $lines=& $smi '--query-gpu=name,memory.total,memory.free,driver_version' '--format=csv,noheader,nounits'
        if($LASTEXITCODE -eq 0){
            foreach($line in $lines){
                $p=$line -split ','
                if($p.Count -eq 4){
                    $total=0L;$free=0L
                    if([long]::TryParse($p[1].Trim(),[ref]$total) -and [long]::TryParse($p[2].Trim(),[ref]$free) -and $total -gt 0 -and $free -ge 0 -and $free -le $total){
                        $gpu+= [ordered]@{name=$p[0].Trim();total_mib=$total;free_mib=$free;driver=$p[3].Trim()}
                    }
                }
            }
        }else{$notes+='nvidia-smi returned an error'}
    }else{$notes+='nvidia-smi signature was not validated; skipped'}
}else{$notes+='nvidia-smi not found in fixed locations'}
if($gpu.Count -eq 0){$notes+='Dedicated VRAM free is UNKNOWN; do not substitute nominal adapter memory'}
[ordered]@{
    schema=1;observed_at_utc=[DateTime]::UtcNow.ToString('o');
    os=$os.Caption;architecture=$os.OSArchitecture;
    cpu=@($cpu|ForEach-Object {[ordered]@{name=$_.Name;cores=$_.NumberOfCores;logical=$_.NumberOfLogicalProcessors}});
    physical_total_mib=[math]::Floor($os.TotalVisibleMemorySize/1024);
    physical_free_mib=[math]::Floor($os.FreePhysicalMemory/1024);
    gpu=$gpu;notes=$notes
}|ConvertTo-Json -Depth 6
