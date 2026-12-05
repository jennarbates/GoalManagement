"""Check the lessons of every track in linalg.TRACKS (maths, machine learning, EMT, kernels).

    python test_linalg_bank.py

Every lesson needs all its printed parts, every maths token has to be well
formed, every picture and colouring page has to draw, every problem needs an answer, every
picture-book panel needs a real little guy and prop, and every
"at the computer" program has to print exactly what the lesson says it prints.
Exits non-zero and lists every problem it finds.
"""
from __future__ import annotations

import contextlib
import io
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import critters  # noqa: E402
import cs311_visuals  # noqa: E402
import stage  # noqa: E402
import linalg  # noqa: E402

PRACTICE_PER_LESSON = 4
MIN_TASKS = 3
MAX_GRID_CARDS = 4        # tasks plus the code card share a two-by-two grid on one page
MAX_CODE_LINES = 12
MAX_CODE_WIDTH = 46       # the code card is half a page wide
MAX_LISTING_LINES = 18    # a worked example's program spans the full card
MAX_LISTING_WIDTH = 64
_NUMBERISH = re.compile(r"^[\s\d.+\-−·÷/½()√a-z]*$", re.IGNORECASE)


def _texts(lesson: dict):
    """Every (where, string) in a lesson that is printed through linalg.markup."""
    yield "why.text", lesson["why"]["text"]
    for i, t in enumerate(lesson["refresher"]):
        yield f"refresher[{i}]", t["text"]
    for i, w in enumerate(lesson["worked"]):
        yield f"worked[{i}].problem", w["problem"]
        yield f"worked[{i}].takeaway", w["takeaway"]
        for j, step in enumerate(w["steps"]):
            yield f"worked[{i}].steps[{j}]", step
    for i, p in enumerate(lesson["practice"]):
        for field in ("problem", "answer", "hint"):
            yield f"practice[{i}].{field}", p[field]
        for j, version in enumerate(p.get("variants", [])):
            for field in ("problem", "answer", "hint"):
                yield f"practice[{i}].variants[{j}].{field}", version[field]
    yield "application.setup", lesson["application"]["setup"]
    yield "application.takeaway", lesson["application"]["takeaway"]
    for i, t in enumerate(lesson["application"]["tasks"]):
        for field in ("problem", "answer"):
            yield f"application.tasks[{i}].{field}", t[field]
    for i, pn in enumerate(lesson.get("story", [])):
        yield f"story[{i}].says", pn["says"]
        if pn.get("board"):
            yield f"story[{i}].board", pn["board"]
        if pn.get("try"):
            yield f"story[{i}].try.q", pn["try"]["q"]
            yield f"story[{i}].try.a", pn["try"]["a"]


def _check_tokens(errs: list[str], where: str, text: str) -> None:
    if not str(text).strip():
        errs.append(f"{where}: empty")
    leftover = linalg._TOKEN.sub("", text)
    if "{" in leftover or "}" in leftover:
        errs.append(f"{where}: malformed maths token")
    for kind, body in linalg._TOKEN.findall(text):
        rows = body.split(";") if kind in "mt" else [body]
        cells = [c for row in rows for c in row.split(",")]
        if any(not c.strip() for c in cells):
            errs.append(f"{where}: empty entry in {{{kind}:{body}}}")
        if kind != "t" and any(not _NUMBERISH.match(c) for c in cells):
            errs.append(f"{where}: odd entry in {{{kind}:{body}}}")
        if kind in "mt" and len({len(row.split(",")) for row in rows}) != 1:
            errs.append(f"{where}: rows differ in length in {{{kind}:{body}}}")


def _check_code(errs: list[str], where: str, code: dict) -> None:
    lines = code.get("lines") or []
    if not code.get("intro") or not lines or not code.get("output"):
        errs.append(f"{where}: needs intro, lines and output")
        return
    if len(lines) > MAX_CODE_LINES or max(len(line) for line in lines) > MAX_CODE_WIDTH:
        errs.append(f"{where}: at most {MAX_CODE_LINES} lines of {MAX_CODE_WIDTH} characters")
    printed = io.StringIO()
    try:
        with contextlib.redirect_stdout(printed):
            exec("\n".join(lines), {})  # the lessons' own code, written for this project
    except Exception as e:  # noqa: BLE001
        errs.append(f"{where}: does not run: {e}")
        return
    if printed.getvalue().splitlines() != code["output"]:
        errs.append(f"{where}: prints {printed.getvalue().splitlines()}, lesson says {code['output']}")


def _check_listing(errs: list[str], where: str, lines: list[str]) -> None:
    """A program printed in a worked example: valid Python that fits the card.
    It is compiled, not run, since it may need a GPU."""
    if len(lines) > MAX_LISTING_LINES or max(map(len, lines), default=0) > MAX_LISTING_WIDTH:
        errs.append(f"{where}: at most {MAX_LISTING_LINES} lines of {MAX_LISTING_WIDTH} characters")
    try:
        compile("\n".join(lines), where, "exec")
    except SyntaxError as e:
        errs.append(f"{where}: not valid Python: {e}")


def check(track: str) -> list[str]:
    errs = []
    lessons = linalg.load_lessons(track)
    keys = [lesson.get("key") for lesson in lessons]
    if len(set(keys)) != len(keys):
        errs.append(f"{track}: lesson keys are not unique")
    for lesson in lessons:
        name = f"{track}.{lesson.get('key', '?')}"
        try:
            texts = list(_texts(lesson))
        except (KeyError, TypeError) as e:
            errs.append(f"{name}: missing field {e}")
            continue
        if not lesson["why"].get("headline") or not lesson["why"].get("examples"):
            errs.append(f"{name}: why needs a headline and examples")
        if len(lesson["practice"]) != PRACTICE_PER_LESSON:
            errs.append(f"{name}: needs exactly {PRACTICE_PER_LESSON} practice problems")
        for i, p in enumerate(lesson["practice"]):
            asked = [p["problem"]] + [v["problem"] for v in p.get("variants", [])]
            if len(set(asked)) != len(asked):
                errs.append(f"{name}.practice[{i}]: two versions ask the same thing")
        app = lesson["application"]
        if len(app["tasks"]) < MIN_TASKS:
            errs.append(f"{name}: application needs at least {MIN_TASKS} tasks")
        if len(app["tasks"]) + bool(app.get("code")) > MAX_GRID_CARDS:
            errs.append(f"{name}: tasks plus code card must fit in {MAX_GRID_CARDS} cards")
        if app.get("code"):
            _check_code(errs, f"{name}.application.code", app["code"])
        for where, text in texts:
            _check_tokens(errs, f"{name}.{where}", text)
        for i, pn in enumerate(lesson.get("story", [])):
            if pn.get("guy") not in critters.NAMES:
                errs.append(f"{name}.story[{i}]: guy must be one of {critters.NAMES}")
            if pn.get("prop") and pn["prop"] not in critters.PROPS:
                errs.append(f"{name}.story[{i}]: no prop called {pn['prop']}")
            if not pn.get("title"):
                errs.append(f"{name}.story[{i}]: needs a title")
            tr = pn.get("try") or {}
            if "lines" in tr and not (isinstance(tr["lines"], int) and 1 <= tr["lines"] <= 6):
                errs.append(f"{name}.story[{i}].try.lines: a whole number from 1 to 6")
            for kind in ("act", "strip"):
                if pn.get(kind):
                    try:
                        stage.render(pn[kind]) if kind == "act" else stage.strip(pn[kind], **pn.get("strip_size", {}))
                    except Exception as e:  # noqa: BLE001
                        errs.append(f"{name}.story[{i}].{kind}: {e}")
            if pn.get("plot"):
                try:
                    linalg.plot(pn["plot"])
                except Exception as e:  # noqa: BLE001
                    errs.append(f"{name}.story[{i}].plot: {e}")
        drawn = ([(f"worked[{i}]", w) for i, w in enumerate(lesson["worked"])]
                 + [(f"story[{i}]", pn) for i, pn in enumerate(lesson.get("story", []))]
                 + [(f"practice[{i}]", p) for i, p in enumerate(lesson["practice"])]
                 + [(f"application.tasks[{i}]", t) for i, t in enumerate(app["tasks"])])
        for where, item in drawn:
            if item.get("visual"):
                try:
                    cs311_visuals.render(item["visual"])
                except Exception as e:  # noqa: BLE001
                    errs.append(f"{name}.{where}.visual: {e}")
            if "lines" in item and not (isinstance(item["lines"], int) and 1 <= item["lines"] <= 14):
                errs.append(f"{name}.{where}.lines: a whole number from 1 to 14")
        for i, w in enumerate(lesson["worked"]):
            if w.get("code"):
                _check_listing(errs, f"{name}.worked[{i}].code", w["code"])
            if w.get("plot"):
                try:
                    linalg.plot(w["plot"])
                except Exception as e:  # noqa: BLE001
                    errs.append(f"{name}.worked[{i}].plot: {e}")
        col = lesson.get("coloring")
        if col:
            try:
                linalg.coloring(col)
            except Exception as e:  # noqa: BLE001
                errs.append(f"{name}.coloring: {e}")
            if not all(col.get(k) for k in ("title", "how", "why", "parts")):
                errs.append(f"{name}.coloring: needs title, how, why and parts")
            for i, part in enumerate(col.get("parts") or []):
                for field in ("name", "does"):
                    _check_tokens(errs, f"{name}.coloring.parts[{i}].{field}", part.get(field, ""))
    return errs


if __name__ == "__main__":
    problems = [p for track in linalg.TRACKS for p in check(track)]
    for p in problems:
        print("✗", p)
    counts = ", ".join(f"{len(linalg.load_lessons(t))} {t}" for t in linalg.TRACKS)
    print(f"{counts} lessons, {len(problems)} problems")
    sys.exit(1 if problems else 0)
