param(
  [int]$Id = 0,
  [Parameter(Mandatory=$true)][string[]]$Keys   # e.g. ENTER, SPACE, ESC, DOWN
)
# Post key presses to the DOSBox-X window (works while it is occluded).
Add-Type @"
using System;
using System.Runtime.InteropServices;
public class KeyPost {
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int Left, Top, Right, Bottom; }
  [DllImport("user32.dll")] public static extern bool PostMessage(IntPtr h, uint msg, IntPtr w, IntPtr l);
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
}
"@
if ($Id -gt 0) { $p = Get-Process -Id $Id -ErrorAction Stop }
else {
  $p = Get-Process -Name dosbox-x -ErrorAction Stop |
       Where-Object { $_.MainWindowHandle -ne 0 } |
       Sort-Object StartTime -Descending | Select-Object -First 1
}
$h = $p.MainWindowHandle
if ($h -eq 0) { Write-Error "pid $($p.Id) has no main window"; exit 1 }

# name -> (virtual key, scan code)
$map = @{
  'ENTER' = @(0x0D, 0x1C); 'RETURN' = @(0x0D, 0x1C); 'SPACE' = @(0x20, 0x39)
  'ESC'   = @(0x1B, 0x01); 'TAB' = @(0x09, 0x0F); 'BACKSPACE' = @(0x08, 0x0E)
  'UP'    = @(0x26, 0x48); 'DOWN' = @(0x28, 0x50); 'LEFT' = @(0x25, 0x4B); 'RIGHT' = @(0x27, 0x4D)
  'CTRL'  = @(0x11, 0x1D); 'ALT' = @(0x12, 0x38); 'SHIFT' = @(0x10, 0x2A)
}
foreach ($k in $Keys) {
  $name = $k.ToUpper()
  if ($map.ContainsKey($name)) {
    $vk, $sc = $map[$name]
  } elseif ($name.Length -eq 1 -and [int][char]$name -ge 0x20) {
    $vk = [int][char]$name
    $sc = 0
  } else {
    Write-Error "unknown key '$k'"; exit 1
  }
  $down = [IntPtr](1 -bor ($sc -shl 16))
  $up   = [IntPtr](0xC0000001 -bor ($sc -shl 16))
  [KeyPost]::PostMessage($h, 0x0100, [IntPtr]$vk, $down) | Out-Null   # WM_KEYDOWN
  Start-Sleep -Milliseconds 60
  [KeyPost]::PostMessage($h, 0x0101, [IntPtr]$vk, $up) | Out-Null     # WM_KEYUP
  Start-Sleep -Milliseconds 120
}
Write-Output "sent $($Keys -join ',') to pid=$($p.Id)"
