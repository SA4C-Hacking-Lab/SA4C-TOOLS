"""Shared pretty-output helpers for ltools: boxes, tables, bars, badges.

Adapts to the terminal width (phones are narrow), honours --no-color / NO_COLOR,
and falls back to plain ASCII when the terminal cannot show box characters
(or when --ascii is given).  Created by Liton Islam.
"""
import os
import re
import shutil
import sys

_CODES = {"bold": "1", "dim": "2", "red": "31", "green": "32", "yellow": "33", "blue": "34",
          "magenta": "35", "cyan": "36", "gray": "90", "white": "97"}
_ANSI = re.compile(r"\x1b\[[0-9;]*m")
BOX_U = dict(tl="╭", tr="╮", bl="╰", br="╯", h="─", v="│", lt="├", rt="┤", tt="┬", bt="┴", x="┼")
BOX_A = dict(tl="+", tr="+", bl="+", br="+", h="-", v="|", lt="+", rt="+", tt="+", bt="+", x="+")
PARTIAL = " ▏▎▍▌▋▊▉"
BADGE = {"ok": "green", "warn": "yellow", "bad": "red", "info": "cyan", "mute": "gray"}


def add_args(p):
    """Add the shared --ascii option to an argparse parser."""
    p.add_argument("--ascii", action="store_true", help="plain ASCII output (no box/graphic characters)")


def vlen(s):
    return len(_ANSI.sub("", s))


class UI:
    def __init__(self, args=None):
        self.color = (not getattr(args, "no_color", False) and not os.environ.get("NO_COLOR")
                      and sys.stdout.isatty())
        enc = (getattr(sys.stdout, "encoding", "") or "").lower()
        self.uni = ("utf" in enc) and not getattr(args, "ascii", False) and not os.environ.get("LTOOLS_ASCII")
        self.width = max(36, min(shutil.get_terminal_size((72, 24)).columns, 100))
        self.B = BOX_U if self.uni else BOX_A

    # ---- text styling
    def c(self, text, *styles):
        if not self.color or not styles:
            return text
        codes = ";".join(_CODES[s] for s in styles if s in _CODES)
        return "\x1b[%sm%s\x1b[0m" % (codes, text) if codes else text

    def pad(self, s, w, align="l"):
        gap = max(0, w - vlen(s))
        if align == "r":
            return " " * gap + s
        if align == "c":
            return " " * (gap // 2) + s + " " * (gap - gap // 2)
        return s + " " * gap

    def cut(self, s, w):
        """Shorten to w visible characters; keeps ANSI colour codes intact and closes them."""
        if vlen(s) <= w:
            return s
        out, shown, i, styled = [], 0, 0, False
        while i < len(s) and shown < max(0, w - 1):
            m = _ANSI.match(s, i)
            if m:
                out.append(m.group())
                i, styled = m.end(), True
                continue
            out.append(s[i])
            shown += 1
            i += 1
        return "".join(out) + ("…" if self.uni else "~") + ("\x1b[0m" if styled else "")

    def badge(self, text, level="info"):
        color = BADGE.get(level, "cyan")
        if self.color:
            return self.c(" %s " % text, "bold", color)
        return "[%s]" % text

    # ---- graphics
    def bar(self, frac, width, color=None):
        frac = max(0.0, min(1.0, frac))
        if self.uni:
            cells = frac * width
            full = int(cells)
            idx = int((cells - full) * 8)
            body = "█" * full + (PARTIAL[idx] if idx and full < width else "")
            track = "·" * (width - vlen(body))
            return self.c(body, color) + self.c(track, "gray") if color else body + self.c(track, "gray")
        n = int(round(frac * width))
        body = "#" * n
        return (self.c(body, color) if color else body) + self.c("." * (width - n), "gray")

    def meter_color(self, value, warn, bad):
        return "red" if value >= bad else ("yellow" if value >= warn else "green")

    def human(self, n):
        if n < 1024:
            return "{:,} B".format(n)
        for unit in ("KiB", "MiB", "GiB", "TiB"):
            n /= 1024.0
            if n < 1024 or unit == "TiB":
                return "%.1f %s" % (n, unit)

    # ---- layout
    def heading(self, text):
        line = self.B["h"] * max(2, self.width - vlen(text) - 6)
        mark = "━━" if self.uni else "=="
        print("\n%s %s %s" % (self.c(mark, "cyan"), self.c(text, "bold"), self.c(line.replace(self.B["h"], "━" if self.uni else "="), "cyan")))

    def kv(self, pairs, indent=2, key_width=None):
        kw = key_width or max([len(k) for k, _ in pairs] + [1])
        for k, v in pairs:
            print("%s%s  %s" % (" " * indent, self.c(k.ljust(kw), "gray"), v))

    def box(self, title, lines, footer=None):
        B = self.B
        lines = [str(x) for x in lines]
        inner = max([vlen(x) for x in lines] + [vlen(title) + 2, vlen(footer or "") + 2, 20])
        inner = min(inner, self.width - 4)
        top = " %s " % self.c(title, "bold", "cyan") if title else ""
        fill = inner + 2 - vlen(top)
        print(B["tl"] + B["h"] + top + B["h"] * max(0, fill - 1) + B["tr"])
        for ln in lines:
            ln = self.cut(ln, inner)
            print("%s %s %s" % (B["v"], self.pad(ln, inner), B["v"]))
        if footer:
            print(B["lt"] + B["h"] * (inner + 2) + B["rt"])
            print("%s %s %s" % (B["v"], self.pad(self.cut(footer, inner), inner), B["v"]))
        print(B["bl"] + B["h"] * (inner + 2) + B["br"])

    def table(self, headers, rows, aligns=None, title=None):
        B = self.B
        n = len(headers)
        aligns = aligns or ["l"] * n
        rows = [[str(c) for c in r] for r in rows]
        widths = [max([vlen(str(headers[i]))] + [vlen(r[i]) for r in rows]) for i in range(n)]
        while sum(widths) + 3 * n + 1 > self.width and max(widths) > 4:
            widths[widths.index(max(widths))] -= 1

        def line(l, m, r):
            return l + m.join(B["h"] * (w + 2) for w in widths) + r

        def row(cells, hdr=False):
            out = []
            for i, c in enumerate(cells):
                c = self.cut(c, widths[i])
                c = self.pad(c, widths[i], aligns[i])
                out.append(self.c(c, "bold") if hdr else c)
            return B["v"] + B["v"].join(" %s " % c for c in out) + B["v"]
        if title:
            print(self.c(title, "bold"))
        print(line(B["tl"], B["tt"], B["tr"]))
        print(row(headers, True))
        print(line(B["lt"], B["x"], B["rt"]))
        for r in rows:
            print(row(r))
        print(line(B["bl"], B["bt"], B["br"]))
