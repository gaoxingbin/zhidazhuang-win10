"""B220: ▸ hidden box beside 重启 showing the 本回合 (current 回合号) funds curve.

Display only: data comes from controller.current_round_curve(), which reuses
the existing 'funds' chart series. Nothing is written. The curve refreshes
live after every recorded hand while the box is open.
"""
from decimal import Decimal


class RoundCurvePopup:
    def __init__(self, app, parent):
        self.app = app
        self.window = None
        self.canvas = None
        self.info = None
        self.button = app.ttk.Button(parent, text='本回合曲线 ▸', style='SmallRound.TButton',
                                     command=self.toggle)
        self.button.pack(side='left', padx=(1, 3))
        self.last = None

    def alive(self):
        return self.window is not None and self.window.winfo_exists()

    def toggle(self):
        if self.alive():
            self.close()
        else:
            self.open()

    def close(self):
        if self.alive():
            self.window.destroy()
        self.window = None
        self.button.configure(text='本回合曲线 ▸')

    def open(self):
        tk, ttk = self.app.tk, self.app.ttk
        window = tk.Toplevel(self.app.root)
        window.title('本回合资金曲线图')
        # Drop down directly under the ▸ button; the user may move/resize it.
        self.button.update_idletasks()
        x = self.button.winfo_rootx()
        y = self.button.winfo_rooty() + self.button.winfo_height() + 2
        window.geometry(f'760x420+{max(0, x - 200)}+{max(0, y)}')
        window.minsize(420, 260)
        try:
            window.transient(self.app.root)
        except tk.TclError:
            pass
        window.protocol('WM_DELETE_WINDOW', self.close)
        self.info = tk.StringVar(window, value='正在读取本回合资金……')
        ttk.Label(window, textvariable=self.info, font=('Microsoft YaHei', 11, 'bold'),
                  wraplength=740).pack(anchor='w', padx=8, pady=(6, 2))
        self.canvas = tk.Canvas(window, bg='white', highlightthickness=0)
        self.canvas.pack(fill='both', expand=True, padx=6, pady=(0, 6))
        ttk.Label(window, text='鼠标点曲线任一位置：显示第几口、总资金、相对本回合起点的输赢（赢为正数，输为负数）。',
                  foreground='#475569').pack(anchor='w', padx=8, pady=(0, 6))
        self.window = window
        self.button.configure(text='本回合曲线 ▾')
        self.canvas.bind('<Configure>', lambda e: self.draw(getattr(self, 'last', None)))
        self.app.chart_windows = getattr(self.app, 'chart_windows', []) + [(window, self.load)]
        self.load()

    def load(self):
        app = self.app
        if not self.alive() or not app.controller:
            return
        if app.busy:
            app.root.after(150, self.load)
            return
        app.submit(app.controller.current_round_curve, self.draw, '正在读取本回合资金曲线……')

    def draw(self, data):
        if data is None or not self.alive():
            return
        self.last = data
        from chart_render import draw as render_chart
        points = data['points']
        base = Decimal(str(data['base']))
        render_chart(self.canvas, points, '本回合资金曲线（第%s回合）' % data['round'],
                     initial=base, reference_label='本回合起点资金')
        state = '已结束（已结算）' if data['ended'] else '进行中（未结束）'
        if points:
            last = Decimal(str(points[-1][1]))
            delta = last - base
            sign = '+' if delta > 0 else ''
            word = '赢' if delta > 0 else '输' if delta < 0 else '平'
            self.info.set(f"第{data['round']}回合｜{state}｜起点资金：{format(base, ',.2f')}｜"
                          f"当前资金：{format(last, ',.2f')}｜本回合输赢：{sign}{format(delta, ',.2f')}（{word}）")
        else:
            self.info.set(f"第{data['round']}回合｜{state}｜暂无记录")
