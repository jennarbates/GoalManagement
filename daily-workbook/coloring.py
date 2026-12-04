"""The topic books a workbook is split into, and their colouring activity book look.

Each workbook number is printed as several thin books, one per subject area.
A book opens with a cover to colour in, and a mascot who shows up again at the
top of every section. Everything is drawn as black line art on white, like the
driver's ed activity book, so the pages are there to be coloured.

    BOOKS            which sections go in which book
    cover(...)       a book's first page
    mascot(...)      the book's character, as an SVG
    CSS, SCRIPT      restyle the workbook's pages as colouring pages
"""
from __future__ import annotations

import math
from html import escape

INK = "#2b2b2b"

BOOKS = [
    {"key": "life", "title": "Daily Life", "mascot": "Luna the moon",
     "hello": "Hi! I am Luna. This is the gentle book: mornings, chores, moving, reading and winding down.",
     "sections": ["cover", "moon", "cycle", "chores", "body", "offline", "reading", "evening", "back"]},
    {"key": "cs", "title": "Computer Science", "mascot": "Dot the robot",
     "hello": "Beep! I am Dot. Algorithms, LeetCode and GPU kernels live in this book.",
     "sections": ["cs311", "algos", "leetcode", "lc_answers", "kernels"]},
    {"key": "maths", "title": "Maths and Machine Learning", "mascot": "Pi the owl",
     "hello": "Hoo! I am Pi. One maths idea and one machine learning idea, each from the very start.",
     "sections": ["linalg", "ml"]},
    {"key": "emt", "title": "EMT", "mascot": "Pulse the heart",
     "hello": "Hello! I am Pulse. One small EMT idea today, with a picture to colour.",
     "sections": ["emt"]},
    {"key": "languages", "title": "Languages", "mascot": "Bao the panda",
     "hello": "你好! Ciao! I am Bao. Chinese first, then Italian.",
     "sections": ["chinese", "italian"]},
]

SECTION_NAMES = {
    "cover": "Morning care", "moon": "Moon check-in", "cycle": "Cycle check-in", "chores": "Chores",
    "body": "Stretch, move and dinner", "offline": "Offline time", "reading": "Reading",
    "evening": "Evening wind-down", "back": "Wrap-up",
    "cs311": "Algorithms (CS311)", "algos": "Algorithms lesson","leetcode": "LeetCode worksheet", "lc_answers": "LeetCode hints and solutions",
    "kernels": "Kernel programming",
    "linalg": "Maths", "ml": "Machine learning", "emt": "EMT lesson",
    "chinese": "Chinese", "italian": "Italian",
}


def book(key: str) -> dict:
    return next(b for b in BOOKS if b["key"] == key)


# ── Line art ─────────────────────────────────────────────────────────────────

def _star(cx, cy, r=12, sw=2.5):
    pts = []
    for i in range(10):
        rr = r if i % 2 == 0 else r * 0.48
        a = -math.pi / 2 + i * math.pi / 5
        pts.append(f"{cx + rr * math.cos(a):.1f},{cy + rr * math.sin(a):.1f}")
    return f'<polygon points="{" ".join(pts)}" stroke-width="{sw}"/>'


def _eyes(x1, x2, y, r=5):
    return "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{INK}"/>' for x in (x1, x2))


def _moon():
    """A round, sleepy moon with craters, and stars around her."""
    return (
        '<circle cx="96" cy="108" r="68" stroke-width="4"/>'
        '<circle cx="62" cy="76" r="10" stroke-width="2.5"/><circle cx="128" cy="146" r="12" stroke-width="2.5"/>'
        '<circle cx="138" cy="84" r="6" stroke-width="2.5"/><circle cx="70" cy="150" r="6" stroke-width="2.5"/>'
        '<path d="M70 106 q10 9 20 0 M104 106 q10 9 20 0" fill="none" stroke-width="3.5"/>'
        '<path d="M86 128 q11 10 22 0" fill="none" stroke-width="3.5"/>'
        '<circle cx="66" cy="124" r="7" stroke-width="2"/><circle cx="128" cy="124" r="7" stroke-width="2"/>'
        + _star(170, 30, 15) + _star(186, 76, 9) + _star(22, 34, 10) + _star(176, 176, 8)
    )


def _robot():
    return (
        '<line x1="100" y1="34" x2="100" y2="16" stroke-width="4"/><circle cx="100" cy="12" r="7" stroke-width="3.5"/>'
        '<rect x="48" y="34" width="104" height="72" rx="18" stroke-width="4"/>'
        '<rect x="34" y="58" width="14" height="26" rx="5" stroke-width="3.5"/>'
        '<rect x="152" y="58" width="14" height="26" rx="5" stroke-width="3.5"/>'
        '<circle cx="78" cy="64" r="13" stroke-width="3.5"/><circle cx="122" cy="64" r="13" stroke-width="3.5"/>'
        + _eyes(78, 122, 64) +
        '<path d="M80 88 q20 14 40 0" fill="none" stroke-width="3.5"/>'
        '<rect x="62" y="114" width="76" height="60" rx="12" stroke-width="4"/>'
        '<rect x="76" y="126" width="48" height="22" rx="5" stroke-width="3"/>'
        '<circle cx="82" cy="160" r="5" stroke-width="2.5"/><circle cx="100" cy="160" r="5" stroke-width="2.5"/>'
        '<circle cx="118" cy="160" r="5" stroke-width="2.5"/>'
        '<path d="M62 126 q-26 6 -24 34" fill="none" stroke-width="4"/><circle cx="38" cy="166" r="8" stroke-width="3.5"/>'
        '<path d="M138 126 q26 -4 30 -30" fill="none" stroke-width="4"/><circle cx="169" cy="90" r="8" stroke-width="3.5"/>'
        '<rect x="70" y="174" width="20" height="14" rx="4" stroke-width="3.5"/>'
        '<rect x="110" y="174" width="20" height="14" rx="4" stroke-width="3.5"/>'
    )


def _owl():
    return (
        '<path d="M48 50 L58 18 L84 40 Z" stroke-width="4"/><path d="M152 50 L142 18 L116 40 Z" stroke-width="4"/>'
        '<ellipse cx="100" cy="108" rx="62" ry="74" stroke-width="4"/>'
        '<path d="M44 96 q-22 36 6 66" fill="none" stroke-width="4"/>'
        '<path d="M156 96 q22 36 -6 66" fill="none" stroke-width="4"/>'
        '<circle cx="76" cy="82" r="24" stroke-width="4"/><circle cx="124" cy="82" r="24" stroke-width="4"/>'
        + _eyes(78, 122, 84, 7) +
        '<path d="M100 96 L90 112 L110 112 Z" stroke-width="3.5"/>'
        '<path d="M72 134 q9 9 18 0 M96 134 q9 9 18 0 M120 134 q9 9 18 0 M84 152 q9 9 18 0 M108 152 q9 9 18 0" '
        'fill="none" stroke-width="3"/>'
        '<path d="M78 180 l-8 12 M78 180 l0 13 M78 180 l8 12 M122 180 l-8 12 M122 180 l0 13 M122 180 l8 12" '
        'fill="none" stroke-width="3.5"/>'
    )


def _heart():
    return (
        '<path d="M100 178 C20 122 22 44 66 40 C86 38 98 54 100 66 C102 54 114 38 134 40 C178 44 180 122 100 178 Z" '
        'stroke-width="4"/>'
        + _eyes(78, 122, 86, 6) +
        '<path d="M82 106 q18 16 36 0" fill="none" stroke-width="3.5"/>'
        '<circle cx="62" cy="100" r="7" stroke-width="2"/><circle cx="138" cy="100" r="7" stroke-width="2"/>'
        '<path d="M92 126 h16 v10 h10 v16 h-10 v10 h-16 v-10 h-10 v-16 h10 Z" stroke-width="3"/>'
        '<path d="M30 96 q-18 -4 -20 -22" fill="none" stroke-width="4"/><circle cx="10" cy="68" r="7" stroke-width="3.5"/>'
        '<path d="M170 96 q18 -4 20 -22" fill="none" stroke-width="4"/><circle cx="190" cy="68" r="7" stroke-width="3.5"/>'
    )


def _panda():
    return (
        '<circle cx="52" cy="48" r="24" stroke-width="4"/><circle cx="148" cy="48" r="24" stroke-width="4"/>'
        '<circle cx="52" cy="48" r="11" stroke-width="2.5"/><circle cx="148" cy="48" r="11" stroke-width="2.5"/>'
        '<circle cx="100" cy="104" r="70" stroke-width="4"/>'
        '<ellipse cx="72" cy="94" rx="19" ry="24" transform="rotate(18 72 94)" stroke-width="3.5"/>'
        '<ellipse cx="128" cy="94" rx="19" ry="24" transform="rotate(-18 128 94)" stroke-width="3.5"/>'
        + _eyes(74, 126, 94, 6) +
        '<ellipse cx="100" cy="120" rx="10" ry="7" stroke-width="3"/>'
        '<path d="M100 127 v8 M100 135 q-10 10 -20 2 M100 135 q10 10 20 2" fill="none" stroke-width="3.5"/>'
        '<circle cx="54" cy="128" r="8" stroke-width="2"/><circle cx="146" cy="128" r="8" stroke-width="2"/>'
    )


_ART = {"life": _moon, "cs": _robot, "maths": _owl, "emt": _heart, "languages": _panda}


def mascot(key: str, size: int = 70) -> str:
    return (f'<svg class="cb-mascot" width="{size}" height="{size}" viewBox="0 0 200 200" fill="#fff" stroke="{INK}" '
            f'stroke-linecap="round" stroke-linejoin="round">{_ART[key]()}</svg>')


def star_row(count: int, size: int = 26) -> str:
    one = (f'<svg width="{size}" height="{size}" viewBox="0 0 30 30" fill="#fff" stroke="{INK}" '
           f'stroke-linejoin="round">{_star(15, 16, 13, 2)}</svg>')
    return f'<span class="cb-stars">{one * count}</span>'


def say(key: str, html: str, size: int = 78) -> str:
    """The book's mascot with a speech bubble."""
    return f'<div class="cb-say"><div class="cb-who">{mascot(key, size)}</div><div class="cb-talk">{html}</div></div>'


def cover(bk: dict, number: int, sections: list[str]) -> str:
    """A book's first page: a title and mascot to colour, and what is inside."""
    rows = "".join(f'<li>{star_row(1, 22)} {escape(SECTION_NAMES.get(s, s))}</li>' for s in sections)
    return f"""
<div class="page cb-cover"><div class="frame">
  <div class="cb-top"><span class="section-label">Workbook {number}</span><span style="flex:1"></span>
    <span class="cb-pill">color me</span><span class="cb-pill">pick it up whenever you're ready</span></div>
  <div class="cb-cover-title">{escape(bk["title"])}</div>
  <div class="cb-cover-art">{mascot(bk["key"], 330)}</div>
  <div class="cb-name">{escape(bk["mascot"])}</div>
  <div class="cb-say cb-hello"><div class="cb-talk">{escape(bk["hello"])}</div></div>
  <div class="cb-box"><span class="cb-lab">this book belongs to</span><div class="cb-line"></div></div>
  <div class="cb-box"><span class="cb-lab">inside · color a star when a part is done</span><ul class="cb-inside">{rows}</ul></div>
  <div style="flex:1"></div>
  <div class="cb-cover-foot">{star_row(9, 30)}</div>
</div></div>
"""


# ── Page look ────────────────────────────────────────────────────────────────

# Loaded after the workbook's own styles. Text and borders turn ink black, and
# SCRIPT below turns every tinted box white, so what is left is line art.
CSS = f"""
<style>
  body {{ font-family:'Comic Sans MS','Segoe Print','Chalkboard SE',sans-serif; color:{INK}; background:#fff; }}
  .page {{ background:#fff !important; }}
  .page *:not(svg):not(svg *) {{ color:{INK} !important; border-color:{INK} !important; box-shadow:none !important; }}
  .page .frame {{ border:3px solid {INK} !important; border-radius:26px; background:#fff !important; }}
  .page .frame .section-label, .page .frame .eyebrow {{ display:inline-block; font-family:inherit; font-size:10.5px;
      letter-spacing:0.07em; background:{INK}; color:#fff !important; border-radius:12px; padding:2px 11px; margin-bottom:5px; }}
  .page .frame .section-title, .page .frame .main-title {{ font-size:28px; line-height:1.15; color:#fff !important;
      -webkit-text-stroke:1.5px {INK}; letter-spacing:0.02em; }}
  .page .frame .main-title {{ font-size:34px; }}
  .page .frame > .section-label, .page .frame > .eyebrow, .page .frame > .mascot {{ align-self:flex-start; }}
  .bubble, .mascot {{ -webkit-text-stroke:0; border:2px solid {INK}; background:#fff; letter-spacing:0; font-weight:400; }}
  .section-head {{ overflow:hidden; }}
  .cb-mascot {{ display:block; }}
  .section-head > .cb-mascot {{ float:right; margin:-4px 0 0 10px; }}
  .hero-card, .card {{ border-width:2.5px; }}
  .chip {{ border-style:solid; }}
  .page .frame .cb-line, .page .frame .cb-wline, .page .frame .one-thing-line, .page .frame .brain-dump-line,
  .page .frame .moon-write-line, .page .frame .cycle-write-line, .page .frame .chore-commit-line,
  .page .frame .chore-commit-pts {{ border-color:#8a8a8a !important; }}
  .cb-ink {{ border:2px solid {INK}; }}
  .ps-t {{ border-top-style:solid !important; }} .ps-r {{ border-right-style:solid !important; }}
  .ps-b {{ border-bottom-style:solid !important; }} .ps-l {{ border-left-style:solid !important; }}

  .cb-top {{ display:flex; align-items:center; gap:8px; }}
  .cb-pill {{ border:2px solid {INK}; border-radius:12px; padding:1px 10px; font-size:10.5px; text-transform:uppercase;
      letter-spacing:0.07em; white-space:nowrap; }}
  .page .frame .cb-cover-title {{ font-size:50px; line-height:1.08; font-weight:800; text-align:center; margin:16px 0 4px;
      color:#fff !important; -webkit-text-stroke:2.2px {INK}; letter-spacing:0.03em; }}
  .cb-cover-art {{ display:flex; justify-content:center; margin:4px 0 0; }}
  .cb-name {{ text-align:center; font-size:17px; font-weight:800; margin-bottom:8px; }}
  .cb-say {{ display:flex; align-items:flex-end; gap:8px; margin:6px 0 10px; }}
  .cb-who {{ flex:0 0 auto; }}
  .cb-talk {{ flex:1; border:2.5px solid {INK}; border-radius:18px; padding:8px 14px; font-size:14px; line-height:1.4; background:#fff; }}
  .cb-hello .cb-talk {{ text-align:center; font-size:15.5px; }}
  .cb-box {{ border:2.5px solid {INK}; border-radius:16px; padding:14px 14px 9px; margin:14px 0 4px; position:relative; }}
  .cb-lab {{ position:absolute; top:-11px; left:14px; background:#fff; border:2px solid {INK}; border-radius:10px;
      padding:0 9px; font-size:11px; text-transform:uppercase; letter-spacing:0.07em; font-weight:700; }}
  .cb-line {{ border-bottom:2px solid; height:26px; margin:0 6px 6px; }}
  .cb-inside {{ list-style:none; margin:0; padding:0; display:grid; grid-template-columns:1fr 1fr; gap:3px 16px; font-size:14.5px; }}
  .cb-inside li {{ display:flex; align-items:center; gap:7px; }}
  .cb-stars {{ display:inline-flex; gap:9px; }}
  .cb-cover-foot {{ display:flex; justify-content:center; padding-bottom:4px; }}

  @media print {{
    .page {{ background:#fff !important; }}
    .hero-card, .card {{ box-shadow:none !important; }}
  }}
</style>
"""

# Tinted boxes become white ones to colour in. A box that was only a patch of
# colour, with no border of its own, gets an ink outline so it is still a box.
# Drawings (SVG) and the dark label pills are left alone.
SCRIPT = """<script>
document.addEventListener('DOMContentLoaded', function () {
  var clear = { 'rgba(0, 0, 0, 0)': 1, 'transparent': 1, 'rgb(255, 255, 255)': 1 };
  document.querySelectorAll('.page, .page *').forEach(function (el) {
    if (el.closest('svg') || el.matches('.section-label, .eyebrow')) return;
    var s = getComputedStyle(el);
    if (clear[s.backgroundColor]) return;
    el.style.setProperty('background-color', '#fff', 'important');
    var bare = ['Top', 'Right', 'Bottom', 'Left'].every(function (side) {
      return s['border' + side + 'Style'] === 'none' || parseFloat(s['border' + side + 'Width']) === 0;
    });
    if (bare && el.matches('.frame *')) el.classList.add('cb-ink');
  });
});
</script>
"""
