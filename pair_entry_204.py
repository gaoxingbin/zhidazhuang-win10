"""Display alias for the existing second casino-road pattern on each side."""
NAME = '庄庄闲闲买点'
def display_name(text):
    return str(text or '').replace('庄图形2', NAME).replace('闲图形2', NAME)
def bank_reference(text, selected, state):
    if (selected or {}).get('name') == '赌场图形' and ('B', 'BBPP') in ((state or {}).get('casino_rolling_matches') or ()):
        text = text.replace('赌场图形', NAME)
    return display_name(text)
