"""Read-only, non-modal indicator transition notifications."""
import tkinter as tk
from tkinter import ttk

NAMES = ('庄闲强弱', 'LSI60', 'CHOP', '翻牌率')
LABELS = (('庄强','闲强'), ('偏庄','偏闲'), ('长路','短路'), ('长路','短路'))

class TransitionTracker:
    def __init__(self):
        self.road = None
        self.mode = None
        self.last = [0]*4

    def update(self, road, mode, states):
        # Baseline on startup, edits, history replacement or display-mode change.
        if self.road is None or self.mode != mode or not road.startswith(self.road) or len(road) > len(self.road)+1:
            self.last = list(states)
            events = []
        elif road == self.road:
            return []
        else:
            events = []
            for i, state in enumerate(states):
                if not state:
                    continue
                old = self.last[i]
                if old and old != state:
                    names = LABELS[i]
                    events.append((i, names[0 if old == 1 else 1]+' → '+names[0 if state == 1 else 1], state))
                self.last[i] = state
        self.road, self.mode = road, mode
        return events

class IndicatorAlerts:
    def __init__(self, owner):
        self.owner = owner
        self.tracker = TransitionTracker()
        self.window = None
        self.lines = []

    def close(self):
        if self.window is not None and self.window.winfo_exists():
            self.window.destroy()
        self.window = None
        self.lines = []

    def update(self, road, mode, states):
        events = self.tracker.update(road, mode, states)
        if not events:
            return
        try:
            import winsound
            winsound.MessageBeep(winsound.MB_OK)
        except (ImportError, RuntimeError):
            self.owner.bell()
        if self.window is None or not self.window.winfo_exists():
            root = self.owner.winfo_toplevel()
            self.window = win = tk.Toplevel(root)
            win.title('指标切换提醒')
            win.transient(root)
            win.protocol('WM_DELETE_WINDOW', self.close)
            win.resizable(False, False)
            self.lines = []
            for name in NAMES:
                row = ttk.Frame(win, padding=(12,3))
                row.pack(fill='x')
                ttk.Label(row, text=name, width=12).pack(side='left')
                label = ttk.Label(row, text='—', width=20, foreground='#64748b')
                label.pack(side='left')
                self.lines.append(label)
            ttk.Button(win, text='知道了', command=self.close).pack(pady=8)
            win.update_idletasks()
            # Upper-right of main window; no modal grab or input blocking.
            x = max(0, root.winfo_rootx()+root.winfo_width()-win.winfo_reqwidth()-12)
            y = max(0, root.winfo_rooty()+24)
            win.geometry(f'+{x}+{y}')
        for i, message, state in events:
            self.lines[i].configure(text=message, foreground='#b3233c' if state==1 else '#1558bb')
