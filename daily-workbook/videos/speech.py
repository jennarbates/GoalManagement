"""Narration: turn on-screen text into speakable text, split it into sentences, and speak it with Piper.

The screen always shows the exact text; only the spoken copy is rewritten (say_text), following
videos/SPEAKING_MATH.md. Each little guy has its own voice and speed (CAST_VOICES, shared by every lesson);
anything without a speaker uses the narrator voice. Each spoken clip is cached as a WAV named by the hash of
(voice, speaker, speed, text), so reruns never synthesise twice.
"""
import hashlib
import re
import wave
from pathlib import Path

import numpy as np

VOICES = Path.home() / "piper-voices"
VOICE = VOICES / "en_US-lessac-medium.onnx"
SPEED = 0.9
LIBRI = "en_US-libritts_r-medium"

SENTENCE_SILENCE = 0.32   # seconds Piper leaves between sentences inside one clip

# The cast sheet, shared by every lesson: each little guy's pronouns and voice. Pronouns are balanced (four
# she/her, four he/him, four they/them) and not by personality type. Voices were picked by measurement from all
# 904 libritts_r speakers (plus lessac for Frog, the main teacher: a different model, so her voice stands apart):
#   - quality: no clipping, steady loudness, mostly voiced, no long odd pauses, pitch steady across sentences;
#   - pitch: median F0 over three different sentences. he/him low (97-132 Hz), they/them middle (142-187),
#     she/her high (202-251), every voice at least 6.9% from the next one up, and Frog alone in a 7-8% gap
#     between the they/them band and the other she/her voices;
#   - timbre: spectral centroid, rolloff, tilt and a 24-band spectrum shape (PCA to 5 dimensions), grouped into
#     8 k-means clusters ("cluster"); pitch neighbours never share a cluster, and within a pronoun group only
#     Frog (lessac) and Fish share one;
#   - pace: "speed" is Piper's length_scale (bigger is slower), chosen so pitch neighbours differ in pace by at
#     least 17% ("pace" = ms per phoneme at that speed). Snail is the slowest; Bunny is among the fastest.
# "pitch" is Hz, "centroid" is the measured spectral centroid in Hz.
CAST = {
    "frog": {"pronouns": "she/her", "model": "en_US-lessac-medium", "speaker": None, "speed": 0.85,
             "pitch": 202, "centroid": 436, "cluster": 6, "pace": 49},
    "cloud": {"pronouns": "she/her", "model": LIBRI, "speaker": 370, "speed": 0.9, "pitch": 216, "centroid": 476, "cluster": 2, "pace": 42},
    "snail": {"pronouns": "she/her", "model": LIBRI, "speaker": 138, "speed": 1.4, "pitch": 232, "centroid": 354, "cluster": 1, "pace": 59},
    "fish": {"pronouns": "she/her", "model": LIBRI, "speaker": 737, "speed": 0.9, "pitch": 251, "centroid": 379, "cluster": 6, "pace": 50},
    "bee": {"pronouns": "he/him", "model": LIBRI, "speaker": 841, "speed": 1.15, "pitch": 97, "centroid": 268, "cluster": 0, "pace": 48},
    "bunny": {"pronouns": "he/him", "model": LIBRI, "speaker": 522, "speed": 0.85, "pitch": 109, "centroid": 274, "cluster": 5, "pace": 40},
    "flower": {"pronouns": "he/him", "model": LIBRI, "speaker": 584, "speed": 1.0, "pitch": 118, "centroid": 361, "cluster": 4, "pace": 49},
    "ladybug": {"pronouns": "he/him", "model": LIBRI, "speaker": 19, "speed": 0.9, "pitch": 132, "centroid": 425, "cluster": 3, "pace": 35},
    "sun": {"pronouns": "they/them", "model": LIBRI, "speaker": 367, "speed": 1.15, "pitch": 142, "centroid": 378, "cluster": 4, "pace": 49},
    "cat": {"pronouns": "they/them", "model": LIBRI, "speaker": 349, "speed": 0.9, "pitch": 158, "centroid": 294, "cluster": 5, "pace": 42},
    "mushroom": {"pronouns": "they/them", "model": LIBRI, "speaker": 17, "speed": 1.1, "pitch": 170, "centroid": 557, "cluster": 7, "pace": 51},
    "bird": {"pronouns": "they/them", "model": LIBRI, "speaker": 13, "speed": 0.9, "pitch": 187, "centroid": 284, "cluster": 1, "pace": 38},
}
CAST_VOICES = CAST

PRONOUN_SETS = {
    "she/her": {"she", "her", "hers", "herself", "she's", "she'll", "she'd"},
    "he/him": {"he", "him", "his", "himself", "he's", "he'll", "he'd"},
    "they/them": {"they", "them", "their", "theirs", "themself", "themselves", "they're", "they'll", "they'd",
                  "they've"},
}
_ALL_PRONOUNS = set().union(*PRONOUN_SETS.values())


def check_pronouns(script):
    """Flag third-person pronouns that follow a cast member's name in the same or the next sentence but
    don't match the cast sheet. Returns a list of (beat index, line text, problem)."""
    names = {g: g.capitalize() for g in CAST}
    names.update(script.get("names", {}))
    by_name = {v.lower(): g for g, v in names.items()}
    out = []
    for bi, b in enumerate(script.get("beats", [])):
        texts = [ln.get("say", "") for ln in b.get("lines", [])]
        for t in texts:
            last = None
            for sent in re.split(r"(?<=[.!?])\s+", t):
                for w in re.findall(r"[A-Za-z']+", sent):
                    lw = w.lower()
                    if lw.rstrip("'s") in by_name and w[0].isupper():
                        last = by_name[lw.rstrip("'s")]
                    elif lw in _ALL_PRONOUNS and last is not None:
                        want = PRONOUN_SETS[CAST[last]["pronouns"]]
                        if lw not in want and not (lw in PRONOUN_SETS["they/them"] and _plural_context(sent)):
                            out.append((bi, t, f"{w!r} after {names[last]} ({CAST[last]['pronouns']})"))
    return out


def _plural_context(sent):
    """'they'/'them' about things (nodes, edges, planks) rather than a guy."""
    return bool(re.search(r"(nodes|edges|planks|pads|lists|layers|pieces|roads|both|and)", sent, re.I))


LETTER_NAMES = {"a": "eigh"}
_A_NEXT_WORDS = {"to", "is", "goes", "on", "with", "and", "or", "then", "has", "in", "are", "was", "over", "minus",
                 "times", "equals", "squared", "cubed", "sub", "dot"}
_A_PREV_WORDS = {"from", "at", "of", "node", "start:"}


def _speak_a(text):
    """'a' as a node name is read 'eigh'; 'a' as the article stays as it is."""
    out = []
    toks = list(re.finditer(r"\b[aA]\b", text))
    last = 0
    for m in toks:
        i, j = m.span()
        before = text[:i]
        after = text[j:]
        prev = re.search(r"([A-Za-z:]+)\W*$", before)
        prev_w = prev.group(1).lower() if prev else ""
        nxt = re.match(r"\s*([A-Za-z]+)", after)
        nxt_w = nxt.group(1).lower() if nxt else ""
        letter = False
        if m.group(0) == "a":
            if re.match(r"\s*([,.:;!?)\]=<-]|'s\b|$)", after):
                letter = True
            elif nxt_w in _A_NEXT_WORDS:
                letter = True
            elif prev_w in _A_PREV_WORDS and not re.match(r"\s+[a-z]{2,}", after):
                letter = True
            elif re.search(r"\b[a-z],\s*$", before):
                letter = True
        out.append(text[last:i])
        out.append(LETTER_NAMES["a"] if letter else m.group(0))
        last = j
    out.append(text[last:])
    return "".join(out)


def _hyphen_letters(m):
    """a-b-c is read 'a, b, c'; an edge a-b is read 'a b'. Words like two-way are left alone."""
    parts = m.group(0).split("-")
    if not all(len(p) == 1 or p == LETTER_NAMES["a"] for p in parts):
        return m.group(0)
    return (" " if len(parts) == 2 else ", then ").join(parts)


_UNITS = {"GB": "gigabytes", "MB": "megabytes", "KB": "kilobytes", "TB": "terabytes", "ms": "milliseconds",
          "s": "seconds", "min": "minutes", "h": "hours", "Hz": "hertz", "kg": "kilograms", "km": "kilometres",
          "cm": "centimetres", "mm": "millimetres", "ml": "millilitres", "mg": "milligrams", "%": "percent"}
_FRACTIONS = {"1/2": "one half", "1/3": "one third", "2/3": "two thirds", "1/4": "one quarter",
              "3/4": "three quarters"}
_SYMBOLS = [("≤", " is at most "), ("≥", " is at least "), ("≠", " is not equal to "), ("≈", " is about "),
            ("→", " goes to "), ("∈", " is in "), ("×", " times "), ("·", " dot "), ("θ", "theta"),
            ("π", "pi"), ("μ", "mu"), ("Σ", "the sum of "), ("²", " squared"), ("³", " cubed")]


def _math_words(t):
    """Readings from SPEAKING_MATH.md that work on plain text: signs, powers, roots, fractions, units."""
    t = t.replace("e.g.", "for example").replace("i.e.", "that is").replace("etc.", "and so on")
    t = re.sub(r"-\(\s*-\s*(\w+)\s*\)", r"the negative of negative \1", t)
    for a, b in _SYMBOLS:
        t = t.replace(a, b)
    t = re.sub(r"√\s*(\w+)", r"the square root of \1", t)
    t = re.sub(r"\^\s*2\b", " squared", t)
    t = re.sub(r"\^\s*3\b", " cubed", t)
    t = re.sub(r"(\d+)\s*\^\s*(\d+)", lambda m: f"{m.group(1)} to the {_ordinal(m.group(2))}", t)
    t = re.sub(r"\^\s*\(?(\w+)\)?", r" to the \1", t)
    t = re.sub(r"(?<=\d),(?=\d{3}\b)", "", t)
    t = re.sub(r"\b(\d+)-(\d+)\b(?![-=+])", r"\1 to \2", t)
    t = re.sub(r"(^|[\s(=,:+*/])-(?=\d)", r"\1negative ", t)
    t = re.sub(r"\b(\d/\d)\b", lambda m: _FRACTIONS.get(m.group(1), m.group(1)), t)
    t = re.sub(r"\b([A-Za-z]|\d+)\s*/\s*([A-Za-z]|\d+)\b", r"\1 over \2", t)
    t = re.sub(r"(\d)\s*°", r"\1 degrees", t)
    t = re.sub(r"(\d)\s*(GB|MB|KB|TB|ms|min|Hz|kg|km|cm|mm|ml|mg|%)(?![A-Za-z])", lambda m: f"{m.group(1)} {_UNITS[m.group(2)]}", t)
    t = re.sub(r"(\d)\s+(s|h)\b(?!')", lambda m: f"{m.group(1)} {_UNITS[m.group(2)]}", t)
    return t


def _ordinal(n):
    n = int(n)
    words = {1: "first", 2: "second", 3: "third", 4: "fourth", 5: "fifth", 6: "sixth", 7: "seventh", 8: "eighth",
             9: "ninth", 10: "tenth", 12: "twelfth"}
    return words.get(n, f"{n}th")


def say_text(text):
    """A copy of on-screen text that Piper reads the way a teacher would say it (see SPEAKING_MATH.md)."""
    t = re.sub(r"\s*\.\.\.\s*", ", ", " ".join(str(text).split())).strip(" ,")
    t = _math_words(t)
    t = _speak_a(t)
    t = re.sub(r"\b[A-Z]{2,}\b", lambda m: m.group(0) if m.group(0) in ("BFS", "DFS", "ABC") else m.group(0).lower(), t)
    t = re.sub(r"\b(\d+)([a-z])\b", r"\1 \2", t)
    t = re.sub(r"O\(\s*([^)]*)\)", lambda m: "big O of " + m.group(1), t)
    t = re.sub(r"\bL\(i\s*\+\s*1\)", "L i plus 1", t)
    t = re.sub(r"\bL\(i\s*-\s*1\)", "L i minus 1", t)
    t = re.sub(r"\bLi\b", "L i", t)
    t = re.sub(r"\bL(\d+)\b", r"L \1", t)
    t = re.sub(r"\b([A-Za-z]+)(?:-([A-Za-z]+))+\b", _hyphen_letters, t)
    t = t.replace("<=>", " exactly when ").replace("<->", " to ").replace("<=", " is at most ")
    t = t.replace("=>", ", so ").replace(">=", " is at least ")
    t = re.sub(r"\s=\s", " equals ", t)
    t = re.sub(r"(?<=\w)\s-\s(?=[\w(])", " minus ", t)
    t = re.sub(r"\s\+\s", " plus ", t)
    t = re.sub(r"(?<=\d)\s+x\s+(?=\d)", " times ", t)
    t = re.sub(r"[\[\]{}]", "", t)
    t = re.sub(r"\s*\(\s*", ", ", t)
    t = re.sub(r"\s*\)\s*", ", ", t)
    t = re.sub(r"\bABC\b", "A B C", t).replace("A B C", "eigh, bee, see")
    t = re.sub(r"\s*,\s*([,.!?:;])", r"\1", t)
    t = re.sub(r",\s*,", ",", t)
    t = re.sub(r"\s+([,.!?:;])", r"\1", t)
    t = re.sub(r"\s+", " ", t).strip(" ,")
    if t and t[-1] not in ".!?":
        t += "."
    return t


def sentences(text):
    """Split prose into sentences, keeping the exact characters of each."""
    text = " ".join(str(text).split())
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"'(])", text)
    return [p for p in parts if p.strip()]


def voice_for(who):
    """(model path, speaker id or None, speed) for a little guy; the narrator voice for anyone else."""
    v = CAST_VOICES.get(who)
    if not v:
        return VOICE, None, SPEED
    return VOICES / f"{v['model']}.onnx", v.get("speaker"), v.get("speed", 1.0)


class Narrator:
    def __init__(self, work, voice=VOICE, speed=SPEED):
        self.dir = Path(work) / "audio"
        self.dir.mkdir(parents=True, exist_ok=True)
        self.voice_path = Path(voice)
        self.speed = speed
        self._voices = {}
        self.rate = 22050

    def _load(self, path):
        path = Path(path)
        if path not in self._voices:
            from piper import PiperVoice
            self._voices[path] = PiperVoice.load(str(path))
            self.rate = self._voices[path].config.sample_rate
        return self._voices[path]

    def clip(self, spoken, who=None):
        """int16 samples of `spoken` (already cleaned) in `who`'s voice, synthesised once and cached."""
        if who in CAST_VOICES:
            path, speaker, speed = voice_for(who)
        else:
            path, speaker, speed = self.voice_path, None, self.speed
        key = f"{path.name}|{speaker}|{speed}|{SENTENCE_SILENCE}|{spoken}"
        h = hashlib.sha1(key.encode("utf-8")).hexdigest()[:20]
        path_wav = self.dir / f"{h}.wav"
        if not path_wav.exists():
            from piper import SynthesisConfig
            voice = self._load(path)
            tmp = path_wav.with_suffix(".tmp")
            with wave.open(str(tmp), "wb") as wf:
                voice.synthesize_wav(spoken, wf, syn_config=SynthesisConfig(
                    speaker_id=speaker, length_scale=speed, sentence_silence=SENTENCE_SILENCE))
            tmp.replace(path_wav)
        path = path_wav
        with wave.open(str(path), "rb") as wf:
            self.rate = wf.getframerate()
            data = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16)
        return _trim(data)


def _trim(a, thresh=300):
    """Cut leading and trailing near-silence so clips butt up neatly against the timeline."""
    loud = np.nonzero(np.abs(a.astype(np.int32)) > thresh)[0]
    if len(loud) == 0:
        return a
    pad = 600
    return a[max(0, loud[0] - pad): loud[-1] + pad]
