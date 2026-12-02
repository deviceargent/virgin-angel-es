param(
  [int]$Id = 0,
  [string]$Out = 'shot.png'
)
# Capture a specific DOSBox-X window (by PID) to a PNG, even when occluded,
# using PrintWindow with PW_RENDERFULLCONTENT (0x2).
Add-Type -AssemblyName System.Drawing
Add-Type @"
using System;
using System.Runtime.InteropServices;
public class WinCap {
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int Left, Top, Right, Bottom; }
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool GetClientRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr hdc, uint flags);
  [DllImport("user32.dll")] public static extern bool IsIconic(IntPtr h);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
  [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h, IntPtr after, int x, int y, int cx, int cy, uint flags);
}
"@
if ($Id -gt 0) {
  $p = Get-Process -Id $Id -ErrorAction Stop
} else {
  $p = Get-Process -Name dosbox-x -ErrorAction Stop |
       Where-Object { $_.MainWindowHandle -ne 0 } |
       Sort-Object StartTime -Descending | Select-Object -First 1
}
$h = $p.MainWindowHandle
if ($h -eq 0) { Write-Error "pid $($p.Id) has no main window"; exit 1 }

$r = New-Object WinCap+RECT
[WinCap]::GetWindowRect($h, [ref]$r) | Out-Null
$w = $r.Right - $r.Left
$hh = $r.Bottom - $r.Top
if ($w -le 0 -or $hh -le 0) { Write-Error "bad window rect ${w}x${hh}"; exit 1 }

$bmp = New-Object System.Drawing.Bitmap $w, $hh
$g = [System.Drawing.Graphics]::FromImage($bmp)
$hdc = $g.GetHdc()
$ok = [WinCap]::PrintWindow($h, $hdc, 2)
$g.ReleaseHdc($hdc)
$g.Dispose()
if (-not $ok) { Write-Output 'PrintWindow reported failure; image may be blank' }

$dir = Split-Path -Parent $Out
if ($dir -and -not (Test-Path $dir)) { New-Item -ItemType Directory -Force $dir | Out-Null }
$bmp.Save($Out, [System.Drawing.Imaging.ImageFormat]::Png)

# crude blank check: count distinct colours in a sample grid
$set = New-Object 'System.Collections.Generic.HashSet[int]'
for ($y = 0; $y -lt $hh; $y += 7) {
  for ($x = 0; $x -lt $w; $x += 7) { [void]$set.Add($bmp.GetPixel($x, $y).ToArgb()) }
}
$bmp.Dispose()
Write-Output "saved $Out ${w}x${hh} pid=$($p.Id) distinctColours=$($set.Count)"
