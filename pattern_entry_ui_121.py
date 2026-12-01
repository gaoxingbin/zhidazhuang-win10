"""Independent display-only pattern entry settings; never touch bet variables."""
from signal_mirror import mirror_text as M
import tkinter as tk
from tkinter import ttk, messagebox
from pattern_entry_121 import NAMES, load, save, display, validate

class PatternEntryUI(ttk.Frame):
    def __init__(self, parent, directory, root, on_error=None):
        super().__init__(parent, padding=0)
        self.directory = directory
        self.root = root
        self.on_error = on_error
        self.values = load(directory)
        self.active = ()
        self.text = tk.StringVar(self, value="")
        self.button = ttk.Button(self, text="图形买点", style="AnalysisCompact.TButton",
                                 command=self.settings)
        self.button.grid(row=0,column=0,sticky="w")
        self.label = tk.Label(self, textvariable=self.text, relief="solid", bd=1,
                              bg="white", fg="#bd1935", font=("Microsoft YaHei",9,"bold"),
                              width=8, anchor="center", padx=1)
        self.label.grid(row=0,column=1,sticky="ew",padx=(2,0))
        self.columnconfigure(1,weight=1)
        self.window = None
        self.fields = {}
    def update(self, active):
        self.active = tuple(active or ())
        value=display(self.active,self.values)
        self.text.set(value)
        self.label.configure(width=0 if value else 5)
    def settings(self):
        if self.window is not None and self.window.winfo_exists():
            self.window.deiconify()
            self.window.lift()
            return
        w = tk.Toplevel(self.root)
        w.title("图形买点｜独立显示注码")
        w.transient(self.root)
        self.window = w
        panel=ttk.Frame(w,padding=10)
        panel.pack(fill="both",expand=True)
        self.fields={}
        for row,name in enumerate(NAMES):
            ttk.Label(panel,text=M(name)).grid(row=row,column=0,sticky="w",padx=(0,8),pady=3)
            var=tk.StringVar(w,value=self.values[name])
            self.fields[name]=var
            entry=ttk.Entry(panel,textvariable=var,width=16)
            entry.grid(row=row,column=1,sticky="ew",pady=3)
            entry.bind("<FocusOut>",lambda event:self.save_now())
            entry.bind("<Return>",lambda event:self.save_now())
            var.trace_add("write", lambda *_:self.save_now())
        help_text = (
            "拍拍连：先出现至少两组连续庄（每组≥2口，中间隔一口或多口闲），"
            "直到单庄后出闲，确认历史模型结束；随后再出现连续庄、闲、首口庄，提示下一口。"
            "后续同类连续庄可重复提示；单庄后出闲则结束旧模型，重新判断刚结束的连续庄组"
            "是否构成新模型，旧历史状态不得取消新成立的模型。\n\n"
            "单拍连：先确认单庄、多庄（至少2口、无上限）、单庄，末尾出闲才确认模型成立，"
            "各组之间隔一口或多口闲；首次只建立模型，不提示。再次出现单庄、多庄、首口庄，"
            "才提示下一口；上一组末尾确认的单庄可同时作为下一组起点，连续衔接无需另起一组；"
            "相同模型可重复，图形破坏后停止并重新识别。\n\n"
            "闲转庄：先确认单闲、多闲（≥2口）、单闲（末尾必须出庄确认），"
            "中间隔一口或多口庄；第一次只建立模型。之后再次出现单闲、多闲、首口闲，"
            "首口闲结算后提示下一口；确认的末尾单闲可作为下一组起点，相同模型可重复，破坏后停止并重新识别。\n\n"
            "七种模式逐口同时独立识别，任意符合就显示；两组提示框和各自注码保持独立。\n\n"
            "提示仅代表历史图形匹配，不保证下一口结果。注码及资金计算保持原样。"
        )
        explanation = ttk.Label(panel, text=M(help_text), wraplength=470, justify="left")
        explanation.grid(row=4, column=0, columnspan=2, sticky="w", pady=(0, 5))
        explanation.grid_remove()
        def toggle_help():
            if explanation.winfo_manager():
                explanation.grid_remove()
                help_button.configure(text="展开图形买点说明")
            else:
                explanation.grid()
                help_button.configure(text="收起图形买点说明")
        help_button = ttk.Button(panel, text="展开图形买点说明", command=toggle_help)
        help_button.grid(row=3, column=0, columnspan=2, sticky="w", pady=(10, 3))
        ttk.Label(panel,text="仅显示，不参与下注、资金及原有注码联动。").grid(row=5,column=0,columnspan=2,sticky="w",pady=5)
        def hide():
            if self.save_now():
                explanation.grid_remove()
                help_button.configure(text="展开图形买点说明")
                w.withdraw()
            else: messagebox.showerror("注码未保存","请填写非负数字或留空，并检查保存位置。",parent=w)
        ttk.Button(panel,text="保存并关闭",command=hide).grid(row=6,column=0,columnspan=2,sticky="e")
        w.protocol("WM_DELETE_WINDOW",hide)
    def save_now(self):
        if not self.fields:
            return True
        raw={name:var.get() for name,var in self.fields.items()}
        try:
            clean={name:validate(value) for name,value in raw.items()}
            if clean != self.values:
                self.values=save(self.directory,clean)
        except ValueError:
            return False
        except OSError as exc:
            if self.on_error:self.on_error("图形注码保存失败："+str(exc))
            return False
        self.update(self.active)
        return True
