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

# Interleaved list markers and quote marks (e.g. "> > ", "- > ", "> - > ").
_LIST_MARK = r"(?:[-*+]|\d+[.)])[ \t]+"
_CONTAINER_RE = re.compile(r"^((?:[ \t]*(?:>|" + _LIST_MARK + r"))*[ \t]*>[ \t]*)")
_CALLOUT_RE = re.compile(
    r"^((?:[ \t]*(?:>|" + _LIST_MARK + r"))*[ \t]*>[ \t]*)\[!([A-Za-z0-9_-]+)\]"
)
_QUOTES_RE = re.compile(r"^[ \t]*(?:>[ \t]*)+")
_LEFTOVER_RE = re.compile(r"^[ \t>*+\-\d.)]*\[!([A-Za-z0-9_-]+)\]")
_BLOCK_START_RE = re.compile(
    r"^[ \t]*(#|```|~~~|" + _LIST_MARK + r"|(?:-[ \t]*){3,}$|(?:\*[ \t]*){3,}$|(?:_[ \t]*){3,}$)"
)


def _depth_and_body(line):
    m = _CONTAINER_RE.match(line)
    if not m:
        return 0, line
    return m.group(1).count(">"), line[m.end():]


def strip_personal_callouts(text, extra_names=()):
    names = {"personal"} | {str(n).lower() for n in extra_names}
    out = []
    removed = 0
    box_depth = 0       # >0 while inside a personal box
    box_can_lazy = False  # True if the last line inside the box had non-blank text
    lazy = False        # after a box: drop plain lines until a blank line
    for line in text.split("\n"):
        if box_depth:
            depth, body = _depth_and_body(line)
            if depth >= box_depth:
                box_can_lazy = bool(body.strip())
                continue
            box_depth = 0
            lazy = box_can_lazy
            box_can_lazy = False
        if lazy:
            body = _QUOTES_RE.sub("", line, count=1)
            if body.strip() and not _BLOCK_START_RE.match(body):
                continue
            lazy = False
        m = _CALLOUT_RE.match(line)
        if m and m.group(2).lower() in names:
            box_depth = m.group(1).count(">")
            box_can_lazy = True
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
