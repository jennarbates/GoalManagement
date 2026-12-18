"""Spaced repetition for the workbooks: what comes back, and when.

A card is one thing to remember: a lesson (maths, machine learning, EMT), a
CS311 topic, a LeetCode problem, a Chinese word or an Italian word. An item is
one question printed about it, named "<card>#<variant>", for example
"maths:vectors#2" is practice problem 3 of the vectors lesson. Each printed
item has tick boxes: missed, hard, got it. Typing those ticks in with

    python srs.py grade 7         # the questions of workbook 7, a key each
    python srs.py grade 7 ggh-m   # the same without prompts ("-" skips one)
    python srs.py status          # how solid each track is, and what is due

moves each card along a ladder of days: 1, 3, 7, 16, 35, then doubling.
"got it" climbs one step, "hard" repeats the step, "missed" goes back to the
first step. A track can have its own ladder (LeetCode's is "review_after" in
leetcode_plan.json). Intervals count calendar days from the day you grade,
because forgetting runs on the calendar even though workbooks are numbered.

Word lists are graded a list at a time: type the numbers you missed.

State lives in srs_state.json:

    cards       per card: step on the ladder, interval, due date, lapses,
                the last grade of each variant, and its history
    workbooks   per workbook: the items it printed (so a rebuild prints the
                same ones), their grades, and each card as it was before that
                workbook was graded (so grading in two sittings counts once)

A question nobody graded is never assumed correct: its card stays where it was.
"""
from __future__ import annotations

import hashlib
import html
import json
import random
import re
import sys
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
STATE_FILE = HERE / "srs_state.json"

LADDER = [1, 3, 7, 16, 35]
GRADES = ("missed", "hard", "good")
GRADE_KEYS = {"m": "missed", "h": "hard", "g": "good"}
SOLID_FROM_DAYS = 16          # a card whose interval has reached this counts as solid
SLIPPING_AFTER = 3            # misses after which a card "keeps slipping" and gets re-taught
TRACK_NAMES = {"maths": "Maths", "ml": "Machine learning", "calc": "AP Calculus", "emt": "EMT", "kernels": "Kernels", "algorithms": "Algorithms", "cs311": "CS311",
               "lc": "LeetCode", "hsk": "Chinese", "it": "Italian"}


def load_state() -> dict:
    try:
        state = json.loads(STATE_FILE.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        state = {}
    state.setdefault("version", 1)
    state.setdefault("cards", {})
    state.setdefault("workbooks", {})
    return state


def save_state(state: dict) -> None:
    STATE_FILE.write_text(json.dumps(state, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def item_id(card: str, variant: int) -> str:
    return f"{card}#{variant}"


def split_item(item: str) -> tuple[str, int]:
    card, _, variant = item.rpartition("#")
    return card, int(variant)


def interval_for(step: int, ladder: list[int] | None = None) -> int:
    """Days until the next review at a ladder step; past the end it doubles."""
    ladder = ladder or LADDER
    if step < len(ladder):
        return ladder[step]
    return ladder[-1] * 2 ** (step - len(ladder) + 1)


def ladder_for(card: str) -> list[int]:
    """The ladder of a card's track: its source's own, or LADDER."""
    track = card.split(":")[0]
    for source in _sources():
        ladders = getattr(source, "srs_ladders", dict)()
        if ladders.get(track):
            return list(ladders[track])
    return LADDER


def scheduled(card: dict | None, grade: str, on: date, ladder: list[int] | None = None) -> dict:
    """The card after one review graded on a given day. A new card is None."""
    if grade not in GRADES:
        raise ValueError(f"unknown grade {grade!r}")
    old = card or {}
    step, lapses = old.get("step", -1), old.get("lapses", 0)
    if grade == "good":
        step += 1
    elif grade == "hard":
        step = max(step, 0)
    else:
        step, lapses = 0, lapses + 1
    days = interval_for(step, ladder)
    return {**old, "step": step, "interval": days, "lapses": lapses,
            "due": (on + timedelta(days=days)).isoformat()}


def printed(n: int, state: dict | None = None) -> list[str] | None:
    """The items workbook n printed, or None if it was never recorded."""
    record = (state or load_state())["workbooks"].get(str(n))
    return None if record is None else list(record.get("items", []))


def record_printed(n: int, items: list[str], today: date | None = None) -> bool:
    """Remember what workbook n printed. A rebuild never changes the record."""
    state = load_state()
    if str(n) in state["workbooks"]:
        return False
    state["workbooks"][str(n)] = {"built": (today or date.today()).isoformat(),
                                  "items": list(items), "grades": {}}
    save_state(state)
    return True


def outstanding(state: dict, before: int | None = None) -> set[str]:
    """Cards whose latest printing (in a workbook earlier than `before`) has no grade yet."""
    waiting: dict[str, bool] = {}
    for number in sorted(state["workbooks"], key=int):
        if before is not None and int(number) >= before:
            continue
        record = state["workbooks"][number]
        graded = {split_item(i)[0] for i in record.get("grades", {})}
        for item in record.get("items", []):
            card = split_item(item)[0]
            waiting[card] = card not in graded
    return {card for card, is_waiting in waiting.items() if is_waiting}


def pick_cards(candidates: list[str], budget: int, today: date, state: dict,
               before: int | None = None, seed: str = "") -> list[str]:
    """Which of the candidate cards (oldest first) to review, at most `budget`.

    Due cards come first, the most overdue first. Any room left goes to cards
    with no grade to go on: never graded, or waiting in an ungraded workbook.
    Of those the newest comes first and the rest in an order fixed by the seed,
    which keeps review coming when workbooks are built ahead or the ticks were
    never typed in. A graded card that is not due yet is never printed early.
    """
    waiting = outstanding(state, before)
    cards, day = state["cards"], today.isoformat()
    due = sorted((c for c in candidates if c in cards and c not in waiting and cards[c]["due"] <= day),
                 key=lambda c: cards[c]["due"])
    unknown = [c for c in candidates if c not in cards or (c in waiting and cards[c]["due"] <= day)]
    older = unknown[:-1]
    random.Random(seed).shuffle(older)
    return (due + unknown[-1:] + older)[:budget]


def pick_variant(card: str, variants, state: dict, seed: str) -> int:
    """Which of a card's questions to print (`variants` is how many there are,
    or the ones allowed): one last missed, else one never graded, else one last
    found hard, else any. Ties are broken by the seed."""
    variants = list(range(variants)) if isinstance(variants, int) else sorted(variants)
    last = (state["cards"].get(card) or {}).get("variants", {})
    rank = {"missed": 0, None: 1, "hard": 2, "good": 3}
    best = min(rank[last.get(str(v))] for v in variants)
    return random.Random(seed).choice([v for v in variants if rank[last.get(str(v))] == best])


def grade_workbook(n: int, grades: dict[str, str], on: date | None = None,
                   items: list[str] | None = None) -> list[str]:
    """Store grades for items of workbook n and reschedule their cards.

    A card with several graded questions in one workbook takes its worst grade.
    Each card moves once per workbook: grading the rest of the workbook later
    recomputes from how the card stood before, it does not climb twice.
    `items` is what the workbook printed, needed only for workbooks built
    before records were kept. Returns the cards that moved.
    """
    on = on or date.today()
    state = load_state()
    record = state["workbooks"].setdefault(str(n), {"built": None, "items": list(items or []), "grades": {}})
    for item, grade in grades.items():
        if grade not in GRADES:
            raise ValueError(f"unknown grade {grade!r}")
        if item not in record["items"]:
            raise ValueError(f"workbook {n} did not print {item}")
    record["grades"].update(grades)
    record["graded"] = on.isoformat()
    before = record.setdefault("before", {})
    moved = sorted({split_item(i)[0] for i in grades})
    for card in moved:
        if card not in before:
            before[card] = state["cards"].get(card)
        mine = {split_item(i)[1]: g for i, g in record["grades"].items() if split_item(i)[0] == card}
        worst = min(mine.values(), key=GRADES.index)
        new = scheduled(before[card], worst, on, ladder_for(card))
        new["variants"] = {**(before[card] or {}).get("variants", {}), **{str(v): g for v, g in mine.items()}}
        history = [h for h in (before[card] or {}).get("history", []) if h[1] != n]
        new["history"] = history + [[on.isoformat(), n, worst]]
        state["cards"][card] = new
    save_state(state)
    return moved


def times_printed(item: str, n: int, state: dict) -> int:
    """How many recorded workbooks before workbook n printed the item."""
    return sum(1 for number, record in state["workbooks"].items()
               if int(number) < n and item in record.get("items", []))


def misses_before(card: str, n: int, state: dict) -> int:
    """How many workbooks before workbook n the card was graded missed in.
    Counted from the history, so a rebuild of workbook n sees the same number."""
    history = (state["cards"].get(card) or {}).get("history", [])
    return sum(1 for _, workbook, grade in history if workbook < n and grade == "missed")


def slipping(state: dict | None = None) -> list[str]:
    """Cards missed SLIPPING_AFTER times or more, the worst first."""
    cards = (state or load_state())["cards"]
    worst = sorted((c for c in cards if cards[c].get("lapses", 0) >= SLIPPING_AFTER),
                   key=lambda c: -cards[c]["lapses"])
    return worst


def ungraded_workbooks(state: dict | None = None) -> list[int]:
    """Recorded workbooks that still have a question without a grade."""
    state = state or load_state()
    return sorted(int(n) for n, r in state["workbooks"].items()
                  if set(r.get("items", [])) - set(r.get("grades", {})))


def summary(today: date | None = None, state: dict | None = None) -> dict[str, dict]:
    """Per track (the part of a card's name before the first colon): how many
    cards are solid, still being learned, and due today."""
    today = (today or date.today()).isoformat()
    out: dict[str, dict] = {}
    for name, card in (state or load_state())["cards"].items():
        row = out.setdefault(name.split(":")[0], {"cards": 0, "solid": 0, "learning": 0, "due": 0, "lapses": 0})
        row["cards"] += 1
        row["solid" if card["interval"] >= SOLID_FROM_DAYS else "learning"] += 1  # whatever its ladder
        row["due"] += card["due"] <= today
        row["lapses"] += card.get("lapses", 0)
    return out


RECALL_COLUMNS = 3
RECALL_ROW_PX = 60            # printed height of one row of recall_grid(), for page packing
RECALL_CSS = """
  .rc-note { font-size:10.5px; color:#8a7a6a; margin:2px 0 6px; }
  .rc-grid { display:grid; grid-template-columns:repeat(3, 1fr); gap:6px 9px; }
  .rc-cell { border:1.3px solid #E0D6CB; border-radius:8px; padding:4px 7px 3px; break-inside:avoid; page-break-inside:avoid; background:#fff; }
  .rc-top { display:flex; align-items:baseline; gap:6px; min-height:19px; }
  .rc-n { font-family:Menlo,Monaco,monospace; font-size:9px; color:#8a7a6a; }
  .rc-q { font-weight:700; font-size:12.5px; line-height:1.2; color:#3c3c3c; }
  .rc-q.rc-big { font-size:19px; font-weight:600; }
  .rc-line { border-bottom:1.3px solid #C9BFB4; height:15px; }
  .rc-foot { display:flex; justify-content:space-between; align-items:flex-end; gap:6px; margin-top:4px; font-size:9px; color:#8a7a6a; }
  .rc-boxes { white-space:nowrap; }
  .rc-boxes i { display:inline-block; width:10px; height:10px; border:1.2px solid #8a7a6a; border-radius:2px; margin:0 2px 0 5px; vertical-align:-2px; }
  .rc-a { transform:rotate(179.99deg); text-align:left; line-height:1.15; }
"""
RECALL_NOTE = ("Write each one from memory, then turn the page around to check. "
               "Fill in missed or hard; leave both empty if you got it.")
# Every box hides a label in white naming its question and grade, so
# scantron.py can find each box in the PDF and read it back from a scan.
BOX_LABEL_PATTERN = re.compile(r"sx[0-9a-f]{6}[mhg]")
SCAN_CSS = """
  .scan-box b { display:block; font-size:2px; line-height:2px; color:#fff; font-weight:400; font-style:normal; }
"""


def box_label(item: str, grade: str) -> str:
    """A box's hidden label: "sx", a hash of the question's id, and the grade's key (m, h or g)."""
    keys = {name: key for key, name in GRADE_KEYS.items()}
    return "sx" + hashlib.sha1(item.encode()).hexdigest()[:6] + keys[grade]


def box_html(item: str, grade: str) -> str:
    """One box to fill in for a question and grade, its label hidden inside."""
    return f'<i class="scan-box"><b>{box_label(item, grade)}</b></i>'


def recall_grid(rows: list[dict], big: bool = False) -> str:
    """Numbered recall cells for a word list, three to a row: what is asked
    ("ask"), a line to write on, boxes for missed and hard, and the answer
    upside down. Each row's "id" is its question's item id. The numbers are the
    ones "python srs.py grade" asks for. `big` prints the asked word large, for
    Chinese characters."""
    cells = "".join(
        f'<div class="rc-cell"><div class="rc-top"><span class="rc-n">{k}</span>'
        f'<span class="rc-q{" rc-big" if big else ""}">{html.escape(str(row["ask"]), quote=False)}</span></div>'
        f'<div class="rc-line"></div><div class="rc-foot"><span class="rc-boxes">'
        f'{box_html(row["id"], "missed")}missed{box_html(row["id"], "hard")}hard</span>'
        f'<span class="rc-a">{html.escape(str(row["answer"]), quote=False)}</span></div></div>'
        for k, row in enumerate(rows, 1))
    return f'<div class="rc-grid">{cells}</div>'


SOURCES = ["linalg", "cs311", "leetcode", "hsk_review", "italian"]


def _sources() -> list:
    """The modules that print graded questions. Each has srs_items(n): the
    questions of workbook n in printed order, as dicts with "id", "label" and
    "problem". Items sharing a "group" are a word list, graded together. A
    module may also have srs_ladders(): {track: its own ladder of days}."""
    import importlib
    return [importlib.import_module(name) for name in SOURCES]


def workbook_items(n: int) -> list[dict]:
    return [item for source in _sources() for item in source.srs_items(n)]


def _parse_list_answer(typed: str, count: int) -> dict[int, str] | None:
    """"3 h5" -> {2: "missed", 4: "hard"}; None if it cannot be read."""
    out = {}
    for token in typed.replace(",", " ").split():
        grade = "hard" if token[:1].lower() == "h" else "missed"
        number = token[1:] if grade == "hard" else token
        if not number.isdigit() or not 1 <= int(number) <= count:
            return None
        out[int(number) - 1] = grade
    return out


def _ask_list(name: str, items: list[dict]) -> dict[str, str]:
    """Grade a word list in one line: everything not named counts as got it."""
    print(f"  {name}")
    for k, item in enumerate(items, 1):
        print(f"    {k:>2}. {item['problem']}")
    while True:
        typed = input("  Numbers you missed, h before hard ones (3 h5). Enter = got them all, s = skip\n  > ").strip()
        if typed.lower() == "s":
            return {}
        marks = _parse_list_answer(typed, len(items))
        if marks is not None:
            return {item["id"]: marks.get(k, "good") for k, item in enumerate(items)}


def _ask_one(item: dict) -> dict[str, str]:
    key = input(f"  {item['label']}: {item['problem'][:70]}\n  > ").strip().lower()[:1]
    while key and key not in GRADE_KEYS:
        key = input("  m, h, g or Enter > ").strip().lower()[:1]
    return {item["id"]: GRADE_KEYS[key]} if key else {}


def _grade_command(args: list[str]) -> int:
    import progression
    on = date.today()
    if "--date" in args:
        at = args.index("--date")
        on = date.fromisoformat(args[at + 1])
        del args[at:at + 2]
    n = int(args[0]) if args else progression.last_built()
    if not 1 <= n <= progression.last_built():
        print(f"Workbook {n} has not been built (the last one is {progression.last_built()}).")
        return 1
    items = workbook_items(n)
    done = (load_state()["workbooks"].get(str(n)) or {}).get("grades", {})
    todo = [i for i in items if i["id"] not in done]
    if not todo:
        print(f"Workbook {n}: nothing left to grade.")
        return 0
    typed = args[1] if len(args) > 1 else None
    if typed is not None and len(typed) != len(todo):
        print(f"Workbook {n} has {len(todo)} questions to grade, got {len(typed)} letters.")
        return 1
    print(f"Workbook {n}: {len(todo)} questions. m = missed, h = hard, g = got it, Enter = skip.\n")
    grades = {}
    if typed is not None:
        for item, key in zip(todo, typed.lower()):
            print(f"  {item['label']}: {item['problem'][:70]}  [{key}]")
            if key in GRADE_KEYS:
                grades[item["id"]] = GRADE_KEYS[key]
    else:
        at = 0
        try:
            while at < len(todo):
                group = todo[at].get("group")
                if not group:
                    grades.update(_ask_one(todo[at]))
                    at += 1
                    continue
                run = next((k for k, i in enumerate(todo[at:]) if i.get("group") != group), len(todo) - at)
                grades.update(_ask_list(group, todo[at:at + run]))
                at += run
        except (EOFError, KeyboardInterrupt):
            print("\nStopped here. What you typed so far is kept; run it again for the rest.")
    if not grades:
        print("\nNothing graded.")
        return 0
    moved = grade_workbook(n, grades, on, items=[i["id"] for i in items])
    cards = load_state()["cards"]
    print(f"\nGraded {len(grades)} of {len(todo)}. Next reviews:")
    for days in sorted({cards[c]["interval"] for c in moved}):
        names = [c for c in moved if cards[c]["interval"] == days]
        shown = ", ".join(names[:8]) + (f" and {len(names) - 8} more" if len(names) > 8 else "")
        print(f"  in {days} day{'' if days == 1 else 's'}: {shown}")
    return 0


def _status_command() -> int:
    state = load_state()
    rows = summary(state=state)
    if not rows:
        print("No cards yet. Grade a workbook first: python srs.py grade")
    for track, row in rows.items():
        print(f"{TRACK_NAMES.get(track, track)}: {row['cards']} card{'' if row['cards'] == 1 else 's'}, {row['solid']} solid, "
              f"{row['learning']} learning, {row['due']} due, {row['lapses']} misses so far")
    worst = slipping(state)
    if worst:
        print("Keeps slipping: " + ", ".join(f"{c} ({state['cards'][c]['lapses']} misses)" for c in worst[:10]))
    waiting = ungraded_workbooks(state)
    if waiting:
        print("Not fully graded: workbook " + ", ".join(map(str, waiting)))
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    command, rest = (sys.argv[1] if len(sys.argv) > 1 else "status"), sys.argv[2:]
    if command == "grade":
        sys.exit(_grade_command(rest))
    if command == "status":
        sys.exit(_status_command())
    print(__doc__)
    sys.exit(1)
