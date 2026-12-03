#!/usr/bin/env python3
"""Chinese stories written by the local model, checked by code before they print.

The model is free with the idea and strict with the words. It gets the words
learned so far plus the BONUS list from hanzi_notes, and a "spark" so each
story starts from a different silly premise. Whatever it writes is then held
to the same rule as the hand-written bank in hsk_stories.py: every word is a
learned HSK 1 word or a BONUS word. A story that breaks the rule is sent back
with the offending words named; if it still fails, the workbook falls back to
the bank.

The model never writes pinyin (small models get tones wrong). Pinyin is put
together here from the word lists, with the tone changes of 不 and 一 marked.

    python3 story_writer.py check    # run the hand-written bank through the same code
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import hanzi_notes  # noqa: E402

MIN_LINES, MAX_LINES = 5, 10
MAX_LINE_CHARS = 20       # Chinese characters in one line
MAX_BONUS_WORDS = 8       # different BONUS words in one story
MAX_TEASER_WORDS = 3      # course words not learned yet, used as a preview of what's coming
MIN_KNOWN_WORDS = 12      # fewer learned words than this: use the bank instead

# Each workbook takes the next spark, so stories don't all start the same way.
SPARKS = [
    "A small misunderstanding that is cleared up in the last line.",
    "Someone asks the same question three times and gets a different answer each time.",
    "The narrator is hiding something silly, and the last line gives it away.",
    "Two people are far too polite to each other and nothing gets done.",
    "Someone says they don't like something, then obviously does.",
    "Everything goes wrong in a tiny way, and the narrator stays cheerful.",
    "A cat, a dog or a baby is treated as a very serious grown-up.",
    "Someone is very proud of something small.",
    "A mystery: who did it? The last line answers.",
    "Two friends disagree about something that doesn't matter at all.",
    "Someone is looking everywhere for a thing that was with them the whole time.",
    "The teacher turns out to know less than the student.",
]

_ASCII_PUNCT = {",": "，", "!": "！", "?": "？", ":": "：", ";": "；", ".": "。",
                "「": "“", "」": "”", "『": "‘", "』": "’", "(": "（", ")": "）"}
_PINYIN_PUNCT = {"，": ",", "。": ".", "！": "!", "？": "?", "：": ":", "；": ";", "、": ","}
_OPEN, _CLOSE = "“‘（", "”’）"
_OTHER_OK = "…—"
_NUMERALS = set("一二三四五六七八九十")
_TONES = {1: "āēīōūǖ", 2: "áéíóúǘ", 3: "ǎěǐǒǔǚ", 4: "àèìòùǜ"}
_VOWEL_START = "aāáǎàoōóǒòeēéěè"


def normalize(cn: str) -> str:
    """Full-width punctuation, curly quotes, no spaces."""
    cn = "".join(_ASCII_PUNCT.get(ch, ch) for ch in str(cn).strip())
    out, opened = [], False
    for ch in cn:
        if ch == '"':
            out.append("”" if opened else "“")
            opened = not opened
        elif not ch.isspace():
            out.append(ch)
    return "".join(out)


def tokens(text: str, vocab: set[str]) -> list[tuple[str, str]]:
    """('w', word) and ('p', other character), cut the way hanzi_notes.segment cuts."""
    words = vocab | set(hanzi_notes.BONUS)
    longest = max(len(w) for w in words)
    out, i = [], 0
    while i < len(text):
        if not hanzi_notes.is_han(text[i]):
            out.append(("p", text[i]))
            i += 1
            continue
        for n in range(min(longest, len(text) - i), 0, -1):
            if text[i:i + n] in words:
                out.append(("w", text[i:i + n]))
                i += n
                break
        else:
            out.append(("w", text[i]))
            i += 1
    return out


def _join(pinyin: str) -> str:
    """'xué sheng' -> 'xuésheng', 'nǚ ér' -> "nǚ'ér"."""
    syllables = pinyin.split()
    out = syllables[0] if syllables else ""
    for s in syllables[1:]:
        out += ("'" if s[0].lower() in _VOWEL_START else "") + s
    return out


def word_pinyin(word: str, index: dict) -> str:
    if word in hanzi_notes.BONUS:
        return hanzi_notes.BONUS[word][0]
    if word in index:
        return _join(index[word]["pinyin"])
    return ""


def _first_tone(pinyin: str) -> int:
    """Tone of a word's first syllable; 0 for neutral or unknown."""
    for ch in (pinyin.split() or [""])[0].lower():
        for tone, marks in _TONES.items():
            if ch in marks:
                return tone
    return 0


def line_pinyin(cn: str, index: dict) -> str:
    """Pinyin for a line, word by word, with 不 and 一 changing tone as they do in speech."""
    toks = tokens(cn, set(index))
    out, capital = "", True
    for i, (kind, t) in enumerate(toks):
        if kind == "p":
            if t in _PINYIN_PUNCT:
                out += _PINYIN_PUNCT[t]
                capital = capital or t in "。！？"
            elif t in _OPEN:
                out += ("" if not out or out[-1] == " " else " ") + t
                capital = capital or t == "“"
            elif t in _CLOSE or t in _OTHER_OK:
                out += t
            continue
        py = word_pinyin(t, index)
        nxt = toks[i + 1][1] if i + 1 < len(toks) and toks[i + 1][0] == "w" else None
        prev = toks[i - 1][1] if i and toks[i - 1][0] == "w" else None
        if t == "不":
            py = "bú" if nxt and _first_tone(word_pinyin(nxt, index)) == 4 else "bù"
        elif t == "一":
            counting = (prev in _NUMERALS) or (nxt in _NUMERALS) or nxt in ("月", "号", "日")
            tone = _first_tone(word_pinyin(nxt, index)) if nxt else 0
            if counting or not tone:
                py = "yī"
            else:
                py = "yí" if tone == 4 else "yì"
        # Written onto the word before: 你们 nǐmen, 这个 zhège, 十二 shí'èr
        glue = bool(prev) and (t == "们" or (t == "个" and prev in ("这", "那", "哪"))
                               or (t in _NUMERALS and prev in _NUMERALS))
        if glue:
            py = "ge" if t == "个" else py
            out += ("'" if py[0] in _VOWEL_START else "") + py
            continue
        if capital and py:
            py, capital = py[0].upper() + py[1:], False
        out += (" " if out and out[-1] not in _OPEN else "") + py
    return out.strip()


def _line_problems(cn: str, vocab: set[str], learned: set[str], where: str
                   ) -> tuple[list[str], list[str], list[str]]:
    """(problems, BONUS words used, teaser words used) for one line of Chinese.

    A teaser is a word from the course list that the reader hasn't reached
    yet: allowed in small numbers, as a preview, and glossed on the page.
    """
    problems, bonus, teasers = [], [], []
    stray = sorted({ch for ch in cn if not hanzi_notes.is_han(ch)
                    and ch not in _PINYIN_PUNCT and ch not in _OPEN + _CLOSE + _OTHER_OK})
    if stray:
        problems.append(f"{where} has characters that aren't Chinese: {' '.join(stray)}")
    for kind, w in tokens(cn, vocab):
        if kind != "w":
            continue
        if w in vocab:
            if w not in learned:
                teasers.append(w)
        elif w in hanzi_notes.BONUS:
            bonus.append(w)
        else:
            problems.append(f"{where} uses {w}, which is not on either list")
    return problems, bonus, teasers


def check(data: dict, index: dict, learned: set[str], focus: list[str]) -> tuple[dict | None, list[str]]:
    """Turn the model's JSON into a story like the ones in hsk_stories, or say what's wrong.

    Returns (story, []) or (None, problems). The story has no id yet.
    """
    vocab = set(index)
    problems: list[str] = []
    raw_lines = data.get("lines")
    if not isinstance(raw_lines, list):
        return None, ['"lines" must be a list']

    lines, bonus_used, teasers = [], [], []
    for n, item in enumerate(raw_lines, 1):
        if not isinstance(item, dict):
            problems.append(f"line {n} must be an object with cn and en")
            continue
        cn, en = normalize(item.get("cn", "")), str(item.get("en", "")).strip()
        if not cn or not en:
            problems.append(f"line {n} needs both cn and en")
            continue
        if sum(hanzi_notes.is_han(ch) for ch in cn) > MAX_LINE_CHARS:
            problems.append(f"line {n} is too long (at most {MAX_LINE_CHARS} characters)")
        found, bonus, ahead = _line_problems(cn, vocab, learned, f"line {n}")
        problems += found
        bonus_used += bonus
        teasers += ahead
        lines.append(("", cn, line_pinyin(cn, index), en))
    if not MIN_LINES <= len(raw_lines) <= MAX_LINES:
        problems.append(f"the story has {len(raw_lines)} lines; write {MIN_LINES} to {MAX_LINES}")

    title, title_en = normalize(data.get("title", "")), str(data.get("title_en", "")).strip()
    if not title or not title_en:
        problems.append("the story needs a title and a title_en")
    else:
        found, bonus, ahead = _line_problems(title, vocab, learned, "the title")
        problems += found
        bonus_used += bonus
        teasers += ahead

    bonus_used = list(dict.fromkeys(bonus_used))
    if len(bonus_used) > MAX_BONUS_WORDS:
        problems.append(f"too many extra words ({len(bonus_used)}); use at most {MAX_BONUS_WORDS} different ones")
    teasers = list(dict.fromkeys(teasers))
    if len(teasers) > MAX_TEASER_WORDS:
        problems.append(f"too many words the reader hasn't learned yet ({' '.join(teasers)}); "
                        f"use at most {MAX_TEASER_WORDS} different ones")

    used = {w for _, cn, _, _ in lines for kind, w in tokens(cn, vocab) if kind == "w"}
    if focus and not used & set(focus):
        problems.append("none of today's words appear; use at least one of: " + " ".join(focus))

    if problems:
        return None, list(dict.fromkeys(problems))

    questions = [str(q).strip() for q in (data.get("questions") or []) if str(q).strip()][:3]
    for spare in ("Who is in this story?", "What happens at the end?", "Which line did you like best?"):
        if len(questions) < 3:
            questions.append(spare)
    return {"title": title, "title_en": title_en, "lines": lines, "questions": questions,
            "note": _note(used, focus, index), "teasers": teasers}, []


def _note(used: set[str], focus: list[str], index: dict) -> tuple[str, str]:
    """A word note for the reference page, from the word lists rather than from the model."""
    hunt = "Find it in the story and circle it each time it shows up."
    for w in focus:
        if w in used and w in index:
            literal = hanzi_notes.word_breakdown(w)["literal"]
            body = f'{index[w]["meaning"].capitalize()}. ' + (f"{literal}. " if literal else "")
            return f"{w} {_join(index[w]['pinyin'])}", body + hunt
    for w in sorted(used):
        if w in hanzi_notes.BONUS and hanzi_notes.BONUS[w][2]:
            py, en, breakdown = hanzi_notes.BONUS[w]
            return f"{w} {py}", f"{en.capitalize()}. {breakdown}. {hunt}"
    return "Read it twice", "Once for the words, once for the joke. Then cover the pinyin and try again."


def build_prompt(index: dict, learned: set[str], focus: list[str], spark: str,
                 recent_titles: list[str], problems: list[str] | None = None) -> str:
    known = " · ".join(f'{w} ({index[w]["meaning"]})' for w in index if w in learned)
    extra = " · ".join(f"{w} ({en})" for w, (_, en, _) in hanzi_notes.BONUS.items())
    coming = " · ".join(f'{w} ({index[w]["meaning"]})' for w in index if w not in learned)
    today = " ".join(focus) if focus else "(none today)"
    avoid = ("\nRecent titles, so write something different: " + "; ".join(recent_titles) + "\n") if recent_titles else ""
    redo = ""
    if problems:
        redo = ("\nYour last attempt broke the rules:\n" + "\n".join(f"- {p}" for p in problems[:12])
                + "\nWrite a new version that fixes every one of these.\n")
    return f"""You write tiny stories for an adult beginner learning Mandarin.
The reader knows very few words, so the fun has to come from the idea: a small
surprise, a misunderstanding, a running joke, a twist in the last line. No
morals and no textbook scenes (no "this is my family, this is my school").

Story spark: {spark}

RULES
1. Use ONLY words from the lists below. Any other Chinese word, even an
   easy one, makes the story unusable. If you need a word that isn't listed,
   change the story instead.
   You may also use up to {MAX_TEASER_WORDS} different words from COMING SOON, as a
   preview of what the reader learns next. They will be explained on the page.
2. {MIN_LINES + 1} to {MAX_LINES - 1} lines. One short sentence per line.
3. Use at least two of today's words: {today}
4. Simple, natural, correct Mandarin, the way people really talk.
5. Chinese lines contain Chinese characters and punctuation only: no pinyin,
   no English, no digits.
6. People can only have names that are in the extra list.

WORDS THE READER KNOWS
{known}

EXTRA WORDS (allowed, but use at most {MAX_BONUS_WORDS - 2} different ones)
{extra}

COMING SOON (at most {MAX_TEASER_WORDS} different ones in the whole story)
{coming}
{avoid}{redo}
Return one JSON object and nothing else:
{{"title": "Chinese title, from the allowed words", "title_en": "English title",
 "lines": [{{"cn": "Chinese sentence", "en": "natural English translation"}}],
 "questions": ["three short comprehension questions in English"]}}"""


_Q = '"\\""'                                      # a double quote, as GBNF writes it
_GBNF_STRING = f'{_Q} [^"\\\\\\x7F\\x00-\\x1F]+ {_Q}'   # any JSON string without escapes


def _gbnf_key(name: str) -> str:
    return f'"\\"{name}\\":" ws'


def build_grammar(index: dict, learned: set[str], force_words: bool = False) -> str:
    """A llama.cpp grammar (GBNF) for the story's JSON: the right keys, 6 to 9 lines.

    With force_words, each Chinese string can also only be built from learned
    words, BONUS words and punctuation, so a word off the lists can't come out
    at all. That is OFF by default because of what it did to an 8B model: it
    starts a word that isn't allowed, gets cut off half-way and finishes with
    whatever is (看不见 -> 看不个, 晚饭 -> 晚饭店). The words pass, the sentence
    is nonsense. Better to let the model write freely and have check() throw
    out a story that strays.
    """
    words = sorted({w for w in index if w in learned} | set(hanzi_notes.BONUS), key=lambda w: (-len(w), w))
    cn = f'{_Q} "“"? word (word | punct)* {_Q}' if force_words else _GBNF_STRING
    return "\n".join([
        f'root ::= "{{" ws {_gbnf_key("title")} cn "," ws {_gbnf_key("title_en")} en "," ws {_gbnf_key("lines")} '
        f'"[" ws line ("," ws line){{{MIN_LINES},{MAX_LINES - 2}}} ws "]" "," ws {_gbnf_key("questions")} '
        f'"[" ws en "," ws en "," ws en ws "]" ws "}}"',
        f'line ::= "{{" ws {_gbnf_key("cn")} cn "," ws {_gbnf_key("en")} en ws "}}"',
        f"cn ::= {cn}",
        "word ::= " + " | ".join(f'"{w}"' for w in words),
        'punct ::= "，" | "。" | "！" | "？" | "：" | "“" | "”"',
        f"en ::= {_GBNF_STRING}",
        'ws ::= " "?',
    ]) + "\n"


# check() can tell that every word is allowed. It can't tell that the sentence
# is Chinese. So the model proofreads the finished story as a strict teacher,
# line by line, before it is accepted. This is a model judging a model: it
# catches a lot, not everything.

REVIEW_GRAMMAR = "\n".join([
    f'root ::= "{{" ws {_gbnf_key("lines")} "[" ws verdict ("," ws verdict)* ws "]" ws "}}"',
    f'verdict ::= "{{" ws {_gbnf_key("n")} num "," ws {_gbnf_key("ok")} ("true" | "false") "," ws '
    f'{_gbnf_key("why")} en ws "}}"',
    "num ::= [1-9] [0-9]?",
    f"en ::= {_GBNF_STRING}",
    'ws ::= " "?',
]) + "\n"


def build_review_prompt(story: dict) -> str:
    lines = "\n".join(f"{n}. {cn}  ({en})" for n, (_, cn, _, en) in enumerate(story["lines"], 1))
    return f"""You are a strict Mandarin teacher proofreading a tiny story before it is printed
in a beginner's workbook. The learner cannot tell a wrong sentence from a right
one, so anything doubtful must be marked wrong.

Title: {story["title"]} ({story["title_en"]})
{lines}

Judge every line on its own:
- Is it grammatical Mandarin that a native speaker would really say? Words
  glued together into something meaningless, a missing measure word, a verb
  with the wrong kind of object: all wrong.
- Does the English in brackets say what the Chinese says?
Simple and repetitive is fine. Wrong is not.

Return one JSON object with a verdict for every line, in order:
{{"lines": [{{"n": 1, "ok": true, "why": "fine"}}, {{"n": 2, "ok": false, "why": "what is wrong"}}]}}"""


def review_problems(verdict: dict, story: dict) -> list[str]:
    """What the proofreader objected to, as problems to send back to the writer."""
    rows = verdict.get("lines") if isinstance(verdict, dict) else None
    if not isinstance(rows, list) or len(rows) < len(story["lines"]):
        return ["the proofreader didn't give a verdict on every line"]
    problems = []
    for row in rows:
        n = row.get("n") if isinstance(row, dict) else None
        if isinstance(n, int) and 1 <= n <= len(story["lines"]) and row.get("ok") is not True:
            problems.append(f'line {n} ({story["lines"][n - 1][1]}) is not correct, natural Mandarin: '
                            f'{str(row.get("why", "")).strip() or "no reason given"}')
    return problems


def load_saved(path: Path, number: int) -> dict | None:
    try:
        story = json.loads(path.read_text(encoding="utf-8")).get(str(number))
    except (OSError, ValueError):
        return None
    if not story:
        return None
    story["lines"] = [tuple(line) for line in story["lines"]]
    story["note"] = tuple(story["note"])
    return story


def save(path: Path, number: int, story: dict) -> None:
    try:
        saved = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        saved = {}
    saved[str(number)] = story
    path.write_text(json.dumps(saved, ensure_ascii=False, indent=2), encoding="utf-8")


def recent_titles(path: Path, count: int = 5) -> list[str]:
    try:
        saved = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    keys = sorted(saved, key=lambda k: int(k) if k.isdigit() else 0)[-count:]
    return [f'{saved[k]["title"]} ({saved[k]["title_en"]})' for k in keys]


def write(ask, index: dict, learned: set[str], focus: list[str], number: int,
          saved_path: Path, tries: int = 3, log=print, force_words: bool = False,
          proofread: bool = True) -> dict | None:
    """A checked story for workbook `number`, or None if the model couldn't manage one.

    `ask(prompt, grammar)` sends a prompt to the model and returns its reply as
    a dict (raise when the reply isn't JSON). `grammar` is GBNF for the reply's
    shape; a backend that can't use one may ignore it, and check() still
    catches the rest. A story has to pass check() (the words) and then, with
    `proofread`, the model's own line-by-line review (the grammar).
    """
    known = {w for w in learned if w in index}
    if len(known) < MIN_KNOWN_WORDS:
        log(f"· story: only {len(known)} words learned so far, using the story bank")
        return None
    spark = SPARKS[(number - 1) % len(SPARKS)]
    titles = recent_titles(saved_path)
    grammar = build_grammar(index, known, force_words)
    problems: list[str] | None = None
    for attempt in range(1, tries + 1):
        log(f"⏳ chinese_story (attempt {attempt})")
        try:
            data = ask(build_prompt(index, known, focus, spark, titles, problems), grammar)
        except Exception as e:  # the model is down, or the reply wasn't JSON
            log(f"⚠ chinese_story failed: {e}")
            if getattr(e, "fatal", False):   # not set up, or refused: asking again won't help
                return None
            problems = ["the reply was not one valid JSON object"]
            continue
        if not isinstance(data, dict):
            problems = ["the reply was not one valid JSON object"]
            continue
        story, problems = check(data, index, known, focus)
        if story and proofread:
            log("⏳ chinese_story proofread")
            try:
                problems = review_problems(ask(build_review_prompt(story), REVIEW_GRAMMAR), story)
            except Exception as e:
                log(f"⚠ chinese_story proofread failed: {e}")
                if getattr(e, "fatal", False):
                    return None
                problems = ["the proofreader's reply could not be read"]
            if problems:
                log("⚠ chinese_story failed the proofread: " + "; ".join(problems[:4]))
                continue
        if story:
            story["id"] = f"gen-{number}"
            save(saved_path, number, story)
            log(f"✓ chinese_story: {story['title']} ({story['title_en']})")
            return story
        log("⚠ chinese_story broke the word rules: " + "; ".join(problems[:4]))
    log("⚠ Using the story bank for chinese_story")
    return None


def _selfcheck() -> int:
    """Every bank story must pass check(), and the pinyin built here should match the hand-written pinyin."""
    import hsk_stories
    src = (HERE / "workbooks" / "dailyWorkbookLocal.py").read_text(encoding="utf-8")
    index = {m[0]: {"char": m[0], "pinyin": m[1], "meaning": m[2]} for m in re.findall(
        r'\{"char": "([^"]+)", "pinyin": "([^"]+)", "meaning": "([^"]+)"\}', src)}
    everything = set(index)
    bad = diff = total = 0
    for s in hsk_stories.STORIES:
        data = {"title": s["title"], "title_en": s["title_en"],
                "lines": [{"cn": cn, "en": en} for _, cn, _, en in s["lines"]], "questions": s["questions"]}
        story, problems = check(data, index, everything, [])
        # the bank may quote pinyin inside a line and run over the bonus cap; only word problems count
        problems = [p for p in problems if "uses" in p and not p.startswith("the title")]
        if problems:
            bad += 1
            print(f"✗ {s['id']}: {'; '.join(problems)}")
        for _, cn, py, _ in s["lines"]:
            total += 1
            mine = line_pinyin(normalize(cn), index)
            if mine.replace(" ", "").lower() != py.replace(" ", "").lower():
                diff += 1
                print(f"  {s['id']}: {cn}\n     bank: {py}\n     code: {mine}")
    print(f"{len(hsk_stories.STORIES)} bank stories checked, {bad} with word problems; "
          f"pinyin differs on {diff} of {total} lines")
    return 1 if bad else 0


if __name__ == "__main__":
    if sys.argv[1:2] == ["check"]:
        sys.exit(_selfcheck())
    print(__doc__)
