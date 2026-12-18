"""Maths, machine learning, EMT and kernel programming lessons, one of each per workbook.

Five tracks run side by side, each with its own lesson file:

  maths   linalg_lessons.json   linear algebra, then calculus and probability,
                                each paired with a use in computer science
  ml      ml_lessons.json       machine learning from nothing
  emt     emt_lessons.json      emergency medical technician course, one small
                                idea per workbook
  calc    calc_lessons.json     AP Calculus AB, unit by unit, for the May 2027 exam
  kernels kernel_lessons.json   GPU kernel programming in Python with Numba,
                                after GPU-Puzzles, then matmul and MLIR-AIR

A lesson is printed as four pages:

  1. why        what the idea is used for, then every idea explained from scratch
  2. worked     examples solved step by step
  3. practice   problems to do alone (answers upside down), plus spaced review,
                each with tick boxes: missed, hard, got it
  4. apply      a small task that puts the idea to work, and a few lines of
                Python to run at the computer

A worked example may carry "code": lines of a program printed as written
(the kernels track shows its real Numba kernels this way). It is not run.

A worked example, practice problem or application task may carry "visual":
a drawing spec for cs311_visuals.render (graphs, matchings, intervals,
arrays, trees, tables), and a practice problem or task may set "lines", how
many lines to leave for writing (proofs need more than the default).

A lesson with a "coloring" entry gets two more pages: a line drawing to colour
in (see coloring()), then a guide to why the picture matters and what each
coloured part does.

Lessons are in learning order. Workbook TRACKS[track]["start"] gets lesson 1,
the next workbook lesson 2, and so on. Earlier workbooks have none, so
rebuilding one of them changes nothing. When a track's lessons run out, later
workbooks get its review problems only.

Which lesson a workbook teaches is a function of the workbook number. Which
earlier lessons it reviews comes from srs.py: each lesson is a card, the ticks
typed in with "python srs.py grade" decide when it is due again, and a review
prints one of the lesson's practice problems (one you missed, if there is one)
and one of its terms to explain from memory. A lesson missed in three workbooks
gets its worked example printed again above the problem.

A practice problem can have "variants": the same problem with other numbers,
each with its own answer and hint. The lesson prints the original and each
review prints the next version in turn, so a review tests the method, not the
memory of one answer. Grades still belong to the problem, whichever version
was printed.
Workbooks built before srs.py existed keep the random review they were printed with.

No network, no model.

Lesson text uses three small tokens, turned into HTML by markup():

    {v:3,2}              a column vector
    {m:1,2;3,4}          a matrix, rows separated by semicolons
    {t:x,1,2;y,2,3}      a data table, one row per quantity, its name first

    python linalg.py            # what the next workbook will contain
    python linalg.py 9          # what workbook 9 contains
"""
from __future__ import annotations

import html
import json
import random
import re
from datetime import date
from pathlib import Path

import progression
import srs

HERE = Path(__file__).resolve().parent
REVIEW_PER_DAY = 2     # practice problems from earlier lessons to redo each workbook
REVIEW_ONLY = 4        # the same, once a track has no new lesson to print
TERM_BASE = 100        # item "<card>#<TERM_BASE + i>" asks for term i of the lesson's "refresher"

# "start" is the first workbook not yet printed when the track was added.
TRACKS = {
    "maths": {
        "file": "linalg_lessons.json",
        "subject": "linear algebra",
        "start": 4,
        "intro_note": "Start with what this is used for, then a refresher that assumes you have forgotten all of it.",
        "recall_prompt": "Before reading on: what do you already remember about this from your old course? "
                         "A word, a picture, a half-remembered rule all count.",
        "ideas_title": "Refresher",
        "apply_label": "in computer science",
    },
    "calc": {
        "file": "calc_lessons.json",
        "subject": "AP Calculus AB",
        "start": 6,
        "intro_note": "AP Calculus AB, in the order of the course's eight units. Start with what it is for, then every idea from nothing.",
        "recall_prompt": "Before reading on: what do you already know or guess about this? A half-remembered rule counts.",
        "ideas_title": "The ideas, from scratch",
        "apply_label": "in real life",
    },
    "ml": {
        "file": "ml_lessons.json",
        "subject": "machine learning",
        "start": 4,
        "intro_note": "Start with what this is for, then every idea explained from nothing.",
        "recall_prompt": "Before reading on: what do you already know or guess about this? A guess counts.",
        "ideas_title": "The ideas, from scratch",
        "apply_label": "put it to work",
    },
    "emt": {
        "file": "emt_lessons.json",
        "subject": "EMT",
        "start": 4,
        "intro_note": "One small idea, slowly. Your course and local protocols always have the final word.",
        "recall_prompt": "Before reading on: what do you already know or guess about this? "
                         "Something you saw on a real call or on television counts.",
        "ideas_title": "The ideas, from scratch",
        "apply_label": "on a call",
    },
    "kernels": {
        "file": "kernel_lessons.json",
        "subject": "kernel programming",
        "start": 4,
        "intro_note": "What it is for, then every idea from nothing. Python plays the GPU until lesson 5; after that, your RTX 2060 does.",
        "recall_prompt": "Before reading on: what do you already know or guess about this? A guess counts.",
        "ideas_title": "The ideas, from scratch",
        "apply_label": "at the GPU",
    },
    "algorithms": {
        "file": "algorithms_lessons.json",
        "subject": "algorithms",
        "start": 4,
        "skip": 6,  # stable matching and big-O, already known; starts at graphs
        "intro_note": "CS311, one skill at a time: what it is for, every idea from nothing, then the exact kind of question the homework asks.",
        "recall_prompt": "Before reading on: what do you already know or guess about this? A half-remembered rule counts.",
        "ideas_title": "The ideas, from scratch",
        "apply_label": "homework style",
    },
}

_TOKEN = re.compile(r"\{([vmt]):([^{}]*)\}")
_PX_PER_UNIT = 26
_PLOT_COLORS = ["#5B6EE1", "#E0732C", "#2E9E83", "#B0489C"]


def load_lessons(track: str = "maths") -> list[dict]:
    return json.loads((HERE / TRACKS[track]["file"]).read_text(encoding="utf-8"))["lessons"]


def lesson_index(n: int, track: str = "maths") -> int:
    """Which lesson (0-based) workbook n teaches; negative before the track started.
    A track with "skip": k starts at lesson k + 1 and never teaches or reviews the first k."""
    if n < TRACKS[track]["start"]:
        return -1
    return n - TRACKS[track]["start"] + skipped(track)


def skipped(track: str) -> int:
    """How many lessons at the start of a track are left out because they are already known."""
    return TRACKS[track].get("skip", 0)


def card_id(track: str, lesson: dict) -> str:
    """The lesson's name in srs.py, for example "maths:vectors"."""
    return f"{track}:{lesson['key']}"


def _legacy_picks(n: int, lessons: list[dict], track: str, taught: int) -> list[tuple[int, int]]:
    """The review of workbooks built before srs.py: one problem from the previous
    lesson, the other from anything older (or the previous lesson again while
    there is only one to draw on). A function of the workbook number alone."""
    rng = random.Random(f"{track}-review-{n}")
    pools = [[taught - 1]] + [list(range(skipped(track), taught - 1)) or [taught - 1]] * (REVIEW_PER_DAY - 1)
    picks: list[tuple[int, int]] = []
    for pool in pools[:REVIEW_PER_DAY]:
        options = [(li, pi) for li in pool
                   for pi in range(len(lessons[li].get("practice", [])))
                   if (li, pi) not in picks]
        if options:
            picks.append(rng.choice(options))
    return picks


def review_problems(n: int, lessons: list[dict], track: str = "maths",
                    today: date | None = None) -> list[dict]:
    """Practice problems from lessons taught before workbook n, to redo cold.

    A workbook already recorded in srs.py gets the problems it was printed
    with. An older one gets its original random pair. A new one gets the
    lessons srs.py says are due, one problem each.
    """
    taught = min(lesson_index(n, track), len(lessons))
    if taught <= skipped(track):
        return []
    state = srs.load_state()
    index = {card_id(track, lesson): li for li, lesson in enumerate(lessons)}
    saved = srs.printed(n, state)
    if saved is not None:
        picks = [(index[card], variant) for card, variant in map(srs.split_item, saved)
                 if index.get(card, taught) < taught]
    elif n <= progression.last_built():
        picks = _legacy_picks(n, lessons, track, taught)
    else:
        budget = REVIEW_PER_DAY if lesson_index(n, track) < len(lessons) else REVIEW_ONLY
        candidates = [card_id(track, lesson) for lesson in lessons[skipped(track):taught]]
        picks = []
        for card in srs.pick_cards(candidates, budget, today or date.today(), state,
                                   before=n, seed=f"{track}-review-{n}"):
            lesson = lessons[index[card]]
            picks.append((index[card], srs.pick_variant(card, len(lesson.get("practice", [])),
                                                        state, f"{card}-review-{n}")))
            terms = [TERM_BASE + i for i in range(len(lesson.get("refresher", [])))]
            if terms:
                picks.append((index[card], srs.pick_variant(card, terms, state, f"{card}-term-{n}")))
    return [entry for li, variant in picks
            for entry in [_review_entry(n, track, lessons[li], li, variant, state)] if entry]


def _review_entry(n: int, track: str, lesson: dict, li: int, variant: int, state: dict) -> dict | None:
    """One review question: a practice problem to redo ("kind": "problem") or a
    term to explain ("kind": "term"). A problem of a lesson that keeps slipping
    carries the lesson's first worked example as "relearn"."""
    card = card_id(track, lesson)
    entry = {"lesson": lesson["title"], "from_workbook": TRACKS[track]["start"] + li - skipped(track),
             "srs_id": srs.item_id(card, variant)}
    if variant >= TERM_BASE:
        terms = lesson.get("refresher", [])
        if variant - TERM_BASE >= len(terms):
            return None
        term = terms[variant - TERM_BASE]
        return {**entry, "kind": "term", "answer": term["text"],
                "problem": f"From memory: explain “{term['term']}”. A sentence or a tiny example."}
    if variant >= len(lesson.get("practice", [])):
        return None
    original = lesson["practice"][variant]
    versions = [original] + list(original.get("variants", []))
    version = versions[srs.times_printed(entry["srs_id"], n, state) % len(versions)]
    entry = {**{k: v for k, v in version.items() if k != "variants"}, **entry, "kind": "problem"}
    if srs.misses_before(card, n, state) >= srs.SLIPPING_AFTER and lesson.get("worked"):
        entry["relearn"] = lesson["worked"][0]
    return entry


def daily_set(n: int | None = None, track: str = "maths", today: date | None = None) -> dict:
    """Workbook n's lesson on a track (None once the lessons run out) and its review problems.

    Returns {} for workbooks from before the track existed. n defaults to the
    next workbook to be built. `today` is the day the review is chosen for.
    """
    if n is None:
        n = progression.next_number()
    idx = lesson_index(n, track)
    if idx < 0:
        return {}
    lessons = load_lessons(track)
    lesson = lessons[idx] if idx < len(lessons) else None
    review = review_problems(n, lessons, track, today)
    if lesson is None and not review:
        return {}
    labels = {k: v for k, v in TRACKS[track].items() if k not in ("file", "start")}
    if lesson and lesson.get("subject"):
        labels["subject"] = lesson["subject"]
    return {
        "track": track,
        "workbook": n,
        "lesson_number": idx + 1,
        "lesson_count": len(lessons),
        "lesson": lesson,
        "review": review,
        **labels,
    }


def graded_items(day: dict) -> list[dict]:
    """The questions of one daily_set() that carry tick boxes, in printed order:
    the new lesson's practice problems, then the review. Each has the "id"
    srs.py knows it by, a "label" and the "problem" text."""
    if not day:
        return []
    items = []
    lesson = day.get("lesson")
    if lesson:
        card = card_id(day["track"], lesson)
        items += [{"id": srs.item_id(card, i),
                   "label": f"{day['track']} · {lesson['title']} · on your own {i + 1}",
                   "problem": p["problem"]}
                  for i, p in enumerate(lesson.get("practice", []))]
    items += [{"id": r["srs_id"], "problem": r["problem"],
               "label": f"{day['track']} · {r['lesson']} · "
                        + ("say it cold" if r.get("kind") == "term" else "redo it cold")}
              for r in day.get("review", [])]
    return items


def srs_items(n: int) -> list[dict]:
    """Every graded question of workbook n, across the tracks."""
    return [item for track in TRACKS for item in graded_items(daily_set(n, track))]


def _table(rows: list[list[str]], css_class: str = "la-mat") -> str:
    body = "".join("<tr>" + "".join(f"<td>{cell.strip()}</td>" for cell in row) + "</tr>" for row in rows)
    return f'<table class="{css_class}">{body}</table>'


def markup(text) -> str:
    """Escape text for HTML and turn {v:...}, {m:...} and {t:...} tokens into tables."""
    def swap(match: re.Match) -> str:
        kind, body = match.group(1), match.group(2)
        if kind == "v":
            return _table([[entry] for entry in body.split(",")])
        rows = [row.split(",") for row in body.split(";")]
        return _table(rows, "la-data" if kind == "t" else "la-mat")
    return _TOKEN.sub(swap, html.escape(str(text or ""), quote=False))


def plot(spec: dict) -> str:
    """An SVG grid with arrows, points and plain lines on it.

    spec = {"range": [xmin, xmax, ymin, ymax], "unit": 26,
            "x_label": "size", "y_label": "price",
            "vectors": [{"to": [x, y], "from": [x, y], "label": "v", "dashed": false,
                         "label_at": "tip"}],
            "lines": [{"from": [x, y], "to": [x, y], "label": "h", "dashed": false}],
            "points": [[x, y], ...]}
    "from" defaults to the origin and "unit" (pixels per grid square) to 26;
    "x_unit" stretches the squares sideways when the two axes need different scales.
    "label_at" is "tip" or "middle"; arrows default to the tip and lines to the middle.
    Arrows and lines take colours in order.
    """
    xmin, xmax, ymin, ymax = spec["range"]
    s, pad = spec.get("unit", _PX_PER_UNIT), 14
    sx = spec.get("x_unit", s)
    left = pad + (16 if spec.get("y_label") else 0)
    bottom = pad + (14 if spec.get("x_label") else 0)
    width, height = (xmax - xmin) * sx + left + pad, (ymax - ymin) * s + pad + bottom

    def px(x: float, y: float) -> tuple[float, float]:
        return left + (x - xmin) * sx, pad + (ymax - y) * s

    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
           f'viewBox="0 0 {width} {height}" font-family="Menlo,Consolas,monospace" font-size="11">']
    for x in range(xmin, xmax + 1):
        (x1, y1), (x2, y2) = px(x, ymin), px(x, ymax)
        axis = x == 0
        out.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{"#8a7f75" if axis else "#E6DFD6"}" '
                   f'stroke-width="{1.4 if axis else 1}"/>')
    for y in range(ymin, ymax + 1):
        (x1, y1), (x2, y2) = px(xmin, y), px(xmax, y)
        axis = y == 0
        out.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{"#8a7f75" if axis else "#E6DFD6"}" '
                   f'stroke-width="{1.4 if axis else 1}"/>')
    if spec.get("x_label"):
        out.append(f'<text x="{left + (xmax - xmin) * sx / 2}" y="{height - 4}" text-anchor="middle" '
                   f'fill="#8a7f75">{html.escape(spec["x_label"])}</text>')
    if spec.get("y_label"):
        cy = pad + (ymax - ymin) * s / 2
        out.append(f'<text x="11" y="{cy}" text-anchor="middle" fill="#8a7f75" '
                   f'transform="rotate(-90 11 {cy})">{html.escape(spec["y_label"])}</text>')

    def label(item: dict, x1, y1, x2, y2, color: str) -> None:
        if item.get("label"):
            lx, ly = ((x1 + x2) / 2, (y1 + y2) / 2) if item.get("label_at") == "middle" else (x2, y2)
            out.append(f'<text x="{lx + 6}" y="{ly - 5}" fill="{color}" font-weight="700">'
                       f'{html.escape(item["label"])}</text>')

    drawn = 0
    for item in spec.get("lines", []):
        color = _PLOT_COLORS[drawn % len(_PLOT_COLORS)]
        (x1, y1), (x2, y2) = px(*item["from"]), px(*item["to"])
        dash = ' stroke-dasharray="5 4"' if item.get("dashed") else ""
        out.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="2.2"{dash}/>')
        label({"label_at": "middle", **item}, x1, y1, x2, y2, color)
        drawn += 1
    for item in spec.get("vectors", []):
        color = _PLOT_COLORS[drawn % len(_PLOT_COLORS)]
        (x1, y1), (x2, y2) = px(*item.get("from", [0, 0])), px(*item["to"])
        dash = ' stroke-dasharray="5 4"' if item.get("dashed") else ""
        out.append(f'<defs><marker id="la-tip-{drawn}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" '
                   f'markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{color}"/></marker></defs>')
        out.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="2.4"{dash} '
                   f'marker-end="url(#la-tip-{drawn})"/>')
        label(item, x1, y1, x2, y2, color)
        drawn += 1
    for x, y in spec.get("points", []):
        cx, cy = px(x, y)
        out.append(f'<circle cx="{cx}" cy="{cy}" r="4.2" fill="#3c3c3c"/>')
    out.append("</svg>")
    return "".join(out)


def coloring(spec: dict) -> str:
    """A line drawing to colour in: white shapes with dark outlines and hollow letters.

    spec = {"size": [width, height], "shapes": [...]}; each shape is one of
        {"rect": [x, y, w, h], "r": 10}
        {"circle": [cx, cy, r]}
        {"ellipse": [cx, cy, rx, ry]}
        {"path": "M ... Z", "open": false}       "open" leaves it unfilled
        {"line": [x1, y1, x2, y2], "arrow": false, "dashed": false}
        {"text": [x, y], "say": "HEART", "size": 20, "hollow": true, "anchor": "middle"}
    Later shapes are drawn on top of earlier ones. "w" overrides the outline width.
    """
    width, height = spec["size"]
    ink = "#3c3c3c"
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="100%" '
           f'font-family="Nunito,Arial,sans-serif">'
           f'<defs><marker id="col-tip" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
           f'orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{ink}"/></marker></defs>']
    for s in spec["shapes"]:
        style = f'fill="#fff" stroke="{ink}" stroke-width="{s.get("w", 2)}" stroke-linejoin="round"'
        if "rect" in s:
            x, y, w, h = s["rect"]
            out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{s.get("r", 10)}" {style}/>')
        elif "circle" in s:
            cx, cy, r = s["circle"]
            out.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" {style}/>')
        elif "ellipse" in s:
            cx, cy, rx, ry = s["ellipse"]
            out.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" {style}/>')
        elif "path" in s:
            if s.get("open"):
                style = style.replace('fill="#fff"', 'fill="none"') + ' stroke-linecap="round"'
            out.append(f'<path d="{html.escape(s["path"])}" {style}/>')
        elif "line" in s:
            x1, y1, x2, y2 = s["line"]
            dash = ' stroke-dasharray="6 5"' if s.get("dashed") else ""
            tip = ' marker-end="url(#col-tip)"' if s.get("arrow") else ""
            out.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{ink}" '
                       f'stroke-width="{s.get("w", 2)}"{dash}{tip}/>')
        elif "text" in s:
            x, y = s["text"]
            size = s.get("size", 20)
            look = (f'fill="#fff" stroke="{ink}" stroke-width="1.1" font-weight="900" letter-spacing="1"'
                    if s.get("hollow", True) else 'fill="#6b625a" font-weight="700"')
            out.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{s.get("anchor", "middle")}" '
                       f'{look}>{html.escape(str(s["say"]))}</text>')
        else:
            raise ValueError(f"unknown shape {sorted(s)}")
    out.append("</svg>")
    return "".join(out)


if __name__ == "__main__":
    import sys
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    number = int(sys.argv[1]) if len(sys.argv) > 1 else None
    for name in TRACKS:
        s = daily_set(number, name)
        if not s:
            print(f"{name}: nothing in this workbook")
            continue
        if s["lesson"]:
            print(f"{name}: workbook {s['workbook']}, lesson {s['lesson_number']}/{s['lesson_count']}: "
                  f"{s['lesson']['title']}")
        else:
            print(f"{name}: workbook {s['workbook']}, lessons finished, review only")
        for r in s["review"]:
            print(f"  review ({r['lesson']}, workbook {r['from_workbook']}):", r["problem"][:60]
                  + ("  [worked example reprinted]" if r.get("relearn") else ""))
