"""Capture a generated native test window, including off-screen layout sizes."""
def capture(root,path):
    import ctypes,struct,subprocess,sys
    from ctypes import wintypes
    from pathlib import Path
    if sys.platform!='win32':raise RuntimeError('Native Windows screenshots require Windows')
    root.update();path=Path(path).resolve();path.parent.mkdir(parents=True,exist_ok=True)
    user=ctypes.WinDLL('user32',use_last_error=True);gdi=ctypes.WinDLL('gdi32',use_last_error=True)
    user.GetDC.argtypes=[wintypes.HWND];user.GetDC.restype=wintypes.HDC
    user.ReleaseDC.argtypes=[wintypes.HWND,wintypes.HDC]
    gdi.CreateCompatibleDC.argtypes=[wintypes.HDC];gdi.CreateCompatibleDC.restype=wintypes.HDC
    gdi.CreateCompatibleBitmap.argtypes=[wintypes.HDC,ctypes.c_int,ctypes.c_int];gdi.CreateCompatibleBitmap.restype=wintypes.HANDLE
    gdi.SelectObject.argtypes=[wintypes.HDC,wintypes.HANDLE];gdi.SelectObject.restype=wintypes.HANDLE
    gdi.DeleteObject.argtypes=[wintypes.HANDLE];gdi.DeleteDC.argtypes=[wintypes.HDC]
    user.PrintWindow.argtypes=[wintypes.HWND,wintypes.HDC,wintypes.UINT];user.PrintWindow.restype=wintypes.BOOL
    gdi.GetDIBits.argtypes=[wintypes.HDC,wintypes.HANDLE,wintypes.UINT,wintypes.UINT,ctypes.c_void_p,ctypes.c_void_p,wintypes.UINT];gdi.GetDIBits.restype=ctypes.c_int
    hwnd=wintypes.HWND(root.winfo_id());dc=user.GetDC(hwnd);memory=gdi.CreateCompatibleDC(dc)
    width,height=root.winfo_width(),root.winfo_height();bitmap=gdi.CreateCompatibleBitmap(dc,width,height);old=gdi.SelectObject(memory,bitmap)
    try:
        if not user.PrintWindow(hwnd,memory,2):raise ctypes.WinError(ctypes.get_last_error())
        gdi.SelectObject(memory,old)
        info=ctypes.create_string_buffer(struct.pack('<IiiHHIIiiII',40,width,-height,1,32,0,width*height*4,0,0,0,0))
        pixels=ctypes.create_string_buffer(width*height*4)
        if gdi.GetDIBits(memory,bitmap,0,height,pixels,info,0)!=height:raise RuntimeError('Screenshot bitmap extraction failed')
        bmp=path.with_suffix('.bmp');bmp.write_bytes(struct.pack('<2sIHHI',b'BM',54+len(pixels),0,0,54)+info.raw[:40]+pixels.raw)
        # System.Drawing converts a captured bitmap; no user screen is read.
        source=str(bmp).replace("'","''");target=str(path).replace("'","''")
        code="Add-Type -AssemblyName System.Drawing; $i=[System.Drawing.Image]::FromFile('"+source+"'); try {$i.Save('"+target+"',[System.Drawing.Imaging.ImageFormat]::Png)} finally {$i.Dispose()}"
        subprocess.run(['powershell','-NoProfile','-NonInteractive','-Command',code],check=True,timeout=60)
        bmp.unlink()
    finally:gdi.DeleteObject(bitmap);gdi.DeleteDC(memory);user.ReleaseDC(hwnd,dc)
