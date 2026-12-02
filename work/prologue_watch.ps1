param(
  [Parameter(Mandatory=$true)][string]$Conf,
  [string]$Prefix = 'watch',
  [int]$Frames = 24,
  [int]$Every = 5
)
# Boot to a new game and capture the prologue passively (no keypresses), so the
# typing speed and page behaviour can be read from the frame sequence.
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

Start-Sleep -Seconds 14
& powershell -NoProfile -File $key -Id $p.Id -Keys '{ENTER}' | Out-Null
Start-Sleep -Seconds 12
& powershell -NoProfile -File $key -Id $p.Id -Keys '2' | Out-Null
Start-Sleep -Seconds 5
& powershell -NoProfile -File $key -Id $p.Id -Keys 'Y' | Out-Null
Start-Sleep -Seconds 14
& powershell -NoProfile -File $key -Id $p.Id -Keys '{ENTER}' | Out-Null

for ($i = 1; $i -le $Frames; $i++) {
  Start-Sleep -Seconds $Every
  & powershell -NoProfile -File $shot -Id $p.Id -Out (Join-Path $dir "$Prefix`_$('{0:d2}' -f $i).png") | Out-Null
  Write-Output "frame $i"
}
Write-Output "pid $($p.Id) running: $(-not $p.HasExited)"
