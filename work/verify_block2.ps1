param(
  [Parameter(Mandatory=$true)][string]$Conf,
  [string]$Prefix = 'b2',
  [int]$Pages = 20
)
# Boot the combined build (prologue + TXB blocks 1-2), walk the prologue one
# key per page, then capture every dialogue page with a screenshot.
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

function Shot($name) { & powershell -NoProfile -File $shot -Id $p.Id -Out (Join-Path $dir "$Prefix`_$name.png") | Out-Null }
function Press() { & powershell -NoProfile -File $key -Id $p.Id -Keys '{ENTER}' | Out-Null }

Start-Sleep -Seconds 14
Press   # BIOS boot
Start-Sleep -Seconds 12
& powershell -NoProfile -File $key -Id $p.Id -Keys '2' | Out-Null   # sound board
Start-Sleep -Seconds 5
& powershell -NoProfile -File $key -Id $p.Id -Keys 'Y' | Out-Null   # mouse
Start-Sleep -Seconds 14
Press   # title: new game

# Prologue: four 4-line pages, one key each.
for ($i = 1; $i -le 4; $i++) {
  Start-Sleep -Seconds 12
  if ($i -in 2, 4) { Shot "prologue$i" }
  Press
}
Start-Sleep -Seconds 22
Shot 'logo'
Press
Start-Sleep -Seconds 20
Shot 'page00'
for ($i = 1; $i -le $Pages; $i++) {
  Press
  Start-Sleep -Seconds 4
  Shot ('page{0:d2}' -f $i)
}
Write-Output "pid $($p.Id) running: $(-not $p.HasExited)"
