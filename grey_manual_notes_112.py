"""Independent editable stake memo. Never interacts with betting or accounting."""
import json
import os
from pathlib import Path
import tkinter as tk
from tkinter import ttk

NOTE_FILENAME = "grey_manual_notes_112.json"
NOTE_KEY = "stake_note"


def load_notes(directory):
    path = Path(directory) / NOTE_FILENAME
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError, TypeError):
        return ""
    if not isinstance(payload, dict):
        return ""
    value = payload.get(NOTE_KEY, "")
    return value if isinstance(value, str) else ""


def save_notes(directory, value):
    """Store text in a separate atomic JSON file, never in the ledger."""
    path = Path(directory) / NOTE_FILENAME
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = path.with_name(path.name + ".tmp")
    with temp_path.open("w", encoding="utf-8") as stream:
        json.dump({NOTE_KEY: str(value)}, stream, ensure_ascii=False, indent=2)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temp_path, path)


class GreyManualNotes(ttk.Frame):
    """One row: 注码 [editable /-separated text] [清除]."""

    def __init__(self, parent, directory, on_error=None, *, clear_parent=None):
        super().__init__(parent, padding=(2, 0))
        self.directory = Path(directory)
        self.on_error = on_error
        self.value = tk.StringVar(self, value=load_notes(self.directory))
        self._timer = None
        self._dirty = False
        self.columnconfigure(1, weight=1)
        font = ("Microsoft YaHei", 11, "bold")
        ttk.Label(self, text="注码", font=font, foreground="#a52135").grid(
            row=0, column=0, sticky="w", padx=(2, 5))
        self.entry = tk.Entry(
            self, textvariable=self.value, width=14, font=font,
            bg="#ffffff", fg="#202020", relief="solid", bd=1,
            justify="center", insertbackground="#202020")
        self.entry.grid(row=0, column=1, sticky="ew", padx=(0, 5))
        self.clear_button = ttk.Button(self if clear_parent is None else clear_parent, text="清除", width=5,
                                       command=self.clear, style="AnalysisCompact.TButton")
        if clear_parent is None:
            self.clear_button.grid(row=0, column=2, sticky="e", padx=(0, 3))
        else:
            self.clear_button.pack(fill='x',expand=True)
        self.entry.bind("<FocusOut>", self.save_now, add="+")
        self.entry.bind("<Return>", self.save_now, add="+")
        self.value.trace_add("write", self._changed)

    def clear(self):
        """Delete only the note text, not a bankroll entry or B/P record."""
        self.value.set("")
        self.save_now()

    def _changed(self, *_):
        self._dirty = True
        if self._timer is not None:
            self.after_cancel(self._timer)
        self._timer = self.after(300, self.save_now)

    def save_now(self, event=None):
        if self._timer is not None:
            self.after_cancel(self._timer)
            self._timer = None
        if not self._dirty:
            return True
        try:
            save_notes(self.directory, self.value.get())
        except OSError as exc:
            if self.on_error:
                self.on_error("注码备注保存失败（原账本不受影响）：" + str(exc))
            return False
        self._dirty = False
        return True
