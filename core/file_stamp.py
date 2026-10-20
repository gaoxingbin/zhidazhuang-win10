"""Comparable file stamps from open handles, including native Windows identity."""
import os

def file_stamp(handle):
    if os.name != 'nt':
        s = os.fstat(handle.fileno())
        return (s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
    # Python's path stat and descriptor stat can use different Windows APIs.
    # Use one native API for both the original and reopened path handles.
    import ctypes
    from ctypes import wintypes
    import msvcrt
    class Info(ctypes.Structure):
        _fields_ = [('attributes', wintypes.DWORD),
                    ('created', wintypes.FILETIME), ('accessed', wintypes.FILETIME),
                    ('written', wintypes.FILETIME), ('volume', wintypes.DWORD),
                    ('size_high', wintypes.DWORD), ('size_low', wintypes.DWORD),
                    ('links', wintypes.DWORD), ('index_high', wintypes.DWORD),
                    ('index_low', wintypes.DWORD)]
    api = ctypes.WinDLL('kernel32', use_last_error=True).GetFileInformationByHandle
    api.argtypes = [wintypes.HANDLE, ctypes.POINTER(Info)]
    api.restype = wintypes.BOOL
    info = Info()
    if not api(wintypes.HANDLE(msvcrt.get_osfhandle(handle.fileno())), ctypes.byref(info)):
        raise ctypes.WinError(ctypes.get_last_error())
    return (info.volume, (info.index_high << 32) | info.index_low,
            (info.size_high << 32) | info.size_low,
            (info.written.dwHighDateTime << 32) | info.written.dwLowDateTime,
            (info.created.dwHighDateTime << 32) | info.created.dwLowDateTime)
