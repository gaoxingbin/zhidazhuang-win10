"""210: one short sound when a buy point (买点) appears on a new hand.

Display only: reads the captions already shown in 买点明细; never touches
the ledger, stakes or any calculation.
"""


class EntryChime:
    def __init__(self):
        self.count = None

    def should_ring(self, count, bank, player):
        """True once per newly recorded hand that shows a buy point.

        The first render after start-up, edits that move the hand count
        backwards and repeated refreshes of the same hand stay silent.
        """
        previous, self.count = self.count, count
        if previous is None or count is None or count <= previous:
            return False
        return bool(str(bank or '').strip() or str(player or '').strip())


PREFERENCE_KEY = 'entry_sound_216'


def attach_switch(parent, variable, preferences):
    """216: visible 买点提示音 switch, remembered in desktop preferences.

    Shares the same BooleanVar as the 强弱 ▾ menu item, so both stay in step.
    Default is OFF; only the buy-point chime is affected.
    """
    from tkinter import ttk
    variable.set(preferences.data.get(PREFERENCE_KEY) is True)

    def save(*_):
        try:
            preferences.save(**{PREFERENCE_KEY: bool(variable.get())})
        except (OSError, ValueError, TypeError):
            pass

    variable.trace_add('write', save)
    return ttk.Checkbutton(parent, text='买点提示音', variable=variable,
                           takefocus=False)


def ring(widget):
    try:
        import winsound
        winsound.MessageBeep(winsound.MB_ICONASTERISK)
    except (ImportError, RuntimeError):
        try:
            widget.bell()
        except Exception:
            pass
