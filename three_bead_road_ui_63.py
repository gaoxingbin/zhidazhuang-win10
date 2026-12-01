"""63: fixed-three casino bead-road drawn in the HIDDEN stake-settings window.

Never writes a record, never calculates a wager, never stores a separate road.
The only content is loaded from the live original B/P ledger's valid events.
"""
from signal_mirror import mirror_text as M
from three_bead_road_63 import columns, PAGE_GROUPS, latest_first_group


class ThreeBeadRoad:
    def __init__(self, app, parent):
        self.app = app
        tk,ttk=app.tk,app.ttk
        self.frame=ttk.LabelFrame(parent,text=M("三珠路图｜固定三口一组（仅庄闲，和牌不计）"),padding=6)
        self.frame.pack(fill="both",expand=True,pady=(8,2))
        tools=ttk.Frame(self.frame)
        tools.pack(fill="x",pady=(0,4))
        self.note=tk.StringVar(value="等待主账本有效庄闲记录")
        ttk.Label(tools,textvariable=self.note,font=("Microsoft YaHei",9)).pack(side="left")
        ttk.Label(tools,text=M("  ● 庄"),foreground="#be2532",
                  font=("Microsoft YaHei",9,"bold")).pack(side="left",padx=(7,3))
        ttk.Label(tools,text=M("● 闲"),foreground="#1b64c4",
                  font=("Microsoft YaHei",9,"bold")).pack(side="left")
        self.show_recent=ttk.Button(tools,text="最新",command=self.latest)
        self.show_recent.pack(side="right",padx=2)
        self.next_button=ttk.Button(tools,text="后90组 ▶",command=lambda:self.navigate(1))
        self.next_button.pack(side="right",padx=2)
        self.prev_button=ttk.Button(tools,text="◀ 前90组",command=lambda:self.navigate(-1))
        self.prev_button.pack(side="right",padx=2)
        outer=ttk.Frame(self.frame)
        outer.pack(fill="both",expand=True)
        self.canvas=tk.Canvas(outer,bg="white",height=150,width=770,
                              highlightthickness=1,highlightbackground="#b5bec6")
        self.scroll=ttk.Scrollbar(outer,orient="horizontal",command=self.canvas.xview)
        self.canvas.configure(xscrollcommand=self.scroll.set)
        self.canvas.pack(fill="both",expand=True)
        self.scroll.pack(fill="x")
        self.page=None
        self.latest_page=None
        self.last_signature=None
        self.draw_count=0

    def closed(self):
        self.page=None
        self.latest_page=None
        self.last_signature=None

    def accept_live(self,view):
        if view is None:
            return
        signature=(view.get("total_hands"),view.get("latest_event_id"),view.get("symbols"))
        self.latest_page=view
        if signature!=self.last_signature:
            # Any new, deleted, corrected or imported B/P outcome must be
            # represented immediately from the true ledger, not cached guesses.
            self.last_signature=signature
            self.display(view,at_latest=True)

    def display(self,view,at_latest=False):
        tk=self.app.tk
        self.page=view
        items=columns(view)
        self.canvas.delete("all")
        step=37
        left=10
        top=28
        gap=36
        radius=13
        # Always show at least 3 columns to keep the 3-row grid visible.
        width=max(770,left*2+max(3,len(items))*step)
        for idx,(group_id,cells) in enumerate(items):
            x=left+idx*step+step/2
            self.canvas.create_text(x,14,text=str(group_id),
                                    font=("Arial",8),fill="#596574")
            for row,c in enumerate(cells):
                y=top+row*gap
                self.canvas.create_rectangle(left+idx*step,y-17,
                        left+(idx+1)*step,y+18,outline="#e0e4e9",width=1)
                if c in ("B","P"):
                    color="#c82335" if c=="B" else "#1768c9"
                    self.canvas.create_oval(x-radius,y-radius,x+radius,y+radius,
                                            fill=color,outline="#ffffff",width=1)
                    self.canvas.create_text(x,y,text=M("庄" if c=="B" else "闲"),
                                            fill="white",font=("Microsoft YaHei",9,"bold"))
        if not items:
            for j in range(3):
                self.canvas.create_rectangle(left,top+j*gap-17,
                        left+step,top+j*gap+18,outline="#e0e4e9")
            self.canvas.create_text(170,73,text="暂无庄闲记录",
                                    fill="#7b8794",font=("Microsoft YaHei",11))
        self.canvas.configure(scrollregion=(0,0,width,142))
        if at_latest:
            self.canvas.xview_moveto(1)
        else:
            self.canvas.xview_moveto(0)
        filled=view["total_hands"]
        total=view["total_groups"]
        first=view["first_group"]
        displayed=len(items)
        upto=first+displayed
        status=("当前组三口已满" if filled and filled%3==0 else
                "当前组第{}/3口".format(filled%3) if filled else "等待第1口")
        self.note.set("有效{}口｜第{}—{}组／共{}组｜{}".format(
            filled,first+1 if displayed else 0,upto,total,status))
        self.prev_button.configure(state="normal" if first>0 else "disabled")
        recent=latest_first_group(filled,PAGE_GROUPS)
        self.next_button.configure(state="normal" if first<recent else "disabled")
        self.show_recent.configure(state="normal" if first<recent else "disabled")
        self.draw_count+=1

    def latest(self):
        if self.latest_page:
            self.display(self.latest_page,at_latest=True)

    def navigate(self,direction):
        if not self.page or not self.app.controller:
            return
        present=self.page["first_group"]
        newest=latest_first_group(self.page["total_hands"],PAGE_GROUPS)
        target=min(newest,max(0,present+direction*PAGE_GROUPS))
        if target==present:
            return
        if target==newest and self.latest_page:
            self.latest()
            return
        self.app.submit(
            lambda:self.app.controller.three_bead_page(target,PAGE_GROUPS),
            lambda view:self.display(view,at_latest=False),
            "正在读取主账本三珠路历史组……")
