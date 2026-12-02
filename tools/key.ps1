param(
  [int]$Id = 0,
  [Parameter(Mandatory=$true)][string[]]$Keys   # SendKeys syntax: {ENTER} {ESC} {DOWN} a ...
)
# Focus the DOSBox-X window properly (AttachThreadInput dance) then send real
# keystrokes with SendKeys, which the SDL keyboard path does honour.
Add-Type -AssemblyName System.Windows.Forms
Add-Type @"
using System;
using System.Runtime.InteropServices;
public class Focus {
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
  [DllImport("user32.dll")] public static extern bool AttachThreadInput(uint a, uint b, bool attach);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool BringWindowToTop(IntPtr h);
  [DllImport("user32.dll")] public static extern IntPtr SetFocus(IntPtr h);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
  [DllImport("user32.dll")] public static extern bool IsIconic(IntPtr h);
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

if ([Focus]::IsIconic($h)) { [Focus]::ShowWindow($h, 9) | Out-Null }
$fg = [Focus]::GetForegroundWindow()
$tidFg = [Focus]::GetWindowThreadProcessId($fg, [ref]([uint32]0))
$tidMe = [Focus]::GetWindowThreadProcessId($h, [ref]([uint32]0))
$attached = $false
if ($tidFg -ne $tidMe) { $attached = [Focus]::AttachThreadInput($tidFg, $tidMe, $true) }
[Focus]::BringWindowToTop($h) | Out-Null
[Focus]::SetForegroundWindow($h) | Out-Null
[Focus]::SetFocus($h) | Out-Null
Start-Sleep -Milliseconds 400

foreach ($k in $Keys) {
  [System.Windows.Forms.SendKeys]::SendWait($k)
  Start-Sleep -Milliseconds 350
}
if ($attached) { [Focus]::AttachThreadInput($tidFg, $tidMe, $false) | Out-Null }
Write-Output "sent $($Keys -join ' ') to pid=$($p.Id) title=$($p.MainWindowTitle)"
