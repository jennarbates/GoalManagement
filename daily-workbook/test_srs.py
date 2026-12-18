"""Check the spaced repetition deck (srs.py) and how every track uses it:
lessons, CS311, LeetCode, Chinese words and Italian words.

    python test_srs.py

Runs against throwaway state, counter and progress files, never the real ones.
Exits non-zero and lists every check that fails.
"""
from __future__ import annotations

import builtins
import json
import sys
import tempfile
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cs311  # noqa: E402
import hsk_review  # noqa: E402
import italian  # noqa: E402
import leetcode  # noqa: E402
import linalg  # noqa: E402
import progression  # noqa: E402
import srs  # noqa: E402

REAL_FILES = (srs.STATE_FILE, progression.PROGRESS_FILE, leetcode.PROGRESS_FILE,
              italian.PROGRESS_FILE, hsk_review.PROGRESS_FILE)

DAY = date(2026, 12, 1)
FAILED: list[str] = []


def expect(what: str, got, want) -> None:
    if got != want:
        FAILED.append(f"{what}: got {got!r}, want {want!r}")


def fresh(last_built: int = 0) -> None:
    """Point every module that keeps state at empty files in a new folder."""
    folder = Path(tempfile.mkdtemp(prefix="srs-test-"))
    srs.STATE_FILE = folder / "srs_state.json"
    progression.PROGRESS_FILE = folder / "workbook_progress.json"
    leetcode.PROGRESS_FILE = folder / "leetcode_progress.json"
    italian.PROGRESS_FILE = folder / "italian_progress.json"
    hsk_review.PROGRESS_FILE = folder / "hsk1_progress.json"
    if last_built:
        progression.mark_built(last_built)


def test_ladder() -> None:
    card = None
    for want in (1, 3, 7, 16, 35, 70, 140):
        card = srs.scheduled(card, "good", DAY)
        expect(f"good climbs to {want}", card["interval"], want)
    expect("due date", card["due"], (DAY + timedelta(days=140)).isoformat())
    hard = srs.scheduled(srs.scheduled(srs.scheduled(None, "good", DAY), "good", DAY), "hard", DAY)
    expect("hard repeats the step", hard["interval"], 3)
    expect("hard on a new card", srs.scheduled(None, "hard", DAY)["interval"], 1)
    missed = srs.scheduled(card, "missed", DAY)
    expect("missed goes back to a day", (missed["interval"], missed["lapses"]), (1, 1))


def test_grading_counts_once() -> None:
    fresh()
    items = [srs.item_id("maths:a", v) for v in range(4)]
    srs.record_printed(7, items, DAY)
    expect("rebuild keeps the record", srs.record_printed(7, ["maths:b#0"], DAY), False)
    expect("printed", srs.printed(7), items)
    srs.grade_workbook(7, {items[0]: "good", items[1]: "good"}, DAY)
    expect("still not fully graded", srs.ungraded_workbooks(), [7])
    srs.grade_workbook(7, {items[2]: "good", items[3]: "hard"}, DAY)
    card = srs.load_state()["cards"]["maths:a"]
    expect("two sittings move the card once, by its worst grade", (card["step"], card["interval"]), (0, 1))
    expect("one history entry per workbook", len(card["history"]), 1)
    expect("fully graded", srs.ungraded_workbooks(), [])
    expect("variants remembered", card["variants"], {"0": "good", "1": "good", "2": "good", "3": "hard"})
    try:
        srs.grade_workbook(7, {"maths:zzz#0": "good"}, DAY)
        FAILED.append("grading a question the workbook did not print should fail")
    except ValueError:
        pass


def test_picking() -> None:
    fresh()
    cards = ["t:a", "t:b", "t:c", "t:d"]
    state = srs.load_state()
    expect("nothing graded: newest first", srs.pick_cards(cards, 1, DAY, state), ["t:d"])
    srs.record_printed(1, ["t:a#0", "t:b#0", "t:c#0"], DAY)
    srs.grade_workbook(1, {"t:a#0": "good", "t:b#0": "missed", "t:c#0": "good"}, DAY - timedelta(days=5))
    srs.grade_workbook(2, {"t:c#1": "good"}, DAY, items=["t:c#1"])
    state = srs.load_state()
    picks = srs.pick_cards(cards, 4, DAY, state, seed="x")
    expect("due first, then the ungraded one; a card not due stays out", picks, ["t:a", "t:b", "t:d"])
    expect("a missed variant comes back", srs.pick_variant("t:b", 4, state, "x"), 0)
    expect("otherwise one not yet graded", srs.pick_variant("t:c", 2, {"cards": {"t:c": {"variants": {"0": "good"}}}}, "x"), 1)
    srs.record_printed(3, ["t:a#1"], DAY)
    waiting = srs.pick_cards(cards, 1, DAY, srs.load_state(), seed="x")
    expect("a due card waiting in an ungraded workbook gives way", waiting, ["t:b"])
    expect("but not for the workbook that printed it", srs.pick_cards(cards, 1, DAY, srs.load_state(), before=3), ["t:a"])


def test_tracks() -> None:
    fresh(last_built=6)
    lessons = linalg.load_lessons("maths")
    old = linalg.daily_set(6, "maths", DAY)["review"]
    expect("a workbook from before srs.py keeps its random pair",
           [(r["from_workbook"], r["problem"]) for r in old],
           [(4 + li, lessons[li]["practice"][pi]["problem"])
            for li, pi in linalg._legacy_picks(6, lessons, "maths", 2)])
    items = linalg.srs_items(6)
    # A track that starts at workbook 6 has four new questions and nothing yet to review.
    expected = sum(6 if track["start"] < 6 else 4 for track in linalg.TRACKS.values())
    expect("workbook 6 has four new and two review questions per track", len(items), expected)
    expect("ids are unique", len({i["id"] for i in items}), expected)

    grades = {i["id"]: "good" for i in items}
    vectors = linalg.card_id("maths", lessons[0])
    grades.update({i: "missed" for i in grades if i.startswith(vectors + "#")})
    srs.grade_workbook(6, grades, DAY, items=[i["id"] for i in items])
    missed = {srs.split_item(i)[1] for i in grades if i.startswith(vectors + "#")}

    next_day = linalg.daily_set(7, "maths", DAY + timedelta(days=1))
    first = next_day["review"][0]
    expect("the missed lesson is back the next day", first["lesson"], lessons[0]["title"])
    expect("with the problem that was missed", srs.split_item(first["srs_id"])[1] in missed, True)
    same_day = [r["lesson"] for r in linalg.daily_set(7, "maths", DAY)["review"]]
    expect("nothing graded today is due today", lessons[0]["title"] in same_day, False)

    printed = [i["id"] for t in linalg.TRACKS for i in linalg.graded_items(linalg.daily_set(7, t, DAY + timedelta(days=1)))]
    srs.record_printed(7, printed, DAY + timedelta(days=1))
    progression.mark_built(7)
    later = linalg.daily_set(7, "maths", DAY + timedelta(days=90))["review"]
    expect("a rebuild prints the same review", [r["srs_id"] for r in later], [r["srs_id"] for r in next_day["review"]])
    expect("grading sees what was printed", [i["id"] for i in linalg.srs_items(7)], printed)

    done = len(lessons) + linalg.TRACKS["maths"]["start"]
    after = linalg.daily_set(done, "maths", DAY + timedelta(days=400))["review"]
    expect("more review once the lessons run out",
           [r["kind"] for r in after], ["problem", "term"] * linalg.REVIEW_ONLY)
    solid = srs.summary(DAY)
    expect("summary counts cards per track", solid["maths"]["cards"], 3)
    expect("a missed card counts as a miss", solid["maths"]["lapses"], 1)


def test_terms_and_slipping() -> None:
    fresh(last_built=6)
    lessons = linalg.load_lessons("maths")
    card = linalg.card_id("maths", lessons[0])
    for n in (4, 5):
        srs.grade_workbook(n, {srs.item_id(card, 0): "missed"}, DAY, items=[srs.item_id(card, 0)])
    review = linalg.daily_set(7, "maths", DAY + timedelta(days=1))["review"]
    problem, term = review[0], review[1]
    expect("a due lesson asks a problem, then a term", (problem["kind"], term["kind"]), ("problem", "term"))
    expect("both belong to the lesson", (problem["lesson"], term["lesson"]), (lessons[0]["title"],) * 2)
    number = srs.split_item(term["srs_id"])[1] - linalg.TERM_BASE
    expect("the term's answer is its text in the lesson", term["answer"], lessons[0]["refresher"][number]["text"])
    expect("the term is named in the question", lessons[0]["refresher"][number]["term"] in term["problem"], True)
    expect("two misses: no worked example yet", "relearn" in problem, False)
    labels = [i["label"].rsplit(" · ", 1)[1] for i in linalg.graded_items(linalg.daily_set(7, "maths", DAY + timedelta(days=1)))]
    expect("terms are graded under their own label", labels[-len(review):], ["redo it cold", "say it cold"] * (len(review) // 2))

    srs.grade_workbook(6, {srs.item_id(card, 1): "missed"}, DAY, items=[srs.item_id(card, 1)])
    state = srs.load_state()
    expect("misses are counted per workbook", (srs.misses_before(card, 6, state), srs.misses_before(card, 7, state)), (2, 3))
    expect("and listed as slipping", srs.slipping(state), [card])
    day7 = linalg.daily_set(7, "maths", DAY + timedelta(days=1))
    expect("three misses: the worked example is printed again", day7["review"][0].get("relearn"), lessons[0]["worked"][0])
    expect("with the problem last missed", day7["review"][0]["srs_id"] in (srs.item_id(card, 0), srs.item_id(card, 1)), True)
    srs.record_printed(7, [i["id"] for i in linalg.graded_items(day7)], DAY + timedelta(days=1))
    progression.mark_built(7)
    srs.grade_workbook(7, {day7["review"][0]["srs_id"]: "good", day7["review"][1]["srs_id"]: "good"}, DAY + timedelta(days=1))
    again = linalg.daily_set(7, "maths", DAY + timedelta(days=50))
    expect("a rebuild keeps the questions and the worked example",
           [(r["srs_id"], "relearn" in r) for r in again["review"]],
           [(r["srs_id"], "relearn" in r) for r in day7["review"]])


def test_versions() -> None:
    fresh(last_built=6)
    lessons = linalg.load_lessons("maths")
    card = linalg.card_id("maths", lessons[0])
    expect("every maths problem has other versions",
           [len(p.get("variants", [])) >= 2 for lesson in lessons for p in lesson["practice"]].count(False), 0)
    seen, day = [], DAY
    srs.record_printed(6, [srs.item_id(card, v) for v in range(4)], DAY)
    srs.grade_workbook(6, {srs.item_id(card, 0): "missed"}, DAY)
    for n in (7, 8, 9, 10):
        day += timedelta(days=1)
        asked = linalg.daily_set(n, "maths", day)
        first = asked["review"][0]
        expect(f"workbook {n} redoes the missed problem", first["srs_id"], srs.item_id(card, 0))
        expect("without carrying the other versions along", "variants" in first, False)
        seen.append((first["problem"], first["answer"]))
        srs.record_printed(n, [i["id"] for i in linalg.graded_items(asked)], day)
        progression.mark_built(n)
        srs.grade_workbook(n, {first["srs_id"]: "missed"}, day)
        expect("a rebuild prints the same version", linalg.daily_set(n, "maths", day + timedelta(days=30))["review"][0]["problem"],
               first["problem"])
    original = lessons[0]["practice"][0]
    versions = [(v["problem"], v["answer"]) for v in [original] + original["variants"]]
    expect("reviews walk through the versions, then start again", seen, [versions[1], versions[2], versions[0], versions[1]])
    expect("the lesson itself prints the original",
           linalg.daily_set(4, "maths", DAY)["lesson"]["practice"][0]["problem"], original["problem"])


def build(n: int, day: date) -> list[dict]:
    """What the generator does for workbook n: choose, record what carries ticks, count it built."""
    items = (cs311.graded_items(cs311.daily_set(n, today=day))
             + leetcode.graded_items(leetcode.daily_set(n, today=day))
             + italian.graded_items(italian.daily_set(n, today=day)))
    srs.record_printed(n, [i["id"] for i in items], day)
    progression.mark_built(n)
    return items


def test_own_ladder() -> None:
    fresh()
    expect("leetcode uses the ladder in its plan", srs.ladder_for("lc:two-sum"), leetcode.load_plan()["review_after"])
    expect("other tracks use the shared one", srs.ladder_for("maths:vectors"), srs.LADDER)
    srs.grade_workbook(1, {"lc:two-sum#0": "good"}, DAY, items=["lc:two-sum#0"])
    expect("first re-solve", srs.load_state()["cards"]["lc:two-sum"]["interval"],
           leetcode.load_plan()["review_after"][0])


def test_leetcode() -> None:
    fresh()
    first = build(1, DAY)
    mine = [i for i in first if i["id"].startswith("lc:")]
    expect("workbook 1 has one new problem and no re-solve", len(mine), 1)
    srs.grade_workbook(1, {mine[0]["id"]: "missed"}, DAY)
    for n in (2, 3):
        build(n, DAY)
    gap = leetcode.load_plan()["review_after"][0]
    early = leetcode.daily_set(4, mark=False, today=DAY + timedelta(days=gap - 1))["reviews"]
    expect("a graded problem is not re-solved early",
           mine[0]["id"] in [srs.item_id(leetcode.card_id(r["id"]), 0) for r in early], False)
    due = leetcode.daily_set(4, mark=False, today=DAY + timedelta(days=gap))
    expect("the missed problem is the first re-solve", leetcode.card_id(due["reviews"][0]["id"]) + "#0", mine[0]["id"])
    expect("with how long ago it was new", due["reviews"][0]["workbooks_ago"], 3)
    expect("at most a couple of re-solves", len(due["reviews"]) <= leetcode.REVIEWS_PER_DAY, True)
    printed = build(4, DAY + timedelta(days=gap))
    again = leetcode.graded_items(leetcode.daily_set(4, today=DAY + timedelta(days=200)))
    expect("a rebuild prints the same problems", [i["id"] for i in again],
           [i["id"] for i in printed if i["id"].startswith("lc:")])

    fresh(last_built=5)
    leetcode.save_progress({"by_workbook": {str(k): p["id"] for k, p in
                                            enumerate(leetcode.leetcode_bank.LEVELS["easy"][:5], 1)}})
    old = leetcode.daily_set(4, mark=False)["reviews"]
    expect("a workbook from before srs.py keeps its re-solve from 3 workbooks back",
           [(r["id"], r["workbooks_ago"]) for r in old], [(leetcode.leetcode_bank.LEVELS["easy"][0]["id"], 3)])


def test_cs311() -> None:
    fresh()
    topics = cs311.load_topics()
    first = [i for i in build(1, DAY) if i["id"].startswith("cs311:")]
    expect("workbook 1 has its course questions and a random one, no review",
           len(first), cs311.COURSE_PER_DAY + 1)
    expect("ids are unique", len({i["id"] for i in first}), len(first))
    srs.grade_workbook(1, {i["id"]: "missed" for i in first[:cs311.COURSE_PER_DAY]}, DAY)
    missed = {srs.split_item(i["id"]) for i in first[:cs311.COURSE_PER_DAY]}
    for n in (2, 3):
        build(n, DAY)
    day = cs311.daily_set(4, today=DAY + timedelta(days=1))
    teaching = {q["topic"] for q in day["course_order"]}
    expect("review is printed", len(day["review"]), cs311.REVIEW_PER_DAY)
    expect("never a topic this workbook teaches", [q["topic"] for q in day["review"] if q["topic"] in teaching], [])
    expect("only questions already done", all(
        (next(ti for ti, t in enumerate(topics) if t["name"] == q["topic"]), q["question_number"] - 1)
        in cs311._done_before(4, topics) for q in day["review"]), True)
    due_cards = {card for card, _ in missed if topics[[t["key"] for t in topics].index(card.split(":")[1])]["name"]
                 not in teaching}
    if due_cards:
        back = srs.split_item(day["review"][0]["srs_id"])
        expect("a missed topic comes back first", back[0] in due_cards, True)
        expect("with a question that was missed", back in missed, True)
    printed = [i["id"] for i in build(4, DAY + timedelta(days=1)) if i["id"].startswith("cs311:")]
    expect("a rebuild prints the same questions",
           [i["id"] for i in cs311.graded_items(cs311.daily_set(4, today=DAY + timedelta(days=300)))], printed)
    expect("grading sees them", [i["id"] for i in cs311.srs_items(4)], printed)

    fresh(last_built=6)
    old = cs311.daily_set(6)["review"]
    expect("a workbook from before srs.py keeps its random pair",
           [(q["topic"], q["question_number"], q["from_workbook"]) for q in old],
           [(topics[ti]["name"], qi + 1, k) for (ti, qi), k in cs311._legacy_review(
               6, cs311._done_before(6, topics),
               set(cs311.course_order_questions(6, topics)) | {cs311.random_question(6, topics)})])


def test_italian() -> None:
    fresh()
    build(1, DAY)
    expect("no italian words yet", italian.daily_set(1, today=DAY)["recall"], [])
    day2 = italian.daily_set(2, today=DAY)
    day1_words = {w["it"] for g in italian.day_set_for(1)["vocab"] for w in g["items"]}
    expect("workbook 2 recalls words of day 1", len(day2["recall"]), italian.RECALL_PER_DAY)
    expect("and only those", {w["it"] for w in day2["recall"]} <= day1_words, True)
    expect("the list is on the page", "".join(italian.render(day2)["lesson_pages"]).count("rc-cell"),
           italian.RECALL_PER_DAY)
    items = [i for i in build(2, DAY) if i["id"].startswith("it:")]
    expect("graded as one list", {i.get("group") for i in items}, {italian.RECALL_GROUP})
    srs.grade_workbook(2, {i["id"]: "good" for i in items[1:]}, DAY)
    srs.grade_workbook(2, {items[0]["id"]: "missed"}, DAY - timedelta(days=1))
    day3 = italian.daily_set(3, today=DAY)
    expect("a missed word is back first", day3["recall"][0]["id"], items[0]["id"])
    expect("words just graded are not", {w["id"] for w in day3["recall"]} & {i["id"] for i in items[1:]}, set())
    expect("a rebuild prints the same list", [w["id"] for w in italian.recall_words(2, DAY + timedelta(days=99))],
           [i["id"] for i in items])
    total = len(italian.plan_days())
    italian.save_progress({"by_workbook": {str(k): k for k in range(1, total + 1)}})
    done = italian.daily_set(total + 5, mark=False, today=DAY)
    expect("the list keeps coming after the course", (done["done"], len(done["recall"])), (True, italian.RECALL_PER_DAY))
    expect("on the last page too", "".join(italian.render(done)["lesson_pages"]).count("rc-cell"), italian.RECALL_PER_DAY)


def test_chinese() -> None:
    fresh()
    words = ["你", "好", "你好", "我", "是", "不"]
    expect("nothing graded: the newest word first, all of them", hsk_review.pick(words, 3, DAY)[0], "不")
    expect("up to the budget", len(hsk_review.pick(words, 3, DAY, budget=4)), 4)
    hsk_review.PROGRESS_FILE.write_text(json.dumps({"days": [
        {"day_num": 2, "new_chars": ["是", "不"]},
        {"day_num": 3, "new_chars": ["吗"], "recall_chars": words[:4]}]}), encoding="utf-8")
    expect("an old workbook grades its new words only", [i["problem"] for i in hsk_review.srs_items(2)], ["是", "不"])
    items = hsk_review.srs_items(3)
    expect("recall list first, then the new words", [(i["problem"], i["group"]) for i in items],
           [(w, hsk_review.RECALL_GROUP) for w in words[:4]] + [("吗", hsk_review.NEW_GROUP)])
    srs.grade_workbook(3, {items[0]["id"]: "missed", items[1]["id"]: "good"}, DAY, items=[i["id"] for i in items])
    expect("graded words wait for their day", set(hsk_review.pick(words, 4, DAY)) & {"你", "好"}, set())
    expect("then the missed one leads", hsk_review.pick(words, 4, DAY + timedelta(days=1))[:2], ["你", "好"])


def test_list_grading() -> None:
    expect("numbers are misses, h marks hard", srs._parse_list_answer("3 h5, 1", 6), {2: "missed", 4: "hard", 0: "missed"})
    expect("nothing typed means none missed", srs._parse_list_answer("", 6), {})
    expect("out of range is refused", srs._parse_list_answer("7", 6), None)
    expect("so is anything else", srs._parse_list_answer("x", 6), None)
    items = [{"id": f"hsk:w{k}#0", "label": "words", "problem": f"w{k}", "group": "words"} for k in range(3)]
    answers = iter(["9", "2 h3"])
    real_input, real_print = builtins.input, builtins.print
    builtins.input, builtins.print = (lambda prompt="": next(answers)), (lambda *a, **k: None)
    try:
        got = srs._ask_list("words", items)
    finally:
        builtins.input, builtins.print = real_input, real_print
    expect("a bad line is asked again, the rest counts as got it", list(got.values()), ["good", "missed", "hard"])


if __name__ == "__main__":
    tests = [test_ladder, test_grading_counts_once, test_picking, test_tracks, test_terms_and_slipping, test_versions, test_own_ladder,
             test_leetcode, test_cs311, test_italian, test_chinese, test_list_grading]
    for test in tests:
        try:
            test()
        except Exception as e:  # noqa: BLE001
            FAILED.append(f"{test.__name__}: {type(e).__name__}: {e}")
    (srs.STATE_FILE, progression.PROGRESS_FILE, leetcode.PROGRESS_FILE,
     italian.PROGRESS_FILE, hsk_review.PROGRESS_FILE) = REAL_FILES
    for line in FAILED:
        print("x", line)
    print(f"{len(tests)} tests, {len(FAILED)} failures")
    sys.exit(1 if FAILED else 0)
