"""Default application storage is local per OS user, separate from exports."""
import os,sys
from pathlib import Path

def local_data_directory(environ=None,platform=None,home=None):
    env=os.environ if environ is None else environ
    platform=sys.platform if platform is None else platform
    home=Path.home() if home is None else Path(home)
    if platform=='win32':
        base=Path(env['LOCALAPPDATA']) if env.get('LOCALAPPDATA') else home/'AppData'/'Local'
    else:
        base=Path(env['XDG_STATE_HOME']) if env.get('XDG_STATE_HOME') else home/'.local'/'state'
    return base/'ZhiDaZhuang16'

def active_database_path(environ=None,platform=None,home=None):
    directory=local_data_directory(environ,platform,home)
    directory.mkdir(parents=True,exist_ok=True)
    return directory/'records.sqlite'
