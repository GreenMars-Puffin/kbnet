"""Section-level personal strip.

An Obsidian callout `> [!personal]` (plus any extra names configured via
control/config.json) is excised from anything kbnet exports or serves —
the escape hatch for the one personal paragraph inside a business page.

A box can be opened at any quote depth and behind a list marker:

    > [!personal]            depth 1
    > > [!personal]          depth 2, nested inside another callout
    - > [!personal]          opened on a list line

Every following line whose quote depth is at least the box's depth is part
of the box. A plain line straight after the box is a Markdown "lazy"
continuation and renders inside it, so it is cut too, up to the next blank
line. A tag that still survives behind quote or list markers is cut with
its paragraph: when in doubt, the text stays home.
"""
import re

# Optional indent, optional list marker, then one or more ">" marks.
_PREFIX = r"[ \t]*(?:(?:[-*+]|\d+[.)])[ \t]+)?"
_CALLOUT_RE = re.compile(r"^" + _PREFIX + r"((?:>[ \t]*)+)\[!([A-Za-z0-9_-]+)\]")
_DEPTH_RE = re.compile(r"^" + _PREFIX + r"((?:>[ \t]*)+)")
_LEFTOVER_RE = re.compile(r"^[ \t>*+\-\d.)]*\[!([A-Za-z0-9_-]+)\]")
_BLOCK_START_RE = re.compile(r"^[ \t]*(#|```|~~~|(?:[-*+]|\d+[.)])[ \t])")


def _depth(line):
    m = _DEPTH_RE.match(line)
    return m.group(1).count(">") if m else 0


def strip_personal_callouts(text, extra_names=()):
    names = {"personal"} | {str(n).lower() for n in extra_names}
    out = []
    removed = 0
    box_depth = 0      # >0 while inside a personal box
    lazy = False       # after a box: drop plain lines until a blank line
    for line in text.split("\n"):
        if box_depth:
            if _depth(line) >= box_depth:
                continue
            box_depth = 0
            lazy = True
        if lazy:
            body = _DEPTH_RE.sub("", line, count=1)
            if body.strip() and not _BLOCK_START_RE.match(body):
                continue
            lazy = False
        m = _CALLOUT_RE.match(line)
        if m and m.group(2).lower() in names:
            box_depth = m.group(1).count(">")
            removed += 1
            continue
        m = _LEFTOVER_RE.match(line)
        if m and m.group(1).lower() in names:
            # Unrecognised shape: cut the line and its paragraph.
            removed += 1
            lazy = True
            continue
        out.append(line)
    return "\n".join(out), removed
