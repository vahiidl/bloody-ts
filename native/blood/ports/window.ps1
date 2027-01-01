param([int]$ProcessId, [string]$Destination)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
Add-Type @'
using System;
using System.Runtime.InteropServices;
public static class Capture {
    [StructLayout(LayoutKind.Sequential)] public struct Bounds { public int left, top, right, bottom; }
    [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr window, out Bounds r);
    [DllImport("dwmapi.dll")] public static extern int DwmGetWindowAttribute(IntPtr window, int key, out Bounds r, int size);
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
# GetWindowRect includes invisible resize handles. DWM reports what is painted.
$visible = [Capture+Bounds]::new()
if ([Capture]::DwmGetWindowAttribute($window, 9, [ref]$visible, 16) -ne 0) { throw 'No DWM frame bounds' }
$x = $visible.left - $bounds.left
$y = $visible.top - $bounds.top
$w = $visible.right - $visible.left
$h = $visible.bottom - $visible.top
Write-Host "Window $($image.Width) x $($image.Height), DWM frame $w x $h at $x,$y"
$frame = $image.Clone([System.Drawing.Rectangle]::new($x,$y,$w,$h), $image.PixelFormat)
$frame.Save($Destination, [System.Drawing.Imaging.ImageFormat]::Png)
$frame.Dispose()
$image.Dispose()
