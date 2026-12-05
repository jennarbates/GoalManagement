"""Make a narrated, animated video of one lesson's picture-book story.

    py -3.13 -X utf8 videos\\make_video.py --track algorithms --key bfs-dfs-graph-facts
    py -3.13 -X utf8 videos\\make_video.py --track algorithms --key bfs-dfs-graph-facts --beats 0-4

If videos/scripts/<key>.json exists, the video plays that script (see script_play.py): the little guys
talk, act the scenes out in step with their words and ask you things. --layout vertical makes the phone
version (1080x1920, <key>-vertical.mp4) from the same script and audio; --layout both makes the two. --beats renders only some beats
(for checks); --text only writes scripts/<key>.txt and prints the spoken text; --story ignores the
script and uses the story mode below (--panels 0-2 for some panels).

Story mode (the fallback when a lesson has no script): every story panel becomes, in order:
  1. intro: the panel's guy, big, holding its prop, with the title on a ribbon, reads `says`
     (lip-flap while the narrator speaks, a gentle bob, a blink now and then);
  2. the act (one scene) or strip (frames one after another) builds up item by item, bubbles last;
     strip captions are read aloud, act bubbles are read aloud;
  3. the board, if any, as a chalkboard written line by line while each line is read;
  4. the try, if any: "Your turn!" card read aloud, a 5 second countdown, then the answer card.
Subtitles under the picture show the exact words; the narrator reads a cleaned copy (speech.say_text).

How it is made: every frame is an SVG (anim.py); identical frames share one cache key, raster.py draws
new ones through headless Chrome (for the real Comic Sans) and caches them as PNGs; the narration is
Piper (speech.py), one cached clip per sentence; numpy mixes the audio, and ffmpeg encodes H.264 + AAC.
Frames and audio are cached in the scratchpad work folder, so a rerun only draws what changed.
"""
import argparse
import json
import math
import subprocess
import sys
import time
import wave
from collections import OrderedDict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
for p in (str(HERE), str(REPO), str(REPO / "workbooks")):
    if p not in sys.path:
        sys.path.insert(0, p)

import anim
import raster
import speech
from anim import W, H, CONTENT_H, SUB_H

FPS = 24
DECODE_WORKERS = 6    # processes decoding cached PNG frames ahead of the encoder
DECODE_AHEAD = 60     # frames of look-ahead for those workers
FRAME_CACHE = 600     # decoded frames kept (LRU)
WORK = Path(r"C:\Users\jenna\AppData\Local\Temp\claude\s\665189778241\scratchpad\video_work")
OUT = HERE / "out"

STAGGER = 4
POP = 7
FADE = 8
XFADE = 9
FLAP = 4
COUNTDOWN = 5


def load_lesson(track, key):
    import linalg
    if track not in linalg.TRACKS:
        raise SystemExit(f"unknown track {track!r}; choose from {', '.join(linalg.TRACKS)}")
    data = json.loads((REPO / linalg.TRACKS[track]["file"]).read_text(encoding="utf-8"))
    for lesson in data["lessons"]:
        if lesson.get("key") == key:
            return lesson
    raise SystemExit(f"no lesson {key!r} in {linalg.TRACKS[track]['file']}")


def parse_panels(text, n):
    if not text:
        return list(range(n))
    out = []
    for chunk in text.split(","):
        a, _, b = chunk.partition("-")
        out += range(int(a), int(b or a) + 1)
    return [i for i in out if 0 <= i < n]


class Say:
    """One spoken clip on a shot's clock: frames [start, end)."""

    def __init__(self, sub, samples, start, spf):
        self.sub = sub
        self.samples = samples
        self.start = start
        self.end = start + math.ceil(len(samples) / spf)
        self.spf = spf

    def loud(self, f):
        """Is the voice sounding during frame f (shot clock)?"""
        if not self.start <= f < self.end:
            return False
        i = int((f - self.start) * self.spf)
        chunk = self.samples[i:i + int(self.spf)].astype(np.float32)
        return chunk.size > 0 and float(np.sqrt(np.mean(chunk ** 2))) > 900


class Video:
    def __init__(self, work, log=print):
        self.r = raster.Rasterizer(work)
        self.narr = speech.Narrator(work)
        self.log = log
        self.frames = []
        self.cuts = []
        self.audio = []
        self.subs = {}
        self.marks = []

    @property
    def spf(self):
        return self.narr.rate / FPS

    def says(self, lines, start, gap=7):
        """Schedule (subtitle, spoken) lines one after another from frame `start` of a shot."""
        out, t = [], start
        for sub, spoken in lines:
            s = Say(sub, self.narr.clip(spoken), t, self.spf)
            out.append(s)
            t = s.end + gap
        return out, (out[-1].end if out else start)

    def sub_key(self, text):
        if text not in self.subs:
            self.subs[text] = self.r.add(anim.subtitle_svg(text), W, SUB_H)
        return self.subs[text]

    def shot(self, name, n, draw, says=(), sub_at=None):
        """Append a shot of n frames. draw(f, talking) -> (state key, svg thunk); says are placed on the
        shot clock; the subtitle at frame f is the latest started clip (or sub_at(f) if given)."""
        start = len(self.frames)
        self.marks.append((name, start))
        if start:
            self.cuts.append(start)
        for s in says:
            if s.end > n:
                raise ValueError(f"{name}: speech runs past the end of the shot ({s.end} > {n} frames)")
            self.audio.append((start + s.start, s.samples))
        cache = {}
        for f in range(n):
            talking = next((s for s in says if s.start <= f < s.end), None)
            state, thunk = draw(f, talking)
            if state not in cache:
                cache[state] = self.r.add(thunk(), W, CONTENT_H)
            if sub_at:
                sub = sub_at(f)
            else:
                cur = [s for s in says if s.start <= f]
                sub = cur[-1].sub if cur and f < cur[-1].end + 18 else ""
            self.frames.append((cache[state], self.sub_key(sub)))

    def encode(self, out_path):
        self.r.flush(self.log)
        total = len(self.frames)
        n_samples = int(round(total * self.spf))
        mix = np.zeros(n_samples + 1, dtype=np.float32)
        for f0, samples in self.audio:
            i = int(round(f0 * self.spf))
            seg = samples[: max(0, n_samples - i)].astype(np.float32)
            mix[i:i + len(seg)] += seg
        mix = np.clip(mix[:n_samples], -32768, 32767).astype(np.int16)
        wav = self.r.work / "audio_mix.wav"
        with wave.open(str(wav), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(self.narr.rate)
            wf.writeframes(mix.tobytes())
        import imageio_ffmpeg
        ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
        out_path.parent.mkdir(parents=True, exist_ok=True)
        cmd = [ffmpeg, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
               "-r", str(FPS), "-i", "-", "-i", str(wav), "-c:v", "libx264", "-preset", "medium", "-crf", "20",
               "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-ar", "44100", "-shortest",
               "-movflags", "+faststart", str(out_path)]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        cuts = set(self.cuts)
        prev_full = None
        fade_from, fade_at = None, -1
        # Decoding a big PNG holds the GIL, so worker processes decode ahead of the writer (a bounded window),
        # and decoded frames sit in an LRU cache; content and subtitle rows go to ffmpeg as two writes, no copy.
        cache = OrderedDict()
        pending = {}
        ahead = [0]
        pool = ProcessPoolExecutor(DECODE_WORKERS)

        def prefetch(i):
            while ahead[0] < min(len(self.frames), i + DECODE_AHEAD):
                for key in self.frames[ahead[0]]:
                    if key not in cache and key not in pending:
                        pending[key] = pool.submit(raster.load_png, self.r.path(key))
                ahead[0] += 1

        def img(key):
            if key in cache:
                cache.move_to_end(key)
                return cache[key]
            h, w, raw = (pending.pop(key).result() if key in pending else raster.load_png(self.r.path(key)))
            a = np.frombuffer(raw, dtype=np.uint8).reshape(h, w, 3)
            cache[key] = a
            while len(cache) > FRAME_CACHE:
                cache.popitem(last=False)
            return a

        try:
            for i, (ck, sk) in enumerate(self.frames):
                prefetch(i)
                if i in cuts and prev_full is not None:
                    fade_from, fade_at = prev_full, i
                top, bottom = img(ck), img(sk)
                if fade_from is not None and i - fade_at < XFADE:
                    a = (i - fade_at + 1) / (XFADE + 1)
                    full = np.vstack([top, bottom])
                    frame = (fade_from.astype(np.float32) * (1 - a) + full.astype(np.float32) * a).astype(np.uint8)
                    proc.stdin.write(frame.data)
                else:
                    proc.stdin.write(top.data)
                    proc.stdin.write(bottom.data)
                if i + 1 in cuts:
                    prev_full = np.vstack([top, bottom])
                if i % 1000 == 0:
                    self.log(f"  encoding frame {i}/{total}")
        finally:
            pool.shutdown(cancel_futures=True)
        proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError("ffmpeg failed")
        return total / FPS


_IDLE = {}


def _idle(seed):
    if seed not in _IDLE:
        import motion
        _IDLE[seed] = motion.Idle(motion.seed_of("story", seed), 24 * 60 * 20)
    return _IDLE[seed]


def bob_at(f, amp=4.0, period=40, seed=0):
    """Story mode's resting motion: a breath (seeded, never periodic, eased), at most 2 px, not a bounce."""
    return -int(round(min(amp, 2.0) * _idle((seed, period)).at(f)[0]))


def motion_mod():
    import motion
    return motion


def talk_face(f, talking, base, seed):
    """Story mode's face: the mouth follows the voice's loudness; random blinks otherwise (motion.py)."""
    m = motion_mod().Motion(eyes=_idle(seed).at(f)[5])
    if talking is not None:
        m.mouth = motion_mod().mouth_level(talking, f)
    return m.face(base)


def panel_backdrop(panel):
    if panel.get("act"):
        return panel["act"].get("backdrop", "plain")
    if panel.get("strip"):
        return panel["strip"][0].get("backdrop", "plain")
    return "park"


def sentence_lines(text):
    return [(s, speech.say_text(s)) for s in speech.sentences(text)]


def title_shot(v, lesson, panels):
    names = []
    for p in panels:
        if p["guy"] not in names:
            names.append(p["guy"])
    says, end = v.says([(lesson["title"], speech.say_text(lesson["title"]))], 14)
    n = end + 30
    rib, _ = anim.ribbon(W / 2, 170, lesson["title"], 40, 1000)
    step = min(130, 1100 / max(1, len(names)))
    x0 = W / 2 - step * (len(names) - 1) / 2

    def draw(f, talking):
        hop = [bob_at(f + 7 * k, 5, 30) for k in range(len(names))]

        def svg():
            back = f'<g transform="scale(2)">{anim.stage.BACKDROPS["park"](anim.stage._Ctx(640, 300, True))}</g>'
            guys = "".join(anim.guy_svg(nm, x0 + step * k, 540 + hop[k], 150, "cheer" if k % 2 else "wave",
                                        "excited" if k % 2 else "happy", "right" if k < len(names) / 2 else "left")
                           for k, nm in enumerate(names))
            return anim.content_svg(back + rib + guys)
        return tuple(hop), svg

    v.shot("title", n, draw, says)


def intro_shot(v, idx, panel, total):
    lines = sentence_lines(panel["says"])
    says, end = v.says(lines, 12)
    n = end + 14
    bd = panel_backdrop(panel)
    rib, _ = anim.ribbon(850, 118, panel["title"], 40, 640, number=idx + 1)
    tag = (f'<rect x="770" y="{208}" width="160" height="38" rx="19" fill="#FFF5D9" stroke="{anim.INK}" stroke-width="2.2"/>'
           + anim.text_lines(850, 234, [f"Part {idx + 1} of {total}"], 20, bold=True))
    back = f'<g transform="scale(2)">{anim.stage.BACKDROPS.get(bd, anim.stage._bd_plain)(anim.stage._Ctx(640, 300, True))}</g>'
    seed = idx

    def draw(f, talking):
        face = talk_face(f, talking, "happy", seed)
        dy = bob_at(f)

        def svg():
            guy = anim.guy_svg(panel["guy"], 290, 588 + dy, 400, "stand", face, "right",
                               {"both": panel["prop"]} if panel.get("prop") else None)
            return anim.content_svg(back + rib + tag + guy)
        return (face, dy), svg

    v.shot(f"{idx}:intro", n, draw, says)


def small_banner(idx, title):
    rib, _ = anim.ribbon(W / 2, 38, title, 26, 900, number=idx + 1)
    return rib


SCENE_BOX = (20, 78, 1240, 512)


def _fit(w, h, box=SCENE_BOX):
    bx, by, bw, bh = box
    s = min(bw / w, bh / h)
    return s, bx + (bw - w * s) / 2, by + (bh - h * s) / 2


def build_schedule(parts, start):
    """Frame at which each part starts popping in; bubbles wait for everything else."""
    t = start
    times = []
    for p in parts:
        if p.kind == "bubble" and (not times or parts[len(times) - 1].kind != "bubble"):
            t = (times[-1] + POP + 4) if times else t
        times.append(t)
        t += STAGGER
    done = (times[-1] + POP) if times else start
    first_bubble = next((times[i] for i, p in enumerate(parts) if p.kind == "bubble"), None)
    return times, done, first_bubble


def progress_at(times, f):
    return [0.0 if f < t else min(1.0, (f - t + 1) / POP) for t in times]


def bubble_texts(spec):
    return [it.get("say") or it.get("think") for it in spec.get("items", []) if "guy" in it and (it.get("say") or it.get("think"))]


def act_shot(v, idx, panel):
    spec = panel["act"]
    w, h = spec.get("w", 600), spec.get("h", 240)
    backdrop, parts = anim.scene_parts(spec, w, h)
    times, done, first_bubble = build_schedule(parts, FADE)
    texts = bubble_texts(spec)
    says, end = v.says([(t, speech.say_text(t)) for t in texts], (first_bubble or done) + 5)
    n = max(done + 40, end + 24)
    s, x, y = _fit(w, h)
    banner = small_banner(idx, panel["title"])

    def draw(f, talking):
        prog = tuple(round(p, 3) for p in progress_at(times, f))
        ba = min(1.0, (f + 1) / FADE)

        def svg():
            body = anim.scene_body(backdrop, parts, prog, ba)
            box = anim.frame_box(0, 0, w, h, body, w, h)
            return anim.content_svg(banner + f'<g transform="translate({x:.1f} {y:.1f}) scale({s:.4f})">{box}</g>')
        return (prog, ba), svg

    v.shot(f"{idx}:act", n, draw, says)


def strip_shot(v, idx, panel):
    frames = panel["strip"]
    size = panel.get("strip_size", {"w": 640, "h": 220})
    sw, sh = size["w"], size["h"]
    nf = len(frames)
    gap = 12
    fw, fh = anim.stage.frame_size(nf, sw, sh, gap)
    s, ox, oy = _fit(sw, sh)
    built = []
    for fr in frames:
        vw, vh = fr.get("w", fw), fr.get("h", fh)
        built.append((vw, vh) + anim.scene_parts(fr, vw, vh))
    banner = small_banner(idx, panel["title"])
    clock = 0
    plan = []
    says_all = []
    for k, fr in enumerate(frames):
        parts = built[k][3]
        times, done, _ = build_schedule(parts, clock + FADE)
        cap = fr.get("caption", "")
        says, end = v.says([(cap, speech.say_text(cap))], clock + 6) if cap else ([], clock)
        says_all += says
        stop = max(done + 30, end + 14)
        plan.append((clock, stop, times))
        clock = stop
    n = clock + 24

    def slot(k):
        return 1.5 + k * (fw + gap), 1.5

    def draw(f, talking):
        cur = next((k for k, (a, b, _) in enumerate(plan) if a <= f < b), nf)
        state = []
        for k in range(nf):
            a, b, times = plan[k]
            if f < a:
                state.append(None)
            else:
                state.append((tuple(round(p, 3) for p in progress_at(times, f)), min(1.0, (f - a + 1) / FADE)))
        state = tuple(state)

        def svg():
            out = []
            for k in range(nf):
                x, y = slot(k)
                if state[k] is None:
                    out.append(anim.empty_frame(x, y, fw, fh, k + 1))
                    continue
                vw, vh, backdrop, parts = built[k]
                prog, ba = state[k]
                body = anim.scene_body(backdrop, parts, prog, ba)
                out.append(anim.frame_box(x, y, fw, fh, body, vw, vh, highlight=(k == cur and nf > 1), number=k + 1, s=s))
            return anim.content_svg(banner + f'<g transform="translate({ox:.1f} {oy:.1f}) scale({s:.4f})">{"".join(out)}</g>')
        return (state, cur), svg

    v.shot(f"{idx}:strip", n, draw, says_all)


def board_shot(v, idx, panel):
    lines = panel["board"].split("\n")
    says, end = v.says([(ln, speech.say_text(ln)) for ln in lines if ln.strip()], 14, gap=10)
    starts = []
    it = iter(says)
    for ln in lines:
        starts.append(next(it).start - 4 if ln.strip() else (starts[-1] if starts else 10))
    n = end + 36
    banner = small_banner(idx, panel["title"])
    bx, by, bw, bh = 440, 100, 790, 470
    size = anim.board_size(lines, bw - 88, bh - 88)
    seed = idx + 5

    def draw(f, talking):
        shown = sum(1 for s0 in starts if f >= s0)
        app = 1.0 if shown == 0 else min(1.0, (f - starts[shown - 1] + 1) / 8)
        face = talk_face(f, talking, "happy", seed)
        dy = bob_at(f, 3)

        def svg():
            board = anim.chalkboard(bx, by, bw, bh, lines, shown, app, size)
            guy = anim.guy_svg(panel["guy"], 215, 590 + dy, 380, "point", face, "right")
            return anim.content_svg(banner + board + guy)
        return (shown, round(app, 2), face, dy), svg

    v.shot(f"{idx}:board", n, draw, says)


def try_shot(v, idx, panel):
    q, a = panel["try"]["q"], panel["try"]["a"]
    banner = small_banner(idx, panel["title"])
    cx, cy, cw, ch = 430, 92, 810, 490
    seed = idx + 9
    q_lines = [("Your turn!", "Your turn!")] + sentence_lines(q)
    says, end = v.says(q_lines, 10)
    count = COUNTDOWN * FPS
    n = end + 10 + count + 6
    pause_text = "Pause the video if you need more time."

    def q_draw(f, talking):
        counting = f >= end + 10
        left = max(0, n - 6 - f) if counting else count
        secs = math.ceil(left / FPS)
        frac = round(left / count, 3)
        face = talk_face(f, talking, "thinking", seed)
        dy = bob_at(f, 3)

        def svg():
            c = anim.card(cx, cy, cw, ch, "Your turn!", q, "#FFF5D9", "#E07A62")
            extra = ""
            if counting:
                extra = (anim.countdown(cx + cw - 70, cy + ch - 70, 46, max(1, secs) if left else 0, frac)
                         + anim.text_lines(cx + (cw - 120) / 2 + 10, cy + ch - 62, [pause_text], 22, fill="#6F655B"))
            fx = ["question"] if talking is None else []
            guy = anim.guy_svg(panel["guy"], 215, 590 + dy, 370, "think", face, "right", effects=fx)
            return anim.content_svg(banner + c + extra + guy)
        return (counting, secs, frac if counting else 1, face, dy, talking is None), svg

    def q_sub(f):
        if f >= end + 10:
            return pause_text
        cur = [s for s in says if s.start <= f]
        return cur[-1].sub if cur else ""

    v.shot(f"{idx}:try", n, q_draw, says, sub_at=q_sub)

    a_says, a_end = v.says(sentence_lines(a), 10)
    an = a_end + 30

    def a_draw(f, talking):
        face = talk_face(f, talking, "proud", seed)
        dy = bob_at(f, 3)

        def svg():
            c = anim.card(cx, cy, cw, ch, "Answer", a, "#EAF6E4", "#6DB25B")
            guy = anim.guy_svg(panel["guy"], 215, 590 + dy, 370, "cheer", face, "right")
            return anim.content_svg(banner + c + guy)
        return (face, dy), svg

    v.shot(f"{idx}:answer", an, a_draw, a_says)


def build(v, lesson, panel_ids, with_title=True):
    story = lesson["story"]
    if with_title:
        title_shot(v, lesson, story)
    for i in panel_ids:
        p = story[i]
        t0 = time.time()
        intro_shot(v, i, p, len(story))
        if p.get("act"):
            act_shot(v, i, p)
        elif p.get("strip"):
            strip_shot(v, i, p)
        if p.get("board"):
            board_shot(v, i, p)
        if p.get("try"):
            try_shot(v, i, p)
        v.r.flush(v.log)
        v.log(f"panel {i}: {p['title']} -> {len(v.frames) / FPS:.1f}s so far ({time.time() - t0:.0f}s)")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--track", required=True)
    ap.add_argument("--key", required=True)
    ap.add_argument("--panels", help="only these panels, e.g. 0-2 or 0,4,7-9 (for quick tests)")
    ap.add_argument("--beats", help="script mode: only these beats, e.g. 0-3 or 2,5")
    ap.add_argument("--story", action="store_true", help="ignore videos/scripts/<key>.json, read the story panels")
    ap.add_argument("--text", action="store_true", help="script mode: only write scripts/<key>.txt and list spoken text")
    ap.add_argument("--layout", choices=["horizontal", "vertical", "both"], default="horizontal",
                    help="script mode: 1280x720, the 1080x1920 phone version (<key>-vertical.mp4), or both")
    ap.add_argument("--out", help="output mp4 (default videos/out/<key>.mp4, or <key>_panels-<spec>.mp4)")
    ap.add_argument("--work", default=str(WORK), help="cache folder for frames and audio")
    args = ap.parse_args(argv)
    t0 = time.time()
    lesson = load_lesson(args.track, args.key)
    script_path = HERE / "scripts" / f"{args.key}.json"
    if script_path.exists() and not args.story:
        return main_script(args, lesson, script_path, t0)
    ids = parse_panels(args.panels, len(lesson["story"]))
    out = Path(args.out) if args.out else OUT / (f"{args.key}.mp4" if not args.panels
                                               else f"{args.key}_panels-{args.panels.replace(',', '_')}.mp4")
    v = Video(Path(args.work))
    build(v, lesson, ids, with_title=not args.panels or ids[0] == 0)
    secs = v.encode(out)
    with open(v.r.work / f"{out.stem}_marks.json", "w", encoding="utf-8") as fh:
        json.dump({"fps": FPS, "marks": v.marks}, fh, indent=1)
    print(f"done: {out} ({secs / 60:.1f} min, {out.stat().st_size / 1e6:.1f} MB) in {time.time() - t0:.0f}s")


def main_script(args, lesson, script_path, t0):
    import script_play
    script = script_play.load_script(script_path)
    script_path.with_suffix(".txt").write_text(script_play.script_text(script), encoding="utf-8")
    for bi, text, problem in speech.check_pronouns(script):
        print(f"PRONOUN CHECK: beat {bi}: {problem}: {text}")
    if args.text:
        for i, b in enumerate(script["beats"]):
            for ln in b["lines"]:
                print(f"[{i}] {ln.get('who')}: {ln.get('speak') or speech.say_text(ln['say'])}")
        return
    ids = parse_panels(args.beats, len(script["beats"]))
    layouts = ["horizontal", "vertical"] if args.layout == "both" else [args.layout]
    for layout in layouts:
        script_play.set_canvas(layout == "vertical")
        # this module may be running as __main__, a different module object from script_play's copy
        globals().update(W=anim.W, H=anim.H, CONTENT_H=anim.CONTENT_H, SUB_H=anim.SUB_H)
        tag = "" if layout == "horizontal" else "-vertical"
        out = Path(args.out) if args.out and len(layouts) == 1 else OUT / (
            f"{args.key}{tag}.mp4" if not args.beats else f"{args.key}{tag}_beats-{args.beats.replace(',', '_')}.mp4")
        v = Video(Path(args.work))
        script_play.play(v, script, lesson, ids)
        secs = v.encode(out)
        with open(v.r.work / f"{out.stem}_marks.json", "w", encoding="utf-8") as fh:
            json.dump({"fps": FPS, "marks": v.marks, "lines": getattr(v, "lines", [])}, fh, indent=1)
        print(f"done: {out} ({secs / 60:.1f} min, {out.stat().st_size / 1e6:.1f} MB) in {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
