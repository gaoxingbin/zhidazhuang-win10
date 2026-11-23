"""B134: read-only continuation count for the ORIGINAL 拍拍连 entry.

Do not alter PatternModelTracker's recognition or any financial settlement.
Only count a confirmed success when an eligible first B is followed by B.
A singleton B that closes into P breaks the chain (including first failure).
Ties never change the count.
"""


def next_count(current, recognizer, outcome):
    """Current recognizer must be BEFORE consuming the settled outcome."""
    if outcome not in ("B", "P"):
        return current
    if recognizer.symbol == "B" and recognizer.length == 1:
        if outcome == "P":
            return 0
        if recognizer.pat():
            return current + 1
    return current
