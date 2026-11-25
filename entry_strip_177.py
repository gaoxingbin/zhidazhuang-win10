"""B177: fixed one-line read-only entry captions, no overlay or ledger writes."""
import tkinter as tk
from tkinter import ttk


def single_line(value):
    return " ".join(str(value or "").split())


class EntryStrip:
    def __init__(self, parent, bank_var, player_var):
        self.bank_var, self.player_var = bank_var, player_var
        self.frame = ttk.Frame(parent, padding=0)
        self.frame.columnconfigure(1, weight=1)
        self.title = ttk.Label(self.frame, text="买点明细",
            font=("Microsoft YaHei", 9, "bold"), padding=(2, 0))
        self.title.grid(row=0, column=0, sticky="w", padx=(0, 3))
        self.text = tk.Text(self.frame, height=1, width=1, wrap="none",
            relief="solid", bd=1, highlightthickness=0, padx=4, pady=1,
            bg="#ffffff", font=("Microsoft YaHei", 9, "bold"),
            takefocus=False, cursor="arrow", exportselection=False)
        self.text.grid(row=0, column=1, sticky="ew")
        self.text.tag_configure("bank", foreground="#bd1935")
        self.text.tag_configure("player", foreground="#1558bb")
        self.text.tag_configure("neutral", foreground="#586474")
        self.left = ttk.Button(self.frame, text="‹", width=2,
            style="AnalysisCompact.TButton", command=lambda: self.scroll(-1))
        self.right = ttk.Button(self.frame, text="›", width=2,
            style="AnalysisCompact.TButton", command=lambda: self.scroll(1))
        self.left.grid(row=0,column=2,sticky="ns",padx=(2,0))
        self.right.grid(row=0,column=3,sticky="ns")
        self.text.configure(xscrollcommand=self._scroll_state)
        self.text.bind("<Shift-MouseWheel>", self._wheel)
        self.text.bind("<MouseWheel>", self._wheel)
        self._signature = None
        self._traces = [(v, v.trace_add("write", self.refresh))
                        for v in (bank_var, player_var)]
        self.frame.bind("<Destroy>", self._destroy, add="+")
        self.refresh()

    def _destroy(self, event):
        if event.widget is self.frame:
            for var, token in self._traces:
                try:
                    var.trace_remove("write", token)
                except tk.TclError:
                    pass

    def _wheel(self, event):
        self.scroll(-1 if event.delta > 0 else 1)
        return "break"

    def scroll(self, direction):
        self.text.xview_scroll(direction, "pages")

    def _scroll_state(self, first, last):
        self.left.configure(state="normal" if float(first) > 0.0001 else "disabled")
        self.right.configure(state="normal" if float(last) < 0.9999 else "disabled")

    def refresh(self, *_):
        bank, player = map(single_line, (self.bank_var.get(), self.player_var.get()))
        signature = (bank, player)
        if signature == self._signature:
            return
        self._signature = signature
        self.text.configure(state="normal")
        self.text.delete("1.0", "end")
        if bank:
            self.text.insert("end", bank, "bank")
        if bank and player:
            self.text.insert("end", "  ｜  ", "neutral")
        if player:
            self.text.insert("end", player, "player")
        self.text.configure(state="disabled")
        self.text.xview_moveto(0)
