"""Temporary display mode only on GitHub's isolated Windows runner, never user PCs."""
def configure():
 import os,sys
 result={'status':'not_changed','reason':'requires isolated Windows CI'}
 if sys.platform!='win32' or os.environ.get('GITHUB_ACTIONS')!='true':return result
 import atexit,ctypes
 from ctypes import wintypes as W
 class DM(ctypes.Structure):
  _fields_=[('device',W.WCHAR*32),('spec',W.WORD),('driver',W.WORD),('size',W.WORD),('extra',W.WORD),('fields',W.DWORD),('union',ctypes.c_byte*16)]+[(x,ctypes.c_short) for x in ('color','duplex','yresolution','ttoption','collate')]+[('form',W.WCHAR*32),('logpixels',W.WORD)]+[(x,W.DWORD) for x in ('bits','width','height','flags','frequency','icmmethod','icmintent','media','dither','reserved1','reserved2','panningwidth','panningheight')]
 if ctypes.sizeof(DM)!=220:raise RuntimeError('Unexpected DEVMODEW layout')
 user=ctypes.WinDLL('user32',use_last_error=True)
 user.EnumDisplaySettingsW.argtypes=[W.LPCWSTR,W.DWORD,ctypes.POINTER(DM)];user.EnumDisplaySettingsW.restype=W.BOOL
 user.ChangeDisplaySettingsExW.argtypes=[W.LPCWSTR,ctypes.POINTER(DM),W.HWND,W.DWORD,ctypes.c_void_p];user.ChangeDisplaySettingsExW.restype=W.LONG
 old=DM();old.size=ctypes.sizeof(old)
 if not user.EnumDisplaySettingsW(None,0xffffffff,ctypes.byref(old)):return {'status':'unavailable','reason':'cannot query display mode'}
 modes=[];index=0
 while index<1024:
  mode=DM();mode.size=ctypes.sizeof(mode)
  if not user.EnumDisplaySettingsW(None,index,ctypes.byref(mode)):break
  if mode.bits>=32 and mode.width>=1920 and mode.height>=1080 and mode.width<=4096 and mode.height<=2160:modes.append(mode)
  index+=1
 result={'status':'unavailable','before':[old.width,old.height],'modes_enumerated':index,'reason':'no suitable display mode'}
 for mode in sorted(modes,key=lambda m:(m.width<2000 or m.height<1200,m.width*m.height)):
  if user.ChangeDisplaySettingsExW(None,ctypes.byref(mode),None,2,None)!=0:continue
  if user.ChangeDisplaySettingsExW(None,ctypes.byref(mode),None,0,None)==0:
   atexit.register(lambda:user.ChangeDisplaySettingsExW(None,ctypes.byref(old),None,0,None))
   return {'status':'temporarily_changed','before':[old.width,old.height],'after':[mode.width,mode.height],'modes_enumerated':index,'persisted_to_registry':False}
 return result
