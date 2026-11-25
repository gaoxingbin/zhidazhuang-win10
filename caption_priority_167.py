"""B167: choose one visible advisory caption, never change the wager."""
from entry_amounts_153 import display as entry_display
from boll_entry_161 import label as boll_label
from player_entry_165 import label as player_label

def visible(selected, boll, players):
    players = tuple(players or ())
    if selected and (selected.get('pat_priority') or selected.get('name') == '拍拍连'):
        return entry_display(selected), ''
    if boll:
        if boll.get('direction') == 'B':
            return boll_label(boll), ''
        player_boll = next((p for p in players if p[0] == '布林线'), None)
        if player_boll is not None:
            return '', player_label((player_boll,))
    if selected:
        return entry_display(selected), ''
    if players:
        return '', player_label(players[:1])
    return '', ''
