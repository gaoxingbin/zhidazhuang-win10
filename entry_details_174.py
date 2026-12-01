"""B174: read-only numbered list of existing active entry signals.
No changes to recognition, wager selection, record buttons or accounting.
"""
from signal_mirror import mirror_text as M
from casino_road_141 import NAME as CASINO

def detail_rows(state, selected, names, players):
    state = state or {}
    if not state:
        return ()
    rows = []
    for name in names or ():
        rows.append(('庄', name))
    name = (selected or {}).get('name')
    if name and not (name == CASINO and any(
            side == '庄' and n.startswith('庄图形') for side,n in rows)):
        rows.append(('庄', name))
    rows.extend(('闲', name) for name, _ in players or ())
    from pair_entry_204 import display_name
    return tuple(dict.fromkeys((side, display_name(name)) for side, name in rows))

class EntryDetails:
    """Non-modal main-window overlay, anchored below the analysis area."""
    def __init__(self, root, parent, anchor):
        import tkinter as tk
        from tkinter import ttk
        self.root, self.anchor = root, anchor
        self.rows = ()
        self.signature = None
        self.expanded = False
        self.button = ttk.Button(parent, text='▾', width=2, command=self.toggle)
        self.panel = tk.Frame(root, relief='solid', bd=1, bg='white')
        self.panel.columnconfigure(0, weight=1)
        self.panel.rowconfigure(1, weight=1)
        self.title = tk.Label(self.panel, text='', anchor='w', bg='white',
                              font=('Microsoft YaHei', 9, 'bold'))
        self.title.grid(row=0,column=0,sticky='ew',padx=4)
        ttk.Button(self.panel,text='收起 ▴',command=self.collapse).grid(row=0,column=1,sticky='e')
        self.listbox = tk.Listbox(self.panel, bg='white', activestyle='none',
                                  exportselection=False, font=('Microsoft YaHei',10,'bold'),
                                  relief='flat', highlightthickness=0, height=1, width=18)
        self.listbox.grid(row=1,column=0,sticky='nsew',padx=(4,0),pady=3)
        scroll = ttk.Scrollbar(self.panel,command=self.listbox.yview)
        scroll.grid(row=1,column=1,sticky='ns')
        self.listbox.configure(yscrollcommand=scroll.set)
        root.bind('<Configure>', self._geometry_changed, add='+')
        anchor.bind('<Configure>', self._geometry_changed, add='+')

    def _geometry_changed(self, event):
        if event.widget in (self.root, self.anchor) and self.expanded:
            self._position()

    def _position(self):
        if not self.expanded or not self.rows:
            return
        root, anchor = self.root, self.anchor
        width = min(max(1, root.winfo_width()), 310)
        x = max(0,min(anchor.winfo_rootx()-root.winfo_rootx(),
                       root.winfo_width()-width))
        y = max(0,anchor.winfo_rooty()-root.winfo_rooty()+anchor.winfo_height())
        available = max(1,root.winfo_height()-y)
        height = min(available,self.panel.winfo_reqheight())
        self.panel.place(x=x,y=y,width=width,height=height)
        self.panel.lift()

    def expand(self):
        if not self.rows:
            return
        self.expanded = True
        self.button.configure(text='▴')
        self._position()
        self.root.after_idle(self._position)

    def collapse(self):
        self.expanded = False
        self.panel.place_forget()
        self.button.configure(text='▾')

    def toggle(self):
        if self.expanded:
            self.collapse()
        else:
            self.expand()

    def update(self, rows, hand_key):
        rows = tuple(rows or ())
        signature = (hand_key, rows)
        changed = signature != self.signature
        self.signature, self.rows = signature, rows
        self.button.configure(state='normal' if rows else 'disabled')
        if not rows:
            self.collapse()
            self.listbox.delete(0,'end')
            return
        if changed:
            self.listbox.delete(0,'end')
            colors = {'庄':'#bd1935','闲':'#1558bb','停':'#E8791A'}
            for i,row in enumerate(rows,1):
                side, name = row[:2]
                if len(row) > 2:
                    amount, progression = row[2:]
                    name += '  ' + (amount or '未设注码')
                    if progression:
                        name += '（自动胜进）'
                label = '买'+side if side in ('庄','闲') else '不打'
                self.listbox.insert('end',M(f'{i}. {label}  {name}'))
                self.listbox.itemconfigure(i-1,foreground=colors[side])
            self.listbox.configure(height=min(len(rows),10))
            conflict = {'庄','闲'}.issubset({row[0] for row in rows})
            self.title.configure(text=M(f'买点明细 {len(rows)}项'+('｜庄闲冲突' if conflict else '')))
            if len(rows)>=2:
                self.expand()
            else:
                self.collapse()
        elif self.expanded:
            self._position()
