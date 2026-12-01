"""Native Windows screenshots of the main window and its popups (sample data).

Used only by the build to check the layout; never touches a real account.
Usage: python tests/capture_ui_210.py OUTPUT_DIRECTORY
"""
import random, sys, tempfile, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'core')]


def sample_ledger(directory):
    from desktop_app import boot
    c = boot(directory, auto_import=False)
    c.set_initial('18000')
    rng = random.Random(81858)
    for n in range(260):
        # Mostly placeholder hands with some real stakes, long enough for a
        # deep downwind, CHOP/LSI readings and the 20-hand stake tiers.
        result = 'P' if rng.random() < 0.56 else 'B'
        bet = rng.choice(['0.1'] * 6 + ['40', '60', '100', '120'])
        c.record(result, bet)
    c.append_virtual('25')
    c.close(False)


def main(out):
    import tkinter as tk
    from desktop_app import Desktop
    from native_capture import capture
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    data = tempfile.mkdtemp(prefix='zdz-capture-')
    sample_ledger(data)
    root = tk.Tk()
    app = Desktop(root, data)
    # Same shape as the user's laptop: a narrow window, full screen height.
    size = __import__('os').environ.get('CAPTURE_SIZE', '470x740')
    root.geometry(size + '+0+0')
    deadline = time.monotonic() + 180
    steps = []

    def shot(widget, name):
        widget.update_idletasks(); widget.update()
        capture(widget, out / name)
        steps.append(name)

    def drive(stage=[0]):
        if time.monotonic() > deadline:
            root.destroy(); return
        if not getattr(app, 'controller', None) or not hasattr(app, 'view') or app.busy:
            root.after(300, drive); return
        try:
            if stage[0] == 0:
                root.update(); shot(root, '01-main.png')
                app.toggle_current_assets()
            elif stage[0] == 1:
                shot(app.current_assets_window, '02-assets-small-round.png')
                app.hide_current_assets()
                app.feature_hubs.toggle('current')
            elif stage[0] == 2:
                win = app.feature_hubs.windows['current']
                app.feature_hubs._expand_all('current', True)
                shot(win, '03-hub-current.png')
                app.feature_hubs.toggle('current')
                app.feature_hubs.toggle('history')
            elif stage[0] == 3:
                win = app.feature_hubs.windows['history']
                app.feature_hubs._expand_all('history', True)
                shot(win, '04-hub-history.png')
                app.feature_hubs.toggle('history')
            else:
                root.destroy(); return
        except Exception as error:  # keep going; a missing shot is not fatal
            (out / f'error-{stage[0]}.txt').write_text(repr(error), encoding='utf-8')
        stage[0] += 1
        root.after(800, drive)

    root.after(1500, drive)
    root.mainloop()
    print('captured', steps)


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'delivery_reports/ui-shots')
