"""Banker signal at the second isolated Player candidate in a road."""
import re

NAME = "单闲买庄"
_PATTERN = re.compile(r"BPB{2,}P$")


def signal(road):
    symbols = (road or {}).get("symbols") or ""
    return bool(_PATTERN.search("".join(symbols).replace("T", "")))
