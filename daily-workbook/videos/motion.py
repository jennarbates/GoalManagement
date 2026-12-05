"""Natural motion for the little guys (ANIMATION_GUIDE.md): breathing, blinks, weight shifts, listening and
talking, all eased and never periodic.

Every character gets its own seeded generator per shot, so no two guys move in step and nothing loops:

    troupe = Troupe(seed, says, nframes)
    m = troupe.at("frog", f, talking, listeners_of_line)   # -> Motion
    m.face("happy")                                        # face name with blink / talking mouth applied
    m.rig(px_per_unit)                                     # (drop, lean, tilt, head_dx, stretch) for the rig

Motion is in screen pixels and degrees; rig() turns it into cast.figure units for one drawn size and
rounds it, so frames that look the same are the same (and are drawn once). Idle motion and the mouth update
on twos (12 times a second), the way hand-drawn animation does; blinks run on ones.

cast.py is not edited: anim.posed() lays these numbers onto a pose for the length of one figure() call.
"""
import math
import random
import re
import zlib
from dataclasses import dataclass

import cast

FPS = 24
STEP = 2

RISE_PX = 1.6        # breathing: body rise at the top of an in-breath (screen px)
STRETCH = 0.005      # breathing: tiny vertical stretch of the whole figure, lagging the rise
HEAD_LAG = (3, 6)    # frames the stretch (and so the head) trails the body

QUESTION = re.compile(r"\?\s*$")
CONFUSED = re.compile(r"\b(wait|huh|hmm|really|why|what\?|um+)\b", re.I)


def seed_of(*parts):
    return zlib.crc32("|".join(str(p) for p in parts).encode("utf-8"))


def ease(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def bump(u):
    """0 -> 1 -> 0 with zero slope at both ends (a smooth, eased there-and-back)."""
    if u <= 0 or u >= 1:
        return 0.0
    return math.sin(math.pi * u) ** 2


def envelope(f, start, t_in, hold_until, t_out):
    """Eased in over t_in frames from start, held, eased out over t_out frames after hold_until."""
    if f < start:
        return 0.0
    if f < start + t_in:
        return ease((f - start) / t_in)
    if f < hold_until:
        return 1.0
    return 1.0 - ease((f - hold_until) / t_out)


class Idle:
    """One character's resting motion for one shot: breathing, blinks, weight shifts and a slow sway."""

    def __init__(self, seed, n):
        r = random.Random(seed)
        n = max(1, n) + 120
        # breathing, cycle by cycle: each 3.2-4.8 s, the in-breath (rise) slower than the out-breath
        br = []
        offset = r.randint(0, 80)
        while len(br) < n + offset:
            T = r.uniform(3.2, 4.8) * FPS
            ti = T * r.uniform(0.57, 0.64)
            depth = r.uniform(0.7, 1.0)
            for i in range(int(T)):
                if i < ti:
                    v = 0.5 - 0.5 * math.cos(math.pi * i / ti)
                else:
                    v = 0.5 + 0.5 * math.cos(math.pi * (i - ti) / (T - ti))
                br.append(v * depth)
        self.breath = br[offset:]
        self.lag = r.randint(*HEAD_LAG)
        # blinks every 2-6 s, sometimes double: shut in one frame, open over two
        self.eyes = {}
        f = int(r.uniform(0.4, 3.0) * FPS)
        while f < n:
            self._blink(f)
            if r.random() < 0.2:
                self._blink(f + r.randint(5, 7))
            f += int(r.uniform(2.0, 6.0) * FPS)
        # weight shifts every 5-10 s: an eased lean and a little sideways head move, held, then back
        self.shifts = []
        f = int(r.uniform(1.5, 6.0) * FPS)
        while f < n:
            t_in, hold, t_out = r.randint(14, 22), r.randint(30, 90), r.randint(18, 28)
            self.shifts.append((f, t_in, f + t_in + hold, t_out, r.choice((-1, 1)) * r.uniform(1.0, 2.2),
                                r.uniform(-0.8, 0.8)))
            f += t_in + hold + t_out + int(r.uniform(3.0, 7.0) * FPS)
        # a slow sway from three sines at unrelated periods (never lines up, so never loops)
        self.sway = [(r.uniform(6.1, 13.7) * FPS, r.uniform(0, 2 * math.pi), r.uniform(0.25, 0.45)) for _ in range(3)]

    def _blink(self, f):
        for i, e in enumerate(("closed", "closed", "half", "half")):
            self.eyes[f + i] = e

    def at(self, f):
        g = max(0, f - f % STEP)
        b = self.breath[min(g, len(self.breath) - 1)]
        bl = self.breath[min(max(0, g - self.lag), len(self.breath) - 1)]
        lean = sum(a * math.sin(2 * math.pi * g / T + ph) for T, ph, a in self.sway) * 0.6
        tilt = sum(a * math.sin(2 * math.pi * g / (T * 0.83) + ph * 1.7) for T, ph, a in self.sway)
        hdx = 0.0
        for s0, t_in, s1, t_out, ln, hx in self.shifts:
            e = envelope(g, s0, t_in, s1, t_out)
            if e:
                lean += ln * e
                hdx += hx * e
                tilt -= ln * 0.6 * e
        return b, bl, lean, tilt, hdx, self.eyes.get(f)


@dataclass
class Motion:
    rise: float = 0.0      # px up (breath, hops); negative dips the body (knees bend, feet stay)
    lean: float = 0.0      # degrees, positive = forward (towards where the guy faces)
    tilt: float = 0.0      # head tilt, degrees
    hdx: float = 0.0       # head sideways, figure units
    stretch: float = 1.0   # vertical scale about the feet
    eyes: str = None       # "closed" / "half" while blinking
    mouth: int = None      # talking: 0 shut, 1 half open, 2 open

    def face(self, base):
        """The face to draw: the base face with blinking eyes and/or the talking mouth laid on it."""
        if self.mouth is None and self.eyes is None:
            return base
        spec = dict(cast.FACES.get(base) or cast.FACES["happy"])
        name = base
        if self.mouth is not None:
            spec["mouth"] = ("smile", "open_small", "open")[self.mouth] if base not in ("worried", "sad", "scared") \
                else ("flat", "open_small", "O")[self.mouth]
            name += f"~m{self.mouth}"
        if self.eyes is not None and spec.get("eyes") not in ("closed",):
            spec["eyes"] = self.eyes
            name += f"~{self.eyes}"
        cast.FACES.setdefault(name, spec)
        return name

    def rig(self, px_per_unit):
        """(drop, lean, tilt, head_dx, stretch) in figure units, rounded so equal-looking frames match."""
        u = max(px_per_unit, 1e-6)
        drop = -round(self.rise * 2) / 2 / u
        return (round(drop, 2), round(self.lean * 2) / 2, round(self.tilt * 2) / 2,
                round(self.hdx * 4) / 4, round(self.stretch, 3))


def mouth_level(talking, f):
    """0 shut / 1 half / 2 open from the voice's loudness around frame f (on twos, with a short release so
    the mouth closes over a frame rather than snapping), or None if this clip isn't sounding."""
    if talking is None or not talking.start <= f < talking.end:
        return None
    g = f - (f - talking.start) % STEP

    def rms(fr):
        if not talking.start <= fr < talking.end:
            return 0.0
        i = int((fr - talking.start) * talking.spf)
        chunk = talking.samples[i:i + int(talking.spf * STEP)]
        if len(chunk) == 0:
            return 0.0
        c = chunk.astype("float32")
        return float((c * c).mean() ** 0.5)

    now, before = rms(g), rms(g - STEP)
    lvl = 2 if now > 2600 else (1 if now > 700 else 0)
    if lvl == 0 and before > 2600:
        lvl = 1
    return lvl


class Troupe:
    """Everyone's motion in one shot. says: the shot's spoken clips (with .who and .line["say"])."""

    def __init__(self, seed, says, n):
        self.seed = seed
        self.says = list(says)
        self.n = n
        self.idle = {}

    def _idle(self, name):
        if name not in self.idle:
            self.idle[name] = Idle(seed_of(self.seed, name), self.n)
        return self.idle[name]

    def _delay(self, name, i):
        return 4 + seed_of(self.seed, name, i) % 5

    def at(self, name, f, talking=None, walking=False):
        b, bl, lean, tilt, hdx, eyes = self._idle(name).at(f)
        m = Motion(rise=RISE_PX * b, lean=lean, tilt=tilt, hdx=hdx, stretch=1 + STRETCH * bl, eyes=eyes)
        if walking:
            m.lean, m.tilt, m.hdx = 0.0, 0.0, 0.0
            return m
        g = f - f % STEP
        for i, s in enumerate(self.says):
            if s.start - 2 > g or g > s.end + 40:
                continue
            text = s.line.get("say", "") if hasattr(s, "line") else ""
            if s.who == name:
                # speaker: lean in as the line starts, settle, ease back after it
                e1 = envelope(g, s.start - 2, 6, s.start + 14, 16)
                e2 = envelope(g, s.start - 2, 6, s.end, 10)
                m.lean += 2.6 * e1 + 1.0 * e2
                m.rise += 1.2 * bump((g - s.start + 2) / 14)
            else:
                d = s.start + self._delay(name, i)
                if QUESTION.search(text):
                    m.lean += 2.4 * envelope(g, d, 8, s.end, 12)
                elif CONFUSED.search(text) and s.who != name:
                    m.tilt += 6.0 * envelope(g, d, 8, s.end, 12)
                elif text.rstrip().endswith("!"):
                    m.rise += 3.0 * bump((g - d) / 10)
                elif seed_of(self.seed, name, i, "nod") % 10 < 6:
                    u = (g - d) / 12
                    m.rise -= 2.2 * bump(u)
                    m.tilt -= 2.0 * bump(u)
        m.mouth = mouth_level(talking, f) if (talking is not None and talking.who == name) else None
        return m


def walk_hop(f, amp=5.0):
    """A walking guy's step: an eased hop per step (no cusp at the ground)."""
    return amp * math.sin(math.pi * ((f % 12) / 12)) ** 2
