param(
  [Parameter(Mandatory=$true)][string]$Conf,
  [Parameter(Mandatory=$true)][string]$Prefix,
  [int]$BootWait = 14,
  [int]$AfterEnterWait = 12
)
# Deterministic "boot to first scene" sequence used for A/B comparison:
# BIOS boot menu -> sound board 2 -> mouse Y -> title menu Enter -> screenshots.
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
Start-Sleep -Seconds $BootWait

# BIOS fixed-disk boot menu: Enter boots "1:MS-DOS 6.20"
& powershell -NoProfile -File $key -Id $p.Id -Keys '{ENTER}'
Start-Sleep -Seconds $AfterEnterWait
& powershell -NoProfile -File $shot -Id $p.Id -Out (Join-Path $dir "$Prefix`_01_dos.png")

# sound board prompt -> 2 (86 board, PCM)
& powershell -NoProfile -File $key -Id $p.Id -Keys '2'
Start-Sleep -Seconds 5
# mouse prompt -> Y
& powershell -NoProfile -File $key -Id $p.Id -Keys 'Y'
Start-Sleep -Seconds 14
& powershell -NoProfile -File $shot -Id $p.Id -Out (Join-Path $dir "$Prefix`_02_title.png")

# title menu: Enter = first item (new game)
& powershell -NoProfile -File $key -Id $p.Id -Keys '{ENTER}'
Start-Sleep -Seconds 8
& powershell -NoProfile -File $shot -Id $p.Id -Out (Join-Path $dir "$Prefix`_03_scene_a.png")
Start-Sleep -Seconds 8
& powershell -NoProfile -File $shot -Id $p.Id -Out (Join-Path $dir "$Prefix`_04_scene_b.png")
Write-Output "pid $($p.Id) still running: $(-not $p.HasExited)"
