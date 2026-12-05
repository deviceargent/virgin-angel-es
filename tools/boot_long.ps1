param(
  [Parameter(Mandatory=$true)][string]$Conf,
  [Parameter(Mandatory=$true)][string]$Prefix
)
$ErrorActionPreference = 'Stop'
$base = 'C:\Users\inmul\Documents\OpenCode Proyectos\virgin-angel-es'
$exe  = Join-Path $base 'runtime\dosbox-x\bin\x64\Release\dosbox-x.exe'
$shot = Join-Path $base 'tools\shot.ps1'
$key  = Join-Path $base 'tools\key.ps1'
$dir  = Join-Path $base 'output\captures'

Get-Process -Name dosbox-x -ErrorAction SilentlyContinue | Stop-Process -Force
Start-Sleep -Seconds 2
$p = Start-Process -FilePath $exe -ArgumentList '-conf',"`"$Conf`"" -PassThru
Write-Output "started pid $($p.Id)"
Start-Sleep -Seconds 20
& powershell -NoProfile -File $key -Id $p.Id -Keys '{ENTER}'
Start-Sleep -Seconds 40
& powershell -NoProfile -File $shot -Id $p.Id -Out (Join-Path $dir "$Prefix`_01_afterboot.png")
& powershell -NoProfile -File $key -Id $p.Id -Keys '2'
Start-Sleep -Seconds 15
& powershell -NoProfile -File $shot -Id $p.Id -Out (Join-Path $dir "$Prefix`_02_after2.png")
& powershell -NoProfile -File $key -Id $p.Id -Keys 'Y'
Start-Sleep -Seconds 30
& powershell -NoProfile -File $shot -Id $p.Id -Out (Join-Path $dir "$Prefix`_03_afterY.png")
& powershell -NoProfile -File $key -Id $p.Id -Keys '{ENTER}'
Start-Sleep -Seconds 15
& powershell -NoProfile -File $shot -Id $p.Id -Out (Join-Path $dir "$Prefix`_04_afterEnter.png")
Write-Output "pid $($p.Id) still running: $(-not $p.HasExited)"
