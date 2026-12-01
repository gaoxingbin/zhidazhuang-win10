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


def ring(widget):
    try:
        import winsound
        winsound.MessageBeep(winsound.MB_ICONASTERISK)
    except (ImportError, RuntimeError):
        try:
            widget.bell()
        except Exception:
            pass
