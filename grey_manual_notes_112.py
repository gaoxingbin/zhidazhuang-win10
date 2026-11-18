"""Two editable display-only memo fields in the compact grey dashboard.

They are deliberately separate from the ledger, strategy engine, preview,
automatic stake selection, B/P inputs, and historical reporting.
"""
import json
import os
from pathlib import Path
import tkinter as tk
from tkinter import ttk

NOTE_FILENAME = "grey_manual_notes_112.json"
NOTE_KEYS = ("win_press", "loss_recovery")
DEFAULT_NOTES = {"win_press": "60/120", "loss_recovery": "60/120"}


def load_notes(directory):
    path = Path(directory) / NOTE_FILENAME
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError, TypeError):
        return DEFAULT_NOTES.copy()
    if not isinstance(payload, dict):
        return DEFAULT_NOTES.copy()
    return {key: payload.get(key, DEFAULT_NOTES[key]) if isinstance(payload.get(key, DEFAULT_NOTES[key]), str) else DEFAULT_NOTES[key]
            for key in NOTE_KEYS}


def save_notes(directory, values):
    """Write a standalone JSON memo atomically; never open the account database."""
    path = Path(directory) / NOTE_FILENAME
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = path.with_name(path.name + ".tmp")
    payload = {key: str(values.get(key, "")) for key in NOTE_KEYS}
    with temp_path.open("w", encoding="utf-8") as stream:
        json.dump(payload, stream, ensure_ascii=False, indent=2)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temp_path, path)


class GreyManualNotes(ttk.Frame):
    """One slim row of two notes beneath the grey analysis toolbar."""

    def __init__(self, parent, directory, on_error=None):
        super().__init__(parent, padding=(1, 0))
        self.directory = Path(directory)
        self.on_error = on_error
        self.values = {key: tk.StringVar(self, value=value)
                       for key, value in load_notes(self.directory).items()}
        self._timer = None
        self._dirty = False
        self._last_saved = {key: value.get() for key, value in self.values.items()}
        # Equal flexible columns fit narrow docked windows. Text inside an
        # Entry scrolls horizontally instead of widening/overlapping buttons.
        self.columnconfigure(1, weight=1, uniform="note_field")
        self.columnconfigure(3, weight=1, uniform="note_field")
        font = ("Microsoft YaHei", 10, "bold")
        for column, title, key in ((0, "胜进", "win_press"), (2, "负追", "loss_recovery")):
            ttk.Label(self, text=title, font=font, foreground="#a52135" if column == 0 else "#20539b").grid(
                row=0, column=column, sticky="w", padx=(2, 2))
            entry = tk.Entry(self, textvariable=self.values[key], font=font, width=10,
                             bg="#ffffff", fg="#202020", relief="solid", bd=1, justify="center", insertbackground="#202020")
            entry.grid(row=0, column=column + 1, sticky="ew", padx=(0, 5), pady=0)
            entry.bind("<FocusOut>", self.save_now, add="+")
            entry.bind("<Return>", self.save_now, add="+")
        for variable in self.values.values():
            variable.trace_add("write", self._changed)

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
        contents = {key: variable.get() for key, variable in self.values.items()}
        try:
            save_notes(self.directory, contents)
        except OSError as exc:
            if self.on_error:
                self.on_error("备注保存失败（原账本不受影响）：" + str(exc))
            return False
        self._last_saved = contents
        self._dirty = False
        return True
