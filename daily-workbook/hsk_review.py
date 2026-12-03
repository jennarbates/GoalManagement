"""Which Chinese words come back in a workbook, and which of them are graded.

A card is one HSK 1 word, named "hsk:<word>". Every workbook prints a "recall
first" list of earlier words (srs.py decides which: due ones first), then tests
the day's new words at the end of the Chinese pages. Both lists carry tick
boxes, and their words are stored in the workbook's entry in
hsk1_progress.json ("recall_chars" and "new_chars") by the workbook generator,
which also owns the word list itself.

    python hsk_review.py         # the words the last workbook asked for
    python hsk_review.py 7       # the same for workbook 7
"""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import srs

HERE = Path(__file__).resolve().parent
PROGRESS_FILE = HERE / "hsk1_progress.json"
TRACK = "hsk"
RECALL_PER_DAY = 12
RECALL_GROUP = "Chinese · recall first"
NEW_GROUP = "Chinese · today's new words"


def card_id(word: str) -> str:
    return f"{TRACK}:{word}"


def pick(introduced: list[str], n: int, today: date | None = None, budget: int = RECALL_PER_DAY) -> list[str]:
    """Earlier words (given oldest first) for workbook n to ask for from memory."""
    cards = srs.pick_cards([card_id(w) for w in introduced], budget, today or date.today(),
                           srs.load_state(), before=n, seed=f"{TRACK}-recall-{n}")
    return [c.split(":", 1)[1] for c in cards]


def graded_items(recall: list[str], new: list[str]) -> list[dict]:
    """The tick-box questions of one workbook, in printed order."""
    return ([{"id": srs.item_id(card_id(w), 0), "label": RECALL_GROUP, "problem": w, "group": RECALL_GROUP}
             for w in recall]
            + [{"id": srs.item_id(card_id(w), 0), "label": NEW_GROUP, "problem": w, "group": NEW_GROUP}
               for w in new])


def _day(n: int) -> dict:
    try:
        days = json.loads(PROGRESS_FILE.read_text(encoding="utf-8")).get("days", [])
    except (FileNotFoundError, json.JSONDecodeError):
        return {}
    return next((d for d in days if d.get("day_num") == n), {})


def srs_items(n: int) -> list[dict]:
    """Workbook n's graded words. A workbook from before the recall lists has
    its new words only: they were on its pages even without tick boxes."""
    day = _day(n)
    return graded_items(day.get("recall_chars", []), day.get("new_chars", []))


if __name__ == "__main__":
    import sys

    import progression
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    number = int(sys.argv[1]) if len(sys.argv) > 1 else progression.last_built()
    for item in srs_items(number):
        print(f"{item['label']}: {item['problem']}")
