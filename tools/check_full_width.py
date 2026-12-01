#!/usr/bin/env python3
"""Replays the full-width bubble geometry and checks that the text always stays inside the bubble.

The numbers come straight from patch_files/files/XtelFullWidth.java, so the check cannot drift from
the code it checks: EDGE_DP, DRAW_INSET_DP, TEXT_PADDING_DP, AVATAR_DP and the bubble floor are read
out of the Java source, the four functions are re-implemented line for line, and `dp()` truncates
like AndroidUtilities.dp() does.

Checked for every case:
  * the bubble, starting after its incoming column, ends inside the chat row;
  * the text layout plus its 11dp padding on both sides fits inside the bubble;
  * the text plus padding plus edge gap fits inside the row;
  * a photo/video (bubble minus 8dp) keeps a positive width inside the bubble.

A split-screen row is the interesting case: it is narrow enough for the incoming column to matter.

usage:
  tools/check_full_width.py           print the table, exit 1 when any case is outside the bubble
"""

import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "patch_files", "files", "XtelFullWidth.java")

# ChatActivity.SIDE_MENU_WIDTH from stock Telegram; the patch reuses that constant, it never copies it.
SIDE_MENU_DP = 71


def constant(name):
    text = open(SRC, encoding="utf-8").read()
    match = re.search(r"\b%s\s*=\s*(\d+)\s*;" % name, text)
    if not match:
        raise SystemExit("cannot read %s from %s" % (name, SRC))
    return int(match.group(1))


EDGE_DP = constant("EDGE_DP")
DRAW_INSET_DP = constant("DRAW_INSET_DP")
TEXT_PADDING_DP = constant("TEXT_PADDING_DP")
AVATAR_DP = constant("AVATAR_DP")


def dp(value, density):
    """AndroidUtilities.dp(): (int) (value * density)."""
    return int(value * density)


def bubble_width(row, inset_dp, density):
    # XtelFullWidth.bubbleWidth(): the row is the ceiling, there is no minimum that could win over it
    return max(dp(1, density), row - dp(inset_dp + EDGE_DP * 2, density))


def background_width(row, inset_dp, density, media):
    return bubble_width(row, inset_dp, density) + (0 if media else dp(DRAW_INSET_DP, density))


def text_width(row, inset_dp, density):
    return max(dp(1, density), bubble_width(row, inset_dp, density) - dp(TEXT_PADDING_DP * 2, density))


def cases():
    screens = [(360, 3.0), (412, 2.625), (480, 3.0)]
    rows = [
        ("incoming, avatar", True, False, True),
        ("incoming, no avatar", True, False, False),
        ("outgoing", False, False, False),
        ("outgoing, topics", False, True, False),
    ]
    for width_dp, density in screens:
        for label, incoming, side_menu, avatar in rows:
            inset = SIDE_MENU_DP if side_menu else (AVATAR_DP if (incoming and avatar) else 0)
            name = "%ddp @%.3g %s" % (width_dp, density, label)
            yield name, width_dp, density, inset
        # split screen / freeform: the chat gets half the smallest width
        half = width_dp / 2.0
        for label, incoming, side_menu, avatar in rows:
            inset = SIDE_MENU_DP if side_menu else (AVATAR_DP if (incoming and avatar) else 0)
            name = "%ddp split @%.3g %s" % (width_dp, density, label)
            yield name, half, density, inset
    # the narrowest freeform window Android allows is about 220dp
    yield "220dp window @2.0 incoming, avatar", 220, 2.0, AVATAR_DP


def main():
    failures = 0
    header = "%-38s %8s %8s %8s %8s %8s" % ("case", "row", "bubble", "text", "bg", "result")
    print(header)
    print("-" * len(header))
    for name, width_dp, density, inset_dp in cases():
        row = dp(width_dp, density)
        inset = dp(inset_dp, density)
        bubble = bubble_width(row, inset_dp, density)
        text = text_width(row, inset_dp, density)
        bg = background_width(row, inset_dp, density, False)
        pad = dp(TEXT_PADDING_DP, density)
        edge = dp(EDGE_DP, density)
        media = bubble - dp(8, density)

        problems = []
        if inset + bubble > row:
            problems.append("bubble past the row by %dpx" % (inset + bubble - row))
        if text + pad * 2 > bubble:
            problems.append("text past the bubble by %dpx" % (text + pad * 2 - bubble))
        if inset + text + pad * 2 + edge * 2 > row:
            problems.append("text past the row by %dpx" % (inset + text + pad * 2 + edge * 2 - row))
        if media <= 0:
            problems.append("media width %dpx" % media)

        result = "ok" if not problems else "FAIL: " + "; ".join(problems)
        failures += 1 if problems else 0
        print("%-38s %8d %8d %8d %8d %8s" % (name, row, bubble, text, bg, result))

    print()
    print("text inside its bubble in %d of %d cases" % (len(list(cases())) - failures, len(list(cases()))))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
