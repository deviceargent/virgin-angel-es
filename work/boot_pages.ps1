param(
  [Parameter(Mandatory=$true)][string]$Conf,
  [Parameter(Mandatory=$true)][string]$Prefix,
  [int]$Pages = 4
)
# Boot, get past prologue + logo, then walk dialogue pages with one screenshot each.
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

Start-Sleep -Seconds 14
& powershell -NoProfile -File $key -Id $p.Id -Keys '{ENTER}' | Out-Null   # BIOS boot
Start-Sleep -Seconds 12
& powershell -NoProfile -File $key -Id $p.Id -Keys '2' | Out-Null        # sound board
Start-Sleep -Seconds 5
& powershell -NoProfile -File $key -Id $p.Id -Keys 'Y' | Out-Null        # mouse
Start-Sleep -Seconds 14
& powershell -NoProfile -File $key -Id $p.Id -Keys '{ENTER}' | Out-Null  # title: new game
Start-Sleep -Seconds 10
Shot 'prologue_a'
Start-Sleep -Seconds 8
Shot 'prologue_b'
& powershell -NoProfile -File $key -Id $p.Id -Keys '{ENTER}' | Out-Null  # leave prologue
Start-Sleep -Seconds 22                                                  # fade + logo
Shot 'logo'
& powershell -NoProfile -File $key -Id $p.Id -Keys '{ENTER}' | Out-Null  # leave logo
Start-Sleep -Seconds 20                                                  # scene load
Shot 'page1'
for ($i = 2; $i -le $Pages; $i++) {
  & powershell -NoProfile -File $key -Id $p.Id -Keys '{ENTER}' | Out-Null
  Start-Sleep -Seconds 4
  Shot "page$i"
}
Write-Output "pid $($p.Id) running: $(-not $p.HasExited)"
