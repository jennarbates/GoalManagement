"""Little characters for the workbook's pages: a cat, a bunny, a frog and friends.

Each one is a whole little body (big head, small round tummy, stubby arms and feet)
drawn in a 100 wide by 120 tall box with thick black outlines, standing on the
bottom edge. It can be printed already coloured (critter(name, colored=True)) or
left white to colour in. Colours are solid, never see-through, so the PDF stays
quick to print.

    critter("frog", 60, colored=True)    an <svg> string, 60 px tall
    scene("frog", "pencil", 90)          the frog holding a prop
    NAMES                                every critter, in a fixed order

Every critter reaches its right arm (the viewer's right) out to HANDS[name], so a
prop can be put in its paw the same way for all of them.
"""
from __future__ import annotations

import math

INK = "#2b2b2b"
BLUSH = "#FFB3C1"


def _limb(d, fill, w=9):
    """A stubby arm, leg or stalk: an outlined sausage along the path d."""
    return (f'<path d="{d}" fill="none" stroke-width="{w + 6}"/>'
            f'<path d="{d}" fill="none" stroke="{fill}" stroke-width="{w}"/>')


def _eyes(x1, x2, y, r=3.8):
    shine = r * 0.32
    return "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{INK}" stroke="none"/>'
                   f'<circle cx="{x + r * 0.35:.1f}" cy="{y - r * 0.4:.1f}" r="{shine:.1f}" fill="#fff" stroke="none"/>'
                   for x in (x1, x2))


def _smile(x, y, w=8, color=INK):
    return f'<path d="M{x - w / 2} {y} q{w / 2} {w * 0.6} {w} 0" fill="none" stroke="{color}" stroke-width="2.6"/>'


def _catmouth(x, y, w=4):
    return f'<path d="M{x - w * 1.6} {y} q{w * 0.8} {w} {w * 1.6} 0 q{w * 0.8} {w} {w * 1.6} 0" fill="none" stroke-width="2.4"/>'


def _blush(x1, x2, y, color, rx=5):
    if not color:
        return ""
    return "".join(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{rx * 0.6:.1f}" fill="{color}" stroke="none"/>' for x in (x1, x2))


def _paw(x, y, fill, r=7):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"/>'


def _feet(fill, y=111, gap=11, rx=10, ry=6):
    return "".join(f'<ellipse cx="{50 + s * gap}" cy="{y}" rx="{rx}" ry="{ry}" fill="{fill}"/>' for s in (-1, 1))


def _arms(fill, hand, w=8, start=(64, 84), left=((36, 84), (23, 95))):
    """Both arms, drawn before the body so they come out from behind it."""
    (lx0, ly0), (lx1, ly1) = left
    hx, hy = hand
    return (_limb(f"M{lx0} {ly0} L{lx1} {ly1}", fill, w) + _paw(lx1, ly1, fill, 6)
            + _limb(f"M{start[0]} {start[1]} L{hx} {hy}", fill, w) + _paw(hx, hy, fill))


# Each drawing takes the main colour a, the second colour b, k (which turns any
# extra colour white when the critter is left to colour in) and the blush colour
# (None when uncoloured). It returns the whole body, and the right paw on its own
# so a scene can draw it again on top of whatever the critter holds.

def _cat(a, b, k, blush):
    hand = HANDS["cat"]
    body = (
        _limb("M36 104 C16 110 4 98 8 84 C10 76 19 74 21 80", a, 7)
        + _arms(a, hand) + _feet(a)
        + f'<ellipse cx="50" cy="89" rx="21" ry="19" fill="{a}"/>'
        + f'<ellipse cx="50" cy="94" rx="12" ry="10.5" fill="{k("#FFF1DC")}" stroke-width="2.4"/>'
        + f'<path d="M22 32 L25 4 L47 18 Z" fill="{a}"/><path d="M78 32 L75 4 L53 18 Z" fill="{a}"/>'
        + f'<path d="M28 25 L29.5 12 L39 18.5 Z" fill="{b}" stroke-width="2"/>'
          f'<path d="M72 25 L70.5 12 L61 18.5 Z" fill="{b}" stroke-width="2"/>'
        + f'<ellipse cx="50" cy="41" rx="31" ry="27" fill="{a}"/>'
        + '<path d="M44 15 v6 M50 14 v7 M56 15 v6" fill="none" stroke-width="2.4"/>'
        + _eyes(39, 61, 40) + _blush(29, 71, 50, blush)
        + f'<path d="M46.5 46 L53.5 46 L50 50 Z" fill="{b}" stroke-width="2"/>'
        + _catmouth(50, 50, 3.4)
        + '<path d="M8 42 l11 3 M8 51 l11 -2 M92 42 l-11 3 M92 51 l-11 -2" fill="none" stroke-width="2"/>'
    )
    return body, _paw(*hand, a)


def _bunny(a, b, k, blush):
    hand = HANDS["bunny"]
    body = (
        f'<circle cx="29" cy="102" r="8" fill="{k("#fff")}"/>'
        + _arms(a, hand) + _feet(a, rx=11)
        + f'<ellipse cx="50" cy="89" rx="21" ry="19" fill="{a}"/>'
        + f'<ellipse cx="50" cy="94" rx="11" ry="10" fill="{k("#fff")}" stroke-width="2.4"/>'
        + f'<ellipse cx="37" cy="21" rx="9" ry="19" fill="{a}" transform="rotate(-12 37 36)"/>'
          f'<ellipse cx="63" cy="21" rx="9" ry="19" fill="{a}" transform="rotate(12 63 36)"/>'
          f'<ellipse cx="37" cy="23" rx="4" ry="12" fill="{b}" stroke-width="2" transform="rotate(-12 37 36)"/>'
          f'<ellipse cx="63" cy="23" rx="4" ry="12" fill="{b}" stroke-width="2" transform="rotate(12 63 36)"/>'
        + f'<circle cx="50" cy="44" r="26" fill="{a}"/>'
        + _eyes(40, 60, 43) + _blush(31, 69, 52, blush)
        + f'<ellipse cx="50" cy="49" rx="3.6" ry="2.6" fill="{b}" stroke-width="2"/>'
        + _catmouth(50, 52, 3)
    )
    return body, _paw(*hand, a)


def _frog(a, b, k, blush):
    hand = HANDS["frog"]

    def webbed(x):
        return (f'<path d="M{x} 114 Q{x + 2} 104 {x + 12} 104 Q{x + 22} 104 {x + 24} 114 Q{x + 22} 118 {x + 18} 116 '
                f'Q{x + 15} 119 {x + 12} 116 Q{x + 9} 119 {x + 6} 116 Q{x + 2} 118 {x} 114 Z" fill="{a}"/>')
    body = (
        _arms(a, hand)
        + f'<ellipse cx="31" cy="99" rx="11" ry="12" fill="{a}"/><ellipse cx="69" cy="99" rx="11" ry="12" fill="{a}"/>'
        + webbed(22) + webbed(54)
        + f'<ellipse cx="50" cy="90" rx="19" ry="18" fill="{a}"/>'
        + f'<ellipse cx="50" cy="94" rx="12" ry="11" fill="{b}" stroke-width="2.4"/>'
        + f'<ellipse cx="50" cy="46" rx="33" ry="22" fill="{a}"/>'
        + f'<circle cx="36" cy="26" r="12" fill="{a}"/><circle cx="64" cy="26" r="12" fill="{a}"/>'
        + f'<ellipse cx="50" cy="38" rx="27" ry="12" fill="{a}" stroke="none"/>'
        + '<circle cx="36" cy="26" r="8.4" fill="#fff" stroke-width="2.2"/><circle cx="64" cy="26" r="8.4" fill="#fff" stroke-width="2.2"/>'
        + _eyes(37, 63, 27, 4) + _blush(27, 73, 51, blush)
        + '<path d="M38 48 q12 10 24 0" fill="none" stroke-width="2.6"/>'
    )
    return body, _paw(*hand, a)


def _bee(a, b, k, blush):
    hand = HANDS["bee"]
    w = k("#E3F3FF")
    body = (
        f'<ellipse cx="26" cy="69" rx="8" ry="12.5" fill="{w}" transform="rotate(-50 26 69)"/>'
        f'<ellipse cx="74" cy="69" rx="8" ry="12.5" fill="{w}" transform="rotate(50 74 69)"/>'
        + _arms(b, hand, w=7)
        + _limb("M42 102 L40 109", b, 6) + _limb("M58 102 L60 109", b, 6)
        + _feet(b, y=112, gap=12, rx=7.5, ry=4.8)
        + f'<ellipse cx="50" cy="89" rx="21" ry="19" fill="{a}"/>'
        + f'<path d="M30.1 83 H69.9 L71 91 H29 Z" fill="{b}" stroke-width="2.2"/>'
          f'<path d="M31 97 H69 Q66 102 63 104 H37 Q34 102 31 97 Z" fill="{b}" stroke-width="2.2"/>'
        + '<path d="M42 20 Q38 10 32 6 M58 20 Q62 10 68 6" fill="none" stroke-width="3"/>'
        + f'<circle cx="31" cy="6" r="4.5" fill="{b}"/><circle cx="69" cy="6" r="4.5" fill="{b}"/>'
        + f'<circle cx="50" cy="43" r="26" fill="{a}"/>'
        + _eyes(40, 60, 43) + _blush(31, 69, 52, blush) + _smile(50, 50, 8)
    )
    return body, _paw(*hand, b)


def _snail(a, b, k, blush):
    hand = HANDS["snail"]
    body = (
        _limb("M48 24 L41 7", b, 5) + _limb("M66 24 L73 7", b, 5)
        + f'<circle cx="41" cy="6" r="5" fill="{b}"/><circle cx="73" cy="6" r="5" fill="{b}"/>'
        + f'<path d="M80 111 Q80 117 72 117 L14 117 Q6 117 9 111 Q13 105 36 105 L72 105 Q80 106 80 111 Z" fill="{b}"/>'
        + f'<circle cx="29" cy="84" r="22" fill="{a}"/>'
        + '<path d="M29 84 m-2 -2 a3 3 0 1 1 4 4 a7 7 0 0 1 -10 -8 a11 11 0 0 1 16 12 a15 15 0 0 1 -21 -15"'
          ' fill="none" stroke-width="2.6"/>'
        + _limb("M46 88 L37 99", b, 8) + _paw(37, 99, b, 6)
        + _limb(f"M68 84 L{hand[0]} {hand[1]}", b, 8) + _paw(*hand, b)
        + f'<ellipse cx="59" cy="90" rx="18" ry="20" fill="{b}"/>'
        + f'<circle cx="57" cy="41" r="25" fill="{b}"/>'
        + _eyes(47, 67, 41) + _blush(39, 75, 50, blush) + _smile(57, 48, 8)
    )
    return body, _paw(*hand, b)


def _mushroom(a, b, k, blush):
    hand = HANDS["mushroom"]
    body = (
        _arms(b, hand, start=(62, 86), left=((38, 86), (25, 97)))
        + _feet(b, y=112, gap=10, rx=9, ry=5.5)
        + f'<ellipse cx="50" cy="92" rx="18" ry="17" fill="{b}"/>'
        + f'<ellipse cx="50" cy="57" rx="23" ry="19" fill="{b}"/>'
        + f'<path d="M8 46 Q2 4 50 4 Q98 4 92 46 Q50 56 8 46 Z" fill="{a}"/>'
        + '<circle cx="30" cy="26" r="7" fill="#fff" stroke-width="2.4"/><circle cx="54" cy="15" r="5" fill="#fff" stroke-width="2.4"/>'
          '<circle cx="74" cy="30" r="6.5" fill="#fff" stroke-width="2.4"/><circle cx="50" cy="37" r="4" fill="#fff" stroke-width="2.4"/>'
          '<circle cx="15" cy="40" r="3.5" fill="#fff" stroke-width="2.2"/><circle cx="87" cy="42" r="3" fill="#fff" stroke-width="2.2"/>'
        + _eyes(41, 59, 60) + _blush(33, 67, 68, blush) + _smile(50, 66, 7)
    )
    return body, _paw(*hand, b)


def _sun(a, b, k, blush):
    hand = HANDS["sun"]
    cx, cy = 50, 50
    rays = ""
    for deg in (0, 60, 120, 180, 210, 240, 270, 300, 330):
        t = math.radians(deg)
        p = [(cx + r * math.cos(t + d), cy + r * math.sin(t + d)) for r, d in ((30, -0.2), (44, 0), (30, 0.2))]
        rays += '<path d="M{:.1f} {:.1f} L{:.1f} {:.1f} L{:.1f} {:.1f} Z" fill="{}"/>'.format(*p[0], *p[1], *p[2], a)
    body = (
        rays
        + '<path d="M42 78 L40 106 M58 78 L60 106" fill="none" stroke-width="4"/>'
        + _feet(k("#FFB347"), y=111, gap=12, rx=9, ry=5.5)
        + '<path d="M26 64 L14 74" fill="none" stroke-width="4"/>' + _paw(14, 74, a, 6)
        + f'<path d="M74 64 L{hand[0]} {hand[1]}" fill="none" stroke-width="4"/>' + _paw(*hand, a)
        + f'<circle cx="{cx}" cy="{cy}" r="29" fill="{a}"/>'
        + _eyes(40, 60, 48) + _blush(31, 69, 57, blush) + _smile(50, 55, 10)
    )
    return body, _paw(*hand, a)


def _cloud(a, b, k, blush):
    hand = HANDS["cloud"]
    blob = ("M26 96 A11 11 0 0 1 18 76 A13 13 0 0 1 26 52 A16 16 0 0 1 54 32 A13 13 0 0 1 72 49 "
            "A10 10 0 0 1 73 70 A11 11 0 0 1 66 92 Q46 99 26 96 Z")
    body = (
        _limb("M39 96 L39 106", a, 8) + _limb("M61 94 L61 106", a, 8)
        + _feet(a, y=111, gap=11, rx=9, ry=5.5)
        + _limb("M26 82 L8 92", a, 8) + _paw(8, 92, a, 6)
        + _limb(f"M66 82 L{hand[0]} {hand[1]}", a, 8) + _paw(*hand, a)
        + f'<path d="{blob}" fill="{a}"/>'
        + _eyes(37, 57, 64) + _blush(29, 65, 72, blush) + _smile(47, 71, 8)
    )
    return body, _paw(*hand, a)


def _flower(a, b, k, blush):
    hand = HANDS["flower"]
    pot = k("#E8956B")
    petals = "".join(f'<ellipse cx="50" cy="15" rx="10" ry="13" fill="{a}" transform="rotate({r} 50 36)"/>'
                     for r in range(0, 360, 45))
    body = (
        _limb("M50 60 L50 96", b, 6)
        + f'<path d="M50 86 Q36 94 22 82 Q36 72 50 86 Z" fill="{b}"/>'
        + '<path d="M48 85 Q36 82 28 82" fill="none" stroke-width="2"/>'
        + f'<path d="M50 84 Q68 88 {hand[0] - 2} {hand[1] + 3} Q66 66 50 84 Z" fill="{b}"/>'
        + '<path d="M53 82 Q66 78 78 74" fill="none" stroke-width="2"/>'
        + _paw(*hand, b, 6.5)
        + f'<path d="M34 100 H66 L62 116 H38 Z" fill="{pot}"/><rect x="30" y="93" width="40" height="9" rx="3" fill="{pot}"/>'
        + petals
        + f'<circle cx="50" cy="36" r="17" fill="{k("#FFE08A")}"/>'
        + _eyes(43, 57, 35, 3.2) + _blush(37, 63, 42, blush, 3.6) + _smile(50, 41, 6)
    )
    return body, _paw(*hand, b, 6.5)


def _ladybug(a, b, k, blush):
    hand = HANDS["ladybug"]
    dark = k("#4A4A4A")
    line = "#fff" if blush else INK
    body = (
        _arms(dark, hand, w=7)
        + _limb("M42 102 L40 109", dark, 6) + _limb("M58 102 L60 109", dark, 6)
        + _feet(dark, y=112, gap=12, rx=7.5, ry=4.8)
        + f'<ellipse cx="50" cy="88" rx="22" ry="20" fill="{a}"/>'
        + '<path d="M50 70 V107" fill="none" stroke-width="2.6"/>'
        + f'<circle cx="39" cy="82" r="4.5" fill="{dark}" stroke-width="2"/><circle cx="61" cy="82" r="4.5" fill="{dark}" stroke-width="2"/>'
          f'<circle cx="38" cy="96" r="3.5" fill="{dark}" stroke-width="2"/><circle cx="62" cy="96" r="3.5" fill="{dark}" stroke-width="2"/>'
        + '<path d="M42 20 Q38 10 32 6 M58 20 Q62 10 68 6" fill="none" stroke-width="3"/>'
        + f'<circle cx="31" cy="6" r="4" fill="{dark}"/><circle cx="69" cy="6" r="4" fill="{dark}"/>'
        + f'<circle cx="50" cy="43" r="26" fill="{dark}"/>'
        + '<circle cx="40" cy="42" r="6.5" fill="#fff" stroke-width="2"/><circle cx="60" cy="42" r="6.5" fill="#fff" stroke-width="2"/>'
        + _eyes(41, 61, 43, 3.4) + _blush(30, 70, 52, blush) + _smile(50, 51, 8, line)
    )
    return body, _paw(*hand, dark)


def _fish(a, b, k, blush):
    hand = HANDS["fish"]
    body = (
        f'<path d="M44 94 Q30 102 25 116 Q38 111 50 115 Q62 111 75 116 Q70 102 56 94 Z" fill="{b}"/>'
        + '<path d="M44 104 L38 112 M50 104 V112 M56 104 L62 112" fill="none" stroke-width="2"/>'
        + f'<path d="M40 14 Q44 -1 62 3 Q58 8 60 14 Z" fill="{b}"/>'
        + f'<path d="M24 64 Q8 68 9 86 Q20 82 28 76 Z" fill="{b}"/>'
        + _limb(f"M68 76 L{hand[0]} {hand[1]}", b, 8) + _paw(*hand, b)
        + f'<path d="M50 10 C88 10 88 64 62 98 L38 98 C12 64 12 10 50 10 Z" fill="{a}"/>'
        + f'<ellipse cx="50" cy="78" rx="13" ry="14" fill="{k("#DFF3FF")}" stroke-width="2.4"/>'
        + _eyes(39, 61, 40, 4) + _blush(30, 70, 50, blush) + _smile(50, 48, 8)
    )
    return body, _paw(*hand, b)


def _bird(a, b, k, blush):
    hand = HANDS["bird"]
    paw = f'<ellipse cx="{hand[0]}" cy="{hand[1]}" rx="7.5" ry="6.5" fill="{b}"/>'
    body = (
        '<path d="M44 104 V112 M56 104 V112" fill="none" stroke-width="3.5"/>'
        + '<path d="M44 112 l-5 4 M44 112 v5 M44 112 l5 4 M56 112 l-5 4 M56 112 v5 M56 112 l5 4" fill="none" stroke-width="3"/>'
        + f'<path d="M64 82 Q74 66 {hand[0]} {hand[1] - 4} L{hand[0]} {hand[1] + 4} Q76 82 66 94 Z" fill="{b}"/>' + paw
        + f'<ellipse cx="50" cy="88" rx="21" ry="19" fill="{a}"/>'
        + f'<ellipse cx="50" cy="93" rx="12" ry="11" fill="{k("#FFF6E0")}" stroke-width="2.4"/>'
        + f'<path d="M33 79 Q18 86 21 100 Q31 96 36 88 Z" fill="{b}"/>'
        + f'<path d="M46 20 Q42 4 54 5 Q49 10 51 19 Z M53 19 Q56 8 64 11 Q58 13 57 20 Z" fill="{a}"/>'
        + f'<circle cx="50" cy="43" r="26" fill="{a}"/>'
        + _eyes(39, 61, 42) + _blush(30, 70, 51, blush)
        + f'<path d="M45 47 L55 47 L50 54 Z" fill="{k("#FFB347")}" stroke-width="2.2"/>'
    )
    return body, paw


# name: (drawing, main colour, second colour)
_CAST = {
    "cat": (_cat, "#F7B267", "#FFD6E0"),
    "bunny": (_bunny, "#F3E9FF", "#FFC2D4"),
    "frog": (_frog, "#8ED98A", "#D8F5C8"),
    "bee": (_bee, "#FFD54F", "#4A4A4A"),
    "snail": (_snail, "#C9A2F2", "#BFE9D8"),
    "mushroom": (_mushroom, "#FF7F7F", "#FFF1DC"),
    "sun": (_sun, "#FFD54F", "#FFD54F"),
    "cloud": (_cloud, "#BFE3FF", "#BFE3FF"),
    "flower": (_flower, "#FF9AC1", "#9AD98A"),
    "ladybug": (_ladybug, "#FF6B6B", "#FF6B6B"),
    "fish": (_fish, "#7CC8F2", "#5BA8E0"),
    "bird": (_bird, "#A8D8FF", "#7FB8F0"),
}
NAMES = list(_CAST)

# Where each critter's right paw is, in its 100 by 120 box.
HANDS = {name: (86, 70) for name in NAMES}
HANDS["cloud"] = (88, 70)


def _draw(name: str, colored: bool):
    draw, main, second = _CAST[name]
    if colored:
        return draw(main, second, lambda c: c, BLUSH)
    return draw("#fff", "#fff", lambda c: "#fff", None)


def _svg(width: float, size: float, inner: str) -> str:
    return (f'<svg class="critter" xmlns="http://www.w3.org/2000/svg" width="{size * width / 120:.1f}" height="{size}" '
            f'viewBox="0 0 {width:g} 120" stroke="{INK}" stroke-width="3" stroke-linecap="round" '
            f'stroke-linejoin="round" fill="#fff">{inner}</svg>')


def critter(name: str, size: int = 56, colored: bool = True) -> str:
    """The critter standing in a 100 by 120 box; size is its height in px."""
    return _svg(100, size, _draw(name, colored)[0])


if __name__ == "__main__":
    import sys
    from pathlib import Path
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "critters-preview.html")
    rows = "".join(f'<div style="display:inline-block;text-align:center;margin:8px">{critter(n, 110)}{critter(n, 110, False)}'
                   f'<br>{n}</div>' for n in NAMES)
    out.write_text(f"<!doctype html><meta charset=utf-8><body style='font-family:sans-serif'>{rows}</body>", encoding="utf-8")
    print(out)


from props import PROPS  # noqa: E402

# A prop is shrunk to _HOLD and placed so the point _GRIP of its 100 by 100 box
# sits in the critter's paw, rising up and to the right of it.
_HOLD = 0.6
_GRIP = (30, 84)


def scene(guy: str, prop: str | None = None, size: int = 90, colored: bool = True) -> str:
    """A little guy holding a prop up in its right paw; size is the height in px."""
    body, paw = _draw(guy, colored)
    if not prop:
        return _svg(100, size, body)
    hx, hy = HANDS[guy]
    x, y = hx - _HOLD * _GRIP[0], hy - _HOLD * _GRIP[1]
    width = round(max(100, x + 100 * _HOLD + 3))
    held = f'<g transform="translate({x:.1f} {y:.1f}) scale({_HOLD})">{PROPS[prop]()}</g>'
    return _svg(width, size, body + held + paw)
