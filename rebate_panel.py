import sqlite3
from decimal import Decimal
from tkinter import simpledialog, ttk

from rebate_log import RebateLog


def build_rebate_panel(app, parent, frame, total):
    table = ttk.Treeview(frame, columns=("time", "amount"), show="headings", height=5)
    table.heading("time", text="记录时间")
    table.heading("amount", text="转出金额")
    scrollbar = ttk.Scrollbar(frame, orient="vertical", command=table.yview)
    table.configure(yscrollcommand=scrollbar.set)
    table.grid(row=0, column=0, sticky="ew")
    scrollbar.grid(row=0, column=1, sticky="ns")
    frame.columnconfigure(0, weight=1)
    actions = ttk.Frame(frame)
    actions.grid(row=1, column=0, sticky="w", pady=5)

    def money(cents):
        return f"${Decimal(cents) / 100:,.2f}"

    def ledger():
        return RebateLog(app.controller.workspace.root)

    def refresh():
        try:
            rows = ledger().rows() if app.controller else []
        except (OSError, sqlite3.Error):
            total.set("总金额：读取失败")
            rows = []
        else:
            total.set("总金额 " + money(sum(cents for _, cents, _ in rows)))
        for item in table.get_children():
            table.delete(item)
        for record_id, cents, stamp in rows:
            table.insert("", "end", iid=str(record_id), values=(stamp, money(cents)))

    def apply(operation):
        if not app.controller:
            return
        try:
            operation(ledger())
        except (ValueError, OSError, sqlite3.Error) as exc:
            app.messagebox.showerror("返水记账未完成", str(exc), parent=parent)
        refresh()

    def add():
        value = simpledialog.askstring("返水资金转出", "请输入转出金额（美元）", parent=parent)
        if value is not None:
            apply(lambda log: log.add(value))

    def edit():
        selection = table.selection()
        if not selection:
            return
        record_id = selection[0]
        amount = str(table.set(record_id, "amount")).replace("$", "").replace(",", "")
        value = simpledialog.askstring("修改返水转出", "转出金额（美元）", initialvalue=amount, parent=parent)
        if value is not None:
            apply(lambda log: log.update(int(record_id), value))

    def delete():
        selection = table.selection()
        if selection and app.messagebox.askyesno("删除返水转出", "删除选中的这笔转出记录？", parent=parent):
            apply(lambda log: log.delete(int(selection[0])))

    for label, command in (("新增转出", add), ("修改选中", edit), ("删除选中", delete)):
        ttk.Button(actions, text=label, command=command).pack(side="left", padx=(0, 6))
    table.bind("<Double-1>", lambda _: edit())
    return refresh
