#!/usr/bin/env python3
"""LeetCode practice for the workbook: one new problem per workbook.

How the section teaches (based on common advice for learning LeetCode):
  * Patterns first: problems come in roadmap order, grouped by pattern
    (Arrays & Hashing -> Two Pointers -> ... -> Bit Manipulation), and the first
    problem of each pattern prints a short intro to it.
  * Attempt before help: a timebox (default 25 min), then hints one at a time
    on a separate page, then the solution.
  * A fixed method on paper: UMPIRE (Understand, Match, Plan, Implement,
    Review, Evaluate).
  * Spaced repetition: each problem is a card in srs.py, named "lc:<id>".
    Tick how the solve went (missed = needed the solution, hard = needed a
    hint, got it = alone) and it comes back to re-solve from memory 3, 7, 14
    and 30 days after each success, then at doubling gaps. At most
    REVIEWS_PER_DAY re-solves are printed in one workbook, the most overdue first.

Settings live in leetcode_plan.json: "review_after" is that ladder of days. To
move up a level, change "level" (once leetcode_bank.LEVELS has that level).
Progress lives in leetcode_progress.json: {"by_workbook": {"1": problem id, ...}},
keyed by workbook number, not date. Workbooks built before srs.py keep the
re-solves they were printed with (from 3, 7, 14 and 30 workbooks earlier).

    python3 leetcode.py            # the next workbook's problem and reviews
    python3 leetcode.py status     # progress through the current level
"""
from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

import leetcode_bank
import progression
import srs

HERE = Path(__file__).resolve().parent
PLAN_FILE = HERE / "leetcode_plan.json"
PROGRESS_FILE = HERE / "leetcode_progress.json"

DEFAULT_PLAN = {"level": "easy", "minutes": 25, "review_after": [3, 7, 14, 30]}
TRACK = "lc"
REVIEWS_PER_DAY = 2       # a re-solve is a whole problem, so only a couple per workbook


def load_plan() -> dict:
    plan = dict(DEFAULT_PLAN)
    try:
        plan.update(json.loads(PLAN_FILE.read_text(encoding="utf-8")))
    except (FileNotFoundError, json.JSONDecodeError):
        pass
    if plan["level"] not in leetcode_bank.LEVELS:
        plan["level"] = "easy"
    return plan


def load_progress() -> dict:
    try:
        p = json.loads(PROGRESS_FILE.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        p = {}
    p.setdefault("by_workbook", {})
    return p


def save_progress(p: dict) -> None:
    PROGRESS_FILE.write_text(json.dumps(p, indent=2), encoding="utf-8")


def _all_problems() -> dict:
    return {p["id"]: p for problems in leetcode_bank.LEVELS.values() for p in problems}


def card_id(problem_id: str) -> str:
    return f"{TRACK}:{problem_id}"


def srs_ladders() -> dict:
    return {TRACK: load_plan()["review_after"]}


def _reviews(n: int, pid: str | None, by_wb: dict, by_id: dict, plan: dict, today: date | None) -> list[dict]:
    """Earlier problems to re-solve in workbook n, each with how long ago it was new."""
    first = {}
    for k, old in sorted((int(k), v) for k, v in by_wb.items() if k.isdigit()):
        if k < n and old in by_id and old != pid:
            first.setdefault(old, k)
    state = srs.load_state()
    saved = srs.printed(n, state)
    if saved is not None:
        picks = [c.split(":", 1)[1] for c in (srs.split_item(i)[0] for i in saved) if c.startswith(TRACK + ":")]
    elif n <= progression.last_built():
        picks = [by_wb.get(str(n - ago)) for ago in plan["review_after"]]
    else:
        picks = [c.split(":", 1)[1] for c in srs.pick_cards(
            [card_id(old) for old in first], REVIEWS_PER_DAY, today or date.today(), state,
            before=n, seed=f"{TRACK}-review-{n}")]
    return [{**by_id[old], "workbooks_ago": n - first[old]} for old in picks if old in first]


def graded_items(day: dict) -> list[dict]:
    """The tick-box questions of one daily_set(): the new problem, then the re-solves."""
    day = day or {}
    new = [day["problem"]] if day.get("problem") else []
    return [{"id": srs.item_id(card_id(p["id"]), 0), "label": f"leetcode · {what}",
             "problem": f"#{p['lc']} {p['title']}"}
            for what, problems in (("new problem", new), ("re-solve", day.get("reviews", []))) for p in problems]


def srs_items(n: int) -> list[dict]:
    """Workbook n's graded problems, for "python srs.py grade"."""
    return graded_items(daily_set(n, mark=False))


def daily_set(n: int | None = None, mark: bool = True, today: date | None = None) -> dict:
    """Workbook n's new problem (next in roadmap order) plus any re-solves due.

    n defaults to the next workbook to be built. Rebuilding a workbook gives
    the same problem again.
    """
    n = n or progression.next_number()
    key = str(n)
    plan = load_plan()
    problems = leetcode_bank.LEVELS[plan["level"]]
    progress = load_progress()
    by_wb = progress["by_workbook"]
    by_id = _all_problems()

    pid = by_wb.get(key)
    if pid not in by_id:
        done = set(by_wb.values())
        nxt = next((p for p in problems if p["id"] not in done), None)
        pid = nxt["id"] if nxt else None
        if pid and mark:
            by_wb[key] = pid
            save_progress(progress)

    problem = by_id.get(pid) if pid else None
    new_pattern = False
    if problem:
        earlier = [by_id[i]["pattern"] for k, i in by_wb.items() if int(k) < n and i in by_id]
        new_pattern = problem["pattern"] not in earlier

    reviews = _reviews(n, pid, by_wb, by_id, plan, today)

    position = next((i for i, p in enumerate(problems, 1) if problem and p["id"] == problem["id"]), None)
    return {
        "level": plan["level"],
        "minutes": plan["minutes"],
        "problem": problem,
        "position": position,
        "total": len(problems),
        "new_pattern": new_pattern,
        "pattern_intro": leetcode_bank.PATTERNS.get(problem["pattern"], "") if problem else "",
        "reviews": reviews,
        "level_done": problem is None,
    }


def main(argv: list[str]) -> int:
    s = daily_set(mark=False)
    if argv[:1] == ["status"]:
        done = len(load_progress()["by_workbook"])
        print(f"Level: {s['level']} | problems handed out: {done} of {s['total']}")
        return 0
    if s["level_done"]:
        print(f"All {s['total']} {s['level']} problems done. Time to move up a level.")
    else:
        p = s["problem"]
        print(f"Workbook {progression.next_number()} ({s['level']} {s['position']}/{s['total']}): "
              f"#{p['lc']} {p['title']} [{p['pattern']}]"
              + ("  <- new pattern" if s["new_pattern"] else ""))
    for r in s["reviews"]:
        print(f"  re-solve: #{r['lc']} {r['title']} (from {r['workbooks_ago']} workbooks ago)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
