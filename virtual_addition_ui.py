"""Unified hidden virtual-addition controls; uses the established B9 engine."""
from decimal import Decimal as D
from core.b9_plan import target,nodes

def display(value):
    if value is None:return '等待下风20口基准'
    return format(D(str(value)).normalize(),'f')

def plan_rows(stake,baseline):
    return [(node,None if baseline is None else target(node,baseline,stake)) for node in range(30,101,10)]

def open_manager(ui):
    a=ui.app
    if not ui.data or a.busy:return
    old=getattr(ui,'virtual_additions_window',None)
    if old and old.winfo_exists():old.deiconify();old.lift();old.refresh();return old
    w=a.tk.Toplevel(a.root);ui.virtual_additions_window=w
    w.title('虚拟追加管理 · 自动补差与手动追加');w.geometry('850x650');w.minsize(660,520)
    header=a.tk.StringVar();a.ttk.Label(w,textvariable=header,wraplength=810,font=('Microsoft YaHei',10,'bold')).pack(fill='x',padx=10,pady=6)
    tabs=a.ttk.Notebook(w);tabs.pack(fill='both',expand=True,padx=10,pady=6);w.tabs=tabs
    auto=a.ttk.Frame(tabs,padding=8);manual=a.ttk.Frame(tabs,padding=12);history=a.ttk.Frame(tabs,padding=8)
    tabs.add(auto,text='自动追加：20—100—N口');tabs.add(manual,text='手动追加');tabs.add(history,text='自动节点实际流水')
    b=ui.data['current']['b9'];enabled=a.tk.BooleanVar(value=b['enabled']);stake=a.tk.StringVar(value=b['stake']);w.enabled=enabled;w.stake=stake
    a.ttk.Checkbutton(auto,text='启用20口以后的比例自动补差（同时按起始注缩放前20口）',variable=enabled).pack(anchor='w')
    line=a.ttk.Frame(auto);line.pack(fill='x',pady=5)
    a.ttk.Label(line,text='起始注：').pack(side='left');a.ttk.Entry(line,textvariable=stake,width=12).pack(side='left')
    a.ttk.Label(line,text='  15对应目标130；30对应260；全部阶段同比例缩放').pack(side='left')
    plan=a.tk.StringVar();a.ttk.Label(auto,textvariable=plan,wraplength=790,foreground='#164cc3').pack(fill='x',pady=5)
    grid=a.ttk.Treeview(auto,columns=('node','target'),show='headings',height=8)
    grid.heading('node',text='下风节点（不是总开牌口数）');grid.heading('target',text='本档目标加权平均负')
    for key in ('node','target'):grid.column(key,width=280,anchor='center')
    grid.pack(fill='both',expand=True);w.targets=grid
    a.ttk.Label(auto,text='本次追加 = max(0，目标平均负 × 原公式实际分母 − 当前未取整亏负总额)。\n100口以后：110、120、130……每个新的十口下风节点，低于目标才补足；达标不补，同一节点不重复。\n停用比例补差时，前20口仍保留原预盈分档。目标130不是下注130；手动追加计入原平均负，不重复计算。',wraplength=790).pack(fill='x',pady=6)
    def show_plan(*_):
        for item in grid.get_children():grid.delete(item)
        try:
            from core.modification_one import positive
            base=positive(stake.get());stages=nodes(base);baseline=ui.data['current']['b9']['baseline']
            plan.set('启用后的下风5/10/15/20口新增：'+' / '.join(display(v) for _,v in stages)+'；累计 '+display(sum(v for _,v in stages))+'\n下风20口基准：'+display(baseline)+'；100口及以后目标：'+display(D(130)*base/15))
            for node,goal in plan_rows(base,baseline):grid.insert('','end',values=(str(node)+'口',display(goal) if goal is not None else ('基准已达标，不补' if baseline is not None else '等待下风20口基准')))
        except (ValueError,ArithmeticError):plan.set('请输入有效起始注金额，最多两位小数。')
    stake.trace_add('write',show_plan)
    def save():
        e=enabled.get();s=stake.get()
        def task():a.controller.modification.set_b9(e,s);return a.controller.snapshot()
        a.submit(task,a.render,'正在保存自动补差规则；从下一口生效……')
    a.ttk.Button(auto,text='保存自动追加设置（从下一口生效）',command=save).pack(anchor='w');w.save_rules=save
    manual_text=a.tk.StringVar();a.ttk.Label(manual,textvariable=manual_text,wraplength=780).pack(fill='x',pady=8)
    w.manual_buttons=[]
    for label,command in [('增加一笔手动虚拟追加',a.append_virtual),('修改手动追加总额',a.edit_virtual_total),('查看／修改／删除手动追加流水',lambda:__import__('desktop_history_ui').detail_history(a,'virtual'))]:
        button=a.ttk.Button(manual,text=label,command=command);button.pack(fill='x',pady=8);w.manual_buttons.append(button)
    a.ttk.Label(manual,text='自动与手动追加分开记录、合并参与虚拟计算。真实资金和B/P原始记录不因追加而改变。',wraplength=780).pack(fill='x',pady=10)
    a.ttk.Label(history,text='每次实际检查均留记录，包括本次追加0元；当前庄闲回合内的节点，不倒补旧历史。').pack(anchor='w',pady=5)
    page=[0];page_info=a.tk.StringVar();bar=a.ttk.Frame(history);bar.pack(fill='x')
    def move_page(delta):page[0]=max(0,page[0]+delta);w.refresh()
    a.ttk.Button(bar,text='较新500条',command=lambda:move_page(-1)).pack(side='left')
    a.ttk.Label(bar,textvariable=page_info).pack(side='left',padx=8)
    a.ttk.Button(bar,text='较早500条',command=lambda:move_page(1)).pack(side='left')
    cols=('count','node','denominator','before','target','addition');tree=a.ttk.Treeview(history,columns=cols,show='headings',height=16)
    for key,label in zip(cols,('全局口号','下风节点','实际分母','追加前平均负','目标平均负','本次自动追加')):
        tree.heading(key,text=label);tree.column(key,width=112,anchor='e')
    scrollbar=a.ttk.Scrollbar(history,orient='vertical',command=tree.yview);tree.configure(yscrollcommand=scrollbar.set);scrollbar.pack(side='right',fill='y');tree.pack(fill='both',expand=True);w.history_tree=tree
    def refresh():
        if not w.winfo_exists():return
        c=ui.data['current'];b=c['b9'];den=max(0,-c['diff']);next_node=max(30,(b['max_deficit']//10+1)*10)
        header.set(('20口以后自动补差：已启用' if b['enabled'] else '20口以后补差：已暂停，勾选并保存后生效')+'｜当前下风 '+str(den)+'口｜下一新下风节点 '+str(next_node)+'口\n自动累计 '+c['auto_target']+'；手动累计 '+c['manual_target']+'；加权平均负 '+c['average'])
        manual_text.set('当前手动累计：'+c['manual_target']+' 元\n当前自动累计：'+c['auto_target']+' 元\n两项合计：'+display(D(c['manual_target'])+D(c['auto_target']))+' 元')
        rows=b['rows'];page[0]=min(page[0],max(0,(len(rows)-1)//500));end=max(0,len(rows)-page[0]*500);start=max(0,end-500)
        page_info.set('共'+str(len(rows))+'条｜第'+str(page[0]+1)+'页，最新在前')
        signature=(len(rows),page[0],repr(rows[-1]) if rows else '')
        if getattr(w,'history_signature',None)!=signature:
            for item in tree.get_children():tree.delete(item)
            for row in reversed(rows[start:end]):tree.insert('','end',values=[row[k] if row[k] is not None else '不补' for k in cols])
            w.history_signature=signature
        show_plan()
    w.refresh=refresh;refresh();return w
