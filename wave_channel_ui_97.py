"""Mixin for v97 chart-only minor Fibonacci and historic rebound overlays."""
import math
from wave_explanations_99 import level_side


class WaveChannelOverlay97:
    def _minor_wave_segment(self, last):
        if not self.show_minor_wave.get():
            return None
        tracker = getattr(self.model, "minor_wave", None)
        return tracker.segment_at(last-1) if tracker is not None and last else None

    def _draw_minor_wave(self, first, last, segment, levels):
        """One cyan straight line between confirmed minor peaks/troughs."""
        if segment is None or self.axis is None:
            return
        c = self.canvas
        left, right = self.axis["left"], self.axis["right"]
        start, end = segment
        x1, x2 = self._x(start.index), self._x(end.index)
        if x1 < x2 and x2 >= left and x1 <= right:
            xa, xb = max(x1, left), min(x2, right)
            if xa < xb:
                a, b = (xa-x1)/(x2-x1), (xb-x1)/(x2-x1)
                ya = self._y(start.price+(end.price-start.price)*a)
                yb = self._y(start.price+(end.price-start.price)*b)
                c.create_line(xa, ya, xb, yb, fill="#5aaff4", width=1.9,
                              dash=(4, 3), tags=("minor_wave_97",))
        for pivot in segment:
            if first <= pivot.index < last:
                x, y = self._x(pivot.index), self._y(pivot.price)
                c.create_oval(x-3, y-3, x+3, y+3, fill="#5aaff4",
                              outline="#111827", tags=("minor_pivot_97",))
        current = self.model.closes[last-1]
        from_x = max(left, min(right-1, self._x(end.index)))
        if end.index < first:
            from_x = left
        for ratio, price in levels:
            y = self._y(price)
            if not self.axis["top"] <= y <= self.axis["bottom"]:
                continue
            color = "#7acaff" if price > current else "#458de1"
            c.create_line(from_x, y, right, y, fill=color, width=1.2,
                          dash=(3, 3), tags=("minor_fib_level_97",))
            c.create_text(right-4, y+11, text=f"小{ratio:g} {price:.1f} {level_side(current, price)}",
                          anchor="se", fill=color, font=("Microsoft YaHei", 8),
                          tags=("minor_fib_label_97",))

    def _draw_rebound_channel(self, first, last, levels):
        """Fourth indicator: ten-hand deviation + up to four confirmed lines."""
        if not self.show_rebound_channel.get() or self.axis is None or not last:
            return
        ch = self.model.rebound_channel
        for trace, color in ((ch.middle, "#b2b9d3"), (ch.upper, "#cb87ff"),
                             (ch.lower, "#cb87ff")):
            self._plot_series(trace, first, last, color, 1.15)
        c = self.canvas
        left, right, top = self.axis["left"], self.axis["right"], self.axis["top"]
        for name, color, label in (("support", "#65d7a2", "撑"),
                                    ("resistance", "#f39892", "压")):
            for rank, (value, touches) in enumerate(levels[name], 1):
                y = self._y(value)
                if not self.axis["top"] <= y <= self.axis["bottom"]:
                    continue
                options = dict(fill=color, width=(2.2 if rank == 1 else 1.5),
                               tags=(f"rebound_{name}_97",))
                if rank == 2:
                    options["dash"] = (6, 4)
                c.create_line(left, y, right, y, **options)
                c.create_text(right-4, y-4, anchor="se",
                              text=f"{label}{rank} {value:.1f} ({touches})",
                              fill=color, font=("Microsoft YaHei", 8, "bold"),
                              tags=(f"rebound_label_{name}_97",))
        z = ch.z_at(last-1)
        dense = ch.density_at(last-1)
        if math.isfinite(z):
            bias = "偏庄" if z >= 2 else ("偏闲" if z <= -2 else "常规")
            message = f"10口偏离 Z={z:+.2f} {bias}"
        else:
            message = "10口偏离：不足10口或零波动"
        if dense is not None:
            message += f"  密集位{dense[0]:+d}({dense[1]}次)"
        c.create_text(left+6, top+13, anchor="w", text=message,
                      fill="#e5cfef", font=("Microsoft YaHei", 8),
                      tags=("rebound_status_97",))
