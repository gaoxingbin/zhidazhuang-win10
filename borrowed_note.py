"""Independent local memo. Never imported by accounting, replay or formulas."""
import json,os
from pathlib import Path

def note_path(directory=None):
    if directory is None:
        from edition import PROFILE
        directory=Path(os.environ.get('LOCALAPPDATA',str(Path.home()/'AppData'/'Local')))/PROFILE
    return Path(directory)/'borrowed-note.json'

def read_note(directory=None):
    path=note_path(directory)
    if not path.exists() and directory is not None:
        # Continue the same-direction memo without changing an older profile.
        from edition import PROFILE
        directory=Path(directory)
        if directory.name==PROFILE:
            prefix,_,version=PROFILE.rpartition('-')
            if version.isdigit():
                for prior in range(int(version)-1,36,-1):
                    candidate=note_path(directory.with_name(prefix+'-'+str(prior)))
                    if candidate.exists():path=candidate;break
    if not path.exists():return ''
    value=json.loads(path.read_text(encoding='utf-8')).get('borrowed','')
    if not isinstance(value,str):raise ValueError('已借记录格式异常，原文件保留')
    return value

def write_note(directory,value):
    path=note_path(directory);path.parent.mkdir(parents=True,exist_ok=True)
    temporary=path.with_suffix('.tmp')
    with temporary.open('w',encoding='utf-8') as f:
        json.dump({'borrowed':value},f,ensure_ascii=False);f.flush();os.fsync(f.fileno())
    os.replace(temporary,path)

def attach(app,parent,directory,placement='grid'):
    # Use the existing profit row's empty right-hand cells. No new rows.
    frame=app.ttk.Frame(parent)
    if placement=='pack':frame.pack(side='left')
    else:frame.grid(row=2,column=2,columnspan=2,sticky='w',padx=(2,0))
    app.borrowed_note_frame=frame
    app.ttk.Label(frame,text='已借：').pack(side='left')
    try:initial=read_note(directory)
    except Exception as error:
        initial='';app.notice.set('已借记录未能读取：'+str(error))
    value=app.tk.StringVar(value=initial);app.borrowed_note_value=value
    # Keep the whole text intact; a narrow field scrolls horizontally for long numbers.
    def valid(text):
        import re
        return not text or bool(re.fullmatch(r'[+-]?[0-9]*[.]?[0-9]*',text))
    entry=app.ttk.Entry(frame,textvariable=value,width=8,justify='left',validate='key',validatecommand=(app.root.register(valid),'%P'))
    entry.pack(side='left');app.borrowed_note_entry=entry
    timer=[None];last=[initial];dirty=[False]
    def save(event=None):
        if timer[0] is not None:app.root.after_cancel(timer[0]);timer[0]=None
        if not dirty[0]:return
        try:write_note(directory,value.get());last[0]=value.get();dirty[0]=False
        except Exception as error:app.notice.set('已借记录未能保存：'+str(error))
    def changed(*_):
        dirty[0]=value.get()!=last[0]
        if timer[0] is not None:app.root.after_cancel(timer[0])
        timer[0]=app.root.after(300,save)
    value.trace_add('write',changed)
    entry.bind('<FocusOut>',save);entry.bind('<Return>',save)
    app.save_borrowed_note=save

