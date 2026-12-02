"""B220: click anywhere on a curve to read that point (display only).

Each chart registers its drawn points as (canvas_x, canvas_y, lines). A left
click picks the point nearest to the clicked x position, marks it with a
vertical guide and a dot, and shows the text lines in a box. Nothing here
reads or writes any ledger data; it only shows numbers already drawn.
"""
from decimal import Decimal, InvalidOperation

TAG = 'click_readout'


def signed(value, places=2):
    """Win shows as +, loss as -, zero as 0."""
    try:
        number = Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        return str(value)
    text = format(abs(number), ',.%df' % places)
    if number > 0:
        return '+' + text
    if number < 0:
        return '-' + text
    return format(Decimal(0), '.%df' % places)


def money(value, places=2):
    try:
        return format(Decimal(str(value)), ',.%df' % places)
    except (InvalidOperation, ValueError, TypeError):
        return str(value)


def outcome(delta):
    """Text for a win/loss amount: 赢 +x / 输 -x / 平 0."""
    try:
        number = Decimal(str(delta))
    except (InvalidOperation, ValueError, TypeError):
        return '输赢：' + str(delta)
    word = '赢' if number > 0 else '输' if number < 0 else '平'
    return '输赢：' + signed(number) + '（' + word + '）'


def clear(canvas):
    canvas.delete(TAG)


def attach(canvas, points, bounds=None):
    """Register clickable points for this drawing of the canvas.

    points: list of (x, y, [text lines]) in canvas coordinates.
    bounds: optional (left, top, right, bottom) of the plot area.
    """
    canvas._readout_points = sorted(points, key=lambda p: p[0])
    canvas._readout_bounds = bounds
    if not getattr(canvas, '_readout_bound', False):
        canvas.bind('<Button-1>', lambda event: show_at(canvas, event.x), add='+')
        canvas._readout_bound = True
    try:
        canvas.configure(cursor='crosshair')
    except Exception:
        pass
    # Keep the last chosen x across redraws (live refresh, resize).
    last = getattr(canvas, '_readout_last_x', None)
    if last is not None and canvas._readout_points:
        show_at(canvas, last)


def nearest(points, x):
    if not points:
        return None
    low, high = 0, len(points) - 1
    while low < high:
        mid = (low + high) // 2
        if points[mid][0] < x:
            low = mid + 1
        else:
            high = mid
    best = points[low]
    if low > 0 and abs(points[low - 1][0] - x) <= abs(best[0] - x):
        best = points[low - 1]
    return best


def show_at(canvas, x):
    points = getattr(canvas, '_readout_points', None)
    clear(canvas)
    if not points:
        return None
    point = nearest(points, x)
    if point is None:
        return None
    canvas._readout_last_x = x
    px, py, lines = point
    width = max(200, canvas.winfo_width())
    height = max(160, canvas.winfo_height())
    bounds = getattr(canvas, '_readout_bounds', None)
    top, bottom = (bounds[1], bounds[3]) if bounds else (10, height - 10)
    canvas.create_line(px, top, px, bottom, fill='#64748b', dash=(4, 3), tags=(TAG,))
    canvas.create_oval(px - 5, py - 5, px + 5, py + 5, fill='#f59e0b',
                       outline='#7c2d12', width=1.5, tags=(TAG,))
    text = '\n'.join(lines)
    label = canvas.create_text(0, 0, text=text, anchor='nw', fill='#111827',
                               font=('Microsoft YaHei', 11, 'bold'),
                               tags=(TAG, TAG + '_text'))
    box = canvas.bbox(label) or (0, 0, 120, 40)
    box_w, box_h = box[2] - box[0], box[3] - box[1]
    # Place the box to the right of the point, or to the left near the edge.
    bx = px + 14 if px + 14 + box_w + 12 < width else px - 14 - box_w
    by = min(max(top, py - box_h - 14), bottom - box_h)
    bx = max(4, bx)
    canvas.coords(label, bx, by)
    background = canvas.create_rectangle(bx - 6, by - 4, bx + box_w + 6, by + box_h + 4,
                                         fill='#fffbea', outline='#b45309', width=1.5,
                                         tags=(TAG, TAG + '_box'))
    canvas.tag_lower(background, label)
    return lines
