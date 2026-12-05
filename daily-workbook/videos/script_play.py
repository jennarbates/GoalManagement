"""Play a lesson script: the little guys talk to you, act scenes out and ask you things, shot by shot.

A script is videos/scripts/<key>.json:

    {"key": ..., "title": ..., "names": {"frog": "Frog", ...},
     "specs": {"frog_graph": {scene spec}, ...},          # reusable scenes, same format as stage.render
     "beats": [beat, ...]}

Every beat is one shot. Its "lines" are spoken one after another, each {"who": guy, "say": text}; the
subtitle shows "Frog: text", the narrator speaks a cleaned copy (speech.say_text, or "speak" if given).
Optional on a line: "pause" (seconds of quiet before it, default 0.1), "after" (seconds of quiet after it,
for "what do you think?" beats), "countdown" (seconds of "your turn" pie timer after it), "face" and
"pose" ({guy: value}, or a bare value for the speaker; these stay until changed). Each guy speaks in their
own voice from the cast sheet (speech.CAST). Gaps between lines come from GAP_SAME / GAP_SWITCH /
GAP_QUESTION / GAP_LAST below, and Piper pauses speech.SENTENCE_SILENCE between sentences in a line.

Beat types (all may carry "section": a title that becomes the ribbon at the top from then on):

  talk     guys framed close on a pale backdrop: {"backdrop", "guys": [{"guy", "pose", "face", "hold",
           "facing", "wear"}], "ribbon": optional big title, "behind": {"spec" | "panel", "frame", "set",
           "drop"} (the topic's graph, drawn pale behind them), "enter": false (skip the walk-in)}. They walk
           in; the speaker gestures, lip-flaps and bobs; listeners turn to the speaker and nod. A line's "pic"
           ({"spec": ...}) pops a little picture into a thought cloud over the speaker's head (for recaps).
  scene    a scene that changes in step with the words. The scene is "spec" (a name from "specs" or an
           inline spec) or "panel" (+ "frame" for one strip frame) from the lesson story. Items are
           named by key: a node by its name ("a"), an edge by "a-b" (either order), a guy by its name,
           anything by its "id". Beat options: "backdrop", "node_as", "edge_as" (restyle), "drop" (keys),
           "set" ({key: {prop: value}}, value null deletes the prop), "add" (items), "build" (pop items in
           one by one at the start, default true), "bubbles" (keep speech bubbles, default false),
           "host" ({"guy", "pose", "hold", "face"}: a big guy on the left, scene on the right), "card"
           ({"head", "text", "kind": "q"|"a"}: a card on the right, scene on the left).
           Line options, applied as the line starts: "show"/"hide" (keys; a key shown by some line is
           hidden until then), "set", "add", "card" (change the card; null removes it), "path" ({"guy": key,
           "nodes": [...], "pose": "run", "at": [dx, dy], "trail": true}: the guy travels node by node,
           landing on each node as its name is said, leaving footprints). A guy whose x/y a line changes
           walks there instead of jumping. Beside a card, lily pads become plain round nodes with big
           letters and the scene is cropped to the graph.
  board    a chalkboard written in step with the words: {"guy", "pose", "text": [board lines]};
           a line's "write": n shows the first n board lines from that line on. Whoever speaks stands at
           the board.

Layouts: set_canvas(False) is 1280x720; set_canvas(True) is the 1080x1920 phone version with the scene on
top and the card, host or a big copy of the speaker underneath, and bigger subtitles.

Speaking guys anywhere on screen (host, talk cast, scene guys) lip-flap; listeners blink.
"""
import copy
import json
import math
import re
import time
from pathlib import Path

import anim
import make_video as mv
import motion
import speech
from anim import W, CONTENT_H

FPS = mv.FPS
# Breathing room between lines (seconds). Inside one clip Piper adds speech.SENTENCE_SILENCE between sentences.
GAP_SAME = 0.35       # the same guy goes on
GAP_SWITCH = 0.65     # another guy answers
GAP_QUESTION = 1.1    # after a question (to the viewer or another guy), unless the line sets its own "after"
GAP_LAST = 0.5        # after a shot's last line, before the cut
LEAD = 3
BUILD_STAGGER = 2
PAUSE_TEXT = "Pause the video if you need more time."


VERTICAL = False


def set_canvas(vertical):
    """Switch every module to the horizontal (1280x720) or the vertical phone (1080x1920) canvas."""
    global VERTICAL, W, CONTENT_H
    w, h, ch = (1080, 1920, 1560) if vertical else (1280, 720, 600)
    for mod in (anim, mv):
        mod.W, mod.H, mod.CONTENT_H, mod.SUB_H = w, h, ch, h - ch
    W, CONTENT_H, VERTICAL = w, ch, vertical


def load_script(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def names_of(script):
    out = {n: n.capitalize() for n in anim.cast.CHARS}
    out.update(script.get("names", {}))
    return out


class Line(mv.Say):
    """A spoken script line on a shot clock, with its countdown window (if any)."""

    def __init__(self, line, sub, samples, start, spf):
        super().__init__(sub, samples, start, spf)
        self.line = line
        self.who = line.get("who")
        self.cd = None


def schedule(v, lines, start, names):
    t, out = start, []
    for i, ln in enumerate(lines):
        t += round(ln.get("pause", 0.1) * FPS)
        text = ln["say"]
        spoken = ln.get("speak") or speech.say_text(text)
        who = ln.get("who")
        sub = f"{names.get(who, who)}: {text}" if who else text
        s = Line(ln, sub, v.narr.clip(spoken, who), t, v.spf)
        t = s.end
        if ln.get("countdown"):
            s.cd = (t + 8, t + 8 + round(ln["countdown"] * FPS))
            t = s.cd[1] + 6
        out.append(s)
        nxt = lines[i + 1] if i + 1 < len(lines) else None
        if nxt is None:
            gap = GAP_LAST
        elif ln.get("countdown"):
            gap = GAP_SAME
        elif text.rstrip().endswith("?") and not ln.get("after"):
            gap = GAP_QUESTION
        elif nxt.get("who") != who:
            gap = GAP_SWITCH
        else:
            gap = GAP_SAME
        t += round((ln.get("after", 0) + gap) * FPS)
    return out, t


def sub_at_fn(says):
    def sub_at(f):
        for s in says:
            if s.cd and s.cd[0] <= f < s.cd[1]:
                return PAUSE_TEXT
        cur = [s for s in says if s.start <= f]
        if not cur:
            return ""
        s = cur[-1]
        return s.sub if f < s.end + 18 else ""
    return sub_at


def countdown_at(says, f):
    """(seconds left, fraction left) if a countdown is running at frame f."""
    for s in says:
        if s.cd and s.cd[0] <= f < s.cd[1]:
            left = s.cd[1] - f
            total = s.cd[1] - s.cd[0]
            return max(1, math.ceil(left / FPS)), round(left / total, 3)
    return None


def change_frames(says):
    return [max(0, s.start - LEAD) for s in says]


def state_index(changes, f):
    """0 before the first line's change, k after line k-1's change."""
    return sum(1 for c in changes if c <= f)


class Persona:
    """Faces and poses set by lines, persistent from that line on: persona.at(k)[guy] -> {face, pose}."""

    def __init__(self, lines):
        cur = {}
        self.states = [dict()]
        for ln in lines:
            who = ln.get("who")
            for field in ("face", "pose"):
                val = ln.get(field)
                if val is None:
                    continue
                if not isinstance(val, dict):
                    val = {who: val}
                for g, x in val.items():
                    cur.setdefault(g, {})[field] = x
            self.states.append(copy.deepcopy(cur))

    def at(self, k):
        return self.states[min(k, len(self.states) - 1)]


def live(troupe, name, f, talking, base, size, walking=False):
    """(face, rig) for a guy drawn size px tall: breathing, blinks, weight shifts, listening and talking
    (motion.py), laid on the base face and pose."""
    m = troupe.at(name, f, talking, walking)
    return m.face(base), m.rig(size / 120)


# ---------------------------------------------------------------- scene model

def item_key(it, i):
    if "id" in it:
        return str(it["id"])
    if "node" in it:
        return str(it["node"])
    if "edge" in it:
        return "-".join(str(x) for x in it["edge"])
    if "guy" in it:
        return it["guy"]
    return f"#{i}"


class Items:
    """An ordered key -> item map that finds an edge 'a-b' as 'b-a' too."""

    def __init__(self, items, start=0):
        self.order = []
        self.d = {}
        for i, it in enumerate(items):
            self.add(it, start + i)

    def add(self, it, i=None):
        k = item_key(it, len(self.order) if i is None else i)
        base, n = k, 2
        while k in self.d:
            k = f"{base}#{n}"
            n += 1
        self.order.append(k)
        self.d[k] = copy.deepcopy(it)
        return k

    def find(self, k):
        k = str(k)
        if k in self.d:
            return k
        if "-" in k:
            r = "-".join(reversed(k.split("-")))
            if r in self.d:
                return r
        raise KeyError(f"no scene item {k!r} (have {', '.join(self.order)})")

    def set(self, k, props):
        it = self.d[self.find(k)]
        for p, val in props.items():
            if val is None:
                it.pop(p, None)
            else:
                it[p] = val

    def drop(self, k):
        k = self.find(k)
        self.order.remove(k)
        del self.d[k]

    def copy(self):
        c = Items([])
        c.order = list(self.order)
        c.d = copy.deepcopy(self.d)
        return c


def resolve_spec(script, lesson, b):
    if "panel" in b:
        p = lesson["story"][b["panel"]]
        if "frame" in b:
            frames = p["strip"]
            size = p.get("strip_size", {"w": 640, "h": 220})
            fw, fh = anim.stage.frame_size(len(frames), size["w"], size["h"], 12)
            spec = copy.deepcopy(frames[b["frame"]])
            spec.setdefault("w", fw)
            spec.setdefault("h", fh)
        else:
            spec = copy.deepcopy(p["act"])
    else:
        spec = b["spec"]
        spec = copy.deepcopy(script["specs"][spec] if isinstance(spec, str) else spec)
    spec.pop("caption", None)
    if b.get("backdrop"):
        spec["backdrop"] = b["backdrop"]
    for dim in ("w", "h"):   # a beat can widen a shared scene (room for a queue or stack beside the graph)
        if b.get(dim):
            spec[dim] = b[dim]
    for it in spec.get("items", []):
        if "node" in it and b.get("node_as"):
            it["as"] = b["node_as"]
        if "edge" in it and b.get("edge_as"):
            it["as"] = b["edge_as"]
        if "guy" in it and not b.get("bubbles"):
            for k in ("say", "think", "bubble", "bubble_w"):
                it.pop(k, None)
    return spec


class SceneTrack:
    """The scene's item list before line 0 and after each line, and what changed when."""

    def __init__(self, script, lesson, b, persona, card=False, aspect=None):
        spec = resolve_spec(script, lesson, b)
        self.w, self.h = spec.get("w", 600), spec.get("h", 240)
        self.base = {k: v for k, v in spec.items() if k != "items"}
        items = Items(spec.get("items", []))
        for k in b.get("drop", []):
            items.drop(k)
        for k, props in b.get("set", {}).items():
            items.set(k, props)
        for it in b.get("add", []):
            items.add(it)
        lines = b.get("lines", [])
        hidden = set(b.get("hidden", []))
        later_items = Items([])
        for ln in lines:
            for it in ln.get("add", []):
                later_items.add(it)
            hidden |= set(ln.get("show", []))
        hidden = {items.find(k) if not self._is_later(k, items, later_items) else k for k in hidden}
        self.states = []
        vis = set(items.order) - hidden
        self.states.append((items.copy(), set(vis)))
        for ln in lines:
            for it in ln.get("add", []):
                k = items.add(it)
                if k not in hidden:
                    vis.add(k)
            for k, props in ln.get("set", {}).items():
                items.set(k, props)
            for k in ln.get("show", []):
                vis.add(items.find(k))
            for k in ln.get("hide", []):
                vis.discard(items.find(k))
            self.states.append((items.copy(), set(vis)))
        self.persona = persona
        self.tall = False
        if VERTICAL and not card and self.base.get("tall"):
            self._tall(b)
        elif VERTICAL and not card and (b.get("vset") or b.get("vshift")):
            self._vset(b)   # no graph to re-arrange, but the beat still places things for the narrow box
        if card:
            self._card_fit(aspect or SCENE_CARD[2] / SCENE_CARD[3])
        elif VERTICAL:
            self._card_fit(aspect, restyle=False)

    def _vset(self, b):
        for items, _ in self.states:
            for key, props in b.get("vset", {}).items():
                if key in items.d:
                    items.d[key].update(copy.deepcopy(props))
            for key, (dx, dy) in b.get("vshift", {}).items():
                if key in items.d:
                    _shift(items.d[key], dx, dy)

    def _tall(self, b):
        """Vertical layout: put the nodes where spec["tall"] says (same nodes, edges and labels, re-arranged top to
        bottom). Anything standing near a node moves with that node; anything else keeps its offset from the graph.
        Then the beat's "vset" ({key: props}) and "vshift" ({key: [dx, dy]}) apply in every state."""
        tall = {k: tuple(v) for k, v in self.base["tall"].items()}
        orig = {}
        for items, _ in self.states:
            for it in items.d.values():
                if "node" in it and str(it["node"]) in tall:
                    orig.setdefault(str(it["node"]), (it["x"], it["y"]))
        if not orig:
            return
        self.tall = True
        ox0, ox1 = min(p[0] for p in orig.values()), max(p[0] for p in orig.values())
        oy0, oy1 = min(p[1] for p in orig.values()), max(p[1] for p in orig.values())
        nx0, nx1 = min(tall[k][0] for k in orig), max(tall[k][0] for k in orig)
        ny0, ny1 = min(tall[k][1] for k in orig), max(tall[k][1] for k in orig)

        def g(v, o0, o1, n0, n1):
            if v <= o0:
                return n0 + (v - o0)
            if v >= o1:
                return n1 + (v - o1)
            return n0 + (v - o0) * (n1 - n0) / max(1e-6, o1 - o0)

        def f(x, y):
            best = min(orig, key=lambda k: math.dist((x, y), orig[k]))
            if math.dist((x, y), orig[best]) <= TALL_NEAR:
                return x + tall[best][0] - orig[best][0], y + tall[best][1] - orig[best][1]
            return g(x, ox0, ox1, nx0, nx1), g(y, oy0, oy1, ny0, ny1)

        vset, vshift = b.get("vset", {}), b.get("vshift", {})
        for items, _ in self.states:
            for key, it in items.d.items():
                if "node" in it and str(it["node"]) in tall:
                    it["x"], it["y"] = tall[str(it["node"])]
                elif "x" in it and "y" in it:
                    it["x"], it["y"] = f(it["x"], it["y"])
                for fld in ("arrow", "trail"):
                    if fld in it:
                        it[fld] = [list(f(*pt)) for pt in it[fld]]
                if "ripple" in it:
                    r = it["ripple"]
                    it["ripple"] = list(f(r[0], r[1])) + list(r[2:])
            for key, props in vset.items():
                if key in items.d:
                    items.d[key].update(copy.deepcopy(props))
            for key, (dx, dy) in vshift.items():
                if key in items.d:
                    _shift(items.d[key], dx, dy)
        self.w = max(self.w, nx1 + 80)
        self.h = max(self.h, ny1 + 80)

    def _card_fit(self, aspect, restyle=True):
        """Next to a card the scene is small, so: plain round nodes (a notched lily pad can make "a" look
        like "d"), bigger bold letters, plain lines for planks, and a crop to the graph itself.
        restyle=False (the vertical top box) only crops, so the scene fills the box; labels and rows stay in.
        aspect=None crops to the content and leaves the shape as it is (see fit_aspect)."""
        boxes, extents = [], []
        cx = anim.stage._Ctx(self.w, self.h, True)
        for items, vis in self.states:
            for key, it in items.d.items():
                if "guy" in it and key in vis:
                    sz = it.get("size", 90)
                    extents.append((it["x"] - sz * 0.38, it["y"] - sz * 1.02, it["x"] + sz * 0.38, it["y"] + 4))
                if key in vis and anim.structures.kind_of(it):
                    extents.append(anim.structures.bbox(it))
                if not restyle and key in vis and ("text" in it or "row" in it):
                    try:
                        bb = (anim.stage._text_item if "text" in it else anim.stage._row_item)(it, cx)[1]
                        if "row" in it:  # drawn cells (plates, cups) spill a little past the row's box
                            bb = (bb[0] - 14, bb[1] - 10, bb[2] + 14, bb[3] + 10)
                        extents.append(bb)
                    except Exception:
                        pass
                if not restyle and key in vis and "prop" in it:
                    sz = it.get("size", 50)
                    extents.append((it["x"] - sz / 2, it["y"] - sz / 2, it["x"] + sz / 2, it["y"] + sz / 2))
                if not restyle:
                    if "node" in it:
                        boxes.append((it["x"], it["y"]))
                    continue
                if "node" in it:
                    if it.get("as", "circle") in ("lilypad", "stone", "cloud"):
                        it["as"] = "circle"
                    if it.get("as", "circle") == "circle":
                        it["r"] = max(it.get("r", 26), 27)
                        it["size"] = max(it.get("size", 15), 27)
                    boxes.append((it["x"], it["y"]))
                elif "edge" in it and it.get("as") == "plank":
                    it["as"] = "line"
        if not boxes and not (extents and not restyle):
            return
        mx, my = 58, 52
        if boxes:
            x0, x1 = min(p[0] for p in boxes) - mx, max(p[0] for p in boxes) + mx
            y0, y1 = min(p[1] for p in boxes) - my, max(p[1] for p in boxes) + my
        else:
            x0, y0, x1, y1 = extents[0]
        for ex0, ey0, ex1, ey1 in extents:
            x0, y0, x1, y1 = min(x0, ex0 - 8), min(y0, ey0 - 8), max(x1, ex1 + 8), max(y1, ey1 + 8)
        if not restyle:
            x1 += 70  # room for backdrop corner props (the wall clock) beside a queue or label at the edge
            y0 -= 16
        for items, _ in self.states:
            for it in items.d.values():
                _shift(it, -x0, -y0)
        self.w, self.h = x1 - x0, y1 - y0
        if aspect:
            self.fit_aspect(aspect)

    def fit_aspect(self, aspect):
        """Grow the shorter side (centred) so the scene has this width/height."""
        w, h = self.w, self.h
        dx = dy = 0
        if w / h > aspect:
            h = w / aspect
            dy = (h - self.h) / 2
        else:
            w = h * aspect
            dx = (w - self.w) / 2
        for items, _ in self.states:
            for it in items.d.values():
                _shift(it, dx, dy)
        self.w, self.h = w, h

    def min_text(self, scale, px=None):
        """Text items at least px tall on screen (scale = screen pixels per scene unit)."""
        least = (px or TEXT_MIN_PX) / scale
        for items, _ in self.states:
            for it in items.d.values():
                if "text" in it and it.get("style", "plain") in ("tag", "plain", "sign"):
                    it["size"] = max(it.get("size", 14), least)

    @staticmethod
    def _is_later(k, items, later):
        try:
            items.find(k)
            return False
        except KeyError:
            later.find(k)
            return True

    def visible(self, k):
        items, vis = self.states[min(k, len(self.states) - 1)]
        out = []
        for key in items.order:
            if key in vis:
                it = copy.deepcopy(items.d[key])
                if "guy" in it:
                    pers = self.persona.at(k).get(it["guy"], {})
                    it.update(pers)
                out.append((key, it))
        return out

    def guys(self, k):
        return [it["guy"] for _, it in self.visible(k) if "guy" in it]


def _shift(it, dx, dy):
    """Move one scene item by (dx, dy), whatever its shape."""
    if "x" in it and "y" in it:
        it["x"] += dx
        it["y"] += dy
    for key in ("arrow", "trail"):
        if key in it:
            it[key] = [[p[0] + dx, p[1] + dy] for p in it[key]]
    if "ripple" in it:
        r = it["ripple"]
        it["ripple"] = [r[0] + dx, r[1] + dy] + list(r[2:])


def scene_svg(track, k, prog, faces, rigs, backdrop_alpha=1.0, moving=None, ds=None):
    """The scene body for state k. prog: {key: pop progress}; faces/rigs: {guy name: face / motion rig};
    ds: {key: (item before, eased progress)} for queues and stacks changing right now;
    moving: {guy key: (x, y, pose, facing, trail points or None)} for guys walking right now."""
    keyed = track.visible(k)
    moving = moving or {}
    if moving:
        out = []
        for key, it in keyed:
            if key in moving:
                x, y, pose, facing, trail = moving[key]
                if trail and len(trail) > 1:
                    out.append(("~trail:" + key, {"trail": [list(p) for p in trail], "step": 12}))
                it = dict(it, x=x, y=y)
                if facing:
                    it["facing"] = facing
                if pose:
                    it["pose"] = pose
            out.append((key, it))
        keyed = out
    items = []
    for key, it in keyed:
        if "guy" in it and it["guy"] in faces:
            it["face"] = faces[it["guy"]]
            if it["guy"] in rigs:
                it["_rig"] = rigs[it["guy"]]
        if ds and key in ds:
            it = dict(ds[key][2], _from=ds[key][0], _t=ds[key][1])
        items.append(it)
    spec = dict(track.base)
    spec["items"] = items
    backdrop, parts = anim.scene_parts(spec, track.w, track.h)
    keys = [key for key, _ in keyed]
    progress = []
    for p in parts:
        if p.kind == "bubble":
            progress.append(1.0)
        else:
            progress.append(prog.get(keys[p.order[1]], 1.0))
    return anim.scene_body(backdrop, parts, progress, backdrop_alpha)


# ---------------------------------------------------------------- shared drawing

def banner(title):
    if not title:
        return ""
    if VERTICAL:
        rib, _ = anim.ribbon(W / 2, 66, title, 36, 960)
    else:
        rib, _ = anim.ribbon(W / 2, 38, title, 26, 900)
    return rib


def backdrop_full(name):
    return f'<g transform="scale(2)">{anim.stage.BACKDROPS.get(name, anim.stage._bd_plain)(anim.stage._Ctx(W / 2, CONTENT_H / 2, True))}</g>'


def host_svg(host, face, rig, size=380, x=215):
    return anim.guy_svg(host["guy"], x, CONTENT_H - 10, size, host.get("pose", "stand"), face,
                        host.get("facing", "right"), host.get("hold"), host.get("wear", ()), host.get("effects", ()),
                        rig=rig)


def card_svg(card, box, cd):
    x, y, w, h = box
    size = 46 if VERTICAL else None
    if card.get("kind") == "a":
        out = anim.card(x, y, w, h, card.get("head", "Answer"), card["text"], "#EAF6E4", "#6DB25B", size)
    else:
        out = anim.card(x, y, w, h, card.get("head", "Your turn!"), card["text"], "#FFF5D9", "#E07A62", size)
    if cd:
        secs, frac = cd
        r = 60 if VERTICAL else 44
        out += anim.countdown(x + w - r - 20, y + h - r - 20, r, secs, frac)
    return out


# ---------------------------------------------------------------- beats

def record(v, name, says):
    """Note where each line falls in the whole video (for checking stills against the words)."""
    base = len(v.frames)
    if not hasattr(v, "lines"):
        v.lines = []
    for s in says:
        v.lines.append({"beat": name, "who": s.who, "say": s.line["say"], "start": base + s.start, "end": base + s.end,
                        "countdown": [base + s.cd[0], base + s.cd[1]] if s.cd else None})


# What each guy carries in talk beats when the script doesn't say (held in the back hand, so the front hand
# is free to wave and point).
TALK_PROPS = {"frog": "pencil", "bunny": "stopwatch", "snail": "hourglass", "cat": "magnifier", "bee": "clipboard",
              "sun": "megaphone", "fish": "ruler", "bird": None, "ladybug": "flashlight", "mushroom": "rope",
              "flower": "scissors", "cloud": "umbrella"}
TALK_SIZE = {1: 430, 2: 410, 3: 370, 4: 330, 5: 300, 6: 270}
PIC_W, PIC_H = 330, 200   # a recap line's picture cloud
PIC_W_V, PIC_H_V = 500, 320
WALK = 16
PALE_BACK = 0.5
PALE_SCENE = 0.58


def pale(svg, t, to=None):
    """Every colour in svg mixed t of the way toward the page colour: solid pale colours, no opacity."""
    to = to or anim.CREAM
    tr, tg, tb = (int(to[i:i + 2], 16) for i in (1, 3, 5))

    def mix(m):
        h = m.group(1)
        if len(h) == 3:
            h = "".join(c * 2 for c in h)
        r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
        return "#%02X%02X%02X" % (round(r + (tr - r) * t), round(g + (tg - g) * t), round(b + (tb - b) * t))
    svg = re.sub(r'"(white|black)"', lambda m: '"#FFFFFF"' if m.group(1) == "white" else '"#000000"', svg)
    return re.sub(r"#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})", mix, svg)


def behind_svg(ctx, spec_ref, box):
    """The topic's graph or scene, without its guys, bubbles or backdrop, faded to pale solid colours."""
    return pale(mini_svg(ctx, spec_ref, box, crop=True), PALE_SCENE)


def mini_svg(ctx, spec_ref, box, guys=False, crop=False):
    """A spec's items (no backdrop, no bubbles) fitted into box."""
    spec = resolve_spec(ctx["script"], ctx["lesson"], spec_ref)
    items = Items(spec.get("items", []))
    for k in spec_ref.get("drop", []):
        items.drop(k)
    for k, props in spec_ref.get("set", {}).items():
        items.set(k, props)
    keep = [items.d[k] for k in items.order if guys or "guy" not in items.d[k]]
    for it in keep:
        if guys and "node" in it:   # a recap picture is small: chunkier nodes and letters
            it["r"] = max(it.get("r", 26), 25)
            it["size"] = max(it.get("size", 15), 24)
        for k in ("say", "think"):
            it.pop(k, None)
    w, h = spec.get("w", 600), spec.get("h", 240)
    _, parts = anim.scene_parts({"backdrop": "plain", "items": keep}, w, h)
    body = "".join(p.svg for p in sorted(parts, key=lambda p: p.z) if p.kind != "bubble")
    x0 = y0 = 0
    nodes = [(it["x"], it["y"]) for it in keep if "node" in it]
    if crop and nodes:
        x0, y0 = min(n[0] for n in nodes) - 50, min(n[1] for n in nodes) - 45
        w, h = max(n[0] for n in nodes) + 50 - x0, max(n[1] for n in nodes) + 40 - y0
    s, ox, oy = mv._fit(w, h, box)
    return f'<g transform="translate({ox - x0 * s:.1f} {oy - y0 * s:.1f}) scale({s:.4f})">{body}</g>'


def thought_cloud(x, y, w, h, head, inner, t=1.0):
    """A white thought cloud (top-left x, y) with little puffs down to the speaker's head; inner is drawn
    inside. t < 1 pops it in."""
    ink = anim.INK
    out = [f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{min(w, h) * 0.32:.1f}" fill="#FFFFFF" '
           f'stroke="{ink}" stroke-width="3"/>']
    hx, hy = head
    bx, by = x + w / 2, y + h
    for i, r in enumerate((11, 8, 5)):
        u = (i + 1) / 4
        out.append(f'<circle cx="{bx + (hx - bx) * u:.1f}" cy="{by + (hy - by) * u + 6:.1f}" r="{r}" fill="#FFFFFF" '
                   f'stroke="{ink}" stroke-width="2.5"/>')
    out.append(inner)
    g = "".join(out)
    if t >= 1:
        return g
    sc, op = anim.pop(t)
    cx, cy = x + w / 2, y + h
    return f'<g opacity="{op:.2f}" transform="translate({cx:.1f} {cy:.1f}) scale({sc:.3f}) translate({-cx:.1f} {-cy:.1f})">{g}</g>'



def talk_pose(line, first):
    """A speaking guy's gesture when the script doesn't give one."""
    text = line["say"].rstrip()
    if first:
        return "wave"
    if text.endswith("!"):
        return "cheer"
    return "point"


def talk_beat(v, b, ctx, name):
    """Guys framed close, walking in, gesturing as they speak and turning to listen, in front of a pale
    copy of the topic's graph ("behind": {"spec" | "panel", "frame", "set", "drop"}) on a pale backdrop."""
    guys = b["guys"]
    lines = b["lines"]
    n = len(guys)
    if VERTICAL:
        size = min(470, W / n / 0.6 * 0.9)
        pw, ph = PIC_W_V, PIC_H_V
    else:
        size = TALK_SIZE.get(n, 240)
        pw, ph = PIC_W, PIC_H
    if n == 1:
        xs = [W / 2]
    else:
        spread = 290 if not VERTICAL else 250
        lo, hi = (W / 2 - spread, W / 2 + spread) if n == 2 else (size * 0.38 + 24, W - size * 0.38 - 24)
        xs = [lo + (hi - lo) * i / (n - 1) for i in range(n)]
    feet = CONTENT_H + size * (0.06 if VERTICAL else 0.1)
    enter = b.get("enter", True)
    t_in = WALK + 3 * (n - 1) if enter else 0
    persona = Persona(lines)
    says, end = schedule(v, lines, t_in + 8, ctx["names"])
    nframes = end + 10
    changes = change_frames(says)
    troupe = motion.Troupe(("talk", ctx["n"]), says, nframes)
    ribbon, top = "", 40
    if b.get("ribbon"):
        ribbon, rb = anim.ribbon(W / 2, 70 if VERTICAL else 52, b["ribbon"], 40 if VERTICAL else 34, 1000 if not VERTICAL else 960)
        top = rb[3] + 10
    back = pale(backdrop_full(b.get("backdrop", "park")), PALE_BACK)
    bbox = (40, top + 20, W - 80, 640) if VERTICAL else (60, top, W - 120, max(150, 330 - top))
    behind = behind_svg(ctx, b["behind"], bbox) if b.get("behind") else ""
    first_line = {}
    for i, s_ in enumerate(says):
        first_line.setdefault(s_.who, i)
    start_x = [(-size * 0.5 if x < W / 2 else W + size * 0.5) for x in xs]
    pics = {}
    for j, ln in enumerate(lines):
        if ln.get("pic"):
            gi = next(i for i, g in enumerate(guys) if g["guy"] == ln["who"])
            cw, ch = pw, ph
            head = (xs[gi], feet - size * 0.92)
            cx = min(max(xs[gi] - cw / 2, 16), W - cw - 16)
            cy = max(top - 6, head[1] - ch - 40)
            pad = 18
            inner = mini_svg(ctx, ln["pic"], (cx + pad, cy + pad, cw - 2 * pad, ch - 2 * pad), guys=True)
            pics[j] = (cx, cy, cw, ch, head, inner)

    def draw(f, talking):
        k = state_index(changes, f)
        pers = persona.at(k)
        speaker = talking.who if talking is not None else None
        sx = next((xs[i] for i, g in enumerate(guys) if g["guy"] == speaker), None)
        cur_i = says.index(talking) if talking is not None else None
        excited = talking is not None and talking.line["say"].rstrip().endswith("!")
        st = []
        for i, g in enumerate(guys):
            nm = g["guy"]
            p = pers.get(nm, {})
            t0 = 3 * i
            u = 1.0 if not enter else min(1.0, max(0.0, (f - t0) / WALK))
            walking = enter and u < 1.0
            e = 1 - (1 - u) ** 2
            x = start_x[i] + (xs[i] - start_x[i]) * e
            if walking:
                pose = "walk"
                facing = "right" if start_x[i] < xs[i] else "left"
                dy = -motion.walk_hop(f + 3 * i, 8)
            else:
                dy = 0
                if nm == speaker:
                    pose = p.get("pose") or talk_pose(talking.line, first_line.get(nm) == cur_i and k == cur_i + 1)                         if "pose" not in p else p["pose"]
                    others = [xs[j] for j, gg in enumerate(guys) if gg["guy"] != nm]
                    mid = sum(others) / len(others) if others else W / 2
                    facing = "right" if mid >= xs[i] else "left"
                else:
                    pose = p.get("pose", g.get("pose", "stand"))
                    tx = sx if sx is not None else W / 2
                    facing = "right" if tx >= xs[i] else "left"
            base = p.get("face", g.get("face", "happy"))
            if nm != speaker and excited and "face" not in p:
                base = "excited"
            face, rig = live(troupe, nm, f, talking, base, g.get("size", size), walking)
            st.append((round(x, 1), pose, face, facing, round(dy, 1), rig))
        j = k - 1
        pic = None
        if j in pics:
            pic = (j, round(min(1.0, (f - changes[j] + 1) / mv.POP), 2))
        st = (tuple(st), pic)

        def svg():
            out = [back, behind, ribbon]
            for i, g in enumerate(guys):
                x, pose, face, facing, dy, rig = st[0][i]
                hold = g.get("hold")
                if hold is None and TALK_PROPS.get(g["guy"]):
                    hold = {"left": TALK_PROPS[g["guy"]]}
                if pose == "walk" and isinstance(hold, str):
                    hold = {"left": hold}
                out.append(anim.guy_svg(g["guy"], x, feet + dy, g.get("size", size), pose, face, facing,
                                        hold, g.get("wear", ()), g.get("effects", ()), rig=rig))
            if st[1]:
                cx, cy, cw, ch, head, inner = pics[st[1][0]]
                out.append(thought_cloud(cx, cy, cw, ch, head, inner, st[1][1]))
            return anim.content_svg("".join(out))
        return st, svg

    record(v, name, says)
    v.shot(name, nframes, draw, says, sub_at=sub_at_fn(says))


def scene_layout(has_track, has_card, has_host, content_aspect=None):
    """Boxes for a scene beat: scene box, card box, host (x, size) and speaker-cam (x, size).
    Vertical, no card: the scene box grows taller for a tall scene (content_aspect = w / h) and the guy below
    shrinks to fit the rest."""
    if not VERTICAL:
        if has_track and has_card:
            return {"box": SCENE_CARD, "card": CARD_BOX, "host": None, "cam": None}
        if has_track and has_host:
            return {"box": SCENE_HOST, "card": None, "host": (215, 380), "cam": None}
        if has_track:
            return {"box": SCENE_FULL, "card": None, "host": None, "cam": None}
        return {"box": None, "card": CARD_HOST, "host": (215, 380) if has_host else None, "cam": None}
    top = (20, 130, 1040, 660)
    if has_track and has_card:
        return {"box": top, "card": (24, 820, 660, 720), "host": None, "cam": (885, 440)}
    if has_track:
        bh = 660
        if content_aspect:
            bh = max(660, min(V_BOX_MAX_H, 1040 / content_aspect))
        box = (20, 110, 1040, bh)
        guy = (540, max(360, min(660, (CONTENT_H - 110 - bh - 20) / 1.12)))
        return {"box": box, "card": None, "host": guy if has_host else None, "cam": None if has_host else guy}
    return {"box": None, "card": (40, 130, 1000, 760), "host": (540, 640) if has_host else None, "cam": None}


SCENE_FULL = (20, 78, 1240, 512)
SCENE_HOST = (430, 78, 830, 512)
SCENE_CARD = (10, 84, 824, 492)
CARD_BOX = (848, 88, 416, 492)
CARD_HOST = (430, 92, 810, 490)


V_BOX_MAX_H = 1010  # vertical: tallest scene box (px); the speaker below gets the rest
TALL_NEAR = 85     # scene units: an item this close to a node moves with it in a tall layout
TEXT_MIN_PX = 24   # vertical: smallest text height on screen, so tags read on a phone
WALK_SPEED = 5.0   # scene units per frame for a plain move
NAME_RE = r"(?<![A-Za-z']){}(?![A-Za-z])"


def plan_moves(track, says, changes, k):
    """Guys whose place changes from state k-1 to k walk there instead of jumping. A line's "path"
    ({"guy": key, "nodes": [...], "pose": "run", "at": [dx, dy], "trail": true}) walks node by node, landing on
    each node as its name is said, leaving footprints."""
    prev = dict(track.visible(k - 1))
    cur = dict(track.visible(k))
    s = says[k - 1]
    path = s.line.get("path")
    out = []
    for key, it in cur.items():
        if "guy" not in it or key not in prev:
            continue
        a = prev[key]
        if (a["x"], a["y"]) == (it["x"], it["y"]):
            continue
        if path and path.get("guy") == key:
            nodes = path["nodes"]
            dx, dy = path.get("at", [0, -10])
            pos = {n: (itm["x"] + dx, itm["y"] + dy) for n, itm in cur.items() if "node" in itm}
            pts = [(a["x"], a["y"])] + [pos[n] for n in nodes if (a["x"], a["y"]) != pos[n] or n != nodes[0]]
            text = s.line["say"]
            times, at = [], 0
            for n in nodes:
                m = re.compile(NAME_RE.format(re.escape(n))).search(text, at)
                if m:
                    at = m.end()
                    times.append(s.start + (m.start() / max(1, len(text))) * (s.end - s.start) + 3)
                else:
                    times.append(None)
            if (a["x"], a["y"]) != pos[nodes[0]]:
                times = [s.start] + times
            known = [t for t in times if t is not None]
            if len(known) < len(times):
                t0, t1 = s.start, s.start + 0.8 * (s.end - s.start)
                times = [t0 + (t1 - t0) * i / max(1, len(times) - 1) for i in range(len(times))]
            for i in range(1, len(times)):
                times[i] = max(times[i], times[i - 1] + 4)
            out.append({"key": key, "pts": pts, "times": times, "pose": path.get("pose", "run"),
                        "trail": path.get("trail", True), "last": changes[k] if k < len(changes) else 10 ** 9})
        else:
            t0 = changes[k - 1] + 2
            d = math.dist((a["x"], a["y"]), (it["x"], it["y"]))
            out.append({"key": key, "pts": [(a["x"], a["y"]), (it["x"], it["y"])],
                        "times": [t0, t0 + max(10, d / WALK_SPEED)], "pose": "walk", "trail": False,
                        "end_pose": it.get("pose"), "last": 10 ** 9})
    return out


def moving_at(moves, f):
    out = {}
    for m in moves:
        pts, times = m["pts"], m["times"]
        if f >= times[-1] and not m["trail"]:
            continue
        if f < times[0]:
            x, y = pts[0]
            out[m["key"]] = (round(x, 1), round(y, 1), None, "right" if pts[1][0] >= pts[0][0] else "left",
                             None)
            continue
        i = max(j for j in range(len(times)) if times[j] <= f)
        if i >= len(pts) - 1:
            x, y = pts[-1]
            seg = (pts[-2], pts[-1])
            done = True
        else:
            u = (f - times[i]) / (times[i + 1] - times[i])
            u = u * u * (3 - 2 * u)
            x = pts[i][0] + (pts[i + 1][0] - pts[i][0]) * u
            y = pts[i][1] + (pts[i + 1][1] - pts[i][1]) * u
            seg = (pts[i], pts[i + 1])
            done = False
        facing = "right" if seg[1][0] >= seg[0][0] else "left"
        trail = None
        if m["trail"]:
            trail = [(round(p[0], 1), round(p[1] + 8, 1)) for p in pts[: i + 1]] + [(round(x, 1), round(y + 8, 1))]
        hop = 0 if done else -motion.walk_hop(f, 4)
        out[m["key"]] = (round(x, 1), round(y + hop, 1), None if done else m["pose"], facing if not done else None, trail)
    return out


DS_FRAMES = 16   # a queue / stack / table change slides over this many frames


def ds_at(track, k, changes, f, says=None):
    """{key: (item before, eased progress, item to draw)} for queues, stacks and tables changing at state k
    right now. A queue or stack with "seq" (its states one operation at a time, the last = its final contents)
    steps through them across the line, so every single enqueue / dequeue / push / pop is seen."""
    if k < 1:
        return {}
    prev = dict(track.visible(k - 1))
    out = {}
    for key, it in track.visible(k):
        kind = anim.structures.kind_of(it)
        if not kind or key not in prev or prev[key] == it:
            continue
        if prev[key].get(kind) == it.get(kind):   # only a label or the lit arrow changed: nothing moves
            continue
        seq = it.get("seq")
        if seq and says is not None and kind in ("queue", "stack"):
            s_ = says[k - 1]
            n = len(seq)
            span = max(DS_FRAMES * n, (s_.end - s_.start) * 0.8)
            times = [s_.start + i * span / n for i in range(n)]
            i = max([j for j in range(n) if times[j] <= f] or [0])
            t = (f - times[i]) / DS_FRAMES
            if i == n - 1 and t >= 1:
                continue
            frm = prev[key] if i == 0 else dict(it, **{kind: seq[i - 1]})
            frm = {kk: vv for kk, vv in frm.items() if kk != "seq"}
            out[key] = (frm, round(min(1.0, max(0.0, t)), 3), dict(it, **{kind: seq[i]}))
            continue
        t = (f - changes[k - 1] - 2) / DS_FRAMES
        if t >= 1:
            continue
        out[key] = ({kk: vv for kk, vv in prev[key].items() if kk != "seq"}, round(max(0.0, t), 3), it)
    return out


def scene_beat(v, b, ctx, name):
    script, lesson = ctx["script"], ctx["lesson"]
    lines = b["lines"]
    persona = Persona(lines)
    cards = [b.get("card")]
    for ln in lines:
        cards.append(ln["card"] if "card" in ln else cards[-1])
    has_card = any(cards)
    has_track = "spec" in b or "panel" in b
    if VERTICAL and has_track and not has_card:
        track = SceneTrack(script, lesson, b, persona, aspect=None)
        lay = scene_layout(has_track, has_card, bool(b.get("host")), track.w / track.h)
        box = lay["box"]
        track.fit_aspect(box[2] / box[3])
    else:
        lay = scene_layout(has_track, has_card, bool(b.get("host")))
        box = lay["box"] or SCENE_FULL
        track = SceneTrack(script, lesson, b, persona, card=has_card, aspect=box[2] / box[3]) if has_track else None
    if VERTICAL and track:
        track.min_text(mv._fit(track.w, track.h, box)[0])
    host = b.get("host") if lay["host"] else None
    cam = lay["cam"]
    first_who = next((ln.get("who") for ln in lines if ln.get("who") in anim.cast.CHARS), None)
    build = b.get("build", True) and track is not None
    parts0 = [key for key, _ in track.visible(0)] if track else []
    if build:
        times = {key: mv.FADE + i * BUILD_STAGGER for i, key in enumerate(parts0)}
        done = (max(times.values()) + mv.POP) if times else mv.FADE
    else:
        times, done = {}, 4
    says, end = schedule(v, lines, done + 4, ctx["names"])
    nframes = end + 12
    changes = change_frames(says)
    troupe = motion.Troupe(("scene", ctx["n"]), says, nframes)
    rib = banner(ctx["section"])
    seed = ctx["n"]
    if track:
        s, ox, oy = mv._fit(track.w, track.h, box)
    # what pops when: state k's new or changed items pop from changes[k-1]
    pops = []
    for k in range(1, len(says) + 1):
        prev = dict(track.visible(k - 1)) if track else {}
        cur = dict(track.visible(k)) if track else {}
        new = {key for key in cur if key not in prev}
        changed = set()
        for key in cur:
            if key in prev:
                a, c = dict(cur[key]), dict(prev[key])
                if "guy" in a:
                    for fld in ("face", "pose"):
                        a.pop(fld, None)
                        c.pop(fld, None)
                if a != c:
                    changed.add(key)
        pops.append((new, changed))

    moves = [[]] + [plan_moves(track, says, changes, k) if track else [] for k in range(1, len(says) + 1)]
    for k in range(1, len(says) + 1):
        moved = {m["key"] for m in moves[k]}
        new, changed = pops[k - 1]
        cur = dict(track.visible(k)) if track else {}
        slid = {key for key in changed if anim.structures.kind_of(cur.get(key, {}))}
        pops[k - 1] = (new, changed - moved - slid)

    def draw(f, talking):
        k = state_index(changes, f)
        moving = moving_at(moves[k], f) if track else {}
        prog = {}
        if track:
            if build and k == 0:
                for key, t0 in times.items():
                    prog[key] = 0.0 if f < t0 else min(1.0, (f - t0 + 1) / mv.POP)
            for j in range(1, k + 1):
                new, changed = pops[j - 1]
                t0 = changes[j - 1]
                for key in new:
                    prog[key] = min(1.0, (f - t0 + 1) / mv.POP)
                for key in changed:
                    prog[key] = min(1.0, 0.6 + 0.4 * (f - t0 + 1) / mv.POP)
            prog = {key: round(p, 3) for key, p in prog.items() if p < 1.0}
            faces, rigs = {}, {}
            pers = persona.at(k)
            gitems = {it["guy"]: (key, it) for key, it in track.visible(k) if "guy" in it}
            for i, nm in enumerate(track.guys(k)):
                if host and nm == host["guy"]:
                    continue
                key, it = gitems[nm]
                base = pers.get(nm, {}).get("face")
                if base is None:
                    base = it.get("face", "happy")
                walking = key in moving and moving[key][2] is not None
                faces[nm], rigs[nm] = live(troupe, nm, f, talking, base, it.get("size", 90) * s, walking)
            ds = ds_at(track, k, changes, f, says)
        else:
            faces, rigs, ds = {}, {}, {}
        ba = min(1.0, (f + 1) / mv.FADE) if build else 1.0
        hstate = None
        if host:
            p = persona.at(k).get(host["guy"], {})
            hface, hrig = live(troupe, host["guy"], f, talking, p.get("face", host.get("face", "happy")), lay["host"][1])
            hstate = (hface, hrig, p.get("pose", host.get("pose", "stand")))
        cstate = None
        if cam:
            who = says[k - 1].who if k > 0 and says[k - 1].who in anim.cast.CHARS else first_who
            if who:
                cp = persona.at(k).get(who, {})
                ctalk = talking is not None and talking.who == who
                cface, crig = live(troupe, who, f, talking, cp.get("face", "happy"), cam[1])
                cstate = (who, cface, crig, "point" if ctalk else cp.get("pose", "stand"))
        card = cards[k]
        cd = countdown_at(says, f)
        state = (k, tuple(sorted(prog.items())), tuple(sorted(faces.items())), tuple(sorted(rigs.items())),
                 tuple(sorted((key, x[1], repr(x[0].get('queue', x[0].get('stack'))), repr(x[2].get('queue', x[2].get('stack'))), repr(x[2].get('table'))) for key, x in ds.items())),
                 round(ba, 2), hstate, cd, cstate, tuple(sorted((key, (m[0], m[1], m[2], m[3], len(m[4] or ()))) for key, m in moving.items())))

        def svg():
            out = [rib]
            if host:
                h = dict(host)
                h["pose"] = hstate[2]
                out.append(host_svg(h, hstate[0], hstate[1], lay["host"][1], lay["host"][0]))
            if cstate:
                who, cface, crig, cpose = cstate
                prop = TALK_PROPS.get(who)
                out.append(host_svg({"guy": who, "pose": cpose, "hold": {"left": prop} if prop else None,
                                     "facing": "left" if cam[0] > W * 0.6 else "right"}, cface, crig, cam[1], cam[0]))
            if track:
                body = scene_svg(track, k, prog, faces, rigs, ba, moving, ds)
                fb = anim.frame_box(0, 0, track.w, track.h, body, track.w, track.h)
                out.append(f'<g transform="translate({ox:.1f} {oy:.1f}) scale({s:.4f})">{fb}</g>')
                if cd and not card:
                    out.append(anim.countdown(box[0] + box[2] - 60, box[1] + box[3] - 60, 44, *cd))
            if card:
                out.append(card_svg(card, lay["card"], cd))
            return anim.content_svg("".join(out))
        return state, svg

    record(v, name, says)
    v.shot(name, nframes, draw, says, sub_at=sub_at_fn(says))


def board_beat(v, b, ctx, name):
    lines = b["lines"]
    text = b["text"]
    persona = Persona(lines)
    says, end = schedule(v, lines, 12, ctx["names"])
    nframes = end + 24
    changes = change_frames(says)
    writes = [b.get("write", 0)]
    for ln in lines:
        writes.append(ln.get("write", writes[-1]))
    rib = banner(ctx["section"])
    bx, by, bw, bh = (50, 150, 980, 800) if VERTICAL else (440, 100, 790, 470)
    hx, hsize = (540, 560) if VERTICAL else (215, 380)
    size = anim.board_size(text, bw - 88, bh - 88)
    host = {"guy": b["guy"], "pose": b.get("pose", "point"), "hold": b.get("hold")}
    troupe = motion.Troupe(("board", ctx["n"]), says, nframes)

    def draw(f, talking):
        k = state_index(changes, f)
        shown = writes[k]
        app = 1.0 if k == 0 else min(1.0, (f - changes[k - 1] + 1) / 8)
        if k > 0 and writes[k] == writes[k - 1]:
            app = 1.0
        # whoever is speaking stands at the board (the beat's "guy" before the first line)
        who = says[k - 1].who if k > 0 and says[k - 1].who in anim.cast.CHARS else host["guy"]
        p = persona.at(k).get(who, {})
        face, rig = live(troupe, who, f, talking, p.get("face", "happy"), hsize)
        pose = p.get("pose", host["pose"])
        hold = TALK_PROPS.get(who) if who != host["guy"] else host.get("hold")

        def svg():
            board = anim.chalkboard(bx, by, bw, bh, text, shown, app, size)
            h = {"guy": who, "pose": pose, "hold": {"left": hold} if isinstance(hold, str) else hold}
            return anim.content_svg(rib + board + host_svg(h, face, rig, hsize, hx))
        return (shown, round(app, 2), who, face, rig, pose), svg

    record(v, name, says)
    v.shot(name, nframes, draw, says, sub_at=sub_at_fn(says))


BEATS = {"talk": talk_beat, "scene": scene_beat, "board": board_beat}


def section_at(beats, i):
    sec = ""
    for b in beats[: i + 1]:
        if "section" in b:
            sec = b["section"]
    return sec


def play(v, script, lesson, ids):
    beats = script["beats"]
    names = names_of(script)
    for i in ids:
        b = beats[i]
        t0 = time.time()
        ctx = {"script": script, "lesson": lesson, "names": names, "section": section_at(beats, i), "n": i}
        BEATS[b["type"]](v, b, ctx, f"{i}:{b['type']}")
        v.r.flush(v.log)
        v.log(f"beat {i} ({b['type']}, {ctx['section']}) -> {len(v.frames) / FPS:.1f}s so far ({time.time() - t0:.0f}s)")


def script_text(script):
    """The whole script as readable text: who says what, in order, with the shots marked."""
    names = names_of(script)
    out = [script.get("title", script.get("key", "")), ""]
    sec = None
    for i, b in enumerate(script["beats"]):
        if b.get("section") and b["section"] != sec:
            sec = b["section"]
            out += ["", f"== {sec} ==", ""]
        what = b["type"]
        if b["type"] == "scene":
            src = b.get("spec") if isinstance(b.get("spec"), str) else ("panel %s%s" % (b["panel"], f" frame {b['frame']}" if "frame" in b else "") if "panel" in b else ("inline scene" if "spec" in b else "card"))
            what = f"scene: {src}"
        elif b["type"] == "talk":
            what = "talk: " + ", ".join(names[g["guy"]] for g in b["guys"])
        elif b["type"] == "board":
            what = "board: " + " / ".join(b["text"])
        out.append(f"[{i}] ({what})")
        if b.get("card"):
            out.append(f"    CARD: {b['card'].get('head', 'Your turn!')}: {b['card']['text']}".replace(chr(10), " / "))
        for ln in b["lines"]:
            if ln.get("card"):
                c = ln["card"]
                out.append(f"    CARD: {c.get('head', 'Answer' if c.get('kind') == 'a' else 'Your turn!')}: {c['text']}".replace(chr(10), " / "))
            who = names.get(ln.get("who"), ln.get("who") or "")
            out.append(f"    {who}: {ln['say']}")
            if ln.get("after"):
                out.append(f"        (quiet {ln['after']} s)")
            if ln.get("countdown"):
                out.append(f"        (your turn: {ln['countdown']} s countdown)")
        out.append("")
    return "\n".join(out)
