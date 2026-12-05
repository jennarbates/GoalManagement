"""Queues, stacks, a trace table and a colour key, drawn the way textbooks and courses do (ANIMATION_GUIDE.md).

Scene items (scene units; all keys optional except the first):

  {"queue": [vals front..back], "x": left, "y": middle, "cell": 34, "cw": cell width, "slots": 5,
   "label": "queue", "op": "enqueue" | "dequeue" | None, "gap": empty slots before the front, "size": 17}
      A horizontal row of boxes. "front" points at the first item, "back" at the last. An "enqueue" arrow
      goes into the back end, a "dequeue" arrow comes out of the front; the arrow being used is coloured.
  {"stack": [vals bottom..top], "x": middle, "y": bottom, "cell": 30, "cw": 70, "slots": 5,
   "label": "stack", "op": "push" | "pop" | None, "as": "box" | "plates", "size": 17}
      A column on a fixed bottom, growing upward, with a "top" pointer; "push" comes down onto the top,
      "pop" goes up off it.
  {"table": [[cells], ...], "head": [titles], "x": left, "y": top, "colw": [widths], "rowh": 22, "size": 13}
  {"key": [[colour, words], ...], "x": left, "y": top, "size": 13}   node colours, shown the first time

While one changes, scene_svg adds "_from" (the item before) and "_t" (eased 0..1): items slide between
places, new ones come in along the enqueue / push arrow, leaving ones go out along dequeue / pop. Only solid
colours are used; a leaving item shrinks away instead of fading.
"""
import math

import stage

INK = stage.INK
PAL = stage.PALETTE
WAIT = PAL["yellow"][1]
EMPTY = "#FFFDF8"
PALE = "#D9CFC2"
COLOURS = dict({c: v[1] for c, v in PAL.items()}, white="#ffffff")   # the same fills stage gives nodes
KINDS = ("queue", "stack", "table", "key")


def kind_of(it):
    return next((k for k in KINDS if k in it), None)


def _f(v):
    return stage._f(v)


def _t(x, y, s, size, bold=False, fill=INK, anchor="middle"):
    return stage._text(x, y + size * 0.35, s, size, anchor, bold, fill)


def _ease(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def _arrow(pts, colour, sw=3.2, label=None, size=14, label_at=None):
    a = {"arrow": [list(p) for p in pts], "width": sw}
    if len(pts) == 3:
        a["curve"] = 0.35
    svg = stage._draw_arrow(dict(a, color=None), stage._Ctx(10, 10, True)).replace(f'stroke="{INK}"', f'stroke="{colour}"')
    svg = svg.replace(f'fill="{INK}"', f'fill="{colour}"')
    if label:
        lx, ly = label_at
        svg += _t(lx, ly, label, size, True, INK if colour != PALE else "#9a8f84")
    return svg


def _box(cx, cy, w, h, val, size, fill, scale=1.0, plate=False):
    if scale <= 0.02:
        return ""
    w, h = w * scale, h * scale
    if plate:
        out = (f'<ellipse cx="{_f(cx)}" cy="{_f(cy)}" rx="{_f(w / 2)}" ry="{_f(h / 2)}" fill="#ffffff" stroke="{INK}" stroke-width="2.4"/>'
               f'<ellipse cx="{_f(cx)}" cy="{_f(cy)}" rx="{_f(w * 0.33)}" ry="{_f(h * 0.3)}" fill="{fill}" stroke="#B8AEA2" stroke-width="1.6"/>')
    else:
        out = stage._rect(cx - w / 2, cy - h / 2, w, h, fill, INK, 2.4, rx=5)
    return out + _t(cx, cy, val, size * scale, True)


def _pointer_up(x, y, word, size):
    """A small arrow pointing up at (x, y) with a word under it."""
    return (stage._p(f"M{_f(x)} {_f(y + 16)} L{_f(x)} {_f(y + 3)}", stroke=INK, sw=2.2)
            + stage._p(f"M{_f(x - 5)} {_f(y + 8)} L{_f(x)} {_f(y + 2)} L{_f(x + 5)} {_f(y + 8)}", stroke=INK, sw=2.2)
            + _t(x, y + 16 + size * 0.75, word, size, True))


def _op(it, field, add, take):
    """The operation to colour: while changing, whichever is happening (taking wins); otherwise "op"."""
    prev = it.get("_from")
    if prev is not None and it.get("_t", 1.0) < 1.0:
        a, b = list(prev.get(field, [])), list(it.get(field, []))
        if any(v not in b for v in a):
            return take
        if any(v not in a for v in b):
            return add
    return it.get("op")


def _moves(prev, cur, t, staged):
    """Per value: (from_index, to_index, u) where None means off the end; u is that value's eased progress."""
    pv, cv = list(prev or []), list(cur or [])
    leaving = [v for v in pv if v not in cv]
    out = {}
    for v in set(pv) | set(cv):
        a = pv.index(v) if v in pv else None
        b = cv.index(v) if v in cv else None
        if b is None:
            u = _ease(t / 0.55) if staged else _ease(t)
        elif a is None:
            u = _ease(t)
        else:
            u = _ease((t - 0.35) / 0.65) if (staged and leaving) else _ease(t)
        out[v] = (a, b, u)
    return out


def queue_svg(it):
    q = list(it.get("queue", []))
    x, y = it["x"], it["y"]
    h = it.get("cell", 34)
    w = it.get("cw", h)
    n = max(it.get("slots", 5), len(q))
    size = it.get("size", 17)
    gap = it.get("gap", 0)
    op = _op(it, "queue", "enqueue", "dequeue")
    right = x + n * w
    out = []
    if it.get("label", "queue"):
        out.append(_t(x, y - h / 2 - size * 0.95, it.get("label", "queue"), size, True, anchor="start"))
    # the row of empty slots
    out.append(stage._rect(x, y - h / 2, n * w, h, EMPTY, "#B8AEA2", 2, rx=4))
    for i in range(1, n):
        out.append(stage._p(f"M{_f(x + i * w)} {_f(y - h / 2 + 4)} V{_f(y + h / 2 - 4)}", stroke="#D3C9BC", sw=1.6))
    # the two ends
    ec = PAL["blue"][2] if op == "enqueue" else PALE
    dc = PAL["coral"][2] if op == "dequeue" else PALE
    out.append(_arrow([(right + 62, y), (right + 6, y)], ec, label="enqueue", size=size * 0.8,
                      label_at=(right + 36, y - h / 2 - size * 0.55)))
    out.append(_arrow([(x - 6, y), (x - 62, y)], dc, label="dequeue", size=size * 0.8,
                      label_at=(x - 36, y - h / 2 - size * 0.55)))
    # the items, sliding between places while the queue changes
    prev = it.get("_from")
    t = it.get("_t", 1.0)
    pgap = prev.get("gap", 0) if prev else gap
    mv = _moves(prev.get("queue") if prev else q, q, t if prev else 1.0, staged=True)
    pos = {}
    for v, (a, b, u) in mv.items():
        xa = x + (a + pgap + 0.5) * w if a is not None else right + 40
        xb = x + (b + gap + 0.5) * w if b is not None else x - 70
        cx = xa + (xb - xa) * u
        sc = 1.0
        if b is None:
            sc = 1.0 - _ease((u - 0.7) / 0.3)
        elif a is None:
            sc = 0.7 + 0.3 * u
        pos[v] = cx
        fill = WAIT
        if v in it.get("hl", []):
            fill = PAL["coral"][1]
        out.append(_box(cx, y, w - 6, h - 6, v, size, fill, sc))
    if q:
        fx, bx = pos[q[0]], pos[q[-1]]
        out.append(_pointer_up(fx, y + h / 2, "front", size * 0.8))
        if len(q) > 1:
            out.append(_pointer_up(bx, y + h / 2, "back", size * 0.8))
        else:
            out.append(_t(fx, y + h / 2 + 16 + size * 1.6, "(also back)", size * 0.7))
    else:
        out.append(_t(x + n * w / 2, y, "empty", size * 0.85, fill="#9a8f84"))
    return "".join(out)


def queue_bbox(it):
    x, y = it["x"], it["y"]
    h = it.get("cell", 34)
    w = it.get("cw", h)
    n = max(it.get("slots", 5), len(it.get("queue", [])))
    size = it.get("size", 17)
    return (x - 70, y - h / 2 - size * 1.6, x + n * w + 70, y + h / 2 + 16 + size * 1.9)


def stack_svg(it):
    st = list(it.get("stack", []))
    x, y = it["x"], it["y"]
    h = it.get("cell", 30)
    w = it.get("cw", 70)
    n = max(it.get("slots", 5), len(st))
    size = it.get("size", 17)
    op = _op(it, "stack", "push", "pop")
    plates = it.get("as") == "plates"
    top_y = y - n * h
    out = []
    if it.get("label", "stack"):
        out.append(_t(x, top_y - size * 2.6, it.get("label", "stack"), size, True))
    # walls and a fixed bottom
    out.append(stage._p(f"M{_f(x - w / 2 - 6)} {_f(top_y)} V{_f(y)} H{_f(x + w / 2 + 6)} V{_f(top_y)}",
                        stroke="#B8AEA2", sw=2.4))
    out.append(stage._rect(x - w / 2 - 16, y, w + 32, 7, "#C9B79F", INK, 2, rx=3))
    pc = PAL["blue"][2] if op == "push" else PALE
    oc = PAL["coral"][2] if op == "pop" else PALE
    prev = it.get("_from")
    t = it.get("_t", 1.0)
    mv = _moves(prev.get("stack") if prev else st, st, t if prev else 1.0, staged=False)
    k = len(st)
    land = y - (k + 0.5) * h if op != "pop" else y - (k + 0.5) * h
    out.append(_arrow([(x - w / 2 - 44, top_y - 34), (x - w / 2 - 8, top_y - 30), (x - 6, land - h * 0.2 if op == "push" else top_y - 4)],
                      pc, label="push", size=size * 0.8, label_at=(x - w / 2 - 44, top_y - 34 - size * 0.9)))
    out.append(_arrow([(x + 6, top_y - 4), (x + w / 2 + 8, top_y - 30), (x + w / 2 + 44, top_y - 34)],
                      oc, label="pop", size=size * 0.8, label_at=(x + w / 2 + 44, top_y - 34 - size * 0.9)))
    ys = {}
    for v, (a, b, u) in mv.items():
        ya = y - (a + 0.5) * h if a is not None else top_y - h * 1.2
        yb = y - (b + 0.5) * h if b is not None else top_y - h * 1.2
        xa = x if a is not None else x - w * 0.9
        xb = x if b is not None else x + w * 0.9
        if a is None:   # pushed: comes down from above-left onto the top
            cx, cy = xa + (xb - xa) * _ease(u / 0.5), ya + (yb - ya) * _ease((u - 0.3) / 0.7)
        elif b is None:  # popped: lifts off the top, then goes up-right
            cx, cy = xa + (xb - xa) * _ease((u - 0.4) / 0.6), ya + (yb - ya) * _ease(u / 0.6)
        else:
            cx, cy = x, ya + (yb - ya) * u
        sc = 1.0 - _ease((u - 0.75) / 0.25) if b is None else 1.0
        ys[v] = cy
        fill = WAIT if not plates else PAL["yellow"][0]
        if v in it.get("hl", []):
            fill = PAL["coral"][1]
        out.append(_box(cx, cy, w - 6 if not plates else w + 8, h - 4 if not plates else h + 6, v, size, fill, sc, plates))
    if st:
        ty = ys[st[-1]]
        px = x + w / 2 + 12
        out.append(stage._p(f"M{_f(px + 40)} {_f(ty)} L{_f(px + 2)} {_f(ty)}", stroke=INK, sw=2.2)
                   + stage._p(f"M{_f(px + 8)} {_f(ty - 5)} L{_f(px + 1)} {_f(ty)} L{_f(px + 8)} {_f(ty + 5)}", stroke=INK, sw=2.2)
                   + _t(px + 44, ty, "top", size * 0.8, True, anchor="start"))
    else:
        out.append(_t(x, y - h, "empty", size * 0.85, fill="#9a8f84"))
    return "".join(out)


def stack_bbox(it):
    x, y = it["x"], it["y"]
    h = it.get("cell", 30)
    w = it.get("cw", 70)
    n = max(it.get("slots", 5), len(it.get("stack", [])))
    size = it.get("size", 17)
    return (x - w / 2 - 60, y - n * h - size * 3.4, x + w / 2 + 96, y + 9)


def table_svg(it):
    rows = it.get("table", [])
    head = it.get("head", [])
    x, y = it["x"], it["y"]
    colw = it.get("colw", [40, 120, 60])
    rh = it.get("rowh", 22)
    size = it.get("size", 13)
    W = sum(colw)
    prev = it.get("_from")
    t = it.get("_t", 1.0)
    n_old = len(prev.get("table", [])) if prev else len(rows)
    out = [stage._rect(x, y, W, rh * (len(rows) + 1), "#ffffff", INK, 1.8, rx=4),
           stage._rect(x, y, W, rh, PAL["gray"][1], INK, 1.8, rx=4)]
    cx = x
    for j, wj in enumerate(colw):
        if j:
            out.append(stage._p(f"M{_f(cx)} {_f(y)} V{_f(y + rh * (len(rows) + 1))}", stroke="#B8AEA2", sw=1.4))
        if j < len(head):
            out.append(_t(cx + wj / 2, y + rh / 2, head[j], size * 0.9, True))
        cx += wj
    for i, r in enumerate(rows):
        ry = y + rh * (i + 1)
        if i:
            out.append(stage._p(f"M{_f(x)} {_f(ry)} H{_f(x + W)}", stroke="#E3DACE", sw=1.2))
        sc = 1.0
        if i >= n_old:
            sc = 0.4 + 0.6 * _ease(t)
        cx = x
        for j, wj in enumerate(colw):
            if j < len(r) and sc > 0:
                out.append(_t(cx + wj / 2, ry + rh / 2, r[j], size * sc))
            cx += wj
        if i == len(rows) - 1 and it.get("mark_last", True):
            out.append(stage._rect(x + 1.5, ry + 1.5, W - 3, rh - 3, "none", PAL["coral"][2], 2, rx=3))
    return "".join(out)


def table_bbox(it):
    colw = it.get("colw", [40, 120, 60])
    rh = it.get("rowh", 22)
    return (it["x"], it["y"], it["x"] + sum(colw), it["y"] + rh * (len(it.get("table", [])) + 1))


def key_svg(it):
    x, y = it["x"], it["y"]
    size = it.get("size", 13)
    out = []
    for i, (col, word) in enumerate(it["key"]):
        cy = y + i * size * 1.6 + size * 0.6
        out.append(f'<circle cx="{_f(x + size * 0.6)}" cy="{_f(cy)}" r="{_f(size * 0.55)}" fill="{COLOURS.get(col, col)}" '
                   f'stroke="{INK}" stroke-width="1.8"/>')
        out.append(_t(x + size * 1.5, cy, word, size, anchor="start"))
    return "".join(out)


def key_bbox(it):
    size = it.get("size", 13)
    w = max(stage._tw(wd, size) for _, wd in it["key"]) + size * 1.6
    return (it["x"], it["y"], it["x"] + w, it["y"] + len(it["key"]) * size * 1.6)


def draw(it):
    return {"queue": queue_svg, "stack": stack_svg, "table": table_svg, "key": key_svg}[kind_of(it)](it)


def bbox(it):
    return {"queue": queue_bbox, "stack": stack_bbox, "table": table_bbox, "key": key_bbox}[kind_of(it)](it)
