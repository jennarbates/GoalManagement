"""Acted-out scenes and comic strips for the workbooks, drawn as inline SVG.

render(spec) draws one scene; strip(frames) draws 2 to 4 scenes side by side as comic frames.

spec = {"w": 600, "h": 240, "backdrop": "pond", "items": [...], "caption": "optional",
        "colored": True, "border": True}

Coordinates are pixels of the scene. Items are drawn in list order (later on top), except that every
edge is drawn just before the first node, so edges always run under nodes; speech and
thought bubbles are drawn last, on top of everything, and placed clear of other items where possible.

  guy     {"guy": "frog", "x", "y", "size": 90, "pose", "face", "facing", "hold", "wear", "effects",
           "colored", "say": "text" | "think": "text", "bubble": "left" | "right" | "up", "bubble_w": 150}
          x, y = where the feet stand.
  prop    {"prop": "stopwatch", "x", "y", "size": 50, "rotate": 0}             x, y = centre
  node    {"node": "a", "x", "y", "as": "lilypad" | "house" | "stone" | "circle" | "box" | "cloud" | "seat",
           "label": "a", "color": "yellow", "tag": "L1", "r": 26}                x, y = centre
  edge    {"edge": ["a", "b"], "as": "line" | "bridge" | "road" | "rope" | "plank", "dashed", "highlight",
           "cut", "label", "color"}
  arrow   {"arrow": [[x, y], ...], "curve": 0.3, "dashed", "color", "label", "width": 3}
  trail   {"trail": [[x, y], ...], "color", "step": 15}                       footprints along a path
  ripple  {"ripple": [x, y], "radii": [30, 60, 90], "squash": 0.42}
  text    {"text": "L1", "x", "y", "size": 14, "style": "plain" | "sign" | "tag" | "big" | "board",
           "color", "width": max line width before wrapping, "post": sign post length}   x, y = centre
  row     {"row": ["5", "0"], "x", "y", "cell": 34, "label": "a", "highlight": [1], "as": "boxes" | "seats" |
           "plates", "index": False, "color": "yellow"}                     x, y = centre of the row

Colours: palette names yellow, pink, blue, teal, coral, lavender, gray, green, orange, red, or "#rrggbb".
spec "colored": False makes backdrop, nodes and characters white to colour in.
Solid colours only: no opacity, gradients, filters, masks or clip paths (the workbooks are printed).
"""
import html
import math
import random

import cast
from props import PROPS

INK = "#2b2b2b"
BINK = "#a89d92"
FONT = "'Comic Sans MS','Segoe Print',sans-serif"
PAPER = "#ffffff"

PALETTE = {
    "blue": ("#EAF3F9", "#A8C4D8", "#6F9DC0", "#2F5277"),
    "yellow": ("#FFF5D9", "#F5D38B", "#D6A53C", "#7D5B21"),
    "pink": ("#FDEDF4", "#F2B5CF", "#DB82A8", "#8A3B5E"),
    "lavender": ("#F1ECFF", "#C8B6FF", "#9A84E6", "#4F3F8F"),
    "teal": ("#E5F6F3", "#9DD9D2", "#4FB0A5", "#2B6B64"),
    "coral": ("#FDEAE5", "#F4B4A4", "#E07A62", "#9A4434"),
    "gray": ("#F4F0EA", "#DDD4C8", "#B3A796", "#6F655B"),
    "green": ("#EAF6E4", "#A9DC9A", "#6DB25B", "#36622C"),
    "orange": ("#FFF0DE", "#F9C68A", "#E8963E", "#86501A"),
    "red": ("#FDE7E7", "#F4A3A3", "#E05A5A", "#8A2A2A"),
}
WOOD = "#E3BC8A"
WOOD_DARK = "#B5835A"


def _hex(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def _mix(c, other, t):
    a, b = _hex(c), _hex(other)
    return "#" + "".join(f"{round(x + (y - x) * t):02X}" for x, y in zip(a, b))


def _pal(color, default="gray"):
    if not color:
        color = default
    if color in PALETTE:
        return PALETTE[color]
    if isinstance(color, str) and color.startswith("#") and len(color) == 7:
        return (_mix(color, "#ffffff", 0.75), color, _mix(color, "#000000", 0.2), _mix(color, "#000000", 0.55))
    return PALETTE[default]


def _f(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


_NARROW = set("il.,:;|!'1()[]{}tfjrI ")
_WIDE = set("mwMW%@")


def _cw(ch):
    if ch in _NARROW:
        return 0.36
    if ch in _WIDE:
        return 0.86
    if ch.isupper():
        return 0.66
    if ord(ch) > 0x2000:
        return 0.8
    return 0.56


def _tw(text, size=12, bold=False):
    return sum(_cw(c) for c in str(text)) * size * (1.08 if bold else 1.0)


def _wrap(text, width, size=12, bold=False):
    lines = []
    for para in str(text).split("\n"):
        cur = ""
        for w in para.split():
            trial = (cur + " " + w).strip()
            if cur and _tw(trial, size, bold) > width:
                lines.append(cur)
                cur = w
            else:
                cur = trial
        lines.append(cur)
    return lines or [""]


def _esc(s):
    return html.escape(str(s), quote=True)


def _text(x, y, s, size=12, anchor="middle", bold=False, fill=INK, extra=""):
    b = ' font-weight="bold"' if bold else ""
    return (f'<text x="{_f(x)}" y="{_f(y)}" font-size="{_f(size)}" text-anchor="{anchor}"{b} '
            f'fill="{fill}" stroke="none"{extra}>{_esc(s)}</text>')


def _lines(x, cy, lines, size, lh, bold=False, fill=INK, anchor="middle"):
    """Text lines centred vertically on cy."""
    top = cy - lh * len(lines) / 2
    return "".join(_text(x, top + lh * (i + 0.5) + size * 0.35, ln, size, anchor, bold, fill)
                   for i, ln in enumerate(lines))


def _path(pts):
    return "M" + " L".join(f"{_f(x)} {_f(y)}" for x, y in pts)


def _pill(x, y, s, size=11, fill="#FFF5D9", stroke=INK, sw=1.5, fg=INK):
    w = _tw(s, size, True) + 12
    h = size + 8
    return (f'<rect x="{_f(x - w / 2)}" y="{_f(y - h / 2)}" width="{_f(w)}" height="{_f(h)}" rx="{_f(h / 2)}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
            + _text(x, y + size * 0.36, s, size, bold=True, fill=fg))


def _blob(circles, fill, stroke=INK, sw=2, rects=()):
    """Union outline of circles (and rects) without masks: stroke pass, then a fill pass on top."""
    out = [f'<g fill="{fill}" stroke="{stroke}" stroke-width="{_f(sw)}">']
    out += [f'<circle cx="{_f(x)}" cy="{_f(y)}" r="{_f(r)}"/>' for x, y, r in circles]
    out += [f'<rect x="{_f(x)}" y="{_f(y)}" width="{_f(w)}" height="{_f(h)}" rx="{_f(rx)}"/>'
            for x, y, w, h, rx in rects]
    out.append(f'</g><g fill="{fill}" stroke="none">')
    k = sw / 2 + 0.2
    out += [f'<circle cx="{_f(x)}" cy="{_f(y)}" r="{_f(r - k)}"/>' for x, y, r in circles]
    out += [f'<rect x="{_f(x + k)}" y="{_f(y + k)}" width="{_f(w - 2 * k)}" height="{_f(h - 2 * k)}" '
            f'rx="{_f(max(0, rx - k))}"/>' for x, y, w, h, rx in rects]
    out.append("</g>")
    return "".join(out)


def _cloud(cx, cy, s, fill, stroke=BINK, sw=2):
    c = [(-17, 2, 9), (-6, -5, 12), (8, -6, 11), (18, 2, 8.5)]
    return _blob([(cx + x * s, cy + y * s, r * s) for x, y, r in c], fill, stroke, sw,
                 [(cx - 24 * s, cy - 1 * s, 48 * s, 12 * s, 6 * s)])


class _Ctx:
    def __init__(self, w, h, colored):
        self.w, self.h, self.colored = w, h, colored
        self.rng = random.Random(f"{w}x{h}")

    def c(self, fill):
        return fill if self.colored else PAPER


def _rect(x, y, w, h, fill, stroke=BINK, sw=2, rx=0, extra=""):
    r = f' rx="{_f(rx)}"' if rx else ""
    st = f'stroke="{stroke}" stroke-width="{_f(sw)}"' if stroke != "none" else 'stroke="none"'
    return (f'<rect x="{_f(x)}" y="{_f(y)}" width="{_f(w)}" height="{_f(h)}"{r} fill="{fill}" {st}{extra}/>')


def _p(d, fill="none", stroke=BINK, sw=2, extra=""):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{_f(sw)}"{extra}/>'


def _tree(x, base, s, cx):
    return (_rect(x - 4 * s, base - 30 * s, 8 * s, 30 * s, cx.c("#E2C29F"), rx=2 * s)
            + _blob([(x - 12 * s, base - 38 * s, 13 * s), (x + 11 * s, base - 40 * s, 13 * s),
                     (x, base - 54 * s, 16 * s)], cx.c("#D3EBC4"), BINK, 2))


def _bush(x, base, s, cx):
    return _blob([(x - 10 * s, base - 8 * s, 10 * s), (x + 8 * s, base - 9 * s, 11 * s), (x, base - 15 * s, 11 * s)],
                 cx.c("#D3EBC4"), BINK, 2, [(x - 20 * s, base - 9 * s, 39 * s, 9 * s, 3)])


def _tufts(cx, y0, y1, n, avoid=()):
    out = []
    for _ in range(n):
        x = cx.rng.uniform(12, cx.w - 12)
        y = cx.rng.uniform(y0, y1)
        out.append(_p(f"M{_f(x - 5)} {_f(y)} l2 -6 l2 5 l2 -7 l2 6 l2 -5", sw=1.6))
    return "".join(out)


def _sky(cx, gy, fill="#EEF6FB"):
    return _rect(0, 0, cx.w, gy, cx.c(fill), stroke="none")


def _ground(cx, gy, fill):
    return _rect(0, gy, cx.w, cx.h - gy, cx.c(fill), stroke="none") + _p(f"M0 {_f(gy)} H{_f(cx.w)}")


def _window(x, y, w, h, cx, sky="#E3F1FA"):
    return (_rect(x, y, w, h, cx.c(sky), rx=3) + _p(f"M{_f(x + w / 2)} {_f(y)} V{_f(y + h)} M{_f(x)} {_f(y + h / 2)} H{_f(x + w)}")
            + _rect(x - 4, y + h, w + 8, 5, cx.c("#F3E7D6"), rx=2))


def _house(x, base, w, h, wall, roof, cx, stroke=BINK, sw=2, door=True):
    rh = h * 0.55
    out = _rect(x - w / 2, base - h, w, h, cx.c(wall), stroke, sw)
    out += _p(f"M{_f(x - w / 2 - 5)} {_f(base - h)} L{_f(x)} {_f(base - h - rh)} L{_f(x + w / 2 + 5)} {_f(base - h)} Z",
              cx.c(roof), stroke, sw)
    if door:
        dw, dh = w * 0.26, h * 0.5
        out += _rect(x - dw / 2, base - dh, dw, dh, cx.c("#F3E2C7"), stroke, sw * 0.8, rx=2)
        ww = w * 0.2
        out += _rect(x - w / 2 + w * 0.1, base - h * 0.8, ww, ww, cx.c("#E3F1FA"), stroke, sw * 0.8)
        out += _rect(x + w / 2 - w * 0.1 - ww, base - h * 0.8, ww, ww, cx.c("#E3F1FA"), stroke, sw * 0.8)
    return out


def _bd_plain(cx):
    return _rect(0, 0, cx.w, cx.h, PAPER, stroke="none")


def _bd_park(cx):
    w, h = cx.w, cx.h
    gy = h * 0.6
    out = _sky(cx, gy)
    out += _p(f"M0 {_f(gy - 14)} Q{_f(w * 0.22)} {_f(gy - 44)} {_f(w * 0.45)} {_f(gy - 16)} "
              f"Q{_f(w * 0.7)} {_f(gy - 40)} {_f(w)} {_f(gy - 18)} V{_f(gy)} H0 Z", cx.c("#E4F2D8"))
    out += _ground(cx, gy, "#EDF6E3")
    out += _cloud(w * 0.16, h * 0.16, 0.8, cx.c("#ffffff")) + _cloud(w * 0.74, h * 0.1, 0.65, cx.c("#ffffff"))
    out += _tree(w - 34, gy + 4, 1.0, cx) + _bush(30, gy + 6, 0.9, cx)
    out += _tufts(cx, gy + 14, h - 8, 7)
    return out


def _bd_pond(cx):
    w, h = cx.w, cx.h
    gy = h * 0.34
    out = _sky(cx, gy)
    out += _cloud(w * 0.82, h * 0.12, 0.6, cx.c("#ffffff"))
    out += _rect(0, gy, w, h - gy, cx.c("#EDF6E3"), stroke="none")
    out += _p(f"M0 {_f(gy)} H{_f(w)}")
    shore = gy + 14
    out += _p(f"M-5 {_f(h + 5)} L-5 {_f(shore + 8)} Q{_f(w * 0.25)} {_f(shore - 4)} {_f(w * 0.5)} {_f(shore)} "
              f"Q{_f(w * 0.78)} {_f(shore + 4)} {_f(w + 5)} {_f(shore - 2)} V{_f(h + 5)} Z", cx.c("#E1F0F9"))
    for _ in range(7):
        x, y = cx.rng.uniform(30, w - 30), cx.rng.uniform(shore + 22, h - 10)
        out += _p(f"M{_f(x)} {_f(y)} q5 -4 10 0 q5 4 10 0", stroke="#B4D3E6", sw=1.8)
    for bx, flip in ((14, 1), (w - 14, -1)):
        for k, (dx, hh) in enumerate(((0, 52), (9 * flip, 40), (-7 * flip, 34))):
            x0 = bx + dx
            out += _p(f"M{_f(x0)} {_f(shore + 22)} Q{_f(x0 + 3 * flip)} {_f(shore - hh / 2)} {_f(x0 + 2 * flip)} {_f(shore - hh + 10)}",
                      stroke="#9CBF8A", sw=2)
            out += _rect(x0 + 2 * flip - 3.5, shore - hh + 1, 7, 14, cx.c("#D9B58E"), rx=3.5)
    return out


def _bd_road(cx):
    w, h = cx.w, cx.h
    gy = h * 0.5
    out = _sky(cx, gy) + _ground(cx, gy, "#EDF6E3")
    out += _cloud(w * 0.2, h * 0.14, 0.7, cx.c("#fff")) + _cloud(w * 0.7, h * 0.2, 0.55, cx.c("#fff"))
    out += _tree(w * 0.86, gy + 2, 0.8, cx) + _bush(w * 0.1, gy + 4, 0.7, cx)
    r0, r1 = h * 0.62, h * 0.9
    out += _rect(-2, r0, w + 4, r1 - r0, cx.c("#ECE9E4"))
    mid = (r0 + r1) / 2
    for x in range(10, int(w), 46):
        out += _rect(x, mid - 2.5, 24, 5, cx.c("#FFF3C4"), sw=1.4, rx=2)
    return out


def _bd_town(cx):
    w, h = cx.w, cx.h
    gy = h * 0.58
    out = _sky(cx, gy) + _cloud(w * 0.12, h * 0.12, 0.6, cx.c("#fff")) + _cloud(w * 0.62, h * 0.08, 0.5, cx.c("#fff"))
    out += _p(f"M0 {_f(gy - 10)} Q{_f(w * 0.3)} {_f(gy - 36)} {_f(w * 0.6)} {_f(gy - 12)} T{_f(w)} {_f(gy - 14)} V{_f(gy)} H0 Z",
              cx.c("#E4F2D8"))
    walls = ["#FFF5D9", "#FDEDF4", "#EAF3F9", "#E5F6F3", "#F1ECFF"]
    roofs = ["#F4B4A4", "#C8B6FF", "#F5D38B", "#A8C4D8", "#F2B5CF"]
    n = max(3, int(w // 130))
    for i in range(n):
        x = w * (i + 0.5) / n + cx.rng.uniform(-14, 14)
        out += _house(x, gy, 34, 28, walls[i % 5], roofs[i % 5], cx, sw=1.6)
    out += _ground(cx, gy, "#EDF6E3")
    out += _tufts(cx, gy + 16, h - 6, 6)
    return out


def _bd_street(cx):
    w, h = cx.w, cx.h
    gy = h * 0.56
    out = _sky(cx, gy)
    walls = ["#FBEFE4", "#EEF3F8", "#F5EEF8", "#EEF6EC"]
    awn = ["#F4B4A4", "#A8C4D8", "#C8B6FF", "#A9DC9A"]
    x, i = -10, 0
    while x < w:
        bw = 100 + (i * 37) % 40
        top = h * (0.1 + 0.09 * ((i * 5) % 3))
        out += _rect(x, top, bw, gy - top, cx.c(walls[i % 4]))
        for r in range(int((gy - top - 40) // 30)):
            for c in range(2):
                out += _rect(x + 16 + c * (bw - 52), top + 12 + r * 30, 20, 16, cx.c("#E3F1FA"), sw=1.6, rx=2)
        aw = bw - 30
        out += _p(f"M{_f(x + 15)} {_f(gy - 34)} H{_f(x + 15 + aw)} L{_f(x + 19 + aw)} {_f(gy - 24)} H{_f(x + 11)} Z",
                  cx.c(awn[i % 4]))
        x += bw
        i += 1
    s0, s1 = gy, h * 0.8
    out += _rect(-2, s0, w + 4, s1 - s0, cx.c("#F4F0EA"))
    for xx in range(30, int(w), 60):
        out += _p(f"M{xx} {_f(s0)} L{xx - 8} {_f(s1)}", stroke="#D4CBC0", sw=1.4)
    out += _rect(-2, s1, w + 4, 6, cx.c("#E2DCD3"))
    out += _rect(-2, s1 + 6, w + 4, h - s1, cx.c("#ECE9E4"))
    for xx in range(14, int(w), 50):
        out += _rect(xx, (s1 + h) / 2 + 2, 22, 4, cx.c("#ffffff"), sw=1.2, rx=2)
    lx = w * 0.93
    out += _p(f"M{_f(lx)} {_f(s1 - 4)} V{_f(h * 0.16)} q0 -10 -12 -10", sw=3)
    out += _p(f"M{_f(lx - 22)} {_f(h * 0.06 + 8)} h20 l-4 8 h-12 Z", cx.c("#FFF3C4"))
    return out


def _bd_classroom(cx):
    w, h = cx.w, cx.h
    gy = h * 0.7
    out = _rect(0, 0, w, gy, cx.c("#FBF5EA"), stroke="none")
    out += _rect(-2, gy - 18, w + 4, 18, cx.c("#F1E5D2"))
    out += _ground(cx, gy, "#F3E6D0")
    for k in range(1, 4):
        y = gy + (h - gy) * k / 4
        out += _p(f"M0 {_f(y)} H{_f(w)}", stroke="#DCCBB2", sw=1.4)
    out += _window(w * 0.07, h * 0.12, 64, 54, cx)
    ccx, ccy = w - 40, h * 0.17
    out += f'<circle cx="{_f(ccx)}" cy="{_f(ccy)}" r="15" fill="{cx.c("#fff")}" stroke="{BINK}" stroke-width="2"/>'
    out += _p(f"M{_f(ccx)} {_f(ccy)} V{_f(ccy - 9)} M{_f(ccx)} {_f(ccy)} H{_f(ccx + 6)}", sw=2)
    for i, col in enumerate(("#F5D38B", "#F2B5CF", "#A8C4D8", "#A9DC9A")):
        x = w * 0.28 + i * 22
        out += _p(f"M{_f(x)} 0 V8 l9 9 l9 -9 V0", cx.c(col), sw=1.4)
    return out


def _bd_hospital(cx):
    w, h = cx.w, cx.h
    gy = h * 0.7
    out = _rect(0, 0, w, gy, cx.c("#EEF7F4"), stroke="none")
    out += _rect(-2, gy * 0.55, w + 4, 8, cx.c("#CFEAE4"))
    out += _ground(cx, gy, "#EEF1F3")
    for xx in range(0, int(w) + 40, 40):
        out += _p(f"M{xx} {_f(gy)} L{xx - 20} {_f(h)}", stroke="#D3DAE0", sw=1.3)
    out += _p(f"M0 {_f((gy + h) / 2)} H{_f(w)}", stroke="#D3DAE0", sw=1.3)
    out += _window(w * 0.08, h * 0.1, 60, 50, cx)
    rx, ry = w * 0.5, h * 0.2
    out += f'<circle cx="{_f(rx)}" cy="{_f(ry)}" r="17" fill="{cx.c("#fff")}" stroke="{BINK}" stroke-width="2"/>'
    out += _p(f"M{_f(rx - 4)} {_f(ry - 11)} h8 v7 h7 v8 h-7 v7 h-8 v-7 h-7 v-8 h7 Z", cx.c("#F4A3A3"), sw=1.5)
    px = w - 30
    out += _p(f"M{_f(px)} {_f(gy + 6)} V{_f(h * 0.12)} M{_f(px - 12)} {_f(h * 0.12)} H{_f(px + 8)} "
              f"M{_f(px - 12)} {_f(gy + 6)} H{_f(px + 12)}", sw=2.2)
    out += _rect(px - 18, h * 0.12 + 2, 12, 18, cx.c("#E3F1FA"), rx=4)
    return out


def _bd_ambulance_bay(cx):
    w, h = cx.w, cx.h
    gy = h * 0.62
    out = _sky(cx, gy)
    out += _rect(-2, h * 0.12, w + 4, gy - h * 0.12, cx.c("#F6F1EA"))
    out += _rect(-2, h * 0.12, w + 4, 12, cx.c("#F4A3A3"))
    dw = min(220, w * 0.45)
    dx = w * 0.56
    out += _rect(dx, h * 0.3, dw, gy - h * 0.3, cx.c("#ECE9E4"))
    for k in range(1, 6):
        y = h * 0.3 + (gy - h * 0.3) * k / 6
        out += _p(f"M{_f(dx)} {_f(y)} H{_f(dx + dw)}", stroke="#CFC8BF", sw=1.4)
    sx, sy = w * 0.22, h * 0.32
    out += _rect(sx - 46, sy - 16, 92, 32, cx.c("#fff"), rx=6)
    out += _p(f"M{_f(sx - 4)} {_f(sy - 10)} h8 v6 h6 v8 h-6 v6 h-8 v-6 h-6 v-8 h6 Z", cx.c("#F4A3A3"), sw=1.5)
    out += _ground(cx, gy, "#EEEBE6")
    for k in range(5):
        x = dx + 10 + k * dw / 5
        out += _p(f"M{_f(x)} {_f(gy + 6)} l18 {_f(h - gy - 14)}", stroke="#E9CF7E", sw=4)
    return out


def _bd_kitchen(cx):
    w, h = cx.w, cx.h
    gy = h * 0.68
    out = _rect(0, 0, w, gy, cx.c("#FFF8E8"), stroke="none")
    out += _rect(-2, -2, w + 4, h * 0.2, cx.c("#E9F2E4"))
    for x in range(0, int(w), 70):
        out += _p(f"M{x} -2 V{_f(h * 0.2 - 2)}", sw=1.6)
        out += f'<circle cx="{x + 35}" cy="{_f(h * 0.2 - 10)}" r="2.5" fill="{cx.c("#fff")}" stroke="{BINK}" stroke-width="1.5"/>'
    ty = gy - h * 0.2
    for x in range(0, int(w) + 20, 20):
        out += _p(f"M{x} {_f(ty)} V{_f(gy - 22)}", stroke="#E6DCC8", sw=1.2)
    for y in range(int(ty), int(gy - 22), 20):
        out += _p(f"M0 {y} H{_f(w)}", stroke="#E6DCC8", sw=1.2)
    out += _rect(-2, gy - 22, w + 4, 22, cx.c("#F3E2C7"))
    out += _ground(cx, gy, "#F6EEE2")
    out += _rect(w * 0.7, ty - 4, 54, 18, cx.c("#fff"), rx=3)
    out += f'<circle cx="{_f(w * 0.7 + 14)}" cy="{_f(ty + 5)}" r="3.5" fill="{cx.c("#F4B4A4")}" stroke="{BINK}" stroke-width="1.5"/>'
    return out


def _bd_lab(cx):
    w, h = cx.w, cx.h
    gy = h * 0.68
    out = _rect(0, 0, w, gy, cx.c("#F1F3FB"), stroke="none")
    sy = h * 0.27
    out += _rect(w * 0.55, sy, w * 0.4, 6, cx.c(WOOD))
    cols = ["#C8B6FF", "#9DD9D2", "#F5D38B", "#F2B5CF"]
    for i in range(4):
        x = w * 0.58 + i * w * 0.09
        out += _p(f"M{_f(x - 5)} {_f(sy - 22)} v8 l-7 14 h24 l-7 -14 v-8 Z", cx.c("#fff"), sw=1.6)
        out += _p(f"M{_f(x - 9)} {_f(sy - 6)} h22 l2 6 h-26 Z", cx.c(cols[i]), sw=1.2)
    out += _window(w * 0.08, h * 0.1, 56, 48, cx)
    out += _rect(-2, gy - 20, w + 4, 20, cx.c("#E6E9F2"))
    out += _ground(cx, gy, "#EEEFF3")
    return out


def _star(x, y, r, fill, sw=1.5):
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        rr = r if k % 2 == 0 else r * 0.45
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    return _p(_path(pts) + " Z", fill, sw=sw)


def _bd_space(cx):
    w, h = cx.w, cx.h
    gy = h * 0.76
    out = _rect(0, 0, w, h, cx.c("#F1EEFA"), stroke="none")
    n = max(8, int(w // 50))
    for i in range(n):
        x = w * (i + 0.5) / n + cx.rng.uniform(-12, 12)
        y = cx.rng.uniform(10, gy - 24)
        if x > w * 0.72 or x < w * 0.17 and y < h * 0.35:
            y = cx.rng.uniform(h * 0.42, gy - 20)
        out += _star(x, y, cx.rng.uniform(3, 5.5), cx.c("#FFF1B8"))
    px, py = w * 0.84, h * 0.22
    ring = cx.c("#FFE3A3")
    out += f'<ellipse cx="{_f(px)}" cy="{_f(py)}" rx="34" ry="9" transform="rotate(-12 {_f(px)} {_f(py)})" fill="{ring}" stroke="{BINK}" stroke-width="2"/>'
    out += f'<circle cx="{_f(px)}" cy="{_f(py)}" r="19" fill="{cx.c("#F8D7E5")}" stroke="{BINK}" stroke-width="2"/>'
    out += _p(f"M{_f(px - 33.3)} {_f(py + 7.1)} A34 9 -12 0 0 {_f(px + 33.3)} {_f(py - 7.1)}", stroke=BINK, sw=2)
    mx, my = w * 0.1, h * 0.2
    out += f'<circle cx="{_f(mx)}" cy="{_f(my)}" r="14" fill="{cx.c("#FFF6D5")}" stroke="{BINK}" stroke-width="2"/>'
    out += f'<circle cx="{_f(mx - 4)}" cy="{_f(my - 3)}" r="3" fill="none" stroke="{BINK}" stroke-width="1.5"/>'
    out += _p(f"M-5 {_f(gy + 6)} Q{_f(w * 0.3)} {_f(gy - 10)} {_f(w * 0.6)} {_f(gy + 2)} T{_f(w + 5)} {_f(gy - 4)} "
              f"V{_f(h + 5)} H-5 Z", cx.c("#ECE8F2"))
    for x, y, r in ((w * 0.15, h * 0.88, 14), (w * 0.52, h * 0.93, 10), (w * 0.8, h * 0.87, 12)):
        out += f'<ellipse cx="{_f(x)}" cy="{_f(y)}" rx="{r}" ry="{r * 0.35:.1f}" fill="{cx.c("#DDD6E8")}" stroke="{BINK}" stroke-width="1.6"/>'
    return out


def _bd_stage(cx):
    w, h = cx.w, cx.h
    gy = h * 0.72
    out = _rect(0, 0, w, gy, cx.c("#FBF1EC"), stroke="none")
    out += _ground(cx, gy, "#F5E6CD")
    for k in range(1, 3):
        y = gy + (h - gy) * k / 3
        out += _p(f"M0 {_f(y)} H{_f(w)}", stroke="#DFCBA9", sw=1.3)
    out += f'<ellipse cx="{_f(w / 2)}" cy="{_f(gy + (h - gy) * 0.5)}" rx="{_f(w * 0.24)}" ry="{_f((h - gy) * 0.36)}" fill="{cx.c("#FFF6D5")}" stroke="#E9D9A6" stroke-width="1.6"/>'
    cw = w * 0.1
    for side in (0, 1):
        if side == 0:
            d = (f"M-2 -2 H{_f(cw)} C{_f(cw * 0.7)} {_f(gy * 0.5)} {_f(cw * 0.9)} {_f(gy * 0.8)} "
                 f"{_f(cw * 1.1)} {_f(gy + 4)} H-2 Z")
        else:
            d = (f"M{_f(w + 2)} -2 H{_f(w - cw)} C{_f(w - cw * 0.7)} {_f(gy * 0.5)} {_f(w - cw * 0.9)} {_f(gy * 0.8)} "
                 f"{_f(w - cw * 1.1)} {_f(gy + 4)} H{_f(w + 2)} Z")
        out += _p(d, cx.c("#F6C9C9"))
        for k in (0.35, 0.7):
            xx = cw * k if side == 0 else w - cw * k
            dx = cw * 0.2 if side == 0 else -cw * 0.2
            out += _p(f"M{_f(xx)} 4 Q{_f(xx + dx / 4)} {_f(gy * 0.5)} {_f(xx + dx)} {_f(gy)}", stroke="#E3A9A9", sw=1.6)
    n = max(6, int(w // 40))
    sc = " ".join(f"Q{_f(w * (i + 0.5) / n)} 30 {_f(w * (i + 1) / n)} 16" for i in range(n))
    out += _p(f"M0 16 {sc} V-2 H0 Z", cx.c("#F6C9C9"))
    return out


def _bd_cave(cx):
    w, h = cx.w, cx.h
    gy = h * 0.76
    out = _rect(0, 0, w, h, cx.c("#DDD3C7"), stroke="none")
    top = h * 0.14
    d = (f"M{_f(w * 0.03)} {_f(h + 4)} C{_f(w * 0.0)} {_f(h * 0.4)} {_f(w * 0.08)} {_f(top)} {_f(w * 0.3)} {_f(top)} "
         f"H{_f(w * 0.7)} C{_f(w * 0.92)} {_f(top)} {_f(w)} {_f(h * 0.4)} {_f(w * 0.97)} {_f(h + 4)} Z")
    out += _p(d, cx.c("#F3EFE9"))
    n = max(3, int(w // 110))
    for i in range(n):
        x = w * (0.22 + 0.56 * (i + 0.5) / n) + cx.rng.uniform(-12, 12)
        L = cx.rng.uniform(14, 26)
        out += _p(f"M{_f(x - 8)} {_f(top)} Q{_f(x - 2)} {_f(top + L * 0.6)} {_f(x)} {_f(top + L)} "
                  f"Q{_f(x + 2)} {_f(top + L * 0.6)} {_f(x + 8)} {_f(top)} Z", cx.c("#DDD3C7"))
    out += _p(f"M-4 {_f(gy + 4)} Q{_f(w * 0.3)} {_f(gy - 6)} {_f(w * 0.5)} {_f(gy)} T{_f(w + 4)} {_f(gy - 2)} "
              f"V{_f(h + 4)} H-4 Z", cx.c("#E8E1D7"))
    for x, y in ((w * 0.1, h * 0.95), (w * 0.9, h * 0.93), (w * 0.62, h * 0.97)):
        out += f'<ellipse cx="{_f(x)}" cy="{_f(y)}" rx="6" ry="3.5" fill="{cx.c("#D3C8BA")}" stroke="{BINK}" stroke-width="1.5"/>'
    for x, y in ((w * 0.07, h * 0.3), (w * 0.94, h * 0.45)):
        out += _p(f"M{_f(x - 5)} {_f(y)} l4 -3 l5 2", stroke="#C4B8AA", sw=1.5)
    return out


def _bd_office(cx):
    w, h = cx.w, cx.h
    gy = h * 0.7
    out = _rect(0, 0, w, gy, cx.c("#F3F4F7"), stroke="none")
    out += _ground(cx, gy, "#ECE8F1")
    wx, wy, ww, wh = w * 0.06, h * 0.1, 80, 60
    out += _rect(wx, wy, ww, wh, cx.c("#E3F1FA"), rx=3)
    for k in range(1, 7):
        out += _p(f"M{_f(wx)} {_f(wy + wh * k / 7)} H{_f(wx + ww)}", stroke="#C9D3DD", sw=1.6)
    out += _rect(w * 0.45, h * 0.12, 46, 36, cx.c("#FFF5D9"), rx=2)
    out += _p(f"M{_f(w * 0.45 + 6)} {_f(h * 0.12 + 30)} l10 -12 l8 8 l8 -14 l8 18", stroke="#C9B8A3", sw=1.6)
    px = w - 30
    out += _p(f"M{_f(px - 11)} {_f(gy - 22)} h22 l-3 22 h-16 Z", cx.c("#F3D2B8"))
    out += _blob([(px - 8, gy - 30, 8), (px + 8, gy - 32, 8), (px, gy - 42, 9)], cx.c("#D3EBC4"), BINK, 2)
    return out


BACKDROPS = {
    "plain": _bd_plain, "classroom": _bd_classroom, "park": _bd_park, "pond": _bd_pond, "road": _bd_road,
    "town": _bd_town, "hospital": _bd_hospital, "ambulance_bay": _bd_ambulance_bay, "kitchen": _bd_kitchen,
    "lab": _bd_lab, "space": _bd_space, "stage": _bd_stage, "cave": _bd_cave, "office": _bd_office,
    "street": _bd_street,
}


def _node_dims(n):
    shape = n.get("as", "circle")
    r = n.get("r", 26)
    if shape == "lilypad":
        return r * 1.35, r * 0.6
    if shape == "house":
        return r * 0.9, r * 1.1
    if shape == "stone":
        return r * 1.15, r * 0.75
    if shape == "cloud":
        return r * 1.3, r * 0.85
    if shape == "seat":
        return r * 0.8, r * 1.0
    if shape == "box":
        return r * 0.95, r * 0.95
    return r, r


def _boundary(n, ux, uy):
    """Distance from node centre to its outline along unit direction (ux, uy)."""
    hw, hh = _node_dims(n)
    if n.get("as") in ("box", "house", "seat"):
        tx = hw / abs(ux) if abs(ux) > 1e-9 else 1e9
        ty = hh / abs(uy) if abs(uy) > 1e-9 else 1e9
        return min(tx, ty)
    return 1 / math.sqrt((ux / hw) ** 2 + (uy / hh) ** 2)


def _draw_node(n, cx):
    shape = n.get("as", "circle")
    x, y, r = n["x"], n["y"], n.get("r", 26)
    col = n.get("color")
    hw, hh = _node_dims(n)
    out = []
    label = n.get("label", "")
    ly = y + 5
    lsize = n.get("size", 15)
    if shape == "lilypad":
        fill = cx.c(_pal(col)[1] if col else "#A9DC9A")
        a0 = math.radians(-60)
        nx1, ny1 = x + hw * math.cos(a0), y + hh * math.sin(a0)
        nx2, ny2 = x + hw * math.cos(a0 - 0.45), y + hh * math.sin(a0 - 0.45)
        out.append(f'<ellipse cx="{_f(x)}" cy="{_f(y + 3)}" rx="{_f(hw + 5)}" ry="{_f(hh + 3)}" fill="{cx.c("#CDE4F2")}" stroke="none"/>')
        out.append(f'<path d="M{_f(x)} {_f(y)} L{_f(nx1)} {_f(ny1)} A{_f(hw)} {_f(hh)} 0 1 1 {_f(nx2)} {_f(ny2)} Z" '
                   f'fill="{fill}" stroke="{INK}" stroke-width="2.4"/>')
        for a in (160, 215, 15):
            ar = math.radians(a)
            out.append(_p(f"M{_f(x)} {_f(y)} L{_f(x + hw * 0.62 * math.cos(ar))} {_f(y + hh * 0.62 * math.sin(ar))}",
                          stroke=_mix(_pal(col)[2] if col else "#6DB25B", "#ffffff", 0.2) if cx.colored else BINK, sw=1.5))
        ly = y + hh * 0.55
        if label:
            out.append(_text(x, ly, label, lsize, bold=True, fill=INK,
                             extra=f' paint-order="stroke" stroke="{fill}" stroke-width="4"'))
        label = ""
    elif shape == "house":
        wall = cx.c(_pal(col)[1] if col else "#FFF5D9")
        roof = cx.c(_pal(col)[2] if col else "#F4B4A4")
        bw, bh = hw * 2, hh * 1.15
        base = y + hh
        rt = y - hh
        out.append(_rect(x - bw / 2, base - bh, bw, bh, wall, INK, 2.4))
        out.append(_p(f"M{_f(x - bw / 2 - 6)} {_f(base - bh)} L{_f(x)} {_f(rt)} L{_f(x + bw / 2 + 6)} {_f(base - bh)} Z",
                      roof, INK, 2.4))
        dw, dh = bw * 0.3, bh * 0.5
        out.append(_rect(x - dw / 2, base - dh, dw, dh, cx.c("#E3BC8A"), INK, 2, rx=2))
        out.append(f'<circle cx="{_f(x + dw * 0.25)}" cy="{_f(base - dh / 2)}" r="1.5" fill="{INK}" stroke="none"/>')
        gy = (base - bh + rt) / 2 + (base - bh - rt) * 0.12
        if label:
            rr = max(9, _tw(label, lsize - 2, True) / 2 + 4)
            out.append(f'<circle cx="{_f(x)}" cy="{_f(gy)}" r="{_f(rr)}" fill="{cx.c("#ffffff")}" stroke="{INK}" stroke-width="2"/>')
            out.append(_text(x, gy + (lsize - 2) * 0.36, label, lsize - 2, bold=True))
        label = ""
    elif shape == "stone":
        fill = cx.c(_pal(col)[1] if col else "#DDD4C8")
        pts = []
        for k in range(12):
            a = 2 * math.pi * k / 12
            j = 1 + 0.07 * math.sin(k * 2.3 + x)
            pts.append((x + hw * j * math.cos(a), y + hh * j * math.sin(a)))
        d = f"M{_f(pts[0][0])} {_f(pts[0][1])} "
        for i in range(12):
            p1 = pts[(i + 1) % 12]
            mid = ((pts[i][0] + p1[0]) / 2, (pts[i][1] + p1[1]) / 2)
            d += f"Q{_f(pts[i][0])} {_f(pts[i][1])} {_f(mid[0])} {_f(mid[1])} " if i else f"M{_f(mid[0])} {_f(mid[1])} "
        d += f"Q{_f(pts[0][0])} {_f(pts[0][1])} {_f((pts[0][0] + pts[1][0]) / 2)} {_f((pts[0][1] + pts[1][1]) / 2)} Z"
        out.append(_p(d, fill, INK, 2.4))
        out.append(_p(f"M{_f(x - hw * 0.55)} {_f(y - hh * 0.3)} q{_f(hw * 0.2)} {_f(-hh * 0.35)} {_f(hw * 0.45)} {_f(-hh * 0.4)}",
                      stroke=cx.c("#ffffff") if cx.colored else BINK, sw=2.2))
    elif shape == "cloud":
        fill = cx.c(_pal(col)[1] if col else "#EAF3F9")
        s = r / 20
        out.append(_cloud(x, y + 3 * s, s * 1.08, fill, INK, 2.4))
        ly = y + 7 * s
    elif shape == "seat":
        fill = cx.c(_pal(col)[1] if col else "#A8C4D8")
        out.append(_seat(x, y - hh, hw * 2, hh * 2, fill, label, lsize, cx))
        label = ""
    elif shape == "box":
        fill = cx.c(_pal(col)[1] if col else "#ffffff")
        out.append(_rect(x - hw, y - hh, hw * 2, hh * 2, fill, INK, 2.4, rx=6))
    else:
        fill = cx.c(_pal(col)[1] if col else "#ffffff")
        out.append(f'<circle cx="{_f(x)}" cy="{_f(y)}" r="{_f(r)}" fill="{fill}" stroke="{INK}" stroke-width="2.4"/>')
    if label:
        out.append(_text(x, ly, label, lsize, bold=True))
    if n.get("tag"):
        t = str(n["tag"])
        tw = _tw(t, 10.5, True) + 12
        out.append(_pill(x + hw - tw / 2 + 8, y - hh - 4, t, 10.5, fill=cx.c("#FFF5D9")))
    return "".join(out)


def _seat(x, top, w, h, fill, label, lsize, cx):
    """A chair seen from the front, top-centre at (x, top), w wide, h tall."""
    bw, bh = w * 0.8, h * 0.52
    out = _p(f"M{_f(x - w * 0.36)} {_f(top + h * 0.7)} V{_f(top + h)} M{_f(x + w * 0.36)} {_f(top + h * 0.7)} V{_f(top + h)}",
             stroke=INK, sw=2.4)
    out += _rect(x - bw / 2, top, bw, bh, fill, INK, 2.4, rx=min(8, bw * 0.25))
    out += _rect(x - w / 2, top + bh, w, h * 0.2, _mix(fill, "#000000", 0.08) if fill != PAPER else PAPER, INK, 2.4, rx=4)
    if label:
        out += _text(x, top + bh / 2 + lsize * 0.36, label, lsize, bold=True)
    return out


def _bez_point(p0, c, p1, t):
    return ((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * c[0] + t * t * p1[0],
            (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * c[1] + t * t * p1[1])


def _sample(p0, c, p1, step=4):
    L = math.dist(p0, c) + math.dist(c, p1)
    n = max(2, int(L / step))
    return [_bez_point(p0, c, p1, i / n) for i in range(n + 1)]


def _offset(pts, d):
    out = []
    for i, (x, y) in enumerate(pts):
        a = pts[max(0, i - 1)]
        b = pts[min(len(pts) - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy) or 1
        out.append((x - dy / L * d, y + dx / L * d))
    return out


def _arclen(pts):
    acc = [0.0]
    for a, b in zip(pts, pts[1:]):
        acc.append(acc[-1] + math.dist(a, b))
    return acc


def _at(pts, acc, s):
    """Point and unit tangent at arc length s."""
    s = max(0, min(acc[-1], s))
    for i in range(1, len(acc)):
        if acc[i] >= s:
            seg = acc[i] - acc[i - 1] or 1
            t = (s - acc[i - 1]) / seg
            a, b = pts[i - 1], pts[i]
            L = math.dist(a, b) or 1
            return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t), ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
    a, b = pts[-2], pts[-1]
    L = math.dist(a, b) or 1
    return b, ((b[0] - a[0]) / L, (b[1] - a[1]) / L)


def _sub(pts, acc, s0, s1):
    s0, s1 = max(0, s0), min(acc[-1], s1)
    out = [_at(pts, acc, s0)[0]]
    out += [p for p, s in zip(pts, acc) if s0 < s < s1]
    out.append(_at(pts, acc, s1)[0])
    return out


def _jag(p, t, half, depth=4, n=4):
    """Zigzag across a band end at point p, band direction t, half-width half."""
    nx, ny = -t[1], t[0]
    pts = []
    for k in range(n + 1):
        u = -half + 2 * half * k / n
        o = depth if k % 2 else -depth / 2
        pts.append((p[0] + nx * u + t[0] * o, p[1] + ny * u + t[1] * o))
    return pts


def _droop(sp, sacc, at_end, amount):
    """Bend one end of a broken piece downwards (screen y), as if it hangs from the other end."""
    total = sacc[-1] or 1
    out = []
    for (x, y), s in zip(sp, sacc):
        u = s / total if at_end else 1 - s / total
        out.append((x, y + amount * u * u))
    return out


def _draw_edge(e, nodes, cx):
    a, b = e["edge"]
    if a not in nodes or b not in nodes:
        return ""
    na, nb = nodes[a], nodes[b]
    style = e.get("as", "line")
    ax, ay, bx, by = na["x"], na["y"], nb["x"], nb["y"]
    L = math.hypot(bx - ax, by - ay) or 1
    ux, uy = (bx - ax) / L, (by - ay) / L
    side = style == "bridge" and abs(uy) < 0.45
    sink = {"line": -3, "bridge": 8, "road": 8, "rope": 2, "plank": 7}.get(style, 0)
    da = _boundary(na, ux, uy) - sink
    db = _boundary(nb, -ux, -uy) - sink
    p0 = (ax + ux * da, ay + uy * da)
    p1 = (bx - ux * db, by - uy * db)
    mid = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
    seg = math.dist(p0, p1)
    sag = e.get("sag", 0.1 if style == "rope" else 0.0)
    c = (mid[0], mid[1] + sag * seg)
    pts = _sample(p0, c, p1)
    acc = _arclen(pts)
    total = acc[-1]
    width = {"line": 3, "bridge": 22, "road": 20, "rope": 5, "plank": 12}.get(style, 3)
    if side:
        width = 10
    cut = e.get("cut")
    gap = 0 if not cut else (10 if style in ("line", "rope") else 26)
    parts = [(0, total)] if not cut else [(0, total / 2 - gap / 2), (total / 2 + gap / 2, total)]
    dashed = e.get("dashed")
    out = []
    if e.get("highlight"):
        hc = cx.c(_pal(e.get("hcolor", "yellow"))[1])
        hp = _offset(pts, -9 * (1 if ux >= 0 else -1)) if side else pts
        out.append(_p(_path(hp), stroke=hc, sw=width + 12 + (18 if side else 0), extra=' stroke-linecap="round"'))
    for k, (s0, s1) in enumerate(parts):
        sp = _sub(pts, acc, s0, s1)
        sacc = _arclen(sp)
        if cut and style in ("bridge", "plank") and side or (cut and style == "plank" and abs(uy) < 0.45):
            sp = _droop(sp, sacc, k == 0, min(16, sacc[-1] * 0.18))
            sacc = _arclen(sp)
        if side:
            out.append(_side_bridge(sp, sacc, dashed, cx, k, cut, 1 if ux >= 0 else -1))
        else:
            out.append(_band(style, sp, sacc, width, dashed, e, cx, k, cut))
    if cut:
        out.append(_cut_mark(style, pts, acc, total / 2, gap, width, cx, side))
    if e.get("label"):
        (mx, my), (tx, ty) = _at(pts, acc, total * (0.28 if cut else 0.5))
        nx, ny = -ty, tx
        if ny > 0:
            nx, ny = -nx, -ny
        off = width / 2 + 13 + (24 if side else 0)
        out.append(_pill(mx + nx * off, max(12, my + ny * off), e["label"], 11, fill=cx.c("#ffffff")))
    return "".join(out)


def _side_bridge(sp, sacc, dashed, cx, k, cut, sgn):
    """A little wooden footbridge seen from the side: deck, posts and a top rail."""
    total = sacc[-1]
    up = -sgn
    dash = ' stroke-dasharray="7 6"' if dashed else ""
    wood = cx.c(WOOD if not dashed else "#F3E2C7")
    dark = cx.c(WOOD_DARK if not dashed else "#D9BFA1")
    out = []
    rail = _offset(sp, up * 20)
    n = max(1, round(total / 24))
    posts = [i * total / n for i in range(n + 1)]
    if cut:
        posts = [p for p in posts if (p < total - 8 if k == 0 else p > 8)]
        posts.append(total - 4 if k == 0 else 4)
    for s in posts:
        (x, y), (tx, ty) = _at(sp, sacc, s)
        nx, ny = -ty * up, tx * up
        out.append(_p(f"M{_f(x)} {_f(y)} L{_f(x + nx * 20)} {_f(y + ny * 20)}", stroke=INK, sw=6, extra=dash))
        out.append(_p(f"M{_f(x)} {_f(y)} L{_f(x + nx * 20)} {_f(y + ny * 20)}", stroke=dark, sw=3.2))
    rail_end = _sub(rail, _arclen(rail), 0, total) if not cut else rail
    out.append(_p(_path(rail_end), stroke=INK, sw=6, extra=dash))
    out.append(_p(_path(rail_end), stroke=dark, sw=3.2))
    top = _offset(sp, up * 5)
    bot = _offset(sp, -up * 5)
    out.append(_p(_path(top + bot[::-1]) + " Z", wood, INK, 2.2, extra=dash))
    s = 9
    while s < total - 4:
        (x, y), (tx, ty) = _at(sp, sacc, s)
        nx, ny = -ty, tx
        out.append(_p(f"M{_f(x - nx * 4)} {_f(y - ny * 4)} L{_f(x + nx * 4)} {_f(y + ny * 4)}", stroke=dark if cx.colored else BINK, sw=1.3))
        s += 9
    if not cut:
        for s in (0, total):
            (x, y), _ = _at(sp, sacc, s)
            out.append(f'<circle cx="{_f(x)}" cy="{_f(y)}" r="2" fill="{INK}" stroke="none"/>')
    else:
        s = total if k == 0 else 0
        (x, y), t = _at(sp, sacc, s)
        jt = (t[0], t[1]) if k == 0 else (-t[0], -t[1])
        j = _jag((x, y), jt, 6.5, 4, 4)
        back = [(x - jt[0] * 3 - jt[1] * 7, y - jt[1] * 3 + jt[0] * 7),
                (x - jt[0] * 3 + jt[1] * 7, y - jt[1] * 3 - jt[0] * 7)]
        out.append(_p(_path([back[0]] + j + [back[1]]) + " Z", wood, "none", 0))
        out.append(_p(_path(j), stroke=INK, sw=2))
    return "".join(out)


def _band(style, sp, sacc, width, dashed, e, cx, k, cut):
    d = _path(sp)
    dash = ' stroke-dasharray="7 6"' if dashed else ""
    out = []
    if style == "line":
        col = _pal(e["color"])[2] if e.get("color") else INK
        out.append(_p(d, stroke=col, sw=3, extra=' stroke-linecap="round"' + (' stroke-dasharray="8 7"' if dashed else "")))
    elif style == "road":
        fill = cx.c("#DCD7D0" if not dashed else "#EEEBE7")
        out.append(_p(d, stroke=INK, sw=width + 3, extra=' stroke-linecap="butt"' + dash))
        out.append(_p(d, stroke=fill, sw=width - 0.5, extra=' stroke-linecap="butt"'))
        out.append(_p(d, stroke=cx.c("#ffffff") if cx.colored else BINK, sw=2, extra=' stroke-dasharray="6 6" stroke-linecap="butt"'))
    elif style == "rope":
        col = cx.c("#D9AE73")
        out.append(_p(d, stroke=INK, sw=width + 2.6, extra=dash))
        out.append(_p(d, stroke=col, sw=width))
        total = sacc[-1]
        s = 3
        while s < total - 2:
            (x, y), (tx, ty) = _at(sp, sacc, s)
            nx, ny = -ty, tx
            out.append(_p(f"M{_f(x - nx * 2.4 - tx * 1.6)} {_f(y - ny * 2.4 - ty * 1.6)} "
                          f"L{_f(x + nx * 2.4 + tx * 1.6)} {_f(y + ny * 2.4 + ty * 1.6)}", stroke=INK, sw=1.1))
            s += 5
    elif style == "plank":
        col = cx.c(WOOD if not dashed else "#F3E2C7")
        out.append(_p(d, stroke=INK, sw=width + 3, extra=' stroke-linecap="butt"' + dash))
        out.append(_p(d, stroke=col, sw=width - 0.5, extra=' stroke-linecap="butt"'))
        g = _offset(sp, -1.5)
        total = sacc[-1]
        gpts = _sub(g, _arclen(g), total * 0.12, total * 0.55)
        out.append(_p(_path(gpts), stroke=WOOD_DARK if cx.colored else BINK, sw=1.2))
        ends = [4, total - 4]
        if cut:
            ends = [4] if k == 0 else [total - 4]
        for s in ends:
            (x, y), _ = _at(sp, sacc, s)
            out.append(f'<circle cx="{_f(x)}" cy="{_f(y)}" r="1.6" fill="{INK}" stroke="none"/>')
    elif style == "bridge":
        total = sacc[-1]
        plank = cx.c(WOOD if not dashed else "#F3E2C7")
        rail = cx.c(WOOD_DARK if not dashed else "#D9BFA1")
        half = width / 2
        n = max(1, int(total / 11))
        for i in range(n):
            s = 2 + i * (total - 4) / n
            (x, y), (tx, ty) = _at(sp, sacc, s + (total - 4) / n / 2)
            nx, ny = -ty, tx
            pw = (total - 4) / n * 0.36
            q = [(x - tx * pw + nx * (half - 1), y - ty * pw + ny * (half - 1)),
                 (x + tx * pw + nx * (half - 1), y + ty * pw + ny * (half - 1)),
                 (x + tx * pw - nx * (half - 1), y + ty * pw - ny * (half - 1)),
                 (x - tx * pw - nx * (half - 1), y - ty * pw - ny * (half - 1))]
            out.append(_p(_path(q) + " Z", plank, INK, 1.5, extra=dash))
        for side in (-1, 1):
            rp = _offset(sp, side * half)
            out.append(_p(_path(rp), stroke=INK, sw=6, extra=' stroke-linecap="round"' + dash))
            out.append(_p(_path(rp), stroke=rail, sw=3.4, extra=' stroke-linecap="round"'))
        ends = [0, total]
        if cut:
            ends = [0] if k == 0 else [total]
        for s in ends:
            (x, y), (tx, ty) = _at(sp, sacc, s)
            nx, ny = -ty, tx
            for side in (-1, 1):
                out.append(f'<circle cx="{_f(x + nx * half * side)}" cy="{_f(y + ny * half * side)}" r="4.2" '
                           f'fill="{rail}" stroke="{INK}" stroke-width="1.8"/>')
    if cut and style in ("road", "plank", "bridge"):
        total = sacc[-1]
        s = total if k == 0 else 0
        (x, y), t = _at(sp, sacc, s)
        sgn = 1 if k == 0 else -1
        jt = (t[0] * sgn, t[1] * sgn)
        half = width / 2 + 2
        j = _jag((x, y), jt, half, 5, 6)
        back = [(x - jt[0] * 3 - jt[1] * half, y - jt[1] * 3 + jt[0] * half),
                (x - jt[0] * 3 + jt[1] * half, y - jt[1] * 3 - jt[0] * half)]
        fill = {"road": "#DCD7D0", "plank": WOOD, "bridge": WOOD}[style]
        if style != "bridge":
            out.append(_p(_path([back[0]] + j + [back[1]]) + " Z", cx.c(fill), "none", 0))
        out.append(_p(_path(j), stroke=INK, sw=2))
    return "".join(out)


def _cut_mark(style, pts, acc, s, gap, width, cx, side=False):
    (x, y), (tx, ty) = _at(pts, acc, s)
    nx, ny = -ty, tx
    if ny > 0:
        nx, ny = -nx, -ny
    red = "#E05A5A" if cx.colored else INK
    out = []
    if style in ("line", "rope"):
        for o in (-4, 4):
            cxp, cyp = x + tx * o, y + ty * o
            out.append(_p(f"M{_f(cxp + nx * 9 - tx * 3)} {_f(cyp + ny * 9 - ty * 3)} "
                          f"L{_f(cxp - nx * 9 + tx * 3)} {_f(cyp - ny * 9 + ty * 3)}", stroke=red, sw=2.6))
        return "".join(out)
    if style in ("bridge", "plank"):
        drop = 22 if side or style == "plank" else 12
        for dx, dy, rot, ln in ((-5, drop, 28, 15), (6, drop + 14, -38, 11)):
            out.append(f'<g transform="translate({_f(x + dx)} {_f(y + dy)}) rotate({rot})">'
                       f'<rect x="{_f(-ln / 2)}" y="-2.5" width="{_f(ln)}" height="5" rx="1" fill="{cx.c(WOOD)}" '
                       f'stroke="{INK}" stroke-width="1.4"/></g>')
        out.append(_p(f"M{_f(x - 12)} {_f(y + drop - 6)} v8 M{_f(x + 15)} {_f(y + drop + 2)} v8", stroke=BINK, sw=1.6))
        return "".join(out)
    for o in (-1, 1):
        px, py = x + tx * (gap / 2 + 6) * o, y + ty * (gap / 2 + 6) * o
        out.append(_p(f"M{_f(px)} {_f(py)} l{_f(-tx * 6 * o + nx * 4)} {_f(-ty * 6 * o + ny * 4)} "
                      f"l{_f(-tx * 3 * o - nx * 3)} {_f(-ty * 3 * o - ny * 3)}", stroke=INK, sw=1.3))
    return "".join(out)


def _catmull(points, tension):
    """Cubic Bezier path through points."""
    if len(points) == 2:
        return None
    segs = []
    p = [points[0]] + list(points) + [points[-1]]
    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i - 1], p[i], p[i + 1], p[i + 2]
        c1 = (p1[0] + (p2[0] - p0[0]) * tension / 3, p1[1] + (p2[1] - p0[1]) * tension / 3)
        c2 = (p2[0] - (p3[0] - p1[0]) * tension / 3, p2[1] - (p3[1] - p1[1]) * tension / 3)
        segs.append((p1, c1, c2, p2))
    return segs


def _cubic(p0, c1, c2, p1, t):
    m = 1 - t
    return (m ** 3 * p0[0] + 3 * m * m * t * c1[0] + 3 * m * t * t * c2[0] + t ** 3 * p1[0],
            m ** 3 * p0[1] + 3 * m * m * t * c1[1] + 3 * m * t * t * c2[1] + t ** 3 * p1[1])


def _curve_pts(points, curve):
    points = [tuple(p) for p in points]
    if len(points) == 2:
        (x0, y0), (x1, y1) = points
        L = math.hypot(x1 - x0, y1 - y0) or 1
        nx, ny = (y1 - y0) / L, -(x1 - x0) / L
        c = ((x0 + x1) / 2 + nx * curve * L, (y0 + y1) / 2 + ny * curve * L)
        return _sample(points[0], c, points[1], 3)
    segs = _catmull(points, 1.0 if curve is None else max(0.0, min(1.5, curve * 3 if curve else 0.0)) or 0.0)
    out = []
    for p0, c1, c2, p1 in segs:
        L = math.dist(p0, p1)
        n = max(2, int(L / 3))
        out += [_cubic(p0, c1, c2, p1, i / n) for i in range(0 if not out else 1, n + 1)]
    return out


def _draw_arrow(a, cx):
    pts = _curve_pts(a["arrow"], a.get("curve", 0.0) if len(a["arrow"]) == 2 else a.get("curve", 0.35))
    acc = _arclen(pts)
    total = acc[-1]
    col = cx.c(_pal(a["color"])[2]) if a.get("color") else INK
    if not cx.colored:
        col = INK
    sw = a.get("width", 3)
    head = 7 + sw * 1.6
    body = _sub(pts, acc, 0, total - head * 0.7)
    dash = ' stroke-dasharray="9 7"' if a.get("dashed") else ""
    out = [_p(_path(body), stroke=col, sw=sw, extra=' stroke-linecap="round"' + dash)]
    tip = pts[-1]
    (bxp, byp), _ = _at(pts, acc, total - head)
    dx, dy = tip[0] - bxp, tip[1] - byp
    L = math.hypot(dx, dy) or 1
    tx, ty = dx / L, dy / L
    nx, ny = -ty, tx
    hw = head * 0.6
    base = (tip[0] - tx * head, tip[1] - ty * head)
    tri = [tip, (base[0] + nx * hw, base[1] + ny * hw), (base[0] + tx * head * 0.25, base[1] + ty * head * 0.25),
           (base[0] - nx * hw, base[1] - ny * hw)]
    out.append(_p(_path(tri) + " Z", col, col, 1.6, extra=' stroke-linejoin="round"'))
    if a.get("label"):
        (mx, my), (ttx, tty) = _at(pts, acc, total / 2)
        nnx, nny = -tty, ttx
        if nny > 0:
            nnx, nny = -nnx, -nny
        out.append(_pill(mx + nnx * 14, max(12, my + nny * 14), a["label"], 11, fill=cx.c("#ffffff")))
    return "".join(out)


def _draw_trail(t, cx):
    pts = [tuple(p) for p in t["trail"]]
    if len(pts) > 2:
        pts = _curve_pts(pts, t.get("curve", 0.35))
    elif len(pts) == 2:
        pts = _sample(pts[0], ((pts[0][0] + pts[1][0]) / 2, (pts[0][1] + pts[1][1]) / 2), pts[1], 3)
    acc = _arclen(pts)
    step = t.get("step", 15)
    col = cx.c(_pal(t["color"])[2]) if t.get("color") else cx.c("#B8A794")
    out = []
    s, i = step / 2, 0
    while s < acc[-1]:
        (x, y), (tx, ty) = _at(pts, acc, s)
        side = 1 if i % 2 else -1
        px, py = x - ty * 4.5 * side, y + tx * 4.5 * side
        ang = math.degrees(math.atan2(ty, tx))
        stroke = "none" if cx.colored else INK
        swd = 0 if cx.colored else 1
        out.append(f'<g transform="translate({_f(px)} {_f(py)}) rotate({_f(ang)})" fill="{col}" stroke="{stroke}" stroke-width="{swd}">'
                   f'<ellipse cx="-1" cy="0" rx="4.2" ry="3.3"/><circle cx="4.6" cy="-3" r="1.4"/>'
                   f'<circle cx="5.6" cy="0" r="1.4"/><circle cx="4.6" cy="3" r="1.4"/></g>')
        s += step
        i += 1
    return "".join(out)


def _draw_ripple(r, cx):
    x, y = r["ripple"]
    sq = r.get("squash", 0.42)
    col = cx.c(_pal(r["color"])[2]) if r.get("color") else ("#7FB3D5" if cx.colored else INK)
    out = []
    radii = r.get("radii", [30, 60, 90])
    for i, rad in enumerate(radii):
        ry = rad * sq
        sw = max(1.4, 3 - i * 0.5)
        circ = math.pi * (3 * (rad + ry) - math.sqrt((3 * rad + ry) * (rad + 3 * ry)))
        seg = circ / (6 + 2 * i)
        out.append(f'<ellipse cx="{_f(x)}" cy="{_f(y)}" rx="{_f(rad)}" ry="{_f(ry)}" fill="none" stroke="{col}" '
                   f'stroke-width="{_f(sw)}" stroke-linecap="round" stroke-dasharray="{_f(seg * 0.78)} {_f(seg * 0.22)}"/>')
    return "".join(out)


def _text_item(t, cx):
    """Returns (svg, bbox)."""
    style = t.get("style", "plain")
    s = t["text"]
    x, y = t["x"], t["y"]
    size = t.get("size", 26 if style == "big" else 14)
    width = t.get("width", 220 if style == "board" else 160)
    bold = style in ("big", "tag", "sign")
    lines = _wrap(s, width, size, bold)
    lh = size * 1.25
    tw = max(_tw(l, size, bold) for l in lines)
    th = lh * len(lines)
    col = t.get("color")
    if style == "tag":
        out = []
        h = th + 8
        w = tw + 16
        out.append(_rect(x - w / 2, y - h / 2, w, h, cx.c(_pal(col or "yellow")[0]), INK, 1.6, rx=min(h / 2, 12)))
        out.append(_lines(x, y, lines, size, lh, True))
        return "".join(out), (x - w / 2, y - h / 2, x + w / 2, y + h / 2)
    if style == "big":
        fill = cx.c(_pal(col or "orange")[1])
        out = "".join(_text(x, y - th / 2 + lh * (i + 0.5) + size * 0.35, ln, size, bold=True, fill=fill,
                            extra=f' stroke="{INK}" stroke-width="{_f(max(1.2, size / 18))}" paint-order="stroke" stroke-linejoin="round"')
                      .replace('stroke="none"', "", 1) for i, ln in enumerate(lines))
        return out, (x - tw / 2, y - th / 2, x + tw / 2, y + th / 2)
    if style == "sign":
        w, h = tw + 22, th + 12
        post = t.get("post", 34)
        out = [_rect(x - 4, y + h / 2 - 2, 8, post, cx.c(WOOD_DARK), INK, 2)]
        out.append(_rect(x - w / 2, y - h / 2, w, h, cx.c("#F3D7A8"), INK, 2.4, rx=4))
        out.append(_p(f"M{_f(x - w / 2 + 6)} {_f(y - h / 2 + 5)} h{_f(w * 0.25)} M{_f(x + w / 2 - 6)} {_f(y + h / 2 - 5)} h{_f(-w * 0.2)}",
                      stroke=WOOD_DARK if cx.colored else BINK, sw=1.3))
        out.append(_lines(x, y, lines, size, lh, True))
        return "".join(out), (x - w / 2, y - h / 2, x + w / 2, y + h / 2 + post)
    if style == "board":
        w, h = max(tw + 30, 80), th + 24
        out = [_rect(x - w / 2 - 6, y - h / 2 - 6, w + 12, h + 12, cx.c(WOOD), INK, 2.4, rx=4)]
        out.append(_rect(x - w / 2, y - h / 2, w, h, cx.c("#4F7D66") if cx.colored else PAPER, INK, 1.8, rx=2))
        out.append(_rect(x + w / 2 - 30, y + h / 2 + 2, 14, 4, cx.c("#ffffff"), INK, 1.2, rx=1))
        chalk = "#ffffff" if cx.colored else INK
        out.append(_lines(x, y, lines, size, lh, False, chalk))
        return "".join(out), (x - w / 2 - 6, y - h / 2 - 6, x + w / 2 + 6, y + h / 2 + 6)
    fill = _pal(col)[3] if col else INK
    return _lines(x, y, lines, size, lh, t.get("bold", False), fill), (x - tw / 2, y - th / 2, x + tw / 2, y + th / 2)


def _row_item(r, cx):
    vals = [str(v) for v in r["row"]]
    c = r.get("cell", 34)
    kind = r.get("as", "boxes")
    hl = set(r.get("highlight", []))
    hcol = _pal(r.get("color", "yellow"))[1]
    pitch = c if kind == "boxes" else c * 1.18
    n = len(vals)
    total = pitch * (n - 1) + c
    x0 = r["x"] - total / 2
    y = r["y"]
    size = r.get("size", min(16, c * 0.45))
    out = []
    top = y - c / 2
    bottom = y + c / 2
    for i, v in enumerate(vals):
        cxp = x0 + c / 2 + i * pitch
        on = i in hl
        if kind == "seats":
            fill = cx.c(hcol if on else "#DCE8F2")
            out.append(_seat(cxp, y - c * 0.6, c, c * 1.15, fill, v, size, cx))
            top, bottom = y - c * 0.6, y + c * 0.55
        elif kind == "plates":
            fill = cx.c(hcol if on else "#ffffff")
            out.append(f'<ellipse cx="{_f(cxp)}" cy="{_f(y)}" rx="{_f(c / 2)}" ry="{_f(c * 0.34)}" fill="{cx.c("#ffffff")}" stroke="{INK}" stroke-width="2.2"/>')
            out.append(f'<ellipse cx="{_f(cxp)}" cy="{_f(y)}" rx="{_f(c * 0.34)}" ry="{_f(c * 0.21)}" fill="{fill}" stroke="{BINK}" stroke-width="1.5"/>')
            out.append(_text(cxp, y + size * 0.36, v, size, bold=True))
            top, bottom = y - c * 0.34, y + c * 0.34
        else:
            fill = cx.c(hcol if on else "#ffffff")
            out.append(_rect(cxp - c / 2, y - c / 2, c, c, fill, INK, 2.2))
            out.append(_text(cxp, y + size * 0.36, v, size, bold=True))
        if r.get("index"):
            out.append(_text(cxp, bottom + 13, str(i), 10, fill="#8a7f75"))
    if kind == "boxes":
        out.insert(0, "")
    lab = r.get("label")
    left = x0
    if lab:
        out.append(_text(x0 - 8, y + 5, lab, 14, anchor="end", bold=True))
        left = x0 - 10 - _tw(lab, 14, True)
    return "".join(out), (left, top, x0 + total, bottom + (16 if r.get("index") else 0))


def _place_guy(g, cx):
    size = g.get("size", 90)
    s = size / 120
    tx, ty = g["x"] - 50 * s, g["y"] - 116 * s
    colored = g.get("colored", True) and cx.colored
    fig = cast.figure(g["guy"], pose=g.get("pose", "stand"), face=g.get("face", "happy"),
                      facing=g.get("facing", "right"), hold=g.get("hold"), wear=tuple(g.get("wear", ())),
                      effects=tuple(g.get("effects", ())), colored=colored)
    svg = (f'<g transform="translate({_f(tx)} {_f(ty)}) scale({s:.4f})" stroke="{INK}" stroke-width="3" '
           f'stroke-linecap="round" stroke-linejoin="round" fill="#fff">{fig.svg}</g>')
    anc = {k: (tx + x * s, ty + y * s) for k, (x, y) in fig.anchors.items()}
    ht = anc.get("head_top", (g["x"], g["y"] - size))
    mo = anc.get("mouth", (g["x"], g["y"] - size * 0.55))
    if "head" in anc:
        hc = anc["head"]
        hr = math.dist(hc, ht)
    else:
        hr = abs(mo[1] - ht[1]) * 0.6 + 4
        hc = (ht[0], ht[1] + hr)
    anc["_head"], anc["_head_r"] = hc, hr
    xs = [p[0] for k, p in anc.items() if not k.startswith("_")] + [hc[0] - hr, hc[0] + hr]
    ys = [p[1] for k, p in anc.items() if not k.startswith("_")] + [hc[1] - hr, g["y"]]
    if len([k for k in anc if not k.startswith("_")]) < 4:
        xs += [g["x"] - size * 0.32, g["x"] + size * 0.32]
    bbox = (min(xs) - 4, min(ys) - 2, max(xs) + 4, max(ys))
    return svg, anc, bbox


def _overlap(a, b):
    w = min(a[2], b[2]) - max(a[0], b[0])
    h = min(a[3], b[3]) - max(a[1], b[1])
    return w * h if w > 0 and h > 0 else 0.0


BUBBLE_SIZE = 12.5


def _bubble_layout(bub, obstacles, cx):
    kind = "think" if bub["think"] else "say"
    text = bub["think"] or bub["say"]
    size = BUBBLE_SIZE
    lh = size * 1.28
    maxw = bub.get("w") or min(150, cx.w * 0.42)
    lines = _wrap(text, maxw, size)
    tw = max(_tw(l, size) for l in lines)
    padx, pady = (14, 9) if kind == "say" else (18, 14)
    bw, bh = tw + 2 * padx, lh * len(lines) + 2 * pady
    mx, my = bub["mouth"]
    hx, hy = bub["head_top"]
    x1, y1, x2, y2 = bub["bbox"]
    gap = 16 if kind == "say" else 22
    facing = bub["facing"]
    pref = bub.get("pref")
    side_y = hy + (my - hy) * 0.3 - bh / 2 - 10
    cands = {
        "ur": (mx + 2, hy - gap - bh), "ul": (mx - 2 - bw, hy - gap - bh), "up": (mx - bw / 2, hy - gap - bh),
        "r": (x2 + gap, side_y), "l": (x1 - gap - bw, side_y),
    }
    order = {"right": ["ur", "r", "up"], "left": ["ul", "l", "up"], "up": ["up", "ur", "ul"]}
    preferred = order.get(pref) or (["ur", "up", "r"] if facing != "left" else ["ul", "up", "l"])
    best = None
    for key, (bx0, by0) in cands.items():
        for dx in (0, -24, 24, -48, 48):
            for dy in (0, -14, 14, 28):
                bx, by = bx0 + dx, by0 + dy
                cxl = min(max(bx, 4), cx.w - 4 - bw)
                cyl = min(max(by, 4), cx.h - 4 - bh)
                clamp = abs(cxl - bx) + abs(cyl - by)
                bx, by = cxl, cyl
                rect = (bx, by, bx + bw, by + bh)
                score = clamp * 3
                for ob in obstacles:
                    score += _overlap(rect, ob) * 0.6
                if bx - 6 < mx < bx + bw + 6 and by - 6 < my < by + bh + 6:
                    score += 5000
                hcx, hcy = bub["head"]
                hr = bub["head_r"]
                if _overlap(rect, (hcx - hr - 4, hcy - hr - 4, hcx + hr + 4, hcy + hr + 4)) > 0:
                    score += 3000
                if _overlap(rect, (x1 + 6, hy, x2 - 6, y2)) > 0:
                    score += 600
                score += (preferred.index(key) * 40 if key in preferred else 260)
                ex = min(max(mx, bx), bx + bw)
                ey = min(max(my, by), by + bh)
                dist = math.hypot(mx - ex, my - ey)
                score += max(0, dist - 22 - hr) * 4 + abs(dx) * 0.4
                if dist < 10:
                    score += 400
                if best is None or score < best[0]:
                    best = (score, bx, by)
    _, bx, by = best
    return {"kind": kind, "lines": lines, "x": bx, "y": by, "w": bw, "h": bh, "size": size, "lh": lh,
            "mouth": (mx, my), "head": bub["head"], "head_r": bub["head_r"]}


def _tail_tip(b, base):
    """Where a tail from base towards the mouth should stop: just outside the speaker's head."""
    mx, my = b["mouth"]
    hx, hy = b["head"]
    R = b["head_r"] + 3
    dx, dy = base[0] - mx, base[1] - my
    L = math.hypot(dx, dy) or 1
    ux, uy = dx / L, dy / L
    fx, fy = mx - hx, my - hy
    bq = fx * ux + fy * uy
    c = fx * fx + fy * fy - R * R
    disc = bq * bq - c
    u = -bq + math.sqrt(disc) if disc > 0 else 4
    u = max(4, min(u, L - 6))
    return (mx + ux * u, my + uy * u)


def _draw_bubble(b, cx):
    x, y, w, h = b["x"], b["y"], b["w"], b["h"]
    mx, my = b["mouth"]
    out = []
    ccx, ccy = x + w / 2, y + h / 2
    if b["kind"] == "say":
        rx = min(14, h / 2)
        if my > y + h:
            side = ("b", (0, 1), (1, 0))
        elif my < y:
            side = ("t", (0, -1), (1, 0))
        elif mx < x:
            side = ("l", (-1, 0), (0, 1))
        else:
            side = ("r", (1, 0), (0, 1))
        name, (nx, ny), (tx, ty) = side
        if name in ("b", "t"):
            bxp = min(max(mx * 0.55 + ccx * 0.45, x + rx + 8), x + w - rx - 8)
            base = (bxp, y + h if name == "b" else y)
        else:
            byp = min(max(my * 0.6 + ccy * 0.4, y + rx + 6), y + h - rx - 6)
            base = (x if name == "l" else x + w, byp)
        tip = _tail_tip(b, base)
        hw = 7.5
        b1 = (base[0] - tx * hw, base[1] - ty * hw)
        b2 = (base[0] + tx * hw, base[1] + ty * hw)
        mid = ((base[0] + tip[0]) / 2, (base[1] + tip[1]) / 2)
        c1 = (mid[0] - tx * 2.5, mid[1] - ty * 2.5)
        c2 = (mid[0] + tx * 1.5, mid[1] + ty * 1.5)
        out.append(_rect(x, y, w, h, "#ffffff", INK, 2.2, rx=rx))
        out.append(_p(f"M{_f(b1[0] - nx * 2)} {_f(b1[1] - ny * 2)} L{_f(b1[0])} {_f(b1[1])} "
                      f"Q{_f(c1[0])} {_f(c1[1])} {_f(tip[0])} {_f(tip[1])} Q{_f(c2[0])} {_f(c2[1])} {_f(b2[0])} {_f(b2[1])} "
                      f"L{_f(b2[0] - nx * 2)} {_f(b2[1] - ny * 2)}", "#ffffff", INK, 2.2))
        q = [(b1[0] - nx * 4 + tx * 1.2, b1[1] - ny * 4 + ty * 1.2), (b2[0] - nx * 4 - tx * 1.2, b2[1] - ny * 4 - ty * 1.2),
             (b2[0] + nx * 0.6 - tx * 1.2, b2[1] + ny * 0.6 - ty * 1.2), (b1[0] + nx * 0.6 + tx * 1.2, b1[1] + ny * 0.6 + ty * 1.2)]
        out.append(_p(_path(q) + " Z", "#ffffff", "none", 0))
    else:
        r = 10
        circles = []
        ix, iy, iw, ih = x + r * 0.7, y + r * 0.7, w - r * 1.4, h - r * 1.4
        nxs = max(2, int(iw / (r * 1.5)) + 1)
        nys = max(1, int(ih / (r * 1.5)) + 1)
        for i in range(nxs):
            px = ix + iw * i / (nxs - 1)
            circles += [(px, iy, r), (px, iy + ih, r)]
        for j in range(1, nys):
            py = iy + ih * j / nys
            circles += [(ix, py, r), (ix + iw, py, r)]
        out.append(_blob(circles, "#ffffff", INK, 2.2, [(ix, iy, iw, ih, 2)]))
        ex = min(max(mx, x + 10), x + w - 10)
        ey = min(max(my, y + 6), y + h - 6)
        if y < my < y + h:
            ex = x if mx < x else x + w
        tx_, ty_ = _tail_tip(b, (ex, ey))
        for t, rr in ((0.22, 5.5), (0.58, 3.8), (0.92, 2.4)):
            px, py = ex + (tx_ - ex) * t, ey + (ty_ - ey) * t
            out.append(f'<circle cx="{_f(px)}" cy="{_f(py)}" r="{rr}" fill="#ffffff" stroke="{INK}" stroke-width="1.8"/>')
    out.append(_lines(ccx, ccy, b["lines"], b["size"], b["lh"], fill=INK))
    return "".join(out)


def _scene_body(spec, w, h, colored=True):
    """Backdrop + items for a scene of size w x h, no border or caption."""
    cx = _Ctx(w, h, colored and spec.get("colored", True))
    out = [BACKDROPS.get(spec.get("backdrop", "plain"), _bd_plain)(cx)]
    items = spec.get("items", [])
    nodes = {str(it["node"]): it for it in items if "node" in it}
    obstacles = []
    bubbles = []
    edge_slot = None
    edges = []
    for it in items:
        if "node" in it and edge_slot is None:
            edge_slot = len(out)
            out.append("")
        if "guy" in it:
            svg, anc, bbox = _place_guy(it, cx)
            out.append(svg)
            obstacles.append(bbox)
            if it.get("say") or it.get("think"):
                bubbles.append({"say": it.get("say"), "think": it.get("think"), "pref": it.get("bubble"),
                                "w": it.get("bubble_w"), "facing": it.get("facing", "right"),
                                "mouth": anc.get("mouth", (it["x"], it["y"] - it.get("size", 90) * 0.55)),
                                "head_top": anc.get("head_top", (it["x"], it["y"] - it.get("size", 90))),
                                "bbox": bbox, "head": anc["_head"], "head_r": anc["_head_r"]})
        elif "prop" in it:
            sz = it.get("size", 50)
            k = sz / 100
            rot = it.get("rotate", 0)
            r = f" rotate({_f(rot)} 50 50)" if rot else ""
            out.append(f'<g transform="translate({_f(it["x"] - sz / 2)} {_f(it["y"] - sz / 2)}) scale({k:.4f}){r}" '
                       f'stroke="{INK}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" fill="#fff">'
                       f'{PROPS[it["prop"]]()}</g>')
            obstacles.append((it["x"] - sz / 2, it["y"] - sz / 2, it["x"] + sz / 2, it["y"] + sz / 2))
        elif "node" in it:
            out.append(_draw_node(it, cx))
            hw, hh = _node_dims(it)
            obstacles.append((it["x"] - hw, it["y"] - hh - (10 if it.get("tag") else 0), it["x"] + hw, it["y"] + hh))
        elif "edge" in it:
            edges.append(_draw_edge(it, nodes, cx))
        elif "arrow" in it:
            out.append(_draw_arrow(it, cx))
        elif "trail" in it:
            out.append(_draw_trail(it, cx))
        elif "ripple" in it:
            out.append(_draw_ripple(it, cx))
        elif "text" in it:
            svg, bbox = _text_item(it, cx)
            out.append(svg)
            obstacles.append(bbox)
        elif "row" in it:
            svg, bbox = _row_item(it, cx)
            out.append(svg)
            obstacles.append(bbox)
    if edge_slot is not None:
        out[edge_slot] = "".join(edges)
    placed = []
    for b in bubbles:
        lay = _bubble_layout(b, obstacles + placed, cx)
        placed.append((lay["x"], lay["y"], lay["x"] + lay["w"], lay["y"] + lay["h"]))
        out.append(_draw_bubble(lay, cx))
    return "".join(out)


def _corners(x, y, w, h, r, fill=PAPER):
    """Paper-coloured patches outside the rounded corners of the frame rect (x, y, w, h)."""
    e = 4
    x2, y2 = x + w, y + h
    d = (f"M{_f(x - e)} {_f(y - e)} H{_f(x + r)} V{_f(y)} A{r} {r} 0 0 0 {_f(x)} {_f(y + r)} H{_f(x - e)} Z "
         f"M{_f(x2 + e)} {_f(y - e)} V{_f(y + r)} H{_f(x2)} A{r} {r} 0 0 0 {_f(x2 - r)} {_f(y)} V{_f(y - e)} Z "
         f"M{_f(x2 + e)} {_f(y2 + e)} H{_f(x2 - r)} V{_f(y2)} A{r} {r} 0 0 0 {_f(x2)} {_f(y2 - r)} H{_f(x2 + e)} Z "
         f"M{_f(x - e)} {_f(y2 + e)} V{_f(y2 - r)} H{_f(x)} A{r} {r} 0 0 0 {_f(x + r)} {_f(y2)} V{_f(y2 + e)} Z")
    return f'<path d="{d}" fill="{fill}" stroke="none"/>'


def _frame(x, y, w, h, body, vw, vh, r=14, inset=0.0):
    """body (drawn in a vw x vh box) clipped to the frame rect, rounded corners, ink border."""
    inner = (f'<svg x="{_f(x)}" y="{_f(y)}" width="{_f(w)}" height="{_f(h)}" viewBox="0 0 {_f(vw)} {_f(vh)}" '
             f'preserveAspectRatio="xMidYMid meet" overflow="hidden">{body}</svg>')
    bx, by, bw, bh = x + inset, y + inset, w - 2 * inset, h - 2 * inset
    return (inner + _corners(bx, by, bw, bh, r)
            + f'<rect x="{_f(bx)}" y="{_f(by)}" width="{_f(bw)}" height="{_f(bh)}" rx="{r}" fill="none" '
            f'stroke="{INK}" stroke-width="2.6"/>')


def _svg_open(w, h, cls="scene"):
    return (f'<svg class="{cls}" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {_f(w)} {_f(h)}" width="100%" '
            f'style="max-width:{_f(w)}px;height:auto;display:block" font-family="{FONT}" stroke-linecap="round" '
            f'stroke-linejoin="round">')


def _caption_lines(text, width, size=13):
    return _wrap(text, width - 8, size)


def render(spec):
    w, h = spec.get("w", 600), spec.get("h", 240)
    border = spec.get("border", True)
    cap = spec.get("caption")
    lines = _caption_lines(cap, w) if cap else []
    ch = (len(lines) * 17 + 10) if lines else 0
    body = _scene_body(spec, w, h)
    out = [_svg_open(w, h + ch)]
    if border:
        out.append(_frame(0, 0, w, h, body, w, h, inset=1.3))
    else:
        out.append(body)
    if lines:
        out.append("".join(_text(w / 2, h + 18 + 17 * i, ln, 13) for i, ln in enumerate(lines)))
    out.append("</svg>")
    return "".join(out)


def frame_size(n, w=600, h=210, gap=12):
    """The (width, height) each of n frames gets in strip(..., w, h): author frame specs at this size."""
    return (w - 3 - gap * (n - 1)) / n, h - 3


def strip(frames, w=600, h=210):
    n = len(frames)
    gap = 12
    fw, fh = frame_size(n, w, h, gap)
    caps = [_caption_lines(f.get("caption", ""), fw, 12.5) if f.get("caption") else [] for f in frames]
    nl = max((len(c) for c in caps), default=0)
    ch = nl * 16 + 10 if nl else 0
    out = [_svg_open(w, h + ch, "strip")]
    for i, f in enumerate(frames):
        x = 1.5 + i * (fw + gap)
        vw, vh = f.get("w", fw), f.get("h", fh)
        body = _scene_body(f, vw, vh)
        out.append(_frame(x, 1.5, fw, fh, body, vw, vh))
        out.append(f'<circle cx="{_f(x + 15)}" cy="16.5" r="11" fill="#F5D38B" stroke="{INK}" stroke-width="2"/>')
        out.append(_text(x + 15, 21.5, str(i + 1), 13, bold=True))
        for k, ln in enumerate(caps[i]):
            out.append(_text(x + fw / 2, h + 15 + 16 * k, ln, 12.5))
    out.append("</svg>")
    return "".join(out)
