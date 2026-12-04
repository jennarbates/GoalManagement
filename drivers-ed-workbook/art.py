"""Line art for the driver's ed activity book.

Everything here returns SVG markup as a string. Shapes are white with dark
outlines so they can be coloured in. Nothing uses opacity or rgba, because
transparency makes the printer slow.
"""
import math
import random

K = "#2b2b2b"
FONT = "'Comic Sans MS','Segoe Print',sans-serif"


def svg(w, h, body, width=None, style=""):
    width = width or w
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{width}" '
            f'style="display:block;margin:0 auto;{style}" fill="#fff" stroke="{K}" stroke-width="3" '
            f'stroke-linejoin="round" stroke-linecap="round" font-family="{FONT}">{body}</svg>')


def g(body, x=0, y=0, s=1, rot=0):
    t = f"translate({x} {y})"
    if rot:
        t += f" rotate({rot})"
    if s != 1:
        t += f" scale({s})"
    return f'<g transform="{t}">{body}</g>'


def text(x, y, s, size=14, anchor="middle", weight=700, fill=K, extra=""):
    return (f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" '
            f'fill="{fill}" stroke="none" {extra}>{s}</text>')


def hollow(x, y, s, size=30, anchor="middle", sw=1.4, extra=""):
    """Outlined letters to colour in."""
    return (f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" font-weight="700" '
            f'fill="#fff" stroke="{K}" stroke-width="{sw}" {extra}>{s}</text>')


def rect(x, y, w, h, r=0, sw=3, fill="#fff", extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" stroke-width="{sw}" fill="{fill}" {extra}/>'


def circle(cx, cy, r, sw=3, fill="#fff", extra=""):
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" stroke-width="{sw}" fill="{fill}" {extra}/>'


def ellipse(cx, cy, rx, ry, sw=3, fill="#fff", extra=""):
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" stroke-width="{sw}" fill="{fill}" {extra}/>'


def path(d, sw=3, fill="#fff", extra=""):
    return f'<path d="{d}" stroke-width="{sw}" fill="{fill}" {extra}/>'


def line(x1, y1, x2, y2, sw=3, dash="", extra=""):
    d = f'stroke-dasharray="{dash}"' if dash else ""
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke-width="{sw}" {d} {extra}/>'


def poly(points, sw=3, fill="#fff", extra=""):
    pts = " ".join(f"{round(x, 1)},{round(y, 1)}" for x, y in points)
    return f'<polygon points="{pts}" stroke-width="{sw}" fill="{fill}" {extra}/>'


def arrow(x1, y1, x2, y2, sw=3, head=10, dash=""):
    a = math.atan2(y2 - y1, x2 - x1)
    p1 = (x2 - head * math.cos(a - 0.45), y2 - head * math.sin(a - 0.45))
    p2 = (x2 - head * math.cos(a + 0.45), y2 - head * math.sin(a + 0.45))
    return (line(x1, y1, x2, y2, sw, dash)
            + f'<polyline points="{p1[0]:.1f},{p1[1]:.1f} {x2},{y2} {p2[0]:.1f},{p2[1]:.1f}" fill="none" stroke-width="{sw}"/>')


def fat_arrow(x, y, length=60, rot=0, w=16):
    """A hollow arrow to colour, pointing right before rotation, starting at x, y."""
    L, h = length, w
    pts = [(0, -h / 2), (L - h, -h / 2), (L - h, -h), (L, 0), (L - h, h), (L - h, h / 2), (0, h / 2)]
    return g(poly(pts, 2.5), x, y, 1, rot)


def curve_arrow(d, end, angle, sw=3):
    """An open curved path with an arrow head at `end`, pointing along `angle` degrees."""
    a = math.radians(angle)
    x2, y2 = end
    p1 = (x2 - 11 * math.cos(a - 0.5), y2 - 11 * math.sin(a - 0.5))
    p2 = (x2 - 11 * math.cos(a + 0.5), y2 - 11 * math.sin(a + 0.5))
    return (f'<path d="{d}" fill="none" stroke-width="{sw}"/>'
            f'<polyline points="{p1[0]:.1f},{p1[1]:.1f} {x2},{y2} {p2[0]:.1f},{p2[1]:.1f}" fill="none" stroke-width="{sw}"/>')


def tag(n, x, y, r=12):
    """A numbered callout dot."""
    return circle(x, y, r, 2.2) + text(x, y + 5, n, 14)


def callout(n, x, y, tx, ty):
    """A numbered dot at tx, ty with a leader line to the part at x, y."""
    return line(x, y, tx, ty, 1.6) + circle(x, y, 2.5, 1, K) + tag(n, tx, ty)


# ── Small cute things ────────────────────────────────────────────────────────

def star(cx, cy, r=12, sw=2.2):
    pts = []
    for i in range(10):
        rr = r if i % 2 == 0 else r * 0.48
        a = -math.pi / 2 + i * math.pi / 5
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return poly(pts, sw)


def heart(cx, cy, s=1.0, sw=2.2):
    d = "M0 6 C-14 -6 -8 -16 0 -8 C8 -16 14 -6 0 6 Z"
    return g(path(d, sw / s), cx, cy, s)


def cloud(x, y, s=1.0):
    d = "M10 40 Q-8 40 -4 26 Q-4 12 12 14 Q18 -2 36 4 Q50 -6 62 8 Q82 6 80 24 Q92 38 72 40 Z"
    return g(path(d, 2.6 / s), x, y, s)


def sun(cx, cy, r=26):
    rays = "".join(line(cx + (r + 7) * math.cos(a), cy + (r + 7) * math.sin(a),
                        cx + (r + 18) * math.cos(a), cy + (r + 18) * math.sin(a), 2.6)
                   for a in [i * math.pi / 6 for i in range(12)])
    return rays + circle(cx, cy, r, 2.6) + face(cx, cy + 2, 0.9)


def face(cx, cy, s=1.0, mood="smile"):
    """Two eyes, a mouth and cheeks to colour pink."""
    mouth = {"smile": "M-6 4 Q0 11 6 4", "wow": "M-3 6 Q0 2 3 6 Q0 11 -3 6 Z", "flat": "M-5 6 L5 6",
             "sad": "M-6 9 Q0 3 6 9"}[mood]
    body = (circle(-9, -2, 2.8, 1, K) + circle(9, -2, 2.8, 1, K)
            + f'<path d="{mouth}" fill="none" stroke-width="2"/>'
            + ellipse(-15, 5, 4, 2.5, 1.2) + ellipse(15, 5, 4, 2.5, 1.2))
    return g(body, cx, cy, s)


def tree(x, y, s=1.0):
    body = (rect(-6, 30, 12, 26, 3, 2.6)
            + path("M0 -34 Q-30 -30 -26 -6 Q-40 12 -18 28 Q0 40 18 28 Q40 12 26 -6 Q30 -30 0 -34 Z", 2.6))
    return g(body, x, y, s)


def house(x, y, s=1.0):
    body = (rect(0, 30, 70, 50, 2, 2.6) + poly([(-8, 32), (35, 0), (78, 32)], 2.6)
            + rect(28, 52, 16, 28, 2, 2.2) + rect(8, 42, 14, 14, 2, 2.2) + rect(50, 42, 14, 14, 2, 2.2)
            + circle(40, 67, 1.5, 1, K))
    return g(body, x, y, s)


def flower(x, y, s=1.0):
    petals = "".join(circle(9 * math.cos(a), 9 * math.sin(a), 6, 2) for a in [i * math.pi * 2 / 5 for i in range(5)])
    return g(line(0, 6, 0, 34, 2.4) + path("M0 24 Q10 14 14 24 Q8 30 0 24 Z", 2) + petals + circle(0, 0, 5, 2), x, y, s)


def bubble(x, y, w, h, lines, size=14, tail="left"):
    """A speech bubble with centred lines of text."""
    tx = x + 26 if tail == "left" else x + w - 26
    dx = -18 if tail == "left" else 18
    out = (rect(x, y, w, h, 16, 2.6)
           + path(f"M{tx - 9} {y + h - 1} L{tx + dx} {y + h + 20} L{tx + 11} {y + h - 1}", 2.6)
           + line(tx - 7, y + h, tx + 9, y + h, 4, extra='stroke="#fff"'))
    lh = size * 1.35
    y0 = y + h / 2 - lh * (len(lines) - 1) / 2 + size * 0.36
    for i, s_ in enumerate(lines):
        out += text(x + w / 2, y0 + i * lh, s_, size, weight=400)
    return out


# ── The car ──────────────────────────────────────────────────────────────────

def wheel(cx, cy, r=20):
    spokes = "".join(line(cx + 6 * math.cos(a), cy + 6 * math.sin(a), cx + (r - 8) * math.cos(a), cy + (r - 8) * math.sin(a), 2)
                     for a in [i * math.pi * 2 / 5 + 0.3 for i in range(5)])
    return circle(cx, cy, r) + circle(cx, cy, r - 7, 2) + spokes + circle(cx, cy, 5, 2)


def car_side(x=0, y=0, s=1.0, cute=True, mood="smile"):
    """A little hatchback seen from the side, nose to the right. About 240 by 118."""
    body = ("M14 95 L10 66 Q10 58 18 54 L44 24 Q48 18 58 18 L128 18 Q138 18 144 24 "
            "L170 50 L216 56 Q232 58 232 74 L232 88 Q232 95 224 95 Z")
    out = path(body)
    out += path("M52 27 L86 27 L86 52 L32 52 Z", 2.4)                       # rear side window
    out += path("M94 27 L130 27 Q134 27 137 31 L158 52 L94 52 Z", 2.4)      # front side window
    out += line(90, 52, 90, 93, 2) + line(160, 54, 160, 93, 2)               # door edges
    out += rect(98, 58, 12, 5, 2, 1.8) + rect(40, 58, 12, 5, 2, 1.8)         # door handles
    out += path("M158 44 Q168 40 170 48 Q166 54 158 50 Z", 2)                # wing mirror
    out += ellipse(221, 68, 7, 5, 2.2)                                        # headlight
    out += rect(10, 62, 8, 13, 3, 2.2)                                        # tail light
    out += path("M228 84 L236 84 Q238 84 238 88 L238 92 L228 92", 2.2)        # front bumper
    out += path("M14 84 L6 84 Q4 84 4 88 L4 92 L14 92", 2.2)                  # rear bumper
    out += path("M44 22 Q30 16 24 22", 2.2, "none")                           # spoiler
    out += wheel(58, 95) + wheel(182, 95)
    if cute:
        out += face(125, 72, 1.15, mood)
    return g(out, x, y, s)


def car_front(x=0, y=0, s=1.0, mood="smile", heart_antenna=True):
    """The buddy seen from the front, headlights for eyes. About 160 by 118."""
    out = rect(22, 94, 26, 22, 7, 2.6) + rect(112, 94, 26, 22, 7, 2.6)                 # tyres
    out += path("M38 52 L50 16 Q52 10 60 10 L100 10 Q108 10 110 16 L122 52 Z")          # cabin
    out += path("M49 49 L58 21 L102 21 L111 49 Z", 2.4)                                 # windscreen
    out += ellipse(22, 46, 11, 7, 2.4) + ellipse(138, 46, 11, 7, 2.4)                    # mirrors
    out += rect(12, 48, 136, 54, 20)                                                     # body
    out += circle(42, 72, 14, 2.6) + circle(118, 72, 14, 2.6)                            # headlights
    out += circle(44, 73, 7, 1, K) + circle(116, 73, 7, 1, K)
    out += circle(46.5, 70.5, 2.4, 0.5) + circle(118.5, 70.5, 2.4, 0.5)
    mouth = {"smile": "M68 80 Q80 93 92 80", "wow": "M74 82 Q80 76 86 82 Q80 92 74 82 Z",
             "sad": "M68 90 Q80 80 92 90", "flat": "M70 86 L90 86"}[mood]
    out += f'<path d="{mouth}" fill="none" stroke-width="2.6"/>'
    out += ellipse(62, 91, 6, 3.5, 1.4) + ellipse(98, 91, 6, 3.5, 1.4)                   # cheeks
    if heart_antenna:
        out += f'<path d="M104 10 Q112 -8 122 -14" fill="none" stroke-width="2"/>' + heart(124, -18, 0.8)
    return g(out, x, y, s)


def car_top(x, y, rot=0, s=1.0, label="", signal=""):
    """A car from above, nose pointing up before rotation. Centre at x, y; about 40 by 76.

    signal "L" or "R" draws a blinker star on that front corner.
    """
    out = rect(-23, -22, 6, 9, 3, 2) + rect(17, -22, 6, 9, 3, 2)          # mirrors
    out += rect(-19, -38, 38, 76, 13, 2.6)
    out += path("M-14 -16 Q0 -22 14 -16 L11 -4 L-11 -4 Z", 2)              # windscreen
    out += path("M-11 16 L11 16 L13 26 Q0 30 -13 26 Z", 2)                 # rear window
    out += ellipse(-11, -33, 4, 2.4, 1.6) + ellipse(11, -33, 4, 2.4, 1.6)  # headlights
    if label:
        out += g(text(0, 11, label, 15), 0, 0, 1, -rot)
    if signal:
        sx = -22 if signal == "L" else 22
        out += star(sx, -40, 8, 1.6) + star(sx, 40, 6, 1.4)
    return g(out, x, y, s, rot)


def bus_top(x, y, rot=0, s=1.0):
    out = rect(-22, -60, 44, 120, 8, 2.6) + rect(-17, -54, 34, 14, 3, 2)
    out += "".join(rect(-17, -32 + i * 20, 34, 13, 2, 1.6) for i in range(4))
    out += g(poly(_ngon(0, 0, 11, 8, 22.5), 2) + text(0, 3, "STOP", 5.5), -34, -30)
    out += line(-22, -30, -25, -30, 2)
    return g(out, x, y, s, rot)


def bike_top(x, y, rot=0, s=1.0):
    out = ellipse(0, -16, 3, 9, 2) + ellipse(0, 16, 3, 9, 2) + line(0, -8, 0, 8, 2.4)
    out += line(-9, -12, 9, -12, 2.4) + ellipse(0, 2, 8, 6, 2) + circle(0, -3, 4.5, 2)
    return g(out, x, y, s, rot)


def person(x, y, s=1.0, wave=False):
    """A little round person to colour."""
    arm = "M9 8 L19 -6" if wave else "M9 8 L17 20"
    out = (path("M-9 4 Q-10 -2 0 -2 Q10 -2 9 4 L11 30 L-11 30 Z", 2.4)
           + f'<path d="M-9 8 L-17 20" fill="none" stroke-width="2.4"/><path d="{arm}" fill="none" stroke-width="2.4"/>'
           + rect(-8, 30, 6, 14, 2, 2.2) + rect(2, 30, 6, 14, 2, 2.2)
           + circle(0, -14, 11, 2.4) + circle(-4, -15, 1.4, 1, K) + circle(4, -15, 1.4, 1, K)
           + '<path d="M-3 -10 Q0 -7 3 -10" fill="none" stroke-width="1.6"/>')
    return g(out, x, y, s)


# ── Signs ────────────────────────────────────────────────────────────────────

def _ngon(cx, cy, r, n, start_deg):
    return [(cx + r * math.cos(math.radians(start_deg + i * 360 / n)),
             cy + r * math.sin(math.radians(start_deg + i * 360 / n))) for i in range(n)]


def post(cx, y, h=50):
    return rect(cx - 4, y, 8, h, 2, 2.2)


def sign_stop(cx, cy, r=40, word="STOP", with_face=False):
    out = poly(_ngon(cx, cy, r, 8, 22.5)) + poly(_ngon(cx, cy, r - 6, 8, 22.5), 1.6)
    if with_face:
        out += hollow(cx, cy - 2, word, r * 0.5) + face(cx, cy + r * 0.38, r / 50)
    else:
        out += hollow(cx, cy + r * 0.2, word, r * 0.56)
    return out


def sign_yield(cx, cy, r=42, word="YIELD"):
    def tri(rr):
        return [(cx - rr, cy - rr * 0.58), (cx + rr, cy - rr * 0.58), (cx, cy + rr * 1.1)]
    return poly(tri(r)) + poly(tri(r * 0.66), 1.8) + (text(cx, cy - r * 0.08, word, r * 0.22) if word else "")


def sign_diamond(cx, cy, r=40, inner=""):
    return poly([(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)]) + \
        poly([(cx, cy - r + 6), (cx + r - 6, cy), (cx, cy + r - 6), (cx - r + 6, cy)], 1.4) + inner


def sign_rect(cx, cy, w, h, lines, size=13, big=None):
    """A white rectangle sign. `big` is one large hollow line under the small ones (a number)."""
    out = rect(cx - w / 2, cy - h / 2, w, h, 5) + rect(cx - w / 2 + 4, cy - h / 2 + 4, w - 8, h - 8, 3, 1.3)
    y = cy - h / 2 + 10 + size
    for s_ in lines:
        out += text(cx, y, s_, size)
        y += size * 1.15
    if big is not None:
        out += hollow(cx, cy + h / 2 - 12, big, h * 0.4)
    return out


def sign_pentagon(cx, cy, r=40, inner=""):
    pts = [(cx, cy - r), (cx + r * 0.85, cy - r * 0.25), (cx + r * 0.85, cy + r * 0.8),
           (cx - r * 0.85, cy + r * 0.8), (cx - r * 0.85, cy - r * 0.25)]
    return poly(pts) + inner


def sign_round_rr(cx, cy, r=38):
    k = r * 0.68
    return (circle(cx, cy, r) + circle(cx, cy, r - 5, 1.4)
            + line(cx - k, cy - k, cx + k, cy + k, 5) + line(cx + k, cy - k, cx - k, cy + k, 5)
            + text(cx - r * 0.52, cy + 6, "R", r * 0.42) + text(cx + r * 0.52, cy + 6, "R", r * 0.42))


def sign_pennant(cx, cy, w=96, h=56):
    pts = [(cx - w / 2, cy - h / 2), (cx + w / 2, cy), (cx - w / 2, cy + h / 2)]
    return poly(pts) + text(cx - w * 0.2, cy - 3, "NO", 10) + text(cx - w * 0.2, cy + 8, "PASSING", 8) + text(cx - w * 0.24, cy + 18, "ZONE", 8)


def sign_crossbuck(cx, cy, w=100):
    bar = rect(-w / 2, -9, w, 18, 3, 2.4)
    return (g(bar + text(0, 4, "CROSSING", 9), cx, cy, 1, 32)
            + g(bar + text(0, 4, "RAILROAD", 9), cx, cy, 1, -32))


def sign_do_not_enter(cx, cy, r=38):
    return (rect(cx - r, cy - r, 2 * r, 2 * r, 5) + circle(cx, cy, r - 6, 2.4)
            + rect(cx - r * 0.55, cy - 6, r * 1.1, 12, 2, 2)
            + text(cx, cy - r * 0.34, "DO NOT", r * 0.2) + text(cx, cy + r * 0.52, "ENTER", r * 0.2))


def sign_no(cx, cy, r=36, inner=""):
    """A white square with a circle and slash over a symbol."""
    k = (r - 8) * 0.7
    return (rect(cx - r, cy - r, 2 * r, 2 * r, 5) + inner + circle(cx, cy, r - 7, 4, "none")
            + line(cx - k, cy - k, cx + k, cy + k, 4))


def icon_person_walk(cx, cy, s=1.0):
    out = (circle(0, -13, 4.5, 1, K)
           + '<path d="M0 -8 L-1 6 L-8 18 M-1 6 L7 17 M0 -4 L-8 2 M0 -4 L8 0" fill="none" stroke-width="4"/>')
    return g(out, cx, cy, s)


def icon_turn_arrow(cx, cy, s=1.0, flip=False):
    out = '<path d="M-8 16 L-8 -2 Q-8 -10 2 -10 L10 -10" fill="none" stroke-width="5"/>' + poly([(8, -18), (18, -10), (8, -2)], 1, K)
    return g(out, cx, cy, s) if not flip else f'<g transform="translate({cx} {cy}) scale({-s} {s})">{out}</g>'


def icon_curve(cx, cy, s=1.0):
    return g('<path d="M-6 18 Q-8 2 6 -8" fill="none" stroke-width="5"/>' + poly([(1, -15), (13, -13), (9, -2)], 1, K), cx, cy, s)


def icon_signal(cx, cy, s=1.0):
    return g(rect(-7, -18, 14, 36, 3, 2) + circle(0, -11, 4, 1.4) + circle(0, 0, 4, 1.4) + circle(0, 11, 4, 1.4), cx, cy, s)


def icon_merge(cx, cy, s=1.0):
    return g('<path d="M-2 18 L-2 -8 M10 18 Q10 4 -1 -2" fill="none" stroke-width="5"/>' + poly([(-10, -8), (-2, -19), (6, -8)], 1, K), cx, cy, s)


def icon_slippery(cx, cy, s=1.0):
    return g(rect(-9, -16, 18, 13, 4, 2) + rect(-12, -6, 24, 9, 3, 2)
             + '<path d="M-8 6 Q-13 11 -8 15 Q-3 19 -8 23 M8 6 Q3 11 8 15 Q13 19 8 23" fill="none" stroke-width="2.4"/>', cx, cy, s)


def icon_deer(cx, cy, s=1.0):
    d = "M-14 4 L-10 -6 L4 -8 L8 -16 L6 -22 M8 -16 L13 -21 M8 -16 L12 -12 L8 -8 L10 4 M4 -6 L6 6 M-10 -4 L-8 8 M-14 4 L-16 10"
    return g(f'<path d="{d}" fill="none" stroke-width="3.4"/>', cx, cy + 4, s)


def icon_twoway(cx, cy, s=1.0):
    return g(line(-7, 14, -7, -8, 5) + poly([(-14, -8), (-7, -18), (0, -8)], 1, K)
             + line(7, -14, 7, 8, 5) + poly([(0, 8), (7, 18), (14, 8)], 1, K), cx, cy, s)


def icon_school(cx, cy, s=1.0):
    return g(icon_person_walk(-8, 2, 0.95) + icon_person_walk(9, 6, 0.7), cx, cy, s)


def icon_worker(cx, cy, s=1.0):
    return g(circle(-2, -12, 4.5, 1, K)
             + '<path d="M-2 -7 L-4 6 L-10 18 M-4 6 L3 17 M-2 -3 L8 2 L14 -6 M8 2 L14 14" fill="none" stroke-width="3.6"/>', cx, cy, s)


# ── Traffic lights and roads ─────────────────────────────────────────────────

def traffic_light(cx, y, s=1.0, letters=("R", "Y", "G"), arrows=None, pole=True):
    """Lamps are empty circles to colour. `arrows` puts an arrow in each named lamp index."""
    out = rect(-26, 0, 52, 132, 12)
    for i in range(3):
        cy = 24 + i * 42
        out += circle(0, cy, 17, 2.6)
        if arrows and i in arrows:
            out += g(line(9, 0, -7, 0, 3) + f'<polyline points="-1,-7 -8,0 -1,7" fill="none" stroke-width="3"/>', 0, cy, 1, arrows[i])
        elif letters:
            out += text(0, cy + 5, letters[i], 13, fill="#b9b9b9", weight=400)
    if pole:
        out = rect(-5, 132, 10, 46, 2, 2.4) + out
    return g(out, cx, y, s)


def lane_dash(x, y, length, horizontal=True, n=None, w=6):
    """Hollow dashes of a broken lane line, so they can be coloured yellow or left white."""
    n = n or max(1, int(length // 44))
    step = length / n
    out = ""
    for i in range(n):
        if horizontal:
            out += rect(x + i * step + step * 0.2, y - w / 2, step * 0.6, w, 1, 1.5)
        else:
            out += rect(x - w / 2, y + i * step + step * 0.2, w, step * 0.6, 1, 1.5)
    return out


def lane_solid(x, y, length, horizontal=True, w=6):
    return rect(x, y - w / 2, length, w, 1, 1.5) if horizontal else rect(x - w / 2, y, w, length, 1, 1.5)


def crosswalk(x, y, length, horizontal=True, n=6, depth=26):
    """Zebra bars across a road. horizontal=True means the walkway runs left to right."""
    out = ""
    step = length / n
    for i in range(n):
        if horizontal:
            out += rect(x + i * step + step * 0.2, y, step * 0.6, depth, 1, 1.5)
        else:
            out += rect(x, y + i * step + step * 0.2, depth, step * 0.6, 1, 1.5)
    return out


def intersection(cx, cy, size, road=120, stop_lines=True, center=True):
    """A plus-shaped crossroads in a square of `size`, centred on cx, cy."""
    h, r = size / 2, road / 2
    d = (f"M{cx - r} {cy - h} L{cx + r} {cy - h} L{cx + r} {cy - r} L{cx + h} {cy - r} L{cx + h} {cy + r} "
         f"L{cx + r} {cy + r} L{cx + r} {cy + h} L{cx - r} {cy + h} L{cx - r} {cy + r} L{cx - h} {cy + r} "
         f"L{cx - h} {cy - r} L{cx - r} {cy - r} Z")
    out = path(d, 3)
    # cover the open road ends so the outline reads as kerbs only
    for (x1, y1, x2, y2) in [(cx - r + 2, cy - h, cx + r - 2, cy - h), (cx - r + 2, cy + h, cx + r - 2, cy + h),
                             (cx - h, cy - r + 2, cx - h, cy + r - 2), (cx + h, cy - r + 2, cx + h, cy + r - 2)]:
        out += line(x1, y1, x2, y2, 5, extra='stroke="#fff"')
    arm = h - r
    if center:
        out += lane_solid(cx, cy - h + 4, arm - 14, False, 5) + lane_solid(cx, cy + r + 10, arm - 14, False, 5)
        out += lane_solid(cx - h + 4, cy, arm - 14, True, 5) + lane_solid(cx + r + 10, cy, arm - 14, True, 5)
    if stop_lines:
        out += rect(cx - r + 3, cy - r - 9, r - 6, 7, 1, 1.5) + rect(cx + 3, cy + r + 2, r - 6, 7, 1, 1.5)
        out += rect(cx - r - 9, cy + 3, 7, r - 6, 1, 1.5) + rect(cx + r + 2, cy - r + 3, 7, r - 6, 1, 1.5)
    return out


# ── Inside the car ───────────────────────────────────────────────────────────

def steering_wheel(cx, cy, r=110):
    out = circle(cx, cy, r, 3) + circle(cx, cy, r - 20, 2.6)
    out += path(f"M{cx - r + 20} {cy - 6} L{cx - 34} {cy - 14} Q{cx} {cy - 30} {cx + 34} {cy - 14} L{cx + r - 20} {cy - 6} "
                f"L{cx + r - 21} {cy + 16} L{cx + 34} {cy + 22} L{cx + 16} {cy + r - 21} L{cx - 16} {cy + r - 21} "
                f"L{cx - 34} {cy + 22} L{cx - r + 21} {cy + 16} Z", 2.6)
    out += ellipse(cx, cy + 6, 22, 13, 2)
    return out


def gauge(cx, cy, r, labels, start=135, sweep=270, needle=None, title=""):
    """A round dial. labels are spread along the arc; needle is a fraction 0..1 or None."""
    out = circle(cx, cy, r, 3) + circle(cx, cy, r - 5, 1.2)
    n = len(labels)
    for i, lab in enumerate(labels):
        a = math.radians(start + sweep * i / (n - 1))
        x1, y1 = cx + (r - 6) * math.cos(a), cy + (r - 6) * math.sin(a)
        x2, y2 = cx + (r - 15) * math.cos(a), cy + (r - 15) * math.sin(a)
        out += line(x1, y1, x2, y2, 2)
        out += text(cx + (r - 26) * math.cos(a), cy + (r - 26) * math.sin(a) + 4, lab, max(8, r * 0.14), weight=400)
    if needle is not None:
        a = math.radians(start + sweep * needle)
        out += line(cx, cy, cx + (r - 18) * math.cos(a), cy + (r - 18) * math.sin(a), 3.4)
    out += circle(cx, cy, 5, 2, K)
    if title:
        out += text(cx, cy + r * 0.55, title, max(8, r * 0.14), weight=400)
    return out


def pedal(x, y, w, h, label=""):
    out = rect(x, y, w, h, 7, 3)
    out += "".join(line(x + 6, y + 10 + i * 9, x + w - 6, y + 10 + i * 9, 1.6) for i in range(int((h - 14) // 9)))
    if label:
        out += text(x + w / 2, y + h + 18, label, 13)
    return out


WARNING_ICONS = {}


def _wi(name):
    def deco(fn):
        WARNING_ICONS[name] = fn
        return fn
    return deco


@_wi("seatbelt")
def _w_belt():
    return circle(0, -11, 5, 2) + path("M-9 14 Q-10 -3 0 -3 Q10 -3 9 14 Z", 2) + line(-8, 0, 8, 12, 2.6)


@_wi("oil")
def _w_oil():
    return (path("M-14 -2 L-6 -2 L-2 -7 L8 -7 L8 6 L-10 6 L-14 2 Z", 2) + line(8, -4, 15, -8, 2.4)
            + path("M17 -2 Q14 3 17 5 Q20 3 17 -2 Z", 1.4) + line(-4, -10, 4, -10, 2.2))


@_wi("battery")
def _w_batt():
    return (rect(-14, -7, 28, 17, 2, 2) + rect(-10, -11, 6, 4, 1, 1.6) + rect(4, -11, 6, 4, 1, 1.6)
            + text(-7, 6, "–", 11) + text(7, 6, "+", 11))


@_wi("engine")
def _w_engine():
    return path("M-12 -4 L-6 -4 L-6 -8 L6 -8 L6 -4 L11 -4 L11 0 L15 0 L15 8 L11 8 L8 11 L-6 11 L-9 7 L-12 7 L-12 3 L-16 3 L-16 -1 L-12 -1 Z", 2) \
        + line(-3, -11, 3, -11, 2.2)


@_wi("temp")
def _w_temp():
    return (line(0, -13, 0, 4, 2.6) + circle(0, 6, 4, 2) + line(0, -10, 6, -10, 2) + line(0, -5, 6, -5, 2)
            + '<path d="M-15 12 Q-11 8 -7 12 Q-3 16 1 12 Q5 8 9 12 Q12 15 15 12" fill="none" stroke-width="2"/>')


@_wi("tire")
def _w_tire():
    return path("M-11 10 Q-17 -2 -8 -12 L8 -12 Q17 -2 11 10 Z", 2) + text(0, 5, "!", 15) \
        + "".join(line(-9 + i * 6, 10, -9 + i * 6, 14, 1.8) for i in range(4))


@_wi("brake")
def _w_brake():
    return (circle(0, 0, 9, 2) + text(0, 5, "!", 13)
            + '<path d="M-13 -9 Q-19 0 -13 9 M13 -9 Q19 0 13 9" fill="none" stroke-width="2"/>')


@_wi("abs")
def _w_abs():
    return (circle(0, 0, 11, 2) + text(0, 3.5, "ABS", 8)
            + '<path d="M-15 -9 Q-21 0 -15 9 M15 -9 Q21 0 15 9" fill="none" stroke-width="2"/>')


@_wi("highbeam")
def _w_high():
    return path("M2 -10 Q14 -10 14 0 Q14 10 2 10 Z", 2) + "".join(line(-14, -8 + i * 5.3, -2, -8 + i * 5.3, 2.2) for i in range(4))


@_wi("fuel")
def _w_fuel():
    return (rect(-10, -11, 14, 22, 2, 2) + rect(-7, -8, 8, 7, 1, 1.4)
            + '<path d="M4 -2 L9 -2 L9 8 Q9 11 12 11 Q14 11 14 8 L14 -5 L10 -10" fill="none" stroke-width="2"/>')


@_wi("door")
def _w_door():
    return rect(-6, -12, 12, 24, 4, 2) + path("M-6 -6 L-15 -2 L-15 8 L-6 6", 2) + path("M6 -6 L15 -2 L15 8 L6 6", 2)


@_wi("airbag")
def _w_airbag():
    return circle(-6, -9, 4, 2) + path("M-9 -3 L-3 -3 L1 8 L-11 12 Z", 2) + circle(7, -2, 7, 2)


@_wi("stability")
def _w_stab():
    return (rect(-8, -12, 16, 11, 3, 2) + rect(-11, -4, 22, 8, 2, 2)
            + '<path d="M-7 6 Q-11 10 -7 13 M7 6 Q3 10 7 13" fill="none" stroke-width="2"/>')


@_wi("signal")
def _w_sig():
    return poly([(-16, 0), (-6, -9), (-6, -4), (-1, -4), (-1, 4), (-6, 4), (-6, 9)], 2) + \
        poly([(16, 0), (6, -9), (6, -4), (1, -4), (1, 4), (6, 4), (6, 9)], 2)


def warning_icon(name, cx, cy, s=1.0, boxed=True):
    body = WARNING_ICONS[name]()
    out = (rect(-26, -24, 52, 48, 10, 2.4) if boxed else "") + body
    return g(out, cx, cy, s)


# ── Games ────────────────────────────────────────────────────────────────────

def maze(cols, rows, cell=28, seed=7):
    """A grid maze from the top-left cell to the bottom-right one. Returns (svg body, width, height)."""
    rnd = random.Random(seed)
    seen = [[False] * cols for _ in range(rows)]
    right = [[True] * cols for _ in range(rows)]
    down = [[True] * cols for _ in range(rows)]
    stack = [(0, 0)]
    seen[0][0] = True
    while stack:
        r, c = stack[-1]
        opts = [(r + dr, c + dc) for dr, dc in ((0, 1), (1, 0), (0, -1), (-1, 0))
                if 0 <= r + dr < rows and 0 <= c + dc < cols and not seen[r + dr][c + dc]]
        if not opts:
            stack.pop()
            continue
        nr, nc = rnd.choice(opts)
        if nr == r:
            right[r][min(c, nc)] = False
        else:
            down[min(r, nr)][c] = False
        seen[nr][nc] = True
        stack.append((nr, nc))
    W, H = cols * cell, rows * cell
    d = f"M0 {cell} L0 {H} L{W} {H} M{W} {H - cell} L{W} 0 L0 0 "
    for r in range(rows):
        for c in range(cols):
            if right[r][c] and c < cols - 1:
                d += f"M{(c + 1) * cell} {r * cell} L{(c + 1) * cell} {(r + 1) * cell} "
            if down[r][c] and r < rows - 1:
                d += f"M{c * cell} {(r + 1) * cell} L{(c + 1) * cell} {(r + 1) * cell} "
    return f'<path d="{d}" fill="none" stroke-width="3.4"/>', W, H


def wordsearch(words, size=13, cell=30, seed=3):
    """Returns (svg body, pixel size). Words go right, down or diagonally down-right."""
    rnd = random.Random(seed)
    grid = [[""] * size for _ in range(size)]
    for w in sorted(words, key=len, reverse=True):
        w = w.replace(" ", "").upper()
        for _ in range(4000):
            dr, dc = rnd.choice([(0, 1), (1, 0), (1, 1)])
            r, c = rnd.randrange(size), rnd.randrange(size)
            if r + dr * (len(w) - 1) >= size or c + dc * (len(w) - 1) >= size:
                continue
            if all(grid[r + dr * i][c + dc * i] in ("", ch) for i, ch in enumerate(w)):
                for i, ch in enumerate(w):
                    grid[r + dr * i][c + dc * i] = ch
                break
        else:
            raise ValueError(f"could not place {w}")
    out = rect(0, 0, size * cell, size * cell, 14, 3)
    for r in range(size):
        for c in range(size):
            ch = grid[r][c] or rnd.choice("ABCDEFGHIKLMNOPRSTUVWY")
            out += text(c * cell + cell / 2, r * cell + cell / 2 + 6, ch, 17, weight=400)
    return out, size * cell


# ── Coloring strips to fill the bottom of a page ────────────────────────────

def band(kind="road", h=200, seed=1):
    """A 710-wide decorative coloring scene."""
    rnd = random.Random(seed)
    s = rect(4, 4, 702, h - 8, 26, 2.6)
    if kind == "road":
        s += path(f"M4 {h - 70} L706 {h - 70}", 2.6, "none") + lane_dash(10, h - 40, 690, True, 9, 6)
        s += cloud(40, 20, 0.7) + sun(640, 46, 20) + cloud(420, 14, 0.55)
        s += tree(120, h - 120, 0.75) + house(470, h - 155, 0.9) + tree(600, h - 118, 0.6) + flower(40, h - 110, 0.8) + flower(560, h - 105, 0.7)
        s += car_side(210, h - 125, 0.85, mood="smile")
    elif kind == "garden":
        for i in range(9):
            s += flower(50 + i * 78, h - 80 + rnd.randint(-14, 10), 1.1)
        s += cloud(60, 18, 0.6) + cloud(520, 24, 0.7) + sun(330, 44, 18)
        s += heart(200, 50, 1.4) + heart(450, 60, 1.1) + star(620, 40, 12) + star(130, 70, 9)
    elif kind == "parking":
        for i in range(7):
            x = 30 + i * 96
            s += line(x, 30, x, h - 30, 3)
            if i < 6:
                s += car_top(x + 48, h / 2, 0 if i % 2 else 180, 1.4) if i not in (2, 4) else heart(x + 48, h / 2, 2.4)
        s += line(30, h - 30, 606, h - 30, 3)
        s += star(660, 60, 16) + star(660, 130, 10)
    elif kind == "city":
        x = 20
        while x < 640:
            w = rnd.randint(60, 100); hh = rnd.randint(70, h - 70)
            s += rect(x, h - 40 - hh, w, hh, 6, 2.6)
            for wy in range(h - 30 - hh, h - 50, 26):
                for wx in range(x + 10, x + w - 16, 22):
                    s += rect(wx, wy, 12, 14, 2, 1.6)
            x += w + 8
        s += rect(4, h - 40, 702, 32, 0, 2.6) + lane_dash(10, h - 24, 690, True, 10, 5)
        s += sun(640, 40, 16)
    elif kind == "stars":
        for i in range(14):
            s += star(40 + i * 48, 40 + rnd.randint(0, h - 90), rnd.randint(9, 18))
        s += car_front(270, h - 140, 1.1, "smile") + heart(220, 60, 1.6) + heart(480, 70, 1.3)
    return svg(710, h, s, 690)
