"""Poseable little characters that act out the workbook's scenes.

Every character is a rig, not a fixed drawing: a big head, a small round body, two arms with an
elbow and two legs with a knee. A pose puts the hands and feet where they should be and the elbows
and knees bend to reach (two-bone IK), so every pose works for every character. Each character
keeps its own head, body, colours and extras (tail, wings, shell, petals, rays).

    figure("frog", pose="run", face="determined", facing="left", hold="stopwatch",
           wear=["headset"], effects=["sweat", "motion_left"])        -> Figure(svg, anchors)
    svg("cat", 90, pose="kneel", face="worried")                        -> standalone <svg>, 90 px tall
    critter("bee", 56)                                                  -> standing and smiling
    scene("bunny", "clipboard", 90)                                     -> holding a prop up

Local box: x 0..100, y 0..120, feet centred at (50, 116). Solid colours only, thick ink outlines.
colored=False leaves every fill white (blood included) so the page can be coloured in.

Conventions:
- face=None picks the pose's natural face (sleep -> sleepy, fall -> surprised, cpr -> determined ...).
- "hand_r" is the forward hand (it holds a single prop and points); "hand_l" the back hand. After
  facing="left" both are mirrored, so hand_r is then on the viewer's left. hand_front/hand_back alias them.
- walk, run, kneel, cpr, push, peek, bow, lie_down and sleep are drawn side-on; lie_down and sleep lie
  on their back with the head toward the back (left when facing right).
- motion_right means moving right (speed lines trail on the left); motion_left the opposite.
- Extra anchors: "head" (head centre), "crown" (top of the head itself, ears excluded), "sign"/"sign_tl"/
  "sign_br" for hold_sign (the white board, for the stage to write on), "seat" for sit_chair.
- hold={"both": p} with any pose but hold_sign carries p in front with both hands (hold_up/cheer/jump
  raise it); with hold_sign the prop is drawn on the board. carry with no hold carries a cardboard box.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

from props import PROPS

INK = "#2b2b2b"
BLUSH = "#FFB3C1"
BLOOD = "#E0322F"
BLOOD_DARK = "#A3171B"
MOUTH = "#8A3B3B"
TONGUE = "#FF8FA3"
WHITE = "#fff"

NAMES = ["cat", "bunny", "frog", "bee", "snail", "mushroom", "sun", "cloud", "flower", "ladybug", "fish", "bird"]


def _f(v):
    return f"{v:.1f}".rstrip("0").rstrip(".") if isinstance(v, float) else str(v)


def _mul(m, n):
    a, b, c, d, e, f = m
    a2, b2, c2, d2, e2, f2 = n
    return (a * a2 + c * b2, b * a2 + d * b2, a * c2 + c * d2, b * c2 + d * d2,
            a * e2 + c * f2 + e, b * e2 + d * f2 + f)


def _tr(x, y):
    return (1, 0, 0, 1, x, y)


def _rot(deg, cx=0.0, cy=0.0):
    t = math.radians(deg)
    c, s = math.cos(t), math.sin(t)
    return _mul(_mul(_tr(cx, cy), (c, s, -s, c, 0, 0)), _tr(-cx, -cy))


def _sc(sx, sy=None, cx=0.0, cy=0.0):
    sy = sx if sy is None else sy
    return _mul(_mul(_tr(cx, cy), (sx, 0, 0, sy, 0, 0)), _tr(-cx, -cy))


ID = (1, 0, 0, 1, 0, 0)


def _ap(m, p):
    a, b, c, d, e, f = m
    return (a * p[0] + c * p[1] + e, b * p[0] + d * p[1] + f)


def _mstr(m):
    return "matrix(" + " ".join(f"{v:.4f}" for v in m) + ")"


def _g(m, inner, extra=""):
    if not inner:
        return ""
    return f'<g transform="{_mstr(m)}"{extra}>{inner}</g>'


def _P(pts, close=False):
    s = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    return s + (" Z" if close else "")


def _ik(s, t, l1, l2, pole):
    dx, dy = t[0] - s[0], t[1] - s[1]
    d = math.hypot(dx, dy) or 0.001
    d2 = min(max(d, abs(l1 - l2) + 0.01), l1 + l2 - 0.01)
    ux, uy = dx / d, dy / d
    t = (s[0] + ux * d2, s[1] + uy * d2)
    a = math.acos(max(-1.0, min(1.0, (l1 * l1 + d2 * d2 - l2 * l2) / (2 * l1 * d2))))
    best = None
    for sgn in (1, -1):
        ang = math.atan2(uy, ux) + sgn * a
        e = (s[0] + l1 * math.cos(ang), s[1] + l1 * math.sin(ang))
        dist = math.hypot(e[0] - pole[0], e[1] - pole[1])
        if best is None or dist < best[0]:
            best = (dist, e)
    return best[1], t


def _sausage(pts, fill, w):
    d = _P(pts)
    return (f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{w + 6:.1f}"/>'
            f'<path d="{d}" fill="none" stroke="{fill}" stroke-width="{w:.1f}"/>')


# Characters. Every head is drawn around (50, 46) in its own frame (neck at (50, 72)); every body
# around the shared ellipse (50, 88) rx 17 ry 15, so clothes fit every one of them.

PAL = {
    "cat": dict(a="#F9B66E", b="#FFF1DC", ear="#FFB3C1", nose="#FF8FA3", arm="#F9B66E", leg="#F9B66E", foot="#F9B66E"),
    "bunny": dict(a="#E9DCF8", b="#FFFFFF", ear="#FFB3C1", nose="#FF8FA3", arm="#E9DCF8", leg="#E9DCF8", foot="#E9DCF8"),
    "frog": dict(a="#8ED98A", b="#DDF6CF", arm="#8ED98A", leg="#8ED98A", foot="#8ED98A"),
    "bee": dict(a="#FFD54F", b="#4A4A4A", wing="#E3F3FF", arm="#4A4A4A", leg="#4A4A4A", foot="#4A4A4A"),
    "snail": dict(a="#BFE9D8", b="#C9A2F2", b2="#E4D2FA", arm="#BFE9D8", leg="#BFE9D8", foot="#BFE9D8"),
    "mushroom": dict(a="#FF7F7F", b="#FFE2C2", body="#FFF1DC", c="#FFE2C2", arm="#FFF1DC", leg="#FFF1DC", foot="#E8B98A"),
    "sun": dict(a="#FFD54F", ray="#FFB347", b="#FFB347", arm="#FFD54F", leg="#FFD54F", foot="#FF9F45"),
    "cloud": dict(a="#CFE9FF", b="#FFFFFF", arm="#CFE9FF", leg="#CFE9FF", foot="#A8D3F7"),
    "flower": dict(a="#FF9AC1", face="#FFE08A", b="#9AD98A", leaf="#6CC46A", arm="#9AD98A", leg="#9AD98A", foot="#6CC46A"),
    "ladybug": dict(a="#4A4A4A", face="#FFE9DC", b="#FF6B6B", arm="#4A4A4A", leg="#4A4A4A", foot="#4A4A4A"),
    "fish": dict(a="#7CC8F2", b="#DFF3FF", fin="#5BA8E0", arm="#7CC8F2", leg="#7CC8F2", foot="#5BA8E0"),
    "bird": dict(a="#A8D8FF", b="#FFF6E0", beak="#FFB347", crest="#7FB8F0", arm="#A8D8FF", leg="#FFB347", foot="#FFB347"),
}


def _ell(cx, cy, rx, ry, fill, extra=""):
    return f'<ellipse cx="{_f(cx)}" cy="{_f(cy)}" rx="{_f(rx)}" ry="{_f(ry)}" fill="{fill}"{extra}/>'


def _circ(cx, cy, r, fill, extra=""):
    return f'<circle cx="{_f(cx)}" cy="{_f(cy)}" r="{_f(r)}" fill="{fill}"{extra}/>'


def _puffs(circles, fill):
    out = "".join(_circ(x, y, r, fill, f' stroke-width="6"') for x, y, r in circles)
    return out + "".join(_circ(x, y, r, fill, ' stroke="none"') for x, y, r in circles)


def _antennae(c, x1, x2, base_y, top_y, knob):
    return (f'<path d="M{x1 + 6} {base_y} Q{x1 + 2} {top_y + 8} {x1 - 4} {top_y}" fill="none" stroke-width="3"/>'
            f'<path d="M{x2 - 6} {base_y} Q{x2 - 2} {top_y + 8} {x2 + 4} {top_y}" fill="none" stroke-width="3"/>'
            + _circ(x1 - 4, top_y, 4.2, knob) + _circ(x2 + 4, top_y, 4.2, knob))


def _head_cat(c):
    return (f'<path d="M25 36 L26 10 L47 24 Z" fill="{c("a")}"/><path d="M75 36 L74 10 L53 24 Z" fill="{c("a")}"/>'
            f'<path d="M30 28 L30.5 16 L40 22.5 Z" fill="{c("ear")}" stroke-width="2"/>'
            f'<path d="M70 28 L69.5 16 L60 22.5 Z" fill="{c("ear")}" stroke-width="2"/>'
            + _ell(50, 47, 28, 24.5, c("a"))
            + '<path d="M44 24 v5 M50 23 v6.5 M56 24 v5" fill="none" stroke-width="2.4"/>'
            '<path d="M16 46 l9 2.5 M16 54 l9 -1.5 M84 46 l-9 2.5 M84 54 l-9 -1.5" fill="none" stroke-width="2"/>')


def _head_bunny(c):
    ears = ""
    for x, r in ((39, -9), (61, 9)):
        ears += (f'<g transform="rotate({r} {x} 30)">' + _ell(x, 14, 8, 18, c("a"))
                 + _ell(x, 15, 3.6, 12, c("ear"), ' stroke-width="2"') + '</g>')
    return ears + _ell(50, 47, 26, 24.5, c("a"))


def _head_frog(c):
    return (_ell(50, 50, 30, 21, c("a")) + _circ(36, 31, 11.5, c("a")) + _circ(64, 31, 11.5, c("a"))
            + _ell(50, 42, 26, 11, c("a"), ' stroke="none"')
            + _circ(36, 31, 8, WHITE, ' stroke-width="2.2"') + _circ(64, 31, 8, WHITE, ' stroke-width="2.2"'))


def _head_bee(c):
    return _antennae(c, 40, 60, 25, 6, c("b")) + _circ(50, 47, 25.5, c("a"))


def _head_snail(c):
    return (_antennae(c, 40, 60, 26, 5, c("a")) + _circ(50, 47, 25, c("a")))


def _head_mushroom(c):
    spots = "".join(_circ(x, y, r, WHITE, ' stroke-width="2.4"')
                    for x, y, r in ((30, 26, 6.5), (52, 15, 5), (72, 27, 6), (48, 33, 3.6), (16, 38, 3.2), (85, 38, 3)))
    return (_ell(50, 57, 22, 16, c("body"))
            + f'<path d="M7 40 Q3 7 50 7 Q97 7 93 40 Q72 46 50 44 Q28 46 7 40 Z" fill="{c("a")}"/>' + spots)


def _head_sun(c):
    rays = ""
    for k in range(12):
        t = math.radians(k * 30 + 15)
        p = [(50 + r * math.cos(t + dt), 46 + r * math.sin(t + dt)) for r, dt in ((25, -0.2), (38, 0), (25, 0.2))]
        rays += f'<path d="{_P(p, True)}" fill="{c("ray")}"/>'
    return rays + _circ(50, 46, 26, c("a"))


def _head_cloud(c):
    return _puffs([(50, 30, 15), (33, 38, 13), (67, 38, 13), (26, 53, 12), (74, 53, 12), (40, 60, 13), (60, 60, 13),
                   (50, 47, 22)], c("a"))


def _head_flower(c):
    petals = ""
    for k in range(8):
        a = k * 45 + 22.5
        petals += (f'<g transform="rotate({a} 50 46)">' + _ell(50, 22.5, 10.5, 12.5, c("a")) + '</g>')
    return petals + _circ(50, 46, 20, c("face"))


def _head_ladybug(c):
    return (_antennae(c, 40, 60, 25, 6, c("a")) + _circ(50, 47, 25.5, c("a"))
            + f'<path d="M28 50 Q28 32 50 33 Q72 32 72 50 Q72 68 50 69 Q28 68 28 50 Z" fill="{c("face")}"/>')


def _head_fish(c):
    return (f'<path d="M34 26 Q42 6 64 6 Q58 16 62 26 Z" fill="{c("fin")}"/>'
            + _circ(50, 47, 25.5, c("a"))
            + '<path d="M70 40 q5 7 0 14" fill="none" stroke-width="2.2"/>')


def _head_bird(c):
    return (_ell(43, 17, 4.5, 9, c("crest"), ' transform="rotate(-25 43 24)"')
            + _ell(57, 17, 4.5, 9, c("crest"), ' transform="rotate(25 57 24)"')
            + _ell(50, 13, 5, 11, c("crest"))
            + _circ(50, 47, 25.5, c("a")))


def _body_plain(c, belly=True):
    out = _ell(50, 88, 17, 15, c("body"))
    if belly:
        out += _ell(50, 92, 10, 8.5, c("b"), ' stroke-width="2.4"')
    return out


def _body_bee(c):
    return (_ell(50, 88, 17, 15, c("a"))
            + f'<path d="M34.2 82 Q50 85 65.8 82 L66.8 89 Q50 92 33.2 89 Z" fill="{c("b")}" stroke-width="2.2"/>'
            + f'<path d="M35.5 96 Q50 99 64.5 96 Q60 102 50 103 Q40 102 35.5 96 Z" fill="{c("b")}" stroke-width="2.2"/>')


def _body_sun(c):
    return _ell(50, 88, 17, 15, c("a")) + _circ(50, 91, 8, c("b"), ' stroke-width="2.4"')


def _body_cloud(c):
    return _puffs([(50, 86, 15), (38, 94, 9), (50, 97, 9), (62, 94, 9)], c("a"))


def _body_flower(c):
    return (_ell(50, 88, 17, 15, c("b"))
            + '<path d="M50 76 V100" fill="none" stroke-width="2.2"/>'
            + f'<path d="M50 92 Q58 82 64 86 Q60 96 50 92 Z" fill="{c("leaf")}" stroke-width="2.2"/>')


def _body_ladybug(c):
    spots = "".join(_circ(x, y, r, c("a"), ' stroke="none"') for x, y, r in ((42, 82, 3.2), (59, 81, 3), (40, 94, 3.4),
                                                                              (60, 94, 3.2)))
    return _ell(50, 88, 17, 15, c("b")) + '<path d="M50 74 V103" fill="none" stroke-width="2.4"/>' + spots


def _body_fish(c):
    return (_ell(50, 88, 17, 15, c("a")) + _ell(50, 92, 10, 8.5, c("b"), ' stroke-width="2.4"')
            + '<path d="M44 82 q3 3 6 0 q3 3 6 0" fill="none" stroke-width="2"/>')


def _behind_cat(c):
    d = "M38 99 C26 106 12 102 12 90 C12 80 20 76 25 81"
    return (f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="13"/>'
            f'<path d="{d}" fill="none" stroke="{c("a")}" stroke-width="7"/>'
            '<path d="M13.5 93 l5 -1.5 M15 99 l4.5 -3.5" fill="none" stroke-width="2"/>')


def _behind_bunny(c):
    return _circ(32, 100, 7.5, c("b"))


def _behind_bee(c):
    return (_ell(29, 74, 8, 13, c("wing"), ' transform="rotate(-50 29 74)"')
            + _ell(71, 74, 8, 13, c("wing"), ' transform="rotate(50 71 74)"')
            + f'<path d="M46 101 L50 109 L54 101 Z" fill="{c("b")}" stroke-width="2.4"/>')


def _behind_snail(c):
    return (_circ(31, 84, 19, c("b"))
            + '<path d="M31 84 m-2 -2 a3 3 0 1 1 4 4 a7 7 0 0 1 -10 -8 a11 11 0 0 1 16 12 a15 15 0 0 1 -21 -15"'
              ' fill="none" stroke-width="2.6"/>')


def _behind_flower(c):
    return f'<path d="M36 94 Q22 98 18 88 Q28 82 38 88 Z" fill="{c("leaf")}"/>'


def _behind_fish(c):
    return (f'<path d="M36 94 Q24 88 16 78 Q14 92 20 98 Q14 106 18 116 Q26 104 38 100 Z" fill="{c("fin")}"/>')


def _behind_bird(c):
    return (f'<path d="M36 96 L18 94 L24 100 L16 104 L26 106 L22 111 L38 102 Z" fill="{c("crest")}"/>')


def _nose_cat(c, x, y):
    return f'<path d="M{x - 3.2:.1f} {y - 1.5:.1f} h6.4 l-3.2 3.6 Z" fill="{c("nose")}" stroke-width="2"/>'


def _nose_bunny(c, x, y):
    return _ell(x, y - 0.5, 3.2, 2.3, c("nose"), ' stroke-width="2"')


CHARS = {
    "cat": dict(head=_head_cat, body=_body_plain, behind=_behind_cat, nose=_nose_cat,
                face=dict(ex=10, ey=46, my=56, by=54, bx=17), hat=(23, 19), top=10),
    "bunny": dict(head=_head_bunny, body=_body_plain, behind=_behind_bunny, nose=_nose_bunny,
                  face=dict(ex=10, ey=46, my=56, by=54, bx=16), hat=(24, 18), top=-2),
    "frog": dict(head=_head_frog, body=_body_plain, behind=None, foot="web",
                 face=dict(ex=14, ey=31, my=52, by=53, bx=20, ms=1.5, eye_in_bulb=True), hat=(17, 22), top=19),
    "bee": dict(head=_head_bee, body=_body_bee, behind=_behind_bee,
                face=dict(ex=10, ey=46, my=56, by=54, bx=16), hat=(22, 18), top=2),
    "snail": dict(head=_head_snail, body=_body_plain, behind=_behind_snail,
                  face=dict(ex=10, ey=46, my=56, by=54, bx=16), hat=(22, 17), top=1),
    "mushroom": dict(head=_head_mushroom, body=_body_plain, behind=None,
                     face=dict(ex=9, ey=57, my=64, by=63, bx=15, s=0.9, brow=5.5), hat=(8, 20), top=7, cap=True),
    "sun": dict(head=_head_sun, body=_body_sun, behind=None,
                face=dict(ex=10, ey=45, my=55, by=53, bx=16), hat=(20, 18), top=8),
    "cloud": dict(head=_head_cloud, body=_body_cloud, behind=None,
                  face=dict(ex=10, ey=47, my=57, by=55, bx=17), hat=(16, 16), top=15),
    "flower": dict(head=_head_flower, body=_body_flower, behind=_behind_flower,
                   face=dict(ex=8, ey=45, my=53, by=51, bx=13, s=0.85), hat=(12, 13), top=10),
    "ladybug": dict(head=_head_ladybug, body=_body_ladybug, behind=None,
                    face=dict(ex=9.5, ey=49, my=59, by=57, bx=15), hat=(22, 18), top=2),
    "fish": dict(head=_head_fish, body=_body_fish, behind=_behind_fish,
                 face=dict(ex=10, ey=46, my=56, by=54, bx=16), hat=(22, 18), top=6),
    "bird": dict(head=_head_bird, body=_body_plain, behind=_behind_bird, foot="bird", beak=True,
                 face=dict(ex=10, ey=45, my=55, by=54, bx=17), hat=(22, 18), top=4),
}


HEAD_BOX = {'cat': (20, 10, 80, 72), 'bunny': (24, -4, 76, 72), 'frog': (19, 19, 81, 71), 'bee': (24, 1, 76, 73), 'snail': (24, 0, 76, 72), 'mushroom': (5, 7, 95, 72), 'sun': (12, 8, 88, 84), 'cloud': (13, 15, 87, 74), 'flower': (14, 10, 86, 82), 'ladybug': (24, 1, 76, 73), 'fish': (24, 5, 76, 73), 'bird': (24, 3, 76, 73)}


# Faces: eyes, brows, mouth and blush, drawn in the head frame.

FACES = {
    "happy": dict(eyes="dot", mouth="smile", blush=True),
    "excited": dict(eyes="sparkle", brows="up", mouth="open", blush=True),
    "thinking": dict(eyes="look_up", brows="one_up", mouth="hmm"),
    "surprised": dict(eyes="ring", brows="high", mouth="O"),
    "worried": dict(eyes="dot", brows="worried", mouth="wavy"),
    "proud": dict(eyes="arc", brows="up", mouth="smug", blush=True),
    "sleepy": dict(eyes="closed", mouth="o_small", blush=True),
    "confused": dict(eyes="uneven", brows="confused", mouth="wavy_side"),
    "sad": dict(eyes="teary", brows="worried", mouth="frown"),
    "hurt": dict(eyes="squeeze", brows="pain", mouth="grimace"),
    "determined": dict(eyes="focus", brows="angry", mouth="firm"),
    "laughing": dict(eyes="arc", mouth="laugh", blush=True),
    "neutral": dict(eyes="dot", mouth="flat"),
    "scared": dict(eyes="ring_small", brows="worried", mouth="scream"),
    "angry": dict(eyes="dot", brows="angry", mouth="frown_teeth"),
    "wink": dict(eyes="wink", mouth="tongue", blush=True),
    "dizzy": dict(eyes="spiral", mouth="wavy"),
    "love": dict(eyes="heart", mouth="open_small", blush=True),
    "tired": dict(eyes="half", mouth="flat"),
    "calm": dict(eyes="closed", mouth="smile", blush=True),
}


def _eye(kind, x, y, s, side, c, colored):
    r = 3.9 * s
    w = WHITE
    if kind == "dot":
        return _circ(x, y, r, INK, ' stroke="none"') + _circ(x + r * 0.35, y - r * 0.4, r * 0.34, w, ' stroke="none"')
    if kind == "look_up":
        return (_circ(x, y, r, INK, ' stroke="none"') + _circ(x + r * 0.5, y - r * 0.55, r * 0.36, w, ' stroke="none"'))
    if kind == "sparkle":
        R = r * 1.3
        return (_circ(x, y, R, INK, ' stroke="none"') + _circ(x + R * 0.35, y - R * 0.38, R * 0.36, w, ' stroke="none"')
                + _circ(x - R * 0.35, y + R * 0.4, R * 0.18, w, ' stroke="none"'))
    if kind == "ring":
        return _circ(x, y, r * 1.45, w, ' stroke-width="2.2"') + _circ(x, y, r * 0.75, INK, ' stroke="none"')
    if kind == "ring_small":
        return _circ(x, y, r * 1.45, w, ' stroke-width="2.2"') + _circ(x, y + 0.5, r * 0.42, INK, ' stroke="none"')
    if kind == "arc":
        return f'<path d="M{x - r * 1.2:.1f} {y + r * 0.5:.1f} Q{x:.1f} {y - r * 1.5:.1f} {x + r * 1.2:.1f} {y + r * 0.5:.1f}" fill="none" stroke-width="2.6"/>'
    if kind == "closed":
        return f'<path d="M{x - r * 1.2:.1f} {y - r * 0.2:.1f} Q{x:.1f} {y + r * 1.3:.1f} {x + r * 1.2:.1f} {y - r * 0.2:.1f}" fill="none" stroke-width="2.6"/>'
    if kind == "squeeze":
        d = 1 if side < 0 else -1
        return (f'<path d="M{x - d * r:.1f} {y - r:.1f} L{x + d * r:.1f} {y:.1f} L{x - d * r:.1f} {y + r:.1f}" '
                f'fill="none" stroke-width="2.6"/>')
    if kind == "teary":
        R = r * 1.15
        return (_circ(x, y, R, INK, ' stroke="none"') + _circ(x + R * 0.3, y - R * 0.35, R * 0.42, w, ' stroke="none"')
                + _circ(x - R * 0.35, y + R * 0.35, R * 0.2, w, ' stroke="none"'))
    if kind == "focus":
        return (f'<path d="M{x - r:.1f} {y - r * 0.2:.1f} A{r:.1f} {r:.1f} 0 0 0 {x + r:.1f} {y - r * 0.2:.1f} Z" '
                f'fill="{INK}" stroke-width="2.4"/>'
                + _circ(x + r * 0.35, y + r * 0.25, r * 0.28, w, ' stroke="none"'))
    if kind == "half":
        return (f'<path d="M{x - r:.1f} {y:.1f} A{r:.1f} {r:.1f} 0 0 0 {x + r:.1f} {y:.1f} Z" fill="{INK}" stroke-width="2.2"/>'
                f'<path d="M{x - r * 1.3:.1f} {y - r * 0.1:.1f} H{x + r * 1.3:.1f}" stroke-width="2.4"/>')
    if kind == "uneven":
        rr = r * (1.25 if side > 0 else 0.8)
        return _circ(x, y, rr, INK, ' stroke="none"') + _circ(x + rr * 0.35, y - rr * 0.4, rr * 0.33, w, ' stroke="none"')
    if kind == "wink":
        return _eye("dot" if side < 0 else "arc", x, y, s, side, c, colored)
    if kind == "spiral":
        return (f'<path d="M{x:.1f} {y:.1f} m-0.8 0 a1.2 1.2 0 1 1 1.8 1 a2.6 2.6 0 1 1 -3.6 -3.2 a4 4 0 1 1 1.5 7.4" '
                f'fill="none" stroke-width="1.9"/>')
    if kind == "heart":
        h = r * 1.4
        col = "#FF5C8A" if colored else w
        return (f'<path d="M{x:.1f} {y + h * 0.75:.1f} C{x - h * 1.4:.1f} {y - h * 0.1:.1f} {x - h * 0.6:.1f} {y - h * 1.1:.1f} '
                f'{x:.1f} {y - h * 0.35:.1f} C{x + h * 0.6:.1f} {y - h * 1.1:.1f} {x + h * 1.4:.1f} {y - h * 0.1:.1f} '
                f'{x:.1f} {y + h * 0.75:.1f} Z" fill="{col}" stroke-width="2"/>')
    return ""


def _brow(kind, x, y, s, side):
    w = 4.2 * s
    inner = -side
    if kind == "up":
        return f'<path d="M{x - w:.1f} {y + 0.6:.1f} Q{x:.1f} {y - 2.4:.1f} {x + w:.1f} {y + 0.6:.1f}" fill="none" stroke-width="2.4"/>'
    if kind == "high":
        return f'<path d="M{x - w:.1f} {y - 1:.1f} Q{x:.1f} {y - 5:.1f} {x + w:.1f} {y - 1:.1f}" fill="none" stroke-width="2.4"/>'
    if kind in ("worried", "pain"):
        lift = 3.4 if kind == "worried" else 2.6
        yi, yo = y - lift, y + 0.8
        xi, xo = x + inner * w, x - inner * w
        return f'<path d="M{xo:.1f} {yo:.1f} L{xi:.1f} {yi:.1f}" stroke-width="2.6"/>'
    if kind == "angry":
        yi, yo = y + 2.2, y - 1.8
        xi, xo = x + inner * w, x - inner * w
        return f'<path d="M{xo:.1f} {yo:.1f} L{xi:.1f} {yi:.1f}" stroke-width="2.8"/>'
    if kind == "one_up":
        if side > 0:
            return f'<path d="M{x - w:.1f} {y - 1.5:.1f} Q{x:.1f} {y - 5.5:.1f} {x + w:.1f} {y - 2.5:.1f}" fill="none" stroke-width="2.4"/>'
        return f'<path d="M{x - w:.1f} {y + 0.8:.1f} L{x + w:.1f} {y + 0.8:.1f}" stroke-width="2.4"/>'
    if kind == "confused":
        if side > 0:
            return f'<path d="M{x - w:.1f} {y - 2:.1f} Q{x:.1f} {y - 6:.1f} {x + w:.1f} {y - 2:.1f}" fill="none" stroke-width="2.4"/>'
        return f'<path d="M{x - w:.1f} {y - 1:.1f} L{x + w:.1f} {y + 2:.1f}" stroke-width="2.4"/>'
    return ""


def _mouth(kind, x, y, s, colored):
    m = MOUTH if colored else WHITE
    t = TONGUE if colored else WHITE
    w = 4.2 * s
    if kind == "smile":
        return f'<path d="M{x - w:.1f} {y - 1:.1f} Q{x:.1f} {y + w * 0.95:.1f} {x + w:.1f} {y - 1:.1f}" fill="none" stroke-width="2.6"/>'
    if kind in ("open", "laugh"):
        W = w * (1.25 if kind == "open" else 1.5)
        H = W * (1.05 if kind == "open" else 1.15)
        return (f'<path d="M{x - W:.1f} {y - 1.5:.1f} H{x + W:.1f} Q{x + W:.1f} {y + H:.1f} {x:.1f} {y + H:.1f} '
                f'Q{x - W:.1f} {y + H:.1f} {x - W:.1f} {y - 1.5:.1f} Z" fill="{m}" stroke-width="2.4"/>'
                f'<path d="M{x - W * 0.55:.1f} {y + H * 0.82:.1f} Q{x:.1f} {y + H * 0.2:.1f} {x + W * 0.55:.1f} {y + H * 0.82:.1f} '
                f'Q{x:.1f} {y + H * 1.02:.1f} {x - W * 0.55:.1f} {y + H * 0.82:.1f} Z" fill="{t}" stroke="none"/>')
    if kind == "open_small":
        W = w * 0.9
        return (f'<path d="M{x - W:.1f} {y - 1:.1f} H{x + W:.1f} Q{x + W:.1f} {y + W * 1.1:.1f} {x:.1f} {y + W * 1.1:.1f} '
                f'Q{x - W:.1f} {y + W * 1.1:.1f} {x - W:.1f} {y - 1:.1f} Z" fill="{m}" stroke-width="2.2"/>')
    if kind == "O":
        return _ell(x, y + 2, w * 0.62, w * 0.85, m, ' stroke-width="2.4"')
    if kind == "scream":
        return (f'<path d="M{x - w * 0.8:.1f} {y + 4:.1f} Q{x - w * 0.8:.1f} {y - 1.5:.1f} {x:.1f} {y - 1.5:.1f} '
                f'Q{x + w * 0.8:.1f} {y - 1.5:.1f} {x + w * 0.8:.1f} {y + 4:.1f} Q{x + w * 0.8:.1f} {y + 7:.1f} {x:.1f} {y + 7:.1f} '
                f'Q{x - w * 0.8:.1f} {y + 7:.1f} {x - w * 0.8:.1f} {y + 4:.1f} Z" fill="{m}" stroke-width="2.4"/>')
    if kind == "o_small":
        return _ell(x, y + 1, 1.9 * s, 2.2 * s, m, ' stroke-width="2"')
    if kind == "hmm":
        return f'<path d="M{x - w * 0.3:.1f} {y + 1.2:.1f} Q{x + w * 0.5:.1f} {y + 0.2:.1f} {x + w * 1.1:.1f} {y - 0.6:.1f}" fill="none" stroke-width="2.6"/>'
    if kind == "wavy":
        return (f'<path d="M{x - w:.1f} {y + 1.5:.1f} q{w / 4:.1f} -2.4 {w / 2:.1f} 0 t{w / 2:.1f} 0 t{w / 2:.1f} 0 t{w / 2:.1f} 0" '
                f'fill="none" stroke-width="2.4"/>')
    if kind == "wavy_side":
        return (f'<path d="M{x - w * 0.6:.1f} {y + 2.5:.1f} q{w / 4:.1f} -2.4 {w / 2:.1f} 0 t{w / 2:.1f} -1 t{w / 2:.1f} -1" '
                f'fill="none" stroke-width="2.4"/>')
    if kind == "frown":
        return f'<path d="M{x - w:.1f} {y + 3:.1f} Q{x:.1f} {y - 2:.1f} {x + w:.1f} {y + 3:.1f}" fill="none" stroke-width="2.6"/>'
    if kind == "grimace":
        W, H = w * 1.25, 3.6
        return (f'<rect x="{x - W:.1f}" y="{y - 0.5:.1f}" width="{2 * W:.1f}" height="{H * 2:.1f}" rx="{H:.1f}" fill="{WHITE}" stroke-width="2.4"/>'
                f'<path d="M{x - W + 1:.1f} {y + H - 0.5:.1f} H{x + W - 1:.1f} M{x - W / 3:.1f} {y:.1f} V{y + 2 * H - 1:.1f} '
                f'M{x + W / 3:.1f} {y:.1f} V{y + 2 * H - 1:.1f}" stroke-width="1.6"/>')
    if kind == "frown_teeth":
        W = w * 1.1
        return (f'<path d="M{x - W:.1f} {y + 5:.1f} Q{x - W:.1f} {y - 1:.1f} {x:.1f} {y - 1:.1f} Q{x + W:.1f} {y - 1:.1f} {x + W:.1f} {y + 5:.1f} Z" '
                f'fill="{WHITE}" stroke-width="2.4"/><path d="M{x - W + 1.5:.1f} {y + 2.4:.1f} H{x + W - 1.5:.1f}" stroke-width="1.6"/>')
    if kind == "firm":
        return f'<path d="M{x - w * 0.8:.1f} {y + 1.6:.1f} Q{x:.1f} {y - 0.2:.1f} {x + w * 0.8:.1f} {y + 1.6:.1f}" fill="none" stroke-width="2.8"/>'
    if kind == "flat":
        return f'<path d="M{x - w * 0.7:.1f} {y + 1:.1f} H{x + w * 0.7:.1f}" stroke-width="2.6"/>'
    if kind == "smug":
        return f'<path d="M{x - w:.1f} {y:.1f} Q{x - w * 0.1:.1f} {y + w * 0.9:.1f} {x + w * 1.1:.1f} {y - 2.2:.1f}" fill="none" stroke-width="2.6"/>'
    if kind == "tongue":
        return (f'<path d="M{x - w:.1f} {y - 1:.1f} Q{x:.1f} {y + w * 0.9:.1f} {x + w:.1f} {y - 1:.1f}" fill="none" stroke-width="2.6"/>'
                f'<path d="M{x + 0.2:.1f} {y + 2.4:.1f} q0.4 4.5 3.2 4 q2.6 -0.4 1.8 -5.2" fill="{t}" stroke-width="2"/>')
    return ""


def _beak(kind, x, y, colored, c):
    fill = c("beak")
    open_ = kind in ("open", "laugh", "O", "scream", "grimace", "open_small", "frown_teeth", "tongue")
    if open_:
        return (f'<path d="M{x - 6:.1f} {y - 4:.1f} Q{x + 4:.1f} {y - 5:.1f} {x + 9:.1f} {y - 1:.1f} L{x - 5:.1f} {y + 0.5:.1f} Z" fill="{fill}" stroke-width="2.3"/>'
                f'<path d="M{x - 5:.1f} {y + 3:.1f} L{x + 6:.1f} {y + 4.5:.1f} Q{x + 1:.1f} {y + 9:.1f} {x - 5:.1f} {y + 7:.1f} Z" fill="{fill}" stroke-width="2.3"/>')
    sad = kind in ("frown", "wavy", "wavy_side", "flat", "firm")
    tip = 4 if sad else 2
    return (f'<path d="M{x - 6:.1f} {y - 3.5:.1f} Q{x + 4:.1f} {y - 4:.1f} {x + 9:.1f} {y + tip - 1:.1f} Q{x + 2:.1f} {y + 5:.1f} {x - 5:.1f} {y + 4:.1f} Z" '
            f'fill="{fill}" stroke-width="2.3"/><path d="M{x - 5:.1f} {y + 0.5:.1f} L{x + 7:.1f} {y + tip - 0.5:.1f}" stroke-width="1.6"/>')


def _face(name, face, c, colored, shift):
    spec = FACES.get(face) or FACES["happy"]
    fp = CHARS[name]["face"]
    s = fp.get("s", 1.0)
    ms = fp.get("ms", 1.0) * s
    cx = 50 + shift
    out = ""
    if spec.get("blush") and colored:
        out += "".join(_ell(cx + sd * fp["bx"], fp["by"], 5 * s, 3 * s, BLUSH, ' stroke="none"') for sd in (-1, 1))
    eyes = spec["eyes"]
    ex, ey = fp["ex"], fp["ey"]
    bulb = fp.get("eye_in_bulb")
    for sd in (-1, 1):
        x = cx + sd * ex
        if bulb:
            x = 50 + sd * 14 + shift * 0.4
        out += _eye(eyes, x, ey, s * (1.05 if bulb else 1), sd, c, colored)
        if spec.get("brows"):
            by = ey - (12.5 if bulb else fp.get("brow", 8 * s))
            out += _brow(spec["brows"], x, by, s, sd)
    mouth = spec["mouth"]
    nose = CHARS[name].get("nose")
    my = fp["my"]
    if CHARS[name].get("beak"):
        out += _beak(mouth, cx + 1, my - 2, colored, c)
        return out
    if nose:
        out += nose(c, cx, my - 3.5)
        my += 1.5
    out += _mouth(mouth, cx, my, ms, colored)
    return out


# Wearables.

WEAR = ["nurse_cap", "grad_cap", "glasses", "backpack", "cape", "hard_hat", "headset", "scarf", "chef_hat", "crown",
        "gloves", "stethoscope_neck", "face_mask", "bow", "party_hat", "vest", "helmet"]
GLOVE = "#8FC1F5"


def _hat(kind, name, c, colored):
    hy, hw = CHARS[name]["hat"]
    x = 50
    k = (lambda col: col) if colored else (lambda col: WHITE)
    if kind == "nurse_cap":
        w = min(hw, 17)
        return (f'<path d="M{x - w} {hy + 4} L{x - w + 3} {hy - 9} Q{x} {hy - 14} {x + w - 3} {hy - 9} L{x + w} {hy + 4} '
                f'Q{x} {hy} {x - w} {hy + 4} Z" fill="{WHITE}"/>'
                f'<path d="M{x - 2.5} {hy - 10} h5 v3.5 h3.5 v5 h-3.5 v3.5 h-5 v-3.5 h-3.5 v-5 h3.5 Z" fill="{k("#FF5A5A")}" stroke-width="1.8"/>')
    if kind == "grad_cap":
        return (f'<path d="M{x - 13} {hy - 4} L{x - 13} {hy + 4} Q{x} {hy + 8} {x + 13} {hy + 4} L{x + 13} {hy - 4} Z" fill="{k("#3A3A4A")}"/>'
                f'<path d="M{x - 27} {hy - 7} L{x} {hy - 17} L{x + 27} {hy - 7} L{x} {hy + 3} Z" fill="{k("#3A3A4A")}"/>'
                f'<path d="M{x} {hy - 7} L{x + 19} {hy - 3} V{hy + 8}" fill="none" stroke="{INK}" stroke-width="2"/>'
                + _circ(x + 19, hy + 10, 3, k("#FFD54F"), ' stroke-width="2"') + _circ(x, hy - 7, 2, k("#FFD54F"), ' stroke-width="1.6"'))
    if kind == "hard_hat":
        w = max(hw, 20)
        return (f'<path d="M{x - w + 4} {hy + 6} Q{x - w + 4} {hy - 16} {x} {hy - 16} Q{x + w - 4} {hy - 16} {x + w - 4} {hy + 6} Z" fill="{k("#FFD23F")}"/>'
                f'<path d="M{x - w - 3} {hy + 6} H{x + w + 3} Q{x + w + 4} {hy + 11} {x + w} {hy + 11} H{x - w} Q{x - w - 4} {hy + 11} {x - w - 3} {hy + 6} Z" fill="{k("#FFD23F")}"/>'
                f'<path d="M{x - 4} {hy - 15} V{hy + 5} M{x + 4} {hy - 15} V{hy + 5}" stroke-width="2"/>'
                f'<path d="M{x - 4} {hy - 15} Q{x} {hy - 17} {x + 4} {hy - 15}" fill="none" stroke-width="2"/>')
    if kind == "helmet":
        w = max(hw, 20)
        return (f'<path d="M{x - w - 2} {hy + 9} Q{x - w - 2} {hy - 15} {x} {hy - 15} Q{x + w + 2} {hy - 15} {x + w + 2} {hy + 9} '
                f'Q{x} {hy + 3} {x - w - 2} {hy + 9} Z" fill="{k("#FF7F7F")}"/>'
                f'<path d="M{x - 8} {hy - 13} Q{x - 6} {hy + 2} {x - 9} {hy + 5} M{x + 8} {hy - 13} Q{x + 6} {hy + 2} {x + 9} {hy + 5}" fill="none" stroke-width="2"/>')
    if kind == "chef_hat":
        return (f'<path d="M{x - 13} {hy + 5} V{hy - 4} H{x + 13} V{hy + 5} Q{x} {hy + 8} {x - 13} {hy + 5} Z" fill="{WHITE}"/>'
                + _puffs([(x - 10, hy - 12, 8), (x + 10, hy - 12, 8), (x, hy - 18, 10)], WHITE)
                + f'<path d="M{x - 13} {hy - 4} H{x + 13}" stroke-width="2.4"/>')
    if kind == "crown":
        return (f'<path d="M{x - 14} {hy + 4} L{x - 16} {hy - 12} L{x - 7} {hy - 4} L{x} {hy - 16} L{x + 7} {hy - 4} '
                f'L{x + 16} {hy - 12} L{x + 14} {hy + 4} Q{x} {hy + 7} {x - 14} {hy + 4} Z" fill="{k("#FFD23F")}"/>'
                + _circ(x, hy - 2, 2.6, k("#FF6B8A"), ' stroke-width="1.8"')
                + _circ(x - 16, hy - 13, 2.2, k("#FFD23F"), ' stroke-width="1.8"') + _circ(x + 16, hy - 13, 2.2, k("#FFD23F"), ' stroke-width="1.8"')
                + _circ(x, hy - 17, 2.2, k("#FFD23F"), ' stroke-width="1.8"'))
    if kind == "party_hat":
        return (f'<path d="M{x - 11} {hy + 4} L{x + 3} {hy - 22} L{x + 12} {hy + 3} Q{x} {hy + 7} {x - 11} {hy + 4} Z" fill="{k("#B9A2F2")}"/>'
                f'<path d="M{x - 6} {hy - 6} l12 4 M{x - 2} {hy - 14} l7 3" stroke-width="2.2"/>'
                + _circ(x + 3, hy - 23, 3.6, k("#FFD23F"), ' stroke-width="2"'))
    if kind == "bow":
        bx, by = x + 15, hy + 3
        return (f'<path d="M{bx} {by} L{bx - 11} {by - 7} Q{bx - 13} {by} {bx - 11} {by + 7} Z" fill="{k("#FF6B9A")}"/>'
                f'<path d="M{bx} {by} L{bx + 11} {by - 7} Q{bx + 13} {by} {bx + 11} {by + 7} Z" fill="{k("#FF6B9A")}"/>'
                + _circ(bx, by, 3.4, k("#FF6B9A"), ' stroke-width="2.2"'))
    return ""


def _glasses(name, shift):
    fp = CHARS[name]["face"]
    s = fp.get("s", 1)
    if fp.get("eye_in_bulb"):
        xs = [50 - 14 + shift * 0.4, 50 + 14 + shift * 0.4]
        r = 9.5
    else:
        xs = [50 + shift - fp["ex"] * 1.0, 50 + shift + fp["ex"] * 1.0]
        r = 7 * s
    y = fp["ey"]
    out = "".join(_circ(x, y, r, "none", ' stroke-width="2.4"') for x in xs)
    gap_l, gap_r = xs[0] + r, xs[1] - r
    out += f'<path d="M{gap_l:.1f} {y - 1:.1f} Q{(gap_l + gap_r) / 2:.1f} {y - 4:.1f} {gap_r:.1f} {y - 1:.1f}" fill="none" stroke-width="2.2"/>'
    out += f'<path d="M{xs[0] - r:.1f} {y - 1:.1f} l-5 -2 M{xs[1] + r:.1f} {y - 1:.1f} l5 -2" stroke-width="2.2"/>'
    return out


def _face_mask(name, shift, colored):
    fp = CHARS[name]["face"]
    s = fp.get("s", 1)
    cx, my = 50 + shift, fp["my"]
    w, h = 13 * s * fp.get("ms", 1), 8 * s
    col = "#BFE6F5" if colored else WHITE
    return (f'<path d="M{cx - w - 6:.1f} {my - 6:.1f} L{cx - w:.1f} {my - h * 0.5:.1f} M{cx + w + 6:.1f} {my - 6:.1f} L{cx + w:.1f} {my - h * 0.5:.1f}" stroke-width="1.8"/>'
            f'<rect x="{cx - w:.1f}" y="{my - h * 0.8:.1f}" width="{2 * w:.1f}" height="{h * 1.6:.1f}" rx="{h * 0.5:.1f}" fill="{col}" stroke-width="2.4"/>'
            f'<path d="M{cx - w + 2:.1f} {my - 1:.1f} H{cx + w - 2:.1f} M{cx - w + 2:.1f} {my + 3:.1f} H{cx + w - 2:.1f}" stroke-width="1.6"/>')


def _headset(name, colored):
    hy, hw = CHARS[name]["hat"]
    fp = CHARS[name]["face"]
    col = "#555" if colored else WHITE
    ex = 27
    return (f'<path d="M{50 - ex} {fp["ey"] - 2} Q{50 - ex} {hy - 6} 50 {hy - 6} Q{50 + ex} {hy - 6} {50 + ex} {fp["ey"] - 2}" fill="none" stroke="{INK}" stroke-width="7"/>'
            f'<path d="M{50 - ex} {fp["ey"] - 2} Q{50 - ex} {hy - 6} 50 {hy - 6} Q{50 + ex} {hy - 6} {50 + ex} {fp["ey"] - 2}" fill="none" stroke="{col}" stroke-width="3"/>'
            + f'<rect x="{50 + ex - 4}" y="{fp["ey"] - 7}" width="9" height="14" rx="4" fill="{col}"/>'
            + f'<rect x="{50 - ex - 5}" y="{fp["ey"] - 7}" width="9" height="14" rx="4" fill="{col}"/>'
            + f'<path d="M{50 + ex} {fp["ey"] + 5} Q{50 + ex - 2} {fp["my"] + 6} {50 + 12} {fp["my"] + 3}" fill="none" stroke-width="2.2"/>'
            + _circ(50 + 11, fp["my"] + 3, 2.6, col, ' stroke-width="2"'))


def _scarf(colored):
    col = "#FF7F7F" if colored else WHITE
    return (f'<path d="M33 71 Q50 78 67 71 Q69 77 66 80 Q50 86 34 80 Q31 77 33 71 Z" fill="{col}"/>'
            f'<path d="M57 79 L62 96 L54 97 L52 81 Z" fill="{col}"/>'
            f'<path d="M55 96 v3 M58.5 95.5 v3 M61.5 95 v3" stroke-width="1.8"/>')


def _stethoscope(colored):
    tube = "#5A6B7A" if colored else WHITE
    metal = "#C8C8C8" if colored else WHITE
    d = "M36 74 Q34 88 44 90 M64 74 Q66 88 56 90 M44 90 Q50 92 56 90 M56 90 Q60 96 58 100"
    return (f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="5.5"/>'
            f'<path d="{d}" fill="none" stroke="{tube}" stroke-width="2.2"/>'
            + _circ(58, 102, 4, metal, ' stroke-width="2.2"') + _circ(58, 102, 1.6, INK, ' stroke="none"'))


def _vest(colored):
    col = "#FF9F45" if colored else WHITE
    stripe = "#FFF59A" if colored else WHITE
    return (f'<path d="M37 77 Q33 84 34 92 Q36 101 45 103 L45 77 Q41 75 37 77 Z" fill="{col}"/>'
            f'<path d="M63 77 Q67 84 66 92 Q64 101 55 103 L55 77 Q59 75 63 77 Z" fill="{col}"/>'
            f'<path d="M34.5 90 H45 M55 90 H65.5" stroke="{INK}" stroke-width="5"/>'
            f'<path d="M35 90 H44.5 M55.5 90 H65" stroke="{stripe}" stroke-width="2.2"/>')


def _backpack_back(colored):
    col = "#5BBF8A" if colored else WHITE
    return (f'<rect x="17" y="72" width="28" height="32" rx="8" fill="{col}"/>'
            f'<path d="M17 82 Q31 76 45 82" fill="none" stroke-width="2.2"/>'
            f'<rect x="14" y="88" width="12" height="12" rx="3.5" fill="{col}" stroke-width="2.2"/>')


def _backpack_front(colored):
    col = "#3E9F6E" if colored else WHITE
    return (f'<path d="M38 76 Q37 86 39 98" fill="none" stroke="{INK}" stroke-width="6"/>'
            f'<path d="M38 76 Q37 86 39 98" fill="none" stroke="{col}" stroke-width="2.5"/>'
            f'<path d="M62 76 Q63 86 61 98" fill="none" stroke="{INK}" stroke-width="6"/>'
            f'<path d="M62 76 Q63 86 61 98" fill="none" stroke="{col}" stroke-width="2.5"/>')


def _cape_back(colored):
    col = "#E8505B" if colored else WHITE
    return f'<path d="M38 73 Q24 90 16 112 Q28 117 38 111 Q50 117 62 111 Q72 117 84 112 Q76 90 62 73 Z" fill="{col}"/>'


def _cape_front(colored):
    col = "#E8505B" if colored else WHITE
    return (f'<path d="M37 73 Q50 79 63 73" fill="none" stroke="{INK}" stroke-width="6"/>'
            f'<path d="M37 73 Q50 79 63 73" fill="none" stroke="{col}" stroke-width="2.5"/>'
            + _circ(50, 77, 3, "#FFD23F" if colored else WHITE, ' stroke-width="2"'))


# Poses. Hands are given in the torso frame (shoulders at (37, 80) and (63, 80)), feet in the
# world frame (ground at y 116). "f" is the forward arm/leg (the viewer's right when facing right),
# "b" the back one. Each limb: (target, pole) where the pole is roughly where the elbow/knee goes.

SH_F, SH_B = (63.0, 80.0), (37.0, 80.0)
HIP_F, HIP_B = (57.0, 99.0), (43.0, 99.0)
ARM = (11.0, 10.0)
LEG = (8.5, 8.5)
HAND_R = 5.6

_REST_F = ((75, 98), (74, 87))
_REST_B = ((25, 98), (26, 87))
SIDE = dict(side=True, layer_f="front", leg_f_front=True, sh_f=(52.0, 80.0), sh_b=(58.0, 78.0),
            hip_f=(49.0, 100.0), hip_b=(55.0, 99.0))
_FEET = dict(leg_f=((58, 112), (60, 104)), leg_b=((42, 112), (40, 104)))
_HIP_HAND_B = ((32, 92), (24, 84))

POSES = {
    "stand": dict(arm_f=_REST_F, arm_b=_REST_B, tilt=3, **_FEET),
    "wave": dict(arm_f=((80, 58), (82, 76)), hand_f="open", arm_b=_REST_B, tilt=7, **_FEET),
    "point": dict(arm_f=((86, 74), (76, 75)), hand_f="point", arm_b=_HIP_HAND_B, lean=4, tilt=-2,
                  leg_f=((61, 112), (63, 104)), leg_b=((41, 112), (39, 104))),
    "cheer": dict(arm_f=((78, 56), (76, 70)), arm_b=((22, 56), (24, 70)), hand_f="open", hand_b="open",
                  lift=5, leg_f=((62, 110), (66, 104)), leg_b=((38, 110), (34, 104))),
    "think": dict(arm_f=((58, 69), (72, 84)), layer_f="front", arm_b=_HIP_HAND_B,
                  tilt=-10, head_dx=-1, **_FEET),
    "walk": dict(SIDE, arm_f=((74, 95), (66, 92)), arm_b=((34, 93), (44, 88)), lean=4, tilt=2, bob=-1,
                 leg_f=((65, 112), (64, 103)), leg_b=((38, 111), (42, 104)), foot_b=-15, foot_f=6),
    "run": dict(SIDE, arm_f=((78, 77), (66, 92)), arm_b=((30, 86), (42, 80)), lean=15, tilt=4, lift=4,
                leg_f=((70, 104), (70, 94)), leg_b=((30, 104), (40, 111)), foot_b=-50, foot_f=8),
    "jump": dict(arm_f=((80, 58), (78, 72)), arm_b=((20, 58), (22, 72)), hand_f="open", hand_b="open", lift=16,
                 leg_f=((64, 106), (68, 98)), leg_b=((36, 106), (32, 98)), foot_f=-15, foot_b=15, air=True),
    "sit": dict(arm_f=((68, 99), (72, 90)), arm_b=((28, 104), (26, 94)), drop=14, legs_front=True,
                leg_f=((76, 113), (68, 102)), leg_b=((70, 114), (60, 104)), tilt=3),
    "sit_chair": dict(arm_f=((66, 96), (72, 90)), layer_f="front", arm_b=((34, 96), (28, 90)), drop=8, legs_front=True,
                      leg_f=((67, 116), (66, 104)), leg_b=((57, 116), (58, 104)), tilt=2),
    "carry": dict(arm_f=((72, 90), (74, 82)), arm_b=((28, 90), (26, 82)), lean=-4, carry=True,
                  leg_f=((60, 112), (62, 104)), leg_b=((40, 112), (38, 104))),
    "hold_sign": dict(arm_f=((76, 73), (76, 88)), arm_b=((24, 73), (24, 88)), sign=True, tilt=4, **_FEET),
    "hug": dict(arm_f=((86, 72), (78, 86)), arm_b=((14, 72), (22, 86)), hand_f="open", hand_b="open",
                lean=8, tilt=8, leg_f=((60, 112), (62, 104)), leg_b=((41, 112), (39, 104))),
    "high_five": dict(arm_f=((80, 56), (84, 72)), hand_f="open_big", arm_b=((30, 90), (26, 84)), lean=6, tilt=6,
                      leg_f=((63, 112), (65, 104)), leg_b=((40, 112), (38, 104))),
    "sleep": dict(SIDE, arm_f=((62, 92), (60, 82)), arm_b=((64, 90), (64, 80)), rot=-90, tilt=22,
                  leg_f=((60, 114), (68, 102)), leg_b=((64, 115), (72, 104))),
    "lie_down": dict(SIDE, arm_f=((54, 101), (46, 92)), arm_b=((60, 99), (52, 90)), rot=-90, tilt=24,
                     leg_f=((49, 117), (52, 108)), leg_b=((55, 117), (58, 108))),
    "fall": dict(arm_f=((82, 60), (80, 74)), arm_b=((22, 66), (16, 78)), hand_f="open", hand_b="open", rot=-32,
                 lift=14, air=True, leg_f=((74, 100), (70, 108)), leg_b=((50, 116), (40, 108)), foot_f=-40, tilt=-10),
    "peek": dict(SIDE, arm_f=((82, 86), (70, 92)), arm_b=((85, 79), (74, 82)), lean=24, tilt=12,
                 leg_f=((60, 112), (60, 104)), leg_b=((38, 108), (44, 108)), foot_b=-30),
    "hold_up": dict(arm_f=((76, 60), (82, 74)), arm_b=_HIP_HAND_B, tilt=-5, **_FEET),
    "shrug": dict(arm_f=((84, 76), (74, 90)), arm_b=((16, 76), (26, 90)), hand_f="open", hand_b="open", tilt=10,
                  **_FEET),
    "kneel": dict(SIDE, arm_f=((84, 105), (72, 90)), arm_b=((89, 99), (78, 86)), lean=14, tilt=8, drop=7,
                  leg_f=((70, 112), (68, 98)), leg_b=((30, 112), (46, 117)), foot_b=-80, ground_x=True,
                  hand_f="open", hand_b="open"),
    "cpr": dict(SIDE, arm_f=((76, 113), (82, 96)), arm_b=((79, 111), (85, 94)), lean=28, tilt=10, drop=9,
                hand_f="open", hand_b="open", leg_f=((32, 113), (50, 118)), leg_b=((37, 112), (55, 118)),
                foot_b=-80, foot_f=-80, ground_x=True),
    "push": dict(SIDE, arm_f=((88, 82), (76, 84)), arm_b=((87, 75), (76, 76)), hand_f="open", hand_b="open",
                 lean=20, tilt=4, leg_f=((32, 112), (38, 104)), leg_b=((64, 112), (64, 103)), foot_f=-25),
    "hands_hips": dict(arm_f=((68, 92), (78, 84)), arm_b=_HIP_HAND_B, tilt=-6, leg_f=((61, 112), (64, 104)),
                       leg_b=((39, 112), (36, 104))),
    "dance": dict(arm_f=((80, 58), (80, 74)), arm_b=((22, 90), (22, 80)), hand_f="open", lean=-8, tilt=-10,
                  leg_f=((70, 106), (68, 98)), leg_b=((44, 112), (40, 104)), foot_f=-20, lift=2),
    "bow": dict(SIDE, arm_f=((56, 99), (60, 90)), arm_b=((60, 97), (64, 88)), lean=40, tilt=6,
                leg_f=((50, 112), (52, 104)), leg_b=((56, 112), (58, 104))),
}


# Effects that sit on the body follow every turn of it; the others float around it.

BODY_EFFECTS = {"wound_arm", "wound_head", "bruise", "bandage_head", "sling", "cast_leg", "tears", "wound_leg",
                "blood_drip"}
EFFECTS = ["sweat", "sparkles", "hearts", "question", "exclaim", "zzz", "motion_left", "motion_right", "dust",
           "shadow", "shiver", "steam", "blood_drip", "wound_arm", "wound_head", "bruise", "bandage_head", "sling",
           "cast_leg", "tears", "wound_leg", "dizzy_stars", "notes", "anger"]

_DEFAULT_FACE = {"sleep": "sleepy", "fall": "surprised", "lie_down": "calm", "think": "thinking", "cheer": "excited",
                 "jump": "excited", "shrug": "confused", "cpr": "determined",
                 "push": "determined", "peek": "surprised", "kneel": "worried", "bow": "calm",
                 "hands_hips": "proud", "run": "determined", "high_five": "excited", "hug": "calm",
                 "dance": "laughing", "hold_up": "proud"}

GRIPS = {
    "pencil": ((30, 84), 0.5, 0), "magnifier": ((80, 82), 0.55, 0), "megaphone": ((42, 70), 0.6, 0),
    "paintbrush": ((22, 84), 0.5, 0), "flag": ((32, 88), 0.6, 0), "wrench": ((22, 80), 0.5, 0),
    "hammer": ((50, 88), 0.5, 0), "screwdriver": ((30, 78), 0.48, 0), "flashlight": ((24, 50), 0.55, 0),
    "balloon": ((50, 94), 0.6, 0), "umbrella": ((50, 94), 0.62, 0), "magic_wand": ((24, 80), 0.53, 0),
    "thermometer": ((30, 78), 0.5, 0), "syringe": ((30, 78), 0.5, 0), "microphone": ((50, 88), 0.48, 0),
    "trauma_shears": ((30, 78), 0.5, 0), "penlight": ((30, 78), 0.48, 0), "broom": ((50, 50), 0.62, 0),
    "butterfly_net": ((30, 84), 0.62, 0), "shovel": ((50, 40), 0.62, 0), "key": ((20, 50), 0.46, 0),
    "stopwatch": ((50, 84), 0.48, 0), "clipboard": ((22, 70), 0.53, 0), "first_aid_kit": ((50, 22), 0.53, 0),
    "crutch": ((50, 60), 0.62, 0), "lightbulb": ((50, 86), 0.5, 0), "trophy": ((50, 88), 0.53, 0),
    "toolbox": ((50, 30), 0.53, 0), "suitcase": ((50, 26), 0.55, 0), "bucket": ((50, 30), 0.53, 0),
    "shopping_bag": ((50, 24), 0.53, 0), "lollipop": ((50, 94), 0.5, 0), "candle": ((50, 88), 0.43, 0),
    "kite": ((50, 94), 0.6, 0), "whistle": ((50, 70), 0.38, 0), "phone": ((50, 70), 0.43, 0),
    "book": ((50, 80), 0.53, 0), "envelope": ((20, 60), 0.48, 0), "ice_pack": ((50, 70), 0.48, 0),
    "bandage": ((50, 60), 0.46, 0), "pill_bottle": ((50, 80), 0.43, 0), "water_bottle": ((50, 80), 0.48, 0),
}
_GRIP_DEFAULT = ((50, 86), 0.5, 0)
FLIP_RIGHT = {"magnifier", "flashlight", "key", "envelope"}


@dataclass
class Figure:
    svg: str
    anchors: dict = field(default_factory=dict)


def _hand(kind, p, along, fill):
    x, y = p
    if kind in ("open", "open_big"):
        r = HAND_R + (1.2 if kind == "open_big" else 0.4)
        ang = math.atan2(along[1], along[0])
        fing = ""
        for k in (-0.75, -0.25, 0.25, 0.75):
            a = ang + k * 0.75
            fx, fy = x + math.cos(a) * r * 0.95, y + math.sin(a) * r * 0.95
            fing += _circ(fx, fy, r * 0.42, fill, ' stroke-width="2.4"')
        th = ang + 1.6
        fing += _circ(x + math.cos(th) * r * 0.9, y + math.sin(th) * r * 0.9, r * 0.38, fill, ' stroke-width="2.4"')
        return fing + _circ(x, y, r, fill) + "".join(
            _circ(x + math.cos(ang + k * 0.75) * r * 0.95, y + math.sin(ang + k * 0.75) * r * 0.95, r * 0.42 - 1.1, fill, ' stroke="none"')
            for k in (-0.75, -0.25, 0.25, 0.75))
    if kind == "point":
        ang = math.atan2(along[1], along[0])
        fx, fy = x + math.cos(ang) * 8.5, y + math.sin(ang) * 8.5
        return (_sausage([(x, y), (fx, fy)], fill, 3.4) + _circ(x, y, HAND_R, fill))
    return _circ(x, y, HAND_R, fill)


def _foot(kind, ankle, ang, fill, colored):
    x, y = ankle
    if kind == "web":
        return (f'<g transform="translate({x:.1f} {y:.1f}) rotate({ang:.1f})">'
                f'<path d="M-6 0 Q-6 -5 2 -5 Q10 -5 11 1 Q11 5 8 4 Q6 7 3 4 Q0 7 -2 4 Q-5 6 -6 3 Z" fill="{fill}"/></g>')
    if kind == "bird":
        return (f'<g transform="translate({x:.1f} {y:.1f}) rotate({ang:.1f})">'
                f'<path d="M0 -1 L9 3 M0 -1 L5 5 M0 -1 L-4 4" fill="none" stroke="{INK}" stroke-width="5"/>'
                f'<path d="M0 -1 L9 3 M0 -1 L5 5 M0 -1 L-4 4" fill="none" stroke="{fill}" stroke-width="2"/></g>')
    return (f'<g transform="translate({x:.1f} {y:.1f}) rotate({ang:.1f})">'
            f'<path d="M-6 3.5 Q-7 -4 1 -4.5 Q9 -4.5 10 2 Q10 4.5 7 4.5 H-4 Q-6 4.5 -6 3.5 Z" fill="{fill}"/></g>')


def _norm_hold(hold):
    if hold is None:
        return {}
    if isinstance(hold, str):
        return {"right": hold}
    return {k: v for k, v in dict(hold).items() if v}


def _prop_svg(prop, colored):
    fn = PROPS.get(prop)
    if fn is None:
        return ""
    s = fn()
    if not colored:
        s = _whiten(s)
    return s


def _whiten(s):
    import re
    def fix(m):
        v = m.group(2)
        if v.lower() in ("none",):
            return m.group(0)
        if v.lower() in (INK, "#2b2b2b", "#222", "#333", "#000", "black"):
            return m.group(0) if m.group(1) == "stroke" else f'{m.group(1)}="{v}"'
        return f'{m.group(1)}="{WHITE}"' if m.group(1) == "fill" else f'{m.group(1)}="{INK}"'
    return re.sub(r'\b(fill|stroke)="([^"]+)"', fix, s)


def _place_prop(prop, grip_world, colored, scale=None, rot=0.0, flip=False, big=1.0, ground=None):
    (gx, gy), s0, r0 = GRIPS.get(prop, _GRIP_DEFAULT)
    s = (scale or s0) * big
    m = _mul(_mul(_tr(*grip_world), _rot(rot + r0)), _sc(s))
    if flip:
        m = _mul(m, _sc(-1, 1))
    m = _mul(m, _tr(-gx, -gy))
    if ground is not None:
        low = max(_ap(m, (x, y))[1] for x in (10, 50, 90) for y in (80, 92))
        if low > ground:
            m = _mul(_tr(0, ground - low), m)
    sw = 3 / s * 0.8
    return _g(m, _prop_svg(prop, colored), f' stroke-width="{sw:.2f}"')


def _box(colored):
    col = "#E0B07A" if colored else WHITE
    return (f'<rect x="8" y="22" width="84" height="66" rx="4" fill="{col}"/>'
            f'<path d="M8 22 L20 10 H80 L92 22" fill="{col}"/><path d="M38 22 V44 H62 V22" fill="none" stroke-width="3"/>')


def figure(name, pose="stand", face=None, facing="right", hold=None, wear=(), effects=(), colored=True):
    if name not in CHARS:
        raise ValueError(f"unknown character {name!r}")
    P = dict(POSES.get(pose) or POSES["stand"])
    face = face or _DEFAULT_FACE.get(pose, "happy")
    wear = set(wear or ())
    effects = list(effects or ())
    hold = _norm_hold(hold)
    pal = PAL[name]

    def c(key):
        if not colored:
            return WHITE
        if key == "body":
            return pal.get("body", pal["a"])
        return pal.get(key, pal["a"])

    arm_fill = c("arm")
    hand_fill = GLOVE if ("gloves" in wear and colored) else c("arm")

    if "both" in hold and not P.get("sign"):
        if pose in ("hold_up", "cheer", "jump"):
            P["arm_f"], P["arm_b"] = ((70, 60), (80, 74)), ((30, 60), (20, 74))
            P["both_mode"] = "up"
        else:
            P["arm_f"], P["arm_b"] = ((73, 90), (74, 82)), ((27, 90), (26, 82))
            P["both_mode"] = "carry"
            P.pop("layer_f", None)
            P.pop("layer_b", None)
    elif "right" in hold and pose in ("stand", "walk", "sit", "sit_chair", "hands_hips"):
        P["arm_f"] = ((79, 84), (76, 94))
    if "left" in hold and pose in ("stand", "walk", "hands_hips", "point", "hold_up", "wave", "high_five", "sit"):
        P["arm_b"] = ((21, 84), (24, 94))
        P.pop("layer_b", None)
    if "cast_leg" in effects or "wound_leg" in effects:
        P["leg_f_front"] = True
        if not P.get("side") and P["leg_f"][0][1] >= 110:
            (fx_, fy_), pole_ = P["leg_f"]
            P["leg_f"] = ((fx_ + 6, fy_), (pole_[0] + 8, pole_[1]))
    if "blood_drip" in effects and not any(w in effects for w in ("wound_head", "wound_arm", "wound_leg")):
        effects.append("wound_arm")
    if "sling" in effects:
        P["arm_b"] = ((58, 92), (38, 96))
        P["layer_b"] = "front"
        P["hand_b"] = "fist"

    drop = P.get("drop", 0)
    lift = P.get("lift", 0) + P.get("bob", 0)
    root = _tr(0, drop - lift)
    T = _mul(root, _rot(P.get("lean", 0), 50, 100))
    H = _mul(T, _mul(_rot(P.get("tilt", 0), 50, 72), _tr(P.get("head_dx", 0), 0)))

    def leg(tag, hip):
        tgt, pole = P[f"leg_{tag}"]
        tgt = (tgt[0], tgt[1] - lift)
        pole = (pole[0], pole[1] - lift)
        h = _ap(T, hip)
        knee, ank = _ik(h, tgt, LEG[0], LEG[1], pole)
        return h, knee, ank

    def arm(tag, sh):
        tgt, pole = P[f"arm_{tag}"]
        s = _ap(T, sh)
        el, hand = _ik(s, _ap(T, tgt), ARM[0], ARM[1], _ap(T, pole))
        return s, el, hand

    lf, lb = leg("f", P.get("hip_f", HIP_F)), leg("b", P.get("hip_b", HIP_B))
    af, ab = arm("f", P.get("sh_f", SH_F)), arm("b", P.get("sh_b", SH_B))
    foot_kind = CHARS[name].get("foot", "round")
    leg_fill, foot_fill = c("leg"), c("foot")

    def draw_leg(L, tag):
        h, k, a = L
        out = _sausage([h, k, a], leg_fill, 8.5 if foot_kind != "bird" else 4)
        ang = P.get(f"foot_{tag}", 0)
        out += _foot(foot_kind, a, ang, foot_fill, colored)
        if tag == "f" and "cast_leg" in effects:
            ccol = "#F4F7FB" if colored else WHITE
            top = (h[0] * 0.75 + k[0] * 0.25, h[1] * 0.75 + k[1] * 0.25)
            out += _sausage([top, k, a], ccol, 13) + _foot("round", (a[0], a[1] + 0.5), ang, ccol, colored)
            mx, my = (k[0] + a[0]) / 2, (k[1] + a[1]) / 2
            out += (f'<path d="M{top[0] - 6:.1f} {top[1] + 1:.1f} h12" stroke-width="1.8"/>'
                    f'<path d="M{mx - 4:.1f} {my - 2:.1f} l3 2.5 M{mx:.1f} {my + 2:.1f} l3.5 -1" stroke="{"#FF6B9A" if colored else INK}" stroke-width="1.8"/>')
        if tag == "f" and "wound_leg" in effects:
            mx, my = (k[0] + a[0]) / 2, (k[1] + a[1]) / 2
            out += _wound(mx, my, colored, 1.15)
        return out

    def draw_arm(A, tag):
        s, e, hnd = A
        kind = P.get(f"hand_{tag}", "fist")
        along = (hnd[0] - e[0], hnd[1] - e[1])
        out = _sausage([s, e, hnd], arm_fill, 8)
        out += _hand(kind, hnd, along, hand_fill)
        if tag == "f" and "wound_arm" in effects:
            mx, my = (s[0] + e[0] * 2) / 3 * 0 + (e[0] + hnd[0]) / 2, (e[1] + hnd[1]) / 2
            out += _wound(mx, my, colored, 1.15)
        return out

    behind, front = "", ""
    lying = P.get("rot") in (90, -90)
    if CHARS[name]["behind"] and not (lying and name in ("cat", "bunny", "fish", "bird", "flower", "bee")):
        behind += _g(T, CHARS[name]["behind"](c))
    if "cape" in wear:
        behind = _g(T, _cape_back(colored)) + behind
    if "backpack" in wear:
        behind += _g(T, _backpack_back(colored))

    legs = draw_leg(lb, "b") + ("" if P.get("leg_f_front") else draw_leg(lf, "f"))
    legs_over = draw_leg(lf, "f") if P.get("leg_f_front") else ""
    body = _g(T, CHARS[name]["body"](c))
    if "vest" in wear:
        body += _g(T, _vest(colored))
    if "backpack" in wear:
        body += _g(T, _backpack_front(colored))

    arm_back_layer, arm_front_layer = "", ""
    for A, tag in ((ab, "b"), (af, "f")):
        d = draw_arm(A, tag)
        if P.get(f"layer_{tag}") == "front":
            arm_front_layer += d
        else:
            arm_back_layer += d

    shift = 5.0 if P.get("side") else 2.5
    head_inner = CHARS[name]["head"](c)
    if "bruise" in effects:
        fp = CHARS[name]["face"]
        head_inner += (_ell(50 - fp["bx"] - 2, fp["ey"] - 9, 6, 4.6, "#B48AD9" if colored else WHITE, ' stroke-width="2"')
                       + _ell(50 - fp["bx"] - 2, fp["ey"] - 9, 3, 2.2, "#8E62C2" if colored else WHITE, ' stroke="none"'))
    head_inner += _face(name, face, c, colored, shift)
    if "tears" in effects:
        head_inner += _tears(name, shift, colored)
    if "glasses" in wear:
        head_inner += _glasses(name, shift)
    if "face_mask" in wear:
        head_inner += _face_mask(name, shift, colored)
    if "wound_head" in effects:
        hy, hw = CHARS[name]["hat"]
        head_inner += _wound(*_head_wound_pos(name), colored, 1.25)
    if "bandage_head" in effects:
        head_inner += _bandage_head(name, colored)
    if "headset" in wear:
        head_inner += _headset(name, colored)
    for hat in ("hard_hat", "helmet", "nurse_cap", "chef_hat", "crown", "party_hat", "grad_cap", "bow"):
        if hat in wear:
            head_inner += _hat(hat, name, c, colored)
    head = _g(H, head_inner)

    neckwear = ""
    if "scarf" in wear:
        neckwear += _scarf(colored)
    if "stethoscope_neck" in wear:
        neckwear += _stethoscope(colored)
    if "cape" in wear:
        neckwear += _cape_front(colored)
    neckwear = _g(T, neckwear)

    held = ""
    sign_anchor = None
    grip_hand = {}
    if P.get("sign"):
        hf, hb = af[2], ab[2]
        x0, x1 = hb[0] - 3, hf[0] + 3
        y0 = min(hf[1], hb[1]) - 3
        y1 = y0 + 34
        board = WHITE
        held += (f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{x1 - x0:.1f}" height="{y1 - y0:.1f}" rx="4" fill="{board}"/>')
        sign_anchor = ((x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0)
        p = hold.get("both") or hold.get("right")
        if p:
            held += _place_prop_center(p, ((x0 + x1) / 2, (y0 + y1) / 2), min(x1 - x0, y1 - y0) * 0.85 / 100, colored)
        grip_hand = {"f": True, "b": True}
    elif "both" in hold or P.get("carry"):
        hf, hb = af[2], ab[2]
        cxp, cyp = (hf[0] + hb[0]) / 2, (hf[1] + hb[1]) / 2
        width = abs(hf[0] - hb[0]) + 4
        if "both" in hold:
            held += _place_prop_center(hold["both"], (cxp, cyp - (8 if P.get("both_mode") == "up" else 0)), width / 84,
                                       colored)
        else:
            m = _mul(_tr(cxp, cyp), _mul(_sc(width / 84), _tr(-50, -55)))
            held += _g(m, _box(colored), f' stroke-width="{3 * 84 / width * 0.85:.2f}"')
        grip_hand = {"f": True, "b": True}
    if "right" in hold:
        hnd = af[2]
        rot = 0
        if pose in ("run", "fall", "jump"):
            rot = 0
        big = 1.15 if pose == "hold_up" else 1.0
        held += _place_prop(hold["right"], (hnd[0], hnd[1] + 3), colored, rot=rot, big=big,
                            flip=hold["right"] in FLIP_RIGHT, ground=None if P.get("rot") or P.get("air") else 116)
        grip_hand["f"] = True
    if "left" in hold:
        hnd = ab[2]
        held += _place_prop(hold["left"], (hnd[0], hnd[1] + 3), colored, flip=hold["left"] not in FLIP_RIGHT,
                            ground=None if P.get("rot") or P.get("air") else 116)
        grip_hand["b"] = True
    regrip = ""
    for A, tag in ((ab, "b"), (af, "f")):
        if grip_hand.get(tag):
            s, e, hnd = A
            kind = P.get(f"hand_{tag}", "fist")
            kind = "fist" if kind in ("point",) else kind
            regrip += _hand(kind, hnd, (hnd[0] - e[0], hnd[1] - e[1]), hand_fill)

    sling = ""
    if "sling" in effects:
        s, e, hnd = ab
        scol = WHITE
        sling = (f'<path d="M{e[0] - 3:.1f} {e[1] - 5:.1f} L{hnd[0] + 6:.1f} {hnd[1] - 6:.1f} L{hnd[0] + 4:.1f} {hnd[1] + 6:.1f} '
                 f'Q{e[0]:.1f} {e[1] + 9:.1f} {e[0] - 4:.1f} {e[1] + 3:.1f} Z" fill="{scol}"/>'
                 + _g(T, f'<path d="M38 75 Q50 72 62 76" fill="none" stroke="{INK}" stroke-width="6"/>'
                         f'<path d="M38 75 Q50 72 62 76" fill="none" stroke="{scol}" stroke-width="2.5"/>')
                 + f'<path d="M{hnd[0] + 5:.1f} {hnd[1] - 6:.1f} L{_ap(T, (62, 76))[0]:.1f} {_ap(T, (62, 76))[1]:.1f}" stroke="{INK}" stroke-width="6"/>'
                 f'<path d="M{hnd[0] + 5:.1f} {hnd[1] - 6:.1f} L{_ap(T, (62, 76))[0]:.1f} {_ap(T, (62, 76))[1]:.1f}" stroke="{scol}" stroke-width="2.5"/>')

    legs_front = P.get("legs_front")
    parts = [behind, arm_back_layer]
    if not legs_front:
        parts.append(legs)
    parts += [body]
    if legs_front:
        parts.append(legs)
    parts.append(legs_over)
    parts += [head, neckwear, held, arm_front_layer, regrip, sling]
    inner = "".join(parts)

    body_c = _ap(T, (50, 88))
    x0, y0, x1, y1 = HEAD_BOX[name]
    pts = [_ap(H, (x, y)) for x in (x0, 50, x1) for y in (y0, 46, y1)]
    if name == "snail":
        pts += [_ap(T, p) for p in ((12, 84), (31, 103), (31, 65))]
    pts += [(x, y + 5) for x, y in (lf[2], lb[2])] + [lf[1], lb[1], af[2], ab[2]]
    pts += [_ap(T, (50, 103)), _ap(T, (33, 88)), _ap(T, (67, 88))]

    rotd = P.get("rot", 0)
    G = _rot(rotd, *body_c) if rotd else ID
    gp = [_ap(G, p) for p in pts]
    if rotd:
        maxy = max(y for x, y in gp)
        xs = [x for x, y in gp]
        dx = 50 - (min(xs) + max(xs)) / 2
        dy = 116 + (0 if not P.get("air") else -P.get("lift", 0)) - maxy + 1.5
        if P.get("air"):
            dy = 0
            G = _mul(_tr(0, -P.get("lift", 0) * 0.3), G)
        else:
            G = _mul(_tr(dx, dy), G)
    else:
        feet_y = max(lf[2][1], lb[2][1]) + 4.5
        if not P.get("air") and not P.get("lift"):
            low = max(y for x, y in pts)
            low = max(feet_y, low - 0.5)
            dy = 116.5 - low
            if abs(dy) > 0.01 and (drop or P.get("ground_x")):
                G = _tr(0, dy)
    inner = _g(G, inner) if G != ID else inner

    M = _mul(_tr(100, 0), _sc(-1, 1)) if facing == "left" else ID
    out = _g(M, inner) if M != ID else inner
    W = _mul(M, G)
    hy = CHARS[name]["top"]
    fp = CHARS[name]["face"]
    anchors = {
        "head_top": _ap(_mul(W, H), (50, hy)),
        "mouth": _ap(_mul(W, H), (50 + shift, fp["my"] + 2)),
        "eye_line": _ap(_mul(W, H), (50 + shift, fp["ey"])),
        "head": _ap(_mul(W, H), (50, 46)),
        "crown": _ap(_mul(W, H), (50, CHARS[name]["hat"][0])),
        "hand_r": _ap(W, af[2]),
        "hand_l": _ap(W, ab[2]),
        "feet": _ap(W, ((lf[2][0] + lb[2][0]) / 2, max(lf[2][1], lb[2][1]) + 4)),
        "center": _ap(W, body_c),
    }
    anchors["hand_front"], anchors["hand_back"] = anchors["hand_r"], anchors["hand_l"]
    if not rotd and not P.get("air") and not P.get("lift"):
        anchors["feet"] = (50.0, 116.0) if pose not in ("sit", "kneel", "cpr", "sleep") else anchors["feet"]
    if sign_anchor:
        sx, sy, sw, sh = sign_anchor
        anchors["sign"] = _ap(W, (sx, sy))
        a1, a2 = _ap(W, (sx - sw / 2, sy - sh / 2)), _ap(W, (sx + sw / 2, sy + sh / 2))
        anchors["sign_tl"] = (min(a1[0], a2[0]), min(a1[1], a2[1]))
        anchors["sign_br"] = (max(a1[0], a2[0]), max(a1[1], a2[1]))
    if pose == "sit_chair":
        anchors["seat"] = _ap(W, (50, 103 + drop))
    anchors = {k: (round(v[0], 1), round(v[1], 1)) for k, v in anchors.items()}

    body_fx = "".join(e for e in effects if e in BODY_EFFECTS)
    pre, post = _air_effects(effects, anchors, colored, facing, name, pose, H, W)
    blood = ""
    if "blood_drip" in effects:
        blood = _blood_drip(effects, anchors, af, ab, W, H, name, colored, lf)
    svg_out = (f'<g stroke="{INK}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" fill="#fff">'
               f'{pre}{out}{blood}{post}</g>')
    return Figure(svg_out, anchors)


def _place_prop_center(prop, centre, s, colored):
    m = _mul(_tr(*centre), _mul(_sc(s), _tr(-50, -55)))
    return _g(m, _prop_svg(prop, colored), f' stroke-width="{3 / s * 0.8:.2f}"')


def _head_wound_pos(name):
    fp = CHARS[name]["face"]
    if CHARS[name].get("cap"):
        return 64, 52
    if fp.get("eye_in_bulb"):
        return 62, 42
    return 66, fp["ey"] - 15


def _wound(x, y, colored, s=1.0):
    red = BLOOD if colored else WHITE
    dark = BLOOD_DARK if colored else WHITE
    return (f'<g transform="translate({x:.1f} {y:.1f}) scale({s})">'
            f'<path d="M-6.5 -1.5 Q-4 -6 0 -4 Q4 -6.5 7 -2 Q7.5 3 2 3.5 Q2.5 6 2.5 8.5 Q2.6 11 1 11 Q-0.6 11 -0.4 8.5 Q-0.2 6 -1 4 Q-6 5 -6.5 -1.5 Z" '
            f'fill="{red}" stroke-width="2"/>'
            f'<path d="M-4 -0.5 L-1.5 -2 L1 0 L4 -1.5" fill="none" stroke="{dark if colored else INK}" stroke-width="1.8"/></g>')


def _tears(name, shift, colored):
    fp = CHARS[name]["face"]
    col = "#7CC8F2" if colored else WHITE
    out = ""
    for sd in (-1, 1):
        x = 50 + shift + sd * fp["ex"]
        if fp.get("eye_in_bulb"):
            x = 50 + sd * 14 + shift * 0.4
        y = fp["ey"] + 3
        out += (f'<path d="M{x - 2.5:.1f} {y:.1f} Q{x - 3.5:.1f} {y + 8:.1f} {x - 2:.1f} {y + 14:.1f} Q{x + 1:.1f} {y + 15:.1f} {x + 2:.1f} {y + 12:.1f} '
                f'Q{x + 2.5:.1f} {y + 6:.1f} {x + 2.5:.1f} {y:.1f} Z" fill="{col}" stroke-width="2"/>')
    return out


def _bandage_head(name, colored):
    hy, hw = CHARS[name]["hat"]
    fp = CHARS[name]["face"]
    y = fp["ey"] - 12 if not fp.get("eye_in_bulb") else 40
    if CHARS[name].get("cap"):
        y = 44
    w = 27
    red = "#E0322F" if colored else WHITE
    return (f'<path d="M{50 - w} {y - 3} Q50 {y - 9} {50 + w} {y - 3} L{50 + w} {y + 4} Q50 {y - 2} {50 - w} {y + 4} Z" fill="{WHITE}"/>'
            f'<path d="M{50 - w + 4} {y} Q50 {y - 6} {50 + w - 4} {y}" fill="none" stroke-width="1.4"/>'
            + _ell(62, y - 2, 4, 2.8, red, ' stroke="none"')
            + f'<path d="M{50 - w} {y} l-6 -5 l-1 7 Z M{50 - w} {y + 1} l-5 6 l4 1 Z" fill="{WHITE}" stroke-width="2"/>')


def _blood_drip(effects, A, af, ab, W, H, name, colored, lf):
    red = BLOOD if colored else WHITE
    if "wound_head" in effects:
        wx, wy = _head_wound_pos(name)
        src = _ap(_mul(W, H), (wx + 6, wy + 16))
    elif "wound_arm" in effects or "wound_leg" not in effects:
        s, e, hnd = af
        src = _ap(W, ((e[0] + hnd[0]) / 2 + 1, (e[1] + hnd[1]) / 2 + 3))
    else:
        k, a = lf[1], lf[2]
        src = _ap(W, ((k[0] + a[0]) / 2 + 1, (k[1] + a[1]) / 2 + 3))
    x, y = src
    ground = max(A["feet"][1], 116)
    out = ""
    if abs(A["center"][1] - A["head"][1]) < 18:
        x = A["head"][0] + (A["head"][0] - A["center"][0]) * 0.35
        y = ground + 40
    for k, yy in enumerate((y + 8, y + 18, y + 28, y + 38)):
        if yy < ground - 9:
            xx = x + (k % 2) * 2 - 1
            r = 3.4 - k * 0.3
            out += (f'<path d="M{xx:.1f} {yy - r * 1.9:.1f} Q{xx + r * 1.1:.1f} {yy - r * 0.2:.1f} {xx + r:.1f} {yy + r * 0.4:.1f} '
                    f'A{r:.1f} {r:.1f} 0 1 1 {xx - r:.1f} {yy + r * 0.4:.1f} Q{xx - r * 1.1:.1f} {yy - r * 0.2:.1f} {xx:.1f} {yy - r * 1.9:.1f} Z" '
                    f'fill="{red}" stroke-width="2"/>')
    px = x + 1
    out += (f'<path d="M{px - 13:.1f} {ground + 1:.1f} Q{px - 14:.1f} {ground - 3.5:.1f} {px - 6:.1f} {ground - 3:.1f} Q{px - 1:.1f} {ground - 5.5:.1f} '
            f'{px + 5:.1f} {ground - 3:.1f} Q{px + 14:.1f} {ground - 3.5:.1f} {px + 13:.1f} {ground + 1:.1f} Q{px:.1f} {ground + 4:.1f} {px - 13:.1f} {ground + 1:.1f} Z" '
            f'fill="{red}" stroke-width="2.2"/>'
            + (f'<ellipse cx="{px - 4:.1f}" cy="{ground - 1:.1f}" rx="3" ry="1" fill="{WHITE}" stroke="none"/>' if colored else ""))
    return out


def _star4(x, y, r, fill):
    k = r * 0.32
    return (f'<path d="M{x:.1f} {y - r:.1f} Q{x + k:.1f} {y - k:.1f} {x + r:.1f} {y:.1f} Q{x + k:.1f} {y + k:.1f} {x:.1f} {y + r:.1f} '
            f'Q{x - k:.1f} {y + k:.1f} {x - r:.1f} {y:.1f} Q{x - k:.1f} {y - k:.1f} {x:.1f} {y - r:.1f} Z" fill="{fill}" stroke-width="2"/>')


def _heart(x, y, r, fill):
    return (f'<path d="M{x:.1f} {y + r:.1f} C{x - r * 1.9:.1f} {y - r * 0.2:.1f} {x - r * 0.8:.1f} {y - r * 1.6:.1f} {x:.1f} {y - r * 0.5:.1f} '
            f'C{x + r * 0.8:.1f} {y - r * 1.6:.1f} {x + r * 1.9:.1f} {y - r * 0.2:.1f} {x:.1f} {y + r:.1f} Z" fill="{fill}" stroke-width="2.2"/>')


def _air_effects(effects, A, colored, facing, name, pose, H, W):
    k = (lambda col: col) if colored else (lambda col: WHITE)
    pre, post = "", ""
    hx, hy = A["head"]
    cx_, cy_ = A["crown"]
    fwd = 1 if facing == "right" else -1
    cx, cy = A["center"]
    fx, fy = A["feet"]
    lying = abs(cy - hy) < 18
    side_x = hx + fwd * 30
    top_y = min(cy_, hy - 24)
    for e in effects:
        if e == "shadow":
            ground = 117 if fy < 112 else fy + 1
            col = "#D9D9D9" if colored else WHITE
            sw = ' stroke="none"' if colored else ' stroke-width="1.5"'
            pre += _ell(cx, ground, 30 if lying else 24, 4.5, col, sw)
        elif e == "sweat":
            for x, y, r in ((hx - fwd * 29, hy - 14, 1.0), (hx - fwd * 35, hy - 1, 0.7)):
                post += (f'<path d="M{x:.1f} {y - 10 * r:.1f} Q{x + 7 * r:.1f} {y + 1 * r:.1f} {x:.1f} {y + 5 * r:.1f} '
                         f'Q{x - 7 * r:.1f} {y + 1 * r:.1f} {x:.1f} {y - 10 * r:.1f} Z" fill="{k("#9ED8F5")}" stroke-width="2.2"/>')
        elif e == "sparkles":
            post += (_star4(hx + 32 * fwd, top_y + 2, 8, k("#FFD23F")) + _star4(hx - 33 * fwd, hy - 10, 6, k("#FFD23F"))
                     + _star4(hx + 38 * fwd, hy + 10, 5, k("#FFD23F")) + _star4(hx - 26 * fwd, top_y - 4, 4, k("#FFD23F")))
        elif e == "hearts":
            post += (_heart(side_x, top_y + 4, 7, k("#FF6B9A")) + _heart(hx + 40 * fwd, hy - 6, 5, k("#FF6B9A"))
                     + _heart(hx + 20 * fwd, top_y - 9, 4.2, k("#FF6B9A")))
        elif e == "question":
            x, y, sc = side_x + 2 * fwd, top_y - 2, 1.35
            d = (f"M{x - 5 * sc:.1f} {y - 9 * sc:.1f} Q{x - 5 * sc:.1f} {y - 15 * sc:.1f} {x + 0.5 * sc:.1f} {y - 15 * sc:.1f} "
                 f"Q{x + 6 * sc:.1f} {y - 15 * sc:.1f} {x + 6 * sc:.1f} {y - 10 * sc:.1f} Q{x + 6 * sc:.1f} {y - 6 * sc:.1f} "
                 f"{x + 1 * sc:.1f} {y - 4 * sc:.1f} V{y - 0.5 * sc:.1f}")
            post += (f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="9"/>'
                     f'<path d="{d}" fill="none" stroke="{k("#7FB8F0")}" stroke-width="4.5"/>'
                     + _circ(x + 1 * sc, y + 5.5 * sc, 3.2, k("#7FB8F0"), ' stroke-width="2.2"'))
        elif e == "exclaim":
            x, y = side_x, top_y
            post += (f'<path d="M{x - 4.5:.1f} {y - 22:.1f} H{x + 4.5:.1f} L{x + 2.3:.1f} {y - 3:.1f} H{x - 2.3:.1f} Z" fill="{k("#FF5A5A")}" stroke-width="2.4"/>'
                     + _circ(x, y + 3, 3.2, k("#FF5A5A"), ' stroke-width="2.2"'))
        elif e == "zzz":
            x, y = (hx + 16 * fwd, hy - 30) if lying else (side_x - 6 * fwd, top_y + 4)
            for dx, dy, sz in ((0, 0, 7), (10, -12, 9), (22, -26, 11)):
                X, Y = x + dx * fwd, y + dy
                d = f"M{X - sz / 2:.1f} {Y - sz / 2:.1f} H{X + sz / 2:.1f} L{X - sz / 2:.1f} {Y + sz / 2:.1f} H{X + sz / 2:.1f}"
                post += (f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="6.5"/>'
                         f'<path d="{d}" fill="none" stroke="{k("#B9A2F2")}" stroke-width="2.6"/>')
        elif e in ("motion_left", "motion_right"):
            d = 1 if e == "motion_right" else -1
            x0 = cx - d * 30
            for i, (yy, ln) in enumerate(((hy - 6, 14), (cy - 14, 22), (cy + 2, 18), (cy + 16, 12))):
                xs = x0 - d * (i % 2) * 5
                pre += f'<path d="M{xs:.1f} {yy:.1f} H{xs - d * ln:.1f}" stroke-width="3"/>'
        elif e == "dust":
            x = fx - fwd * 22
            pre += _puffs([(x, 112, 6.5), (x - fwd * 10, 110, 5.5), (x - fwd * 19, 113, 4), (x + fwd * 4, 115, 3.5)],
                          k("#E8E2D6"))
        elif e == "shiver":
            for sd in (-1, 1):
                x = cx + sd * 30
                post += (f'<path d="M{x:.1f} {cy - 14:.1f} l{sd * 3.5} 4 l{-sd * 3.5} 4 l{sd * 3.5} 4 l{-sd * 3.5} 4 l{sd * 3.5} 4" fill="none" stroke-width="2.4"/>'
                         f'<path d="M{x + sd * 7:.1f} {cy - 8:.1f} l{sd * 3.5} 4 l{-sd * 3.5} 4 l{sd * 3.5} 4" fill="none" stroke-width="2.4"/>')
        elif e == "steam":
            for sd in (-1, 1):
                x, y = hx + sd * 31, hy - 8
                post += _puffs([(x, y, 5.5), (x + sd * 6, y - 8, 4.5), (x + sd * 4, y - 16, 3.5)], k("#F2F2F2"))
        elif e == "anger":
            x, y, q = side_x - 2 * fwd, top_y + 8, 1.4
            d = (f"M{x - 6 * q:.1f} {y - 2 * q:.1f} q{4 * q:.1f} 0 {4 * q:.1f} {-4 * q:.1f} M{x + 6 * q:.1f} {y - 2 * q:.1f} q{-4 * q:.1f} 0 {-4 * q:.1f} {-4 * q:.1f} "
                 f"M{x - 6 * q:.1f} {y + 2 * q:.1f} q{4 * q:.1f} 0 {4 * q:.1f} {4 * q:.1f} M{x + 6 * q:.1f} {y + 2 * q:.1f} q{-4 * q:.1f} 0 {-4 * q:.1f} {4 * q:.1f}")
            post += (f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="6.5"/>'
                     f'<path d="{d}" fill="none" stroke="{k("#FF5A5A")}" stroke-width="2.8"/>')
        elif e == "dizzy_stars":
            x, y = cx_, cy_ + 2
            post += (f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="27" ry="7" fill="none" stroke-width="2" stroke-dasharray="3 4"/>'
                     + _star4(x - 22, y + 3, 6.5, k("#FFD23F")) + _star4(x + 6, y + 7, 6, k("#FFD23F"))
                     + _star4(x + 25, y - 2, 5, k("#FFD23F")))
        elif e == "notes":
            x, y = side_x, top_y + 6
            for dx, dy in ((0, 0), (11 * fwd, -13)):
                X, Y = x + dx, y + dy
                post += (f'<path d="M{X + 3.6:.1f} {Y + 7:.1f} V{Y - 6:.1f} l5 2.5" fill="none" stroke-width="2.6"/>'
                         + _ell(X, Y + 7, 4.2, 3.2, k("#7FB8F0"), ' stroke-width="2.2"'))
    return pre, post


def svg(name, size=90, **kw):
    fig = figure(name, **kw)
    w = size * 100 / 120
    return (f'<svg class="critter" xmlns="http://www.w3.org/2000/svg" width="{w:.1f}" height="{size}" '
            f'viewBox="0 0 100 120" style="overflow:visible">{fig.svg}</svg>')


def critter(name, size=56, colored=True):
    return svg(name, size, pose="stand", face="happy", colored=colored)


def scene(guy, prop=None, size=90, colored=True):
    return svg(guy, size, pose="hold_up", hold=prop, colored=colored)
