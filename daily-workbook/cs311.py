"""CS311 (Algorithms, UMass, Kleinberg & Tardos) practice, one set per workbook.

Each workbook gets COURSE_PER_DAY questions in course order plus one random
question. A question is one worked problem (with its explanation) plus the
matching practice problem (same index in the topic's "problems" and
"practice" lists; answers go on a separate answer-key page).

  * Course order: walks every question in course order, COURSE_PER_DAY a
    workbook, starting at workbook 1 (Algorithm Analysis Q1, Q2, Q3, then
    Graphs Q1, ...) and loops back to the start when it runs out. Topics in
    COURSE_SKIP are left out of this walk.
  * Random: dealt from a shuffled deck of every question (each one comes up
    before any repeats), never from a topic this workbook's course-order
    questions cover and never the same as the last workbook's.
  * Review: REVIEW_PER_DAY questions you already did in course order. Only
    the "on your own" part is printed: can you still do it cold? Each topic
    is a card in srs.py, named "cs311:<topic key>". Every "on your own" part
    has tick boxes, the ticks decide when the topic is due again, and a review
    prints one of its questions you already did (one you missed, if any).
    Workbooks built before srs.py keep the random pair they were printed with.

Problems live in cs311_problems.json, so add more there at any time. No
network, no model. The course-order and random questions are a function of
the workbook number (1, 2, 3, ...), so they never fall behind a calendar.
"""
from __future__ import annotations

import json
import random
from datetime import date
from pathlib import Path

import progression
import srs

PROBLEMS_FILE = Path(__file__).resolve().parent / "cs311_problems.json"
COURSE_NAME = "CS311 Algorithms"
COURSE_PER_DAY = 6                # course-order questions per workbook
# Topics (by "key") the course-order walk skips because you already know them.
# They still come up now and then as the random review question.
COURSE_SKIP = {"stable-matching"}
REVIEW_PER_DAY = 2                # past course-order questions to redo each workbook
TRACK = "cs311"
_SHUFFLE_SEED = 311


def load_topics() -> list[dict]:
    return json.loads(PROBLEMS_FILE.read_text(encoding="utf-8"))["topics"]


def all_questions(topics: list[dict]) -> list[tuple[int, int]]:
    """Every (topic index, question index) pair, in course order."""
    return [(ti, qi)
            for ti, t in enumerate(topics)
            for qi in range(min(len(t.get("problems", [])), len(t.get("practice", []))))]


def course_order_questions(n: int, topics: list[dict]) -> list[tuple[int, int]]:
    qs = [q for q in all_questions(topics) if topics[q[0]].get("key") not in COURSE_SKIP] \
        or all_questions(topics)
    first = (n - 1) * COURSE_PER_DAY
    return [qs[(first + k) % len(qs)] for k in range(min(COURSE_PER_DAY, len(qs)))]


def random_question(n: int, topics: list[dict]) -> tuple[int, int]:
    """Deal from a shuffled deck of every question, one card a workbook from workbook 1.

    Each workbook takes the first card that isn't on a topic its course-order
    questions cover and isn't the previous workbook's card. When the deck runs
    out (or nothing left in it fits), a freshly shuffled deck goes underneath,
    so every question comes up once before any comes up twice.
    """
    qs = all_questions(topics)
    deck: list[tuple[int, int]] = []
    shuffles = 0
    prev = None
    for k in range(1, n + 1):
        avoid = {ti for ti, _ in course_order_questions(k, topics)}
        pick = None
        for _ in range(2):
            pick = next((q for q in deck if q[0] not in avoid and q != prev), None)
            if pick is not None:
                break
            deck += [qs[i] for i in _cycle_order(len(qs), shuffles)]
            shuffles += 1
        if pick is None:  # only possible with a tiny bank; just avoid a repeat
            pick = next((q for q in deck if q != prev), deck[0])
        deck.remove(pick)
        prev = pick
    return prev


def card_id(topics: list[dict], ti: int) -> str:
    return f"{TRACK}:{topics[ti]['key']}"


def _done_before(n: int, topics: list[dict]) -> dict[tuple[int, int], int]:
    """Every course-order question of workbooks before n, with the most recent workbook it was in."""
    done = {}
    for k in range(n - 1, 0, -1):
        for q in course_order_questions(k, topics):
            done.setdefault(q, k)
    return done


def review_questions(n: int, topics: list[dict], exclude: set[tuple[int, int]] = frozenset(),
                     today: date | None = None) -> list[tuple[tuple[int, int], int]]:
    """Up to REVIEW_PER_DAY past course-order questions, each with the workbook it was in.

    A recorded workbook gets the questions it was printed with, one from before
    srs.py its original random pair, and a new one the topics srs.py says are
    due (never a topic this workbook is teaching), one question each.
    """
    done = _done_before(n, topics)
    if not done:
        return []
    index = {card_id(topics, ti): ti for ti in range(len(topics))}
    state = srs.load_state()
    saved = srs.printed(n, state)
    if saved is not None:
        picks = [(index[card], qi) for card, qi in map(srs.split_item, saved) if card in index]
        picks = [q for q in picks if q not in exclude]
    elif n <= progression.last_built():
        return _legacy_review(n, done, exclude)
    else:
        busy = {ti for ti, _ in exclude}
        seen = {}
        for ti, qi in sorted(done, key=done.get):
            if ti not in busy and (ti, qi) not in exclude:
                seen.setdefault(card_id(topics, ti), []).append(qi)
        cards = srs.pick_cards(list(seen), REVIEW_PER_DAY, today or date.today(), state,
                               before=n, seed=f"{TRACK}-review-{n}")
        picks = []
        # One question per due topic; while few topics have been taught, the
        # spare slots take a second question from the same topics.
        while len(picks) < REVIEW_PER_DAY and any(seen[c] for c in cards):
            for c in cards:
                if seen[c] and len(picks) < REVIEW_PER_DAY:
                    qi = srs.pick_variant(c, seen[c], state, f"{c}-review-{n}")
                    seen[c].remove(qi)
                    picks.append((index[c], qi))
    return [(q, done[q]) for q in picks if q in done]


def _legacy_review(n: int, done: dict, exclude: set) -> list[tuple[tuple[int, int], int]]:
    """The review of workbooks built before srs.py: one question from two
    workbooks ago (the last one in workbook 2), the next from four or more back
    (or anything earlier when there isn't that much history yet)."""
    past = n - 1
    rng = random.Random(f"workbook-{n}-review")
    recent = [q for q, k in done.items() if n - k == min(2, past)]
    older = [q for q, k in done.items() if n - k >= 4]
    picks: list[tuple[int, int]] = []
    # One recent, one older; any past question fills a slot whose pool is empty.
    for pool in (recent, older) + (list(done),) * REVIEW_PER_DAY:
        if len(picks) >= REVIEW_PER_DAY:
            break
        options = sorted(q for q in pool if q not in picks and q not in exclude)
        if options:
            picks.append(rng.choice(options))
    return [(q, done[q]) for q in picks]


def _cycle_order(n: int, cycle: int) -> list[int]:
    order = list(range(n))
    random.Random(_SHUFFLE_SEED + cycle).shuffle(order)
    return order


def _question(topics: list[dict], ti: int, qi: int, kind: str) -> dict:
    t = topics[ti]
    count = min(len(t.get("problems", [])), len(t.get("practice", [])))
    return {
        "kind": kind,  # "course" or "random"
        "topic": t["name"],
        "chapter": t.get("chapter", ""),
        "lectures": t.get("lectures", ""),
        "intro": t.get("intro") or {},
        "topic_number": ti + 1,
        "topic_count": len(topics),
        "question_number": qi + 1,
        "question_count": count,
        "worked": t["problems"][qi],
        "practice": t["practice"][qi],
        "srs_id": srs.item_id(card_id(topics, ti), qi),
    }


def graded_items(day: dict) -> list[dict]:
    """The tick-box questions of one daily_set(), in printed order: the "on your
    own" part of each course-order question, of the random one, then the reviews."""
    day = day or {}
    questions = (list(day.get("course_order") or []) + ([day["random"]] if day.get("random") else [])
                 + list(day.get("review") or []))
    return [{"id": q["srs_id"],
             "label": f"cs311 · {q['topic']} Q{q['question_number']} · "
                      + ("redo it cold" if q["kind"] == "review" else "on your own"),
             "problem": q["practice"]["problem"]}
            for q in questions]


def srs_items(n: int) -> list[dict]:
    """Workbook n's graded questions, for "python srs.py grade"."""
    return graded_items(daily_set(n))


def daily_set(n: int | None = None, today: date | None = None) -> dict:
    """Workbook n's course-order questions (a list), random question and reviews.

    n defaults to the next workbook to be built. `today` is the day the review
    is chosen for.
    """
    if n is None:
        n = progression.next_number()
    n = max(1, n)
    topics = load_topics()
    course = course_order_questions(n, topics)
    rti, rqi = random_question(n, topics)
    review = review_questions(n, topics, exclude=set(course) | {(rti, rqi)}, today=today)
    return {
        "course": COURSE_NAME,
        "workbook": n,
        "course_order": [_question(topics, ti, qi, "course") for ti, qi in course],
        "random": _question(topics, rti, rqi, "random"),
        "review": [{**_question(topics, ti, qi, "review"), "from_workbook": k}
                   for (ti, qi), k in review],
    }


if __name__ == "__main__":
    import sys
    s = daily_set(int(sys.argv[1]) if len(sys.argv) > 1 else None)
    print(f"Workbook {s['workbook']}")
    for label, q in ([("Course order", q) for q in s["course_order"]] + [("Random", s["random"])]
                     + [(f"Review (from workbook {q['from_workbook']})", q) for q in s["review"]]):
        print(f"{label}: {q['topic']} Q{q['question_number']}/{q['question_count']} "
              f"({q['chapter']}, {q['lectures']})")
        print("  worked:  ", q["worked"]["title"])
        print("  practice:", q["practice"]["problem"][:70])
