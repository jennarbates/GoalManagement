"""The topic books a workbook is split into, and their colouring activity book look.

Each workbook number is printed as several thin books, one per subject area.
Each book has its own colour. Some things come already coloured, to make the
pages bright and happy: the section titles, label pills, the small mascot at
each section, a rainbow of stars on the cover, and the workbook's own pastel
cards. Some are left as black line art to colour in: the cover's big title
and mascot, the stars on the cover's list of contents, and a star beside every
section, to colour in when that section is done.

All colours are solid (no see-through paint), which keeps the PDF quick for
the printer to process.

    BOOKS            which sections go in which book, and each book's colours
    cover(...)       a book's first page
    mascot(...)      the book's character, as an SVG, plain or coloured
    section_badge()  the coloured mascot and the star to colour, for a section's top
    css(book)        the activity book look, in that book's colours
"""
from __future__ import annotations

import math
from html import escape
from pathlib import Path

INK = "#2b2b2b"

BOOKS = [
    {"key": "life", "title": "Daily Life", "mascot": "Luna the moon",
     "color": "#FFC93C", "light": "#FFF4CC", "deep": "#8A5A00",
     "hello": "Hi! I am Luna. This is the gentle book: mornings, chores, moving, reading and winding down.",
     "sections": ["cover", "moon", "cycle", "chores", "body", "offline", "reading", "evening", "back"]},
    {"key": "cs", "title": "Computer Science", "mascot": "Dot the robot",
     "color": "#5BB8F5", "light": "#E3F3FF", "deep": "#1F5F8B",
     "hello": "Beep! I am Dot. Algorithms, LeetCode and GPU kernels live in this book.",
     "sections": ["cs311", "algos", "leetcode", "lc_answers", "kernels"]},
    {"key": "maths", "title": "Maths and Machine Learning", "mascot": "Pi the owl",
     "color": "#A98BEB", "light": "#F0E9FF", "deep": "#4F3A8A",
     "hello": "Hoo! I am Pi. One maths idea and one machine learning idea, each from the very start.",
     "sections": ["linalg", "ml", "calc"]},
    {"key": "emt", "title": "EMT", "mascot": "Pulse the heart",
     "color": "#FF7F95", "light": "#FFE6EB", "deep": "#9A2A40",
     "hello": "Hello! I am Pulse. One small EMT idea today, with a picture to colour.",
     "sections": ["emt"]},
    {"key": "languages", "title": "Languages", "mascot": "Bao the panda",
     "color": "#4CC98A", "light": "#E2F8EC", "deep": "#1F6B44",
     "hello": "你好! Ciao! I am Bao. Chinese first, then Italian.",
     "sections": ["chinese", "italian"]},
]

SECTION_NAMES = {
    "cover": "Morning care", "moon": "Moon check-in", "cycle": "Cycle check-in", "chores": "Chores",
    "body": "Stretch, move and dinner", "offline": "Offline time", "reading": "Reading",
    "evening": "Evening wind-down", "back": "Wrap-up",
    "cs311": "Algorithms (CS311)", "algos": "Algorithms lesson", "leetcode": "LeetCode worksheet", "lc_answers": "LeetCode hints and solutions",
    "kernels": "Kernel programming",
    "linalg": "Maths", "ml": "Machine learning", "calc": "AP Calculus AB", "emt": "EMT lesson",
    "chinese": "Chinese", "italian": "Italian",
}


def book(key: str) -> dict:
    return next(b for b in BOOKS if b["key"] == key)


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


def mascot(key: str, size: int = 70, fill: str = "#fff") -> str:
    """The book's character. fill="#fff" leaves it to colour in; a colour fills it in."""
    return (f'<svg class="cb-mascot" width="{size}" height="{size}" viewBox="0 0 200 200" fill="{fill}" stroke="{INK}" '
            f'stroke-linecap="round" stroke-linejoin="round">{_ART[key]()}</svg>')


def star(size: int = 26, fill: str = "#fff") -> str:
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 30 30" fill="{fill}" stroke="{INK}" '
            f'stroke-linejoin="round">{_star(15, 16, 13, 2)}</svg>')


def star_row(count: int, size: int = 26) -> str:
    """Stars left white, to colour in."""
    return f'<span class="cb-stars">{star(size) * count}</span>'


def rainbow_stars(size: int = 30, rounds: int = 2) -> str:
    """Stars already coloured, one in each book's colour."""
    return f'<span class="cb-stars">{"".join(star(size, b["color"]) for b in BOOKS * rounds)}</span>'


def section_badge(bk: dict) -> str:
    """Top right of every section: the mascot, coloured in, and a star to colour when the section is done."""
    return (f'<div class="cb-badge"><div class="cb-done">{star(30)}<span>color me<br>when done</span></div>'
            f'{mascot(bk["key"], 58, bk["color"])}</div>')


def say(key: str, html: str, size: int = 78) -> str:
    """The book's mascot, coloured in, with a speech bubble."""
    return (f'<div class="cb-say"><div class="cb-who">{mascot(key, size, book(key)["color"])}</div>'
            f'<div class="cb-talk">{html}</div></div>')


def cover(bk: dict, number: int, sections: list[str]) -> str:
    """A book's first page: a title and mascot to colour, and what is inside."""
    rows = "".join(f'<li>{star(22)} {escape(SECTION_NAMES.get(s, s))}</li>' for s in sections)
    return f"""
<div class="page cb-cover"><div class="frame"><div class="cb-no-strip">{NO_STRIP}</div>
  <div class="cb-top"><span class="section-label">Workbook {number}</span><span style="flex:1"></span>
    <span class="cb-pill">color me</span><span class="cb-pill">pick it up whenever you're ready</span></div>
  <div class="cb-cover-title">{escape(bk["title"])}</div>
  <div class="cb-cover-art">{mascot(bk["key"], 330)}</div>
  <div class="cb-name">{escape(bk["mascot"])}</div>
  <div class="cb-say cb-hello"><div class="cb-talk">{escape(bk["hello"])}</div></div>
  <div class="cb-box"><span class="cb-lab">this book belongs to</span><div class="cb-line"></div></div>
  <div class="cb-box cb-inside-box"><span class="cb-lab">inside · color a star when a part is done</span><ul class="cb-inside">{rows}</ul></div>
  <div style="flex:1"></div>
  <div class="cb-cover-foot">{rainbow_stars()}</div>
</div></div>
"""


def css(bk: dict) -> str:
    """The activity book look in this book's colours. Loaded after the workbook's own styles,
    so its pastel cards and page corners stay; this adds the frame, the type and the colour."""
    c, light, deep = bk["color"], bk["light"], bk["deep"]
    return f"""
<style>
  body {{ font-family:'Comic Sans MS','Segoe Print','Chalkboard SE',sans-serif; color:{INK}; }}
  .page .frame {{ border:3px solid {INK} !important; border-radius:26px; background:#fff !important; }}
  .page .frame .section-label, .page .frame .eyebrow {{ display:inline-block; font-family:inherit; font-size:10.5px;
      letter-spacing:0.07em; background:{c}; color:{INK}; border:2px solid {INK}; border-radius:12px;
      padding:1px 11px; margin-bottom:5px; font-weight:700; }}
  .page .frame > .section-label, .page .frame > .eyebrow, .page .frame > .mascot {{ align-self:flex-start; }}
  .page .frame .section-title, .page .frame .main-title {{ font-size:28px; line-height:1.15; color:{c};
      -webkit-text-stroke:1.4px {INK}; letter-spacing:0.02em; }}
  .page .frame .main-title {{ font-size:34px; }}
  .bubble, .mascot {{ -webkit-text-stroke:0; background:{light}; border:2px solid {c}; color:{deep};
      letter-spacing:0; font-weight:700; }}
  .page .frame .la-head, .page .frame .mini-title {{ color:{deep}; }}
  .section-head {{ overflow:hidden; }}
  .cb-mascot {{ display:block; }}
  .cb-badge {{ float:right; display:flex; align-items:center; gap:8px; margin:-4px 0 0 10px; }}
  .cb-done {{ display:flex; flex-direction:column; align-items:center; font-size:8.5px; line-height:1.1;
      text-align:center; color:{deep}; }}
  .ps-t {{ border-top-style:solid !important; }} .ps-r {{ border-right-style:solid !important; }}
  .ps-b {{ border-bottom-style:solid !important; }} .ps-l {{ border-left-style:solid !important; }}

  .cb-top {{ display:flex; align-items:center; gap:8px; }}
  .cb-pill {{ border:2px solid {INK}; border-radius:12px; padding:1px 10px; font-size:10.5px; text-transform:uppercase;
      letter-spacing:0.07em; white-space:nowrap; background:{light}; }}
  .page .frame .cb-cover-title {{ font-size:50px; line-height:1.08; font-weight:800; text-align:center; margin:16px 0 4px;
      color:#fff; -webkit-text-stroke:2.2px {INK}; letter-spacing:0.03em; }}
  .cb-cover-art {{ display:flex; justify-content:center; margin:4px 0 0; }}
  .cb-name {{ text-align:center; font-size:17px; font-weight:800; margin-bottom:8px; color:{deep}; }}
  .cb-say {{ display:flex; align-items:flex-end; gap:8px; margin:6px 0 10px; }}
  .cb-who {{ flex:0 0 auto; }}
  .cb-talk {{ flex:1; border:2.5px solid {INK}; border-radius:18px; padding:8px 14px; font-size:14px; line-height:1.4;
      background:{light}; }}
  .cb-hello .cb-talk {{ text-align:center; font-size:15.5px; }}
  .cb-box {{ border:2.5px solid {INK}; border-radius:16px; padding:14px 14px 9px; margin:14px 0 4px; position:relative;
      background:#fff; }}
  .cb-inside-box {{ background:{light}; }}
  .cb-lab {{ position:absolute; top:-11px; left:14px; background:{c}; border:2px solid {INK}; border-radius:10px;
      padding:0 9px; font-size:11px; text-transform:uppercase; letter-spacing:0.07em; font-weight:700; }}
  .cb-line {{ border-bottom:2px solid #8a8a8a; height:26px; margin:0 6px 6px; }}
  .cb-inside {{ list-style:none; margin:0; padding:0; display:grid; grid-template-columns:1fr 1fr; gap:3px 16px; font-size:14.5px; }}
  .cb-inside li {{ display:flex; align-items:center; gap:7px; }}
  .cb-stars {{ display:inline-flex; gap:9px; }}
  .cb-cover-foot {{ display:flex; justify-content:center; padding-bottom:4px; }}
</style>
"""


CHEERS = ["one step at a time!", "you've got this!", "snack break?", "drink some water!", "proud of you!",
          "tiny steps count!", "look how far you got!", "keep going!", "wiggle your shoulders!",
          "deep breath in... and out", "you're doing great!", "almost there!"]


NO_STRIP = "cb-no-strip"


def stamp_strips(pdf_path) -> int:
    """Sit three little guys on the bottom edge of every sheet's frame, in the PDF itself.

    A page that runs over several sheets has one frame piece per sheet, and only
    the PDF knows where each piece ends, so this is done after printing to PDF.
    Two little guys come coloured and one is left to colour; the first one says
    something nice. Covers and break pages carry NO_STRIP in white and are left
    alone. Which little guys is fixed by the sheet's position, so a rebuild
    prints the same pictures. Returns how many sheets got a strip."""
    import pymupdf
    import critters

    art = {}

    def picture(name, colored):
        if (name, colored) not in art:
            svg = critters.critter(name, 38, colored=colored).encode()
            src = pymupdf.open(stream=svg, filetype="svg")
            art[name, colored] = pymupdf.open("pdf", src.convert_to_pdf())
        return art[name, colored]

    ink = tuple(int(INK[k:k + 2], 16) / 255 for k in (1, 3, 5))
    names, size = critters.NAMES, 28.5
    doc = pymupdf.open(pdf_path)
    done = 0
    for page in doc:
        if NO_STRIP in page.get_text():
            continue
        width = page.rect.width
        frames = [d["rect"] for d in page.get_drawings()
                  if "s" in d["type"] and d["rect"].width > 0.8 * width and d.get("color")
                  and max(abs(c - k) for c, k in zip(d["color"], ink)) < 0.05]
        if not frames:
            continue
        frame = max(frames, key=lambda r: r.height)
        bottom, x = min(frame.y1, page.rect.height - 22), frame.x0 + 22
        i = done
        picks = [(names[(i * 5) % len(names)], True), (names[(i * 5 + 3) % len(names)], False),
                 (names[(i * 5 + 7) % len(names)], True)]
        cheer = CHEERS[i % len(CHEERS)]

        def sit(x, pick):
            box = pymupdf.Rect(x, bottom - 24, x + size, bottom + 12)
            page.draw_oval(box, color=None, fill=(1, 1, 1))
            page.show_pdf_page(box, picture(*pick), 0)
            return x + size

        x = sit(x, picks[0]) + 5
        text_w = pymupdf.get_text_length(cheer, fontname="helv", fontsize=8)
        bubble = pymupdf.Rect(x, bottom - 2, x + text_w + 14, bottom + 12)
        page.draw_rect(bubble, color=ink, fill=(1, 1, 1), width=1.5, radius=0.45)
        page.insert_text((bubble.x0 + 7, bubble.y1 - 4), cheer, fontname="helv", fontsize=8, color=ink)
        x = bubble.x1 + 12
        x = sit(x, picks[1]) + 6
        sit(x, picks[2])
        done += 1
    tmp = Path(pdf_path).with_suffix(".strip.pdf")
    doc.save(tmp, garbage=3, deflate=True)
    doc.close()
    tmp.replace(pdf_path)
    return done


def break_page(bk: dict, done: str, coming: str, i: int) -> str:
    """Between two sections: a cheer, a big little guy to colour, coloured friends, and room to draw."""
    import critters
    names = critters.NAMES
    big = names[(i * 5 + 2) % len(names)]
    friends = "".join(critters.critter(names[(i * 3 + k) % len(names)], 62) for k in range(1, 6))
    nxt = (f'<div class="cb-next">Next up: <b>{escape(coming)}</b>. Take a little break first if you want.</div>'
           if coming else "")
    return f"""
<div class="page cb-break"><div class="frame"><div class="cb-no-strip">{NO_STRIP}</div>
  <div class="cb-top"><span class="section-label">yay!</span><span style="flex:1"></span>
    <span class="cb-pill">color me</span></div>
  <div class="cb-break-title">{escape(done)}: done!</div>
  {say(bk["key"], "You did it! Color in your new friend while your brain rests.", 70)}
  <div class="cb-break-art">{critters.critter(big, 300, colored=False)}</div>
  <div class="cb-friends">{friends}</div>
  <div class="cb-box"><span class="cb-lab">draw your own little guy</span><div style="height:150px"></div></div>
  {nxt}
  <div style="flex:1"></div>
  <div class="cb-cover-foot">{rainbow_stars(24, 1)}</div>
</div></div>
"""


EXTRA_CSS = f"""
<style>
  .page .frame {{ position:relative; }}
  .cb-no-strip {{ position:absolute; left:40px; top:4px; color:#fff; font-size:4px; }}
  .page .frame .cb-break-title {{ font-size:40px; line-height:1.1; font-weight:800; text-align:center; margin:14px 0 6px;
      color:#fff; -webkit-text-stroke:2px {INK}; }}
  .cb-break-art {{ display:flex; justify-content:center; margin:2px 0 4px; }}
  .cb-friends {{ display:flex; justify-content:space-around; margin:4px 16px 2px; }}
  .cb-next {{ text-align:center; font-size:15px; margin-top:12px; }}

  .kg-panel {{ padding:9px 14px 7px; break-inside:avoid; }}
  .kg-row {{ display:flex; align-items:center; gap:12px; }}
  .kg-art {{ flex:0 0 auto; position:relative; }}
  .kg-num {{ position:absolute; top:-6px; left:-6px; width:24px; height:24px; border-radius:50%; background:#fff;
      border:2px solid {INK}; font-size:12px; font-weight:800; text-align:center; line-height:20px; }}
  .kg-bubble {{ flex:1; border:2.5px solid {INK}; border-radius:20px; padding:9px 14px; background:#fff; position:relative; }}
  .kg-bubble::before {{ content:""; position:absolute; left:-13px; top:26px; border:7px solid transparent;
      border-right:12px solid {INK}; }}
  .kg-title {{ font-size:16px; font-weight:800; margin-bottom:3px; }}
  .kg-says {{ font-size:13.5px; line-height:1.45; }}
  .kg-board {{ background:#2F5D50; color:#fff; border:5px solid #B5835A; border-radius:10px; padding:9px 16px;
      margin:8px 0 4px; font-family:'Segoe Print','Comic Sans MS',sans-serif; font-size:14.5px; line-height:1.6; }}
  .kg-board div {{ color:#fff; white-space:pre-wrap; }}
  .kg-try {{ border:2px dashed #F4C87A; border-radius:14px; background:#FFFBEA; padding:6px 12px 4px; margin:8px 0 2px; }}
  .kg-try-head {{ display:flex; align-items:center; gap:6px; font-weight:800; font-size:13px; }}
  .kg-try-q {{ font-size:13.5px; margin:3px 0 2px; }}
  .kg-act {{ margin:8px 0 2px; text-align:center; break-inside:avoid; }}
  .kg-act svg {{ max-width:100%; }}
  .kg-pair {{ display:flex; gap:12px; align-items:flex-start; }}
  .kg-left {{ flex:1; min-width:0; }}
  .kg-right {{ flex:0 0 46%; }}
  .kg-right .viz {{ margin:8px 0 0; }}
  .kg-term {{ display:flex; gap:9px; align-items:flex-start; }}
  .kg-face {{ flex:0 0 auto; margin-top:1px; }}
  .kg-ask {{ display:flex; align-items:center; gap:6px; }}
  .kg-teach {{ display:flex; align-items:center; gap:10px; margin-bottom:4px; }}
  .kg-teach-who {{ font-size:11px; font-weight:800; text-transform:uppercase; letter-spacing:0.06em; }}
  .kg-steps {{ margin:6px 0 4px; }}
  .kg-step {{ display:flex; gap:8px; align-items:flex-start; margin-bottom:6px; break-inside:avoid; }}
  .kg-step-say {{ flex:1; border:2px solid {INK}; border-radius:14px; padding:5px 11px; background:#fff;
      font-size:12.5px; line-height:1.55; }}
  .kg-notice {{ display:flex; gap:8px; align-items:center; margin-top:6px; break-inside:avoid; }}
  .kg-notice-say {{ flex:1; border:2px solid {INK}; border-radius:14px; padding:6px 12px; background:#FFFBEA;
      font-size:12.5px; line-height:1.5; }}
</style>
"""
