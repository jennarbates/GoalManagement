"""Drawing for the lesson videos: scenes that build up item by item, talking guys, banners, boards and cards.

Everything here returns SVG text. A scene spec (the same one stage.render draws for the book) is split
into parts, one per item, each with its draw order (z) and a point to grow from (anchor). A frame of a
scene is then just "these parts, each this far into its pop-in", so a build-up is a list of states.

stage.py and cast.py are used as they are; this module only wraps them.
"""
import math
import sys
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

import cast
import stage
import structures

W, H = 1280, 720
CONTENT_H = 600
SUB_H = H - CONTENT_H
CREAM = "#FFF7EA"
INK = stage.INK
FONT = stage.FONT

cast.FACES.setdefault("talk_open", dict(eyes="dot", mouth="open", blush=True))
cast.FACES.setdefault("talk_shut", dict(eyes="dot", mouth="smile", blush=True))
cast.FACES.setdefault("blink", dict(eyes="closed", mouth="smile", blush=True))

APPEAR = {"guy": 1, "prop": 2, "node": 3, "edge": 4, "arrow": 5, "trail": 5, "ripple": 5, "text": 6, "row": 6,
          "bubble": 9}


@contextmanager
def posed(pose, rig):
    """Lay motion (drop, lean, tilt, head_dx, stretch in figure units: motion.Motion.rig) onto a pose for one
    cast.figure call: the pose's own numbers plus these, put back afterwards. drop < 0 raises the body while
    the feet stay planted."""
    key = pose if pose in cast.POSES else "stand"
    saved = cast.POSES[key]
    if rig:
        drop, lean, tilt, hdx, _ = rig
        P = dict(saved)
        P["drop"] = P.get("drop", 0) + drop
        P["lean"] = P.get("lean", 0) + lean
        P["tilt"] = P.get("tilt", 0) + tilt
        P["head_dx"] = P.get("head_dx", 0) + hdx
        cast.POSES[key] = P
    try:
        yield
    finally:
        cast.POSES[key] = saved


def stretched(svg, x, y, rig):
    """Scale a drawn guy vertically about its feet (x, y) by the rig's stretch."""
    if not rig or abs(rig[4] - 1) < 1e-4:
        return svg
    return f'<g transform="translate({x:.1f} {y:.1f}) scale(1 {rig[4]:.4f}) translate({-x:.1f} {-y:.1f})">{svg}</g>'


def esc(s):
    return stage._esc(s)


def f1(v):
    return stage._f(v)


@dataclass
class Part:
    kind: str
    svg: str
    z: float
    anchor: tuple
    order: tuple


def _centre(b):
    return ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)


def scene_parts(spec, w, h):
    """(backdrop_svg, parts in the order they should appear) for a scene of size w x h.

    Mirrors stage._scene_body item by item, so the finished scene is exactly the book's drawing."""
    cx = stage._Ctx(w, h, spec.get("colored", True))
    backdrop = stage.BACKDROPS.get(spec.get("backdrop", "plain"), stage._bd_plain)(cx)
    items = spec.get("items", [])
    nodes = {str(it["node"]): it for it in items if "node" in it}
    first_node = next((i for i, it in enumerate(items) if "node" in it), None)
    parts, obstacles, bubbles = [], [], []
    n_edges = 0
    for i, it in enumerate(items):
        z = float(i)
        if "guy" in it:
            rig = it.get("_rig")
            with posed(it.get("pose", "stand"), rig):
                svg, anc, bbox = stage._place_guy(it, cx)
            svg = stretched(svg, it["x"], it["y"], rig)
            parts.append(Part("guy", svg, z, (it["x"], it["y"]), (APPEAR["guy"], i)))
            obstacles.append(bbox)
            if it.get("say") or it.get("think"):
                bubbles.append({"say": it.get("say"), "think": it.get("think"), "pref": it.get("bubble"),
                                "w": it.get("bubble_w"), "facing": it.get("facing", "right"),
                                "mouth": anc.get("mouth", (it["x"], it["y"] - it.get("size", 90) * 0.55)),
                                "head_top": anc.get("head_top", (it["x"], it["y"] - it.get("size", 90))),
                                "bbox": bbox, "head": anc["_head"], "head_r": anc["_head_r"]})
        elif "prop" in it:
            sz = it.get("size", 50)
            rot = it.get("rotate", 0)
            r = f" rotate({f1(rot)} 50 50)" if rot else ""
            svg = (f'<g transform="translate({f1(it["x"] - sz / 2)} {f1(it["y"] - sz / 2)}) scale({sz / 100:.4f}){r}" '
                   f'stroke="{INK}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" fill="#fff">'
                   f'{stage.PROPS[it["prop"]]()}</g>')
            parts.append(Part("prop", svg, z, (it["x"], it["y"]), (APPEAR["prop"], i)))
            obstacles.append((it["x"] - sz / 2, it["y"] - sz / 2, it["x"] + sz / 2, it["y"] + sz / 2))
        elif "node" in it:
            parts.append(Part("node", stage._draw_node(it, cx), z, (it["x"], it["y"]), (APPEAR["node"], i)))
            hw, hh = stage._node_dims(it)
            obstacles.append((it["x"] - hw, it["y"] - hh - (10 if it.get("tag") else 0), it["x"] + hw, it["y"] + hh))
        elif "edge" in it:
            svg = stage._draw_edge(it, nodes, cx)
            a, b = (nodes.get(str(k)) for k in it["edge"])
            anchor = ((a["x"] + b["x"]) / 2, (a["y"] + b["y"]) / 2) if a and b else (w / 2, h / 2)
            zz = (first_node - 0.5 + n_edges * 0.001) if first_node is not None else z
            n_edges += 1
            if first_node is not None:
                parts.append(Part("edge", svg, zz, anchor, (APPEAR["edge"], i)))
        elif "arrow" in it:
            pts = it["arrow"]
            anchor = (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))
            parts.append(Part("arrow", stage._draw_arrow(it, cx), z, anchor, (APPEAR["arrow"], i)))
        elif "trail" in it:
            parts.append(Part("trail", stage._draw_trail(it, cx), z, tuple(it["trail"][0]), (APPEAR["trail"], i)))
        elif "ripple" in it:
            parts.append(Part("ripple", stage._draw_ripple(it, cx), z, tuple(it["ripple"]), (APPEAR["ripple"], i)))
        elif "text" in it:
            svg, bbox = stage._text_item(it, cx)
            parts.append(Part("text", svg, z, _centre(bbox), (APPEAR["text"], i)))
            obstacles.append(bbox)
        elif "row" in it:
            svg, bbox = stage._row_item(it, cx)
            parts.append(Part("row", svg, z, _centre(bbox), (APPEAR["row"], i)))
            obstacles.append(bbox)
        elif structures.kind_of(it):
            bbox = structures.bbox(it)
            parts.append(Part("row", structures.draw(it), z, _centre(bbox), (APPEAR["row"], i)))
            obstacles.append(bbox)
    placed = []
    for k, b in enumerate(bubbles):
        lay = stage._bubble_layout(b, obstacles + placed, cx)
        placed.append((lay["x"], lay["y"], lay["x"] + lay["w"], lay["y"] + lay["h"]))
        parts.append(Part("bubble", stage._draw_bubble(lay, cx), 1000.0 + k, b["mouth"], (APPEAR["bubble"], k)))
    parts.sort(key=lambda p: p.order)
    return backdrop, parts


def pop(t):
    """Scale and opacity of an item t (0..1) of the way through its pop-in: overshoots a little, then settles."""
    t = min(max(t, 0.0), 1.0)
    c1 = 1.70158
    u = t - 1
    s = 1 + (c1 + 1) * u ** 3 + c1 * u ** 2
    return max(0.15, s), min(1.0, 0.25 + t * 1.5)


def scene_body(backdrop, parts, progress, backdrop_alpha=1.0):
    """Backdrop plus every part whose progress > 0; progress[i] in (0, 1) pops part i in."""
    out = []
    if backdrop_alpha >= 1:
        out.append(backdrop)
    elif backdrop_alpha > 0:
        out.append(f'<g opacity="{backdrop_alpha:.2f}">{backdrop}</g>')
    shown = [(p, progress[i]) for i, p in enumerate(parts) if progress[i] > 0]
    for p, t in sorted(shown, key=lambda x: x[0].z):
        if t >= 1:
            out.append(p.svg)
            continue
        s, o = pop(t)
        ax, ay = p.anchor
        out.append(f'<g opacity="{o:.2f}" transform="translate({ax:.1f} {ay:.1f}) scale({s:.3f}) '
                   f'translate({-ax:.1f} {-ay:.1f})">{p.svg}</g>')
    return "".join(out)


def frame_box(x, y, w, h, body, vw, vh, r=14, highlight=False, number=None, s=1.0):
    """A comic frame: body clipped into a rounded ink-bordered box, with an optional numbered circle."""
    out = (f'<svg x="{f1(x)}" y="{f1(y)}" width="{f1(w)}" height="{f1(h)}" viewBox="0 0 {f1(vw)} {f1(vh)}" '
           f'preserveAspectRatio="xMidYMid meet" overflow="hidden">{body}</svg>'
           + stage._corners(x, y, w, h, r, fill=CREAM)
           + f'<rect x="{f1(x)}" y="{f1(y)}" width="{f1(w)}" height="{f1(h)}" rx="{r}" fill="none" stroke="{INK}" stroke-width="2.6"/>')
    if highlight:
        out += (f'<rect x="{f1(x - 4)}" y="{f1(y - 4)}" width="{f1(w + 8)}" height="{f1(h + 8)}" rx="{r + 4}" '
                f'fill="none" stroke="#E07A62" stroke-width="{f1(4 / s)}"/>')
    if number is not None:
        out += (f'<circle cx="{f1(x + 15)}" cy="{f1(y + 15)}" r="11" fill="#F5D38B" stroke="{INK}" stroke-width="2"/>'
                + stage._text(x + 15, y + 20, str(number), 13, bold=True))
    return out


def empty_frame(x, y, w, h, number, r=14):
    return (f'<rect x="{f1(x)}" y="{f1(y)}" width="{f1(w)}" height="{f1(h)}" rx="{r}" fill="#F3EDE3" '
            f'stroke="#C9BFB2" stroke-width="2.2" stroke-dasharray="7 6"/>'
            f'<circle cx="{f1(x + 15)}" cy="{f1(y + 15)}" r="11" fill="#EDE5D8" stroke="#B3A796" stroke-width="2"/>'
            + stage._text(x + 15, y + 20, str(number), 13, bold=True, fill="#8a7f75"))


def guy_svg(name, x, y, size, pose="stand", face="happy", facing="right", hold=None, wear=(), effects=(), rig=None):
    """A cast member with feet at (x, y), size px tall, in video coordinates; rig: motion.Motion.rig(size / 120)."""
    g = {"guy": name, "x": x, "y": y, "size": size, "pose": pose, "face": face, "facing": facing, "hold": hold,
         "wear": list(wear), "effects": list(effects)}
    with posed(pose, rig):
        svg, _, _ = stage._place_guy(g, stage._Ctx(W, CONTENT_H, True))
    return stretched(svg, x, y, rig)


def text_lines(x, y, lines, size, fill=INK, bold=False, anchor="middle", lh=1.3, extra=""):
    """Lines of text whose first baseline is at y."""
    b = ' font-weight="bold"' if bold else ""
    return "".join(f'<text x="{f1(x)}" y="{f1(y + i * size * lh)}" font-size="{f1(size)}" text-anchor="{anchor}"{b} '
                   f'fill="{fill}" stroke="none" xml:space="preserve"{extra}>{esc(ln)}</text>'
                   for i, ln in enumerate(lines))


def fit_text(text, max_w, max_h, size=34, min_size=18, bold=False, lh=1.3):
    """Largest font size (<= size) at which text wraps into max_w and fits max_h. Returns (size, lines)."""
    s = size
    if "\n" not in text and stage._tw(text, s, bold) <= max_w and s * lh <= max_h:
        return s, [text]
    while True:
        lines = stage._wrap(text, max_w, s, bold)
        if (len(lines) * s * lh <= max_h and max(stage._tw(l, s, bold) for l in lines) <= max_w) or s <= min_size:
            return s, lines
        s -= 2


def ribbon(cx, cy, title, size=28, max_w=900, number=None):
    """A pastel ribbon banner with the title (wrapped to two lines at most)."""
    s, lines = fit_text(title, max_w, size * 1.3 * 2, size, 16, bold=True)
    tw = max(stage._tw(l, s, True) for l in lines)
    w = tw + 70 + (40 if number is not None else 0)
    h = len(lines) * s * 1.3 + 22
    x0, y0 = cx - w / 2, cy - h / 2
    tail = 30
    out = []
    for side in (-1, 1):
        ex = x0 if side < 0 else x0 + w
        fx = ex + side * (tail + 14)
        out.append(f'<path d="M{f1(ex - side * 6)} {f1(y0 + 12)} L{f1(fx)} {f1(y0 + 12)} L{f1(fx - side * 14)} {f1(y0 + 12 + h / 2)} '
                   f'L{f1(fx)} {f1(y0 + h + 12)} L{f1(ex - side * 6)} {f1(y0 + h + 12)} Z" fill="#F2B5CF" stroke="{INK}" '
                   f'stroke-width="3" stroke-linejoin="round"/>')
        out.append(f'<path d="M{f1(ex)} {f1(y0 + h)} L{f1(ex - side * 6)} {f1(y0 + h + 12)} L{f1(ex - side * 6)} {f1(y0 + h)} Z" '
                   f'fill="#DB82A8" stroke="{INK}" stroke-width="2.5" stroke-linejoin="round"/>')
    out.append(f'<rect x="{f1(x0)}" y="{f1(y0)}" width="{f1(w)}" height="{f1(h)}" rx="8" fill="#F5D38B" stroke="{INK}" stroke-width="3"/>')
    tx = cx + (20 if number is not None else 0)
    if number is not None:
        out.append(f'<circle cx="{f1(x0 + 32)}" cy="{f1(cy)}" r="19" fill="#ffffff" stroke="{INK}" stroke-width="2.6"/>')
        out.append(text_lines(x0 + 32, cy + 8, [str(number)], 22, bold=True))
    first = cy - (len(lines) - 1) * s * 1.3 / 2 + s * 0.36
    out.append(text_lines(tx, first, lines, s, bold=True))
    return "".join(out), (x0 - tail - 14, y0, x0 + w + tail + 14, y0 + h + 12)


def content_svg(inner, bg=CREAM):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{CONTENT_H}" viewBox="0 0 {W} {CONTENT_H}" '
            f'font-family="{FONT}" stroke-linecap="round" stroke-linejoin="round">'
            f'<rect width="{W}" height="{CONTENT_H}" fill="{bg}"/>{inner}</svg>')


def subtitle_svg(text):
    """The subtitle band under the picture: the exact words being said, in a white rounded box."""
    inner = ""
    if text:
        if W < H:   # phone: big words, more lines
            size, lines = fit_text(text, W - 90, SUB_H - 50, 48, 30)
        else:
            size, lines = fit_text(text, 1160, 96, 30, 18)
        lh = size * 1.25
        tw = max(stage._tw(l, size) for l in lines)
        bw, bh = tw + 48, len(lines) * lh + 18
        x0, y0 = (W - bw) / 2, (SUB_H - bh) / 2 - 2
        first = y0 + 9 + lh / 2 + size * 0.35
        inner = (f'<rect x="{f1(x0)}" y="{f1(y0)}" width="{f1(bw)}" height="{f1(bh)}" rx="16" fill="#ffffff" '
                 f'stroke="{INK}" stroke-width="2.5"/>' + text_lines(W / 2, first, lines, size, lh=1.25))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{SUB_H}" viewBox="0 0 {W} {SUB_H}" '
            f'font-family="{FONT}"><rect width="{W}" height="{SUB_H}" fill="{CREAM}"/>{inner}</svg>')


def chalkboard(x, y, w, h, lines, shown, appearing=1.0, size=None):
    """A wooden-framed chalkboard with the first `shown` lines written; the last one fading in."""
    out = [f'<rect x="{f1(x - 14)}" y="{f1(y - 14)}" width="{f1(w + 28)}" height="{f1(h + 28)}" rx="10" fill="{stage.WOOD}" stroke="{INK}" stroke-width="3"/>',
           f'<rect x="{f1(x)}" y="{f1(y)}" width="{f1(w)}" height="{f1(h)}" rx="4" fill="#4F7D66" stroke="{INK}" stroke-width="2.4"/>',
           f'<rect x="{f1(x + w - 90)}" y="{f1(y + h + 2)}" width="40" height="9" rx="2" fill="#ffffff" stroke="{INK}" stroke-width="1.6"/>']
    pad = 44
    if size is None:
        size = board_size(lines, w - 2 * pad, h - 2 * pad)
    lh = size * 1.5
    top = y + h / 2 - lh * len(lines) / 2 + lh / 2 + size * 0.35
    for i, ln in enumerate(lines[:shown]):
        last = i == shown - 1 and appearing < 1
        dx = -24 * (1 - appearing) if last else 0
        op = f' opacity="{appearing:.2f}"' if last else ""
        out.append(f'<g{op}>' + text_lines(x + pad + dx, top + i * lh, [ln], size, fill="#ffffff", anchor="start") + '</g>')
    return "".join(out)


def board_size(lines, max_w, max_h, size=40):
    s = size
    while s > 18 and (max(stage._tw(l, s) for l in lines) > max_w or len(lines) * s * 1.5 > max_h):
        s -= 1
    return s


def card(x, y, w, h, heading, text, fill, head_color, size=None):
    """A rounded question/answer card with a big heading and the text wrapped to fit."""
    out = [f'<rect x="{f1(x + 6)}" y="{f1(y + 8)}" width="{f1(w)}" height="{f1(h)}" rx="28" fill="#E9DFD0"/>',
           f'<rect x="{f1(x)}" y="{f1(y)}" width="{f1(w)}" height="{f1(h)}" rx="28" fill="{fill}" stroke="{INK}" stroke-width="3.2"/>',
           text_lines(x + w / 2, y + 66, [heading], 46, fill=head_color, bold=True,
                      extra=f' stroke="{INK}" stroke-width="2" paint-order="stroke"').replace('stroke="none" ', "", 1)]
    s, lines = fit_text(text, w - 90, h - 190, size or 34, 18)
    lh = s * 1.3
    top = y + 96 + (h - 190 - lh * len(lines)) / 2 + s
    out.append(text_lines(x + w / 2, top, lines, s, lh=1.3))
    return "".join(out)


def countdown(cx, cy, r, secs_left, frac_left):
    """A pie timer: the coloured slice shrinks as time runs out, with the seconds left in the middle."""
    out = [f'<circle cx="{f1(cx)}" cy="{f1(cy)}" r="{f1(r)}" fill="#ffffff" stroke="{INK}" stroke-width="3"/>']
    if frac_left >= 0.999:
        out.append(f'<circle cx="{f1(cx)}" cy="{f1(cy)}" r="{f1(r - 6)}" fill="#9DD9D2"/>')
    elif frac_left > 0.001:
        a = -math.pi / 2 + 2 * math.pi * (1 - frac_left)
        ex, ey = cx + (r - 6) * math.cos(a), cy + (r - 6) * math.sin(a)
        large = 1 if frac_left > 0.5 else 0
        out.append(f'<path d="M{f1(cx)} {f1(cy)} L{f1(ex)} {f1(ey)} A{f1(r - 6)} {f1(r - 6)} 0 {large} 1 {f1(cx)} {f1(cy - r + 6)} Z" fill="#9DD9D2"/>')
    out.append(f'<circle cx="{f1(cx)}" cy="{f1(cy)}" r="{f1(r * 0.52)}" fill="#ffffff" stroke="{INK}" stroke-width="2"/>')
    out.append(text_lines(cx, cy + r * 0.2, [str(secs_left)], r * 0.6, bold=True))
    return "".join(out)
