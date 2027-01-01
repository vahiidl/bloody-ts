param([int]$ProcessId, [string]$Destination)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
Add-Type @'
using System;
using System.Runtime.InteropServices;
public static class Capture {
    [StructLayout(LayoutKind.Sequential)] public struct Bounds { public int left, top, right, bottom; }
    [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr window, out Bounds r);
    [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr window, IntPtr outdc, uint flags);
}
'@
$window = (Get-Process -Id $ProcessId).MainWindowHandle
$bounds = [Capture+Bounds]::new()
if (!$window -or ![Capture]::GetWindowRect($window, [ref]$bounds)) { throw 'No native window' }
$image = [System.Drawing.Bitmap]::new(($bounds.right - $bounds.left), ($bounds.bottom - $bounds.top))
$graphics = [System.Drawing.Graphics]::FromImage($image)
$dc = $graphics.GetHdc()
try {
    if (![Capture]::PrintWindow($window, $dc, 2)) { throw 'Window capture failed' }
} finally {
    $graphics.ReleaseHdc($dc)
    $graphics.Dispose()
}
$image.Save($Destination, [System.Drawing.Imaging.ImageFormat]::Png)
$image.Dispose()
