param(
  [Parameter(Mandatory=$true)][string]$Conf,
  [string]$Prefix = 'plg',
  [int]$Pages = 5,
  [int]$PageWait = 12
)
# Boot to the title screen, start a new game, then capture the M.EXE prologue
# one page at a time (the prologue waits for a key after each 4-line page).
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
& powershell -NoProfile -File $key -Id $p.Id -Keys '{ENTER}' | Out-Null   # BIOS boot
Start-Sleep -Seconds 12
& powershell -NoProfile -File $key -Id $p.Id -Keys '2' | Out-Null        # sound board
Start-Sleep -Seconds 5
& powershell -NoProfile -File $key -Id $p.Id -Keys 'Y' | Out-Null        # mouse
Start-Sleep -Seconds 14
& powershell -NoProfile -File $key -Id $p.Id -Keys '{ENTER}' | Out-Null  # title: new game

for ($i = 1; $i -le $Pages; $i++) {
  Start-Sleep -Seconds $PageWait
  & powershell -NoProfile -File $shot -Id $p.Id -Out (Join-Path $dir "$Prefix`_page$i.png") | Out-Null
  Write-Output "captured $Prefix`_page$i"
  & powershell -NoProfile -File $key -Id $p.Id -Keys '{ENTER}' | Out-Null
}
Write-Output "pid $($p.Id) running: $(-not $p.HasExited)"
