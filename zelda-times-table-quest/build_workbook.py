"""Build "Link's Times-Table Quest", a storybook multiplication workbook for a 7-year-old.

An unofficial, fan-made workbook: all pictures are simple shapes drawn here, no game art.
Writes workbook.html next to this file. To print it to PDF with Edge:
  msedge --headless --no-pdf-header-footer --print-to-pdf=Times-Table-Quest.pdf file:///<this folder>/workbook.html
"""

import math
import random
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Optional

# Fixed so every build gives the same puzzles, and so the answer key always matches.
RANDOM_SEED = 7
OUTPUT_PATH = Path(__file__).with_name("workbook.html")
# Usable width of a page's inner frame in CSS pixels, for laying out pictures.
CONTENT_WIDTH = 676
INK = "#2b2d42"

ItemDrawer = Callable[[float, float, float], str]


# ---------------------------------------------------------------- page model


@dataclass
class Page:
    title: str
    body: str
    main_color: str
    tint_color: str
    answers: list[str] = field(default_factory=list)


@dataclass
class Gem:
    name: str
    fill: str
    dark: str
    light: str


@dataclass
class Song:
    """An ocarina song page: the last digits of the chapter's table make the notes."""

    title: str
    story: list[str]
    ending: str


@dataclass
class Chapter:
    number: int
    table: int
    place: str
    main_color: str
    tint_color: str
    scene: Callable[[], str]
    item: ItemDrawer
    item_plural: str
    gem: Gem
    boss_name: str
    boss: Callable[[float, float, float], str]
    story: list[str]
    tip: str
    tip_groups: int
    practice_word_problem: str
    practice_word_groups: int
    boss_word_problem: str
    boss_word_groups: int
    song: Optional[Song] = None


def main() -> None:
    generator = random.Random(RANDOM_SEED)
    pages = [cover_page(), prologue_page(), map_page(), secret_page()]
    for chapter in CHAPTERS:
        pages.append(story_page(chapter))
        pages.append(practice_page(chapter, generator))
        if chapter.song is not None:
            pages.append(ocarina_page(chapter, chapter.song))
        pages.append(boss_page(chapter, generator))
    pages.append(finale_page())
    pages.append(certificate_page())
    pages.append(answer_key_page(pages))
    OUTPUT_PATH.write_text(render_document(pages), encoding="utf-8")
    print(f"Wrote {len(pages)} pages to {OUTPUT_PATH}")


# ---------------------------------------------------------------- pages


def cover_page() -> Page:
    scene = svg(
        700,
        260,
        scene_woods(link_x=330, fairy_x=420)
        + "".join(
            rupee(x, y, 40, gem)
            for (x, y), gem in zip([(230, 50), (300, 30), (370, 22), (440, 30), (510, 50)], GEMS)
        ),
    )
    guardians = svg(700, 190, "".join(chapter.boss(70 + index * 140, 95, 0.75) for index, chapter in enumerate(CHAPTERS)))
    body = f"""
<div class="cover-title">
  <div class="cover-small">The Legend of the</div>
  <div class="cover-big">{rainbow_text("Times-Table Quest")}</div>
  <div class="cover-sub">Help Link bring the light back to Hyrule!</div>
</div>
{scene}
<div class="cover-sub">Five guardians stand in your way. Can you beat them all?</div>
{guardians}
<div class="owner">This quest belongs to: <span class="name-line"></span></div>
<div class="cover-note">An unofficial fan-made workbook. Not made by or with Nintendo.</div>
"""
    return Page("Cover", body, "#3a9d23", "#e8f8de")


def prologue_page() -> Page:
    scene = svg(700, 260, scene_castle() + gloom(560, 70, 0.55) + link(170, 160, 0.9) + twinkle(250, 95, 0.8))
    body = f"""
{banner("The Story Begins", "Prologue")}
{scene}
<div class="story">
<p>Once upon a time, in the green land of <b>Hyrule</b>, five magic <b>Light Gems</b> kept the kingdom
bright and happy.</p>
<p>One stormy night, a grumpy shadow called <b>Ganon's Gloom</b> swooped in. It hid the five gems
all over the land and locked <b>Princess Zelda</b> in the tallest tower of Hyrule Castle.
The whole kingdom turned grey.</p>
<p>A brave young hero named <b>Link</b> picked up his sword. A tiny glowing fairy named
<b>Twinkle</b> landed on his shoulder. "I know a secret magic that can beat the Gloom,"
she whispered. "It's called <b>MULTIPLYING!</b>"</p>
<p class="you">You are Link's helper! Solve the puzzles, beat each guardian, and color in every
Light Gem you win.</p>
</div>
"""
    return Page("Prologue", body, "#6b4fa0", "#efe8fb")


def map_page() -> Page:
    stops = [(160, 590), (360, 520), (560, 400), (330, 280), (530, 130)]
    path = " ".join(
        ("M" if index == 0 else "L") + f"{x} {y}" for index, (x, y) in enumerate([(44, 676), *stops])
    )
    marks = ""
    for chapter, (x, y) in zip(CHAPTERS, stops):
        marks += (
            f'<circle cx="{x}" cy="{y}" r="50" fill="{chapter.tint_color}" stroke="{chapter.main_color}" stroke-width="7"/>'
            + chapter.item(x, y, 52)
            + f'<text x="{x}" y="{y + 78}" class="map-label" fill="{chapter.main_color}">{chapter.place}</text>'
            + f'<text x="{x}" y="{y + 100}" class="map-small">the {chapter.table}s</text>'
            + gem_outline(x + 78, y - 14, 50)
        )
    picture = svg(
        680,
        720,
        '<rect x="6" y="6" width="668" height="708" rx="34" fill="#fdf0d5" stroke="#c99a5b" stroke-width="6"/>'
        + f'<path d="{path}" fill="none" stroke="#a0724a" stroke-width="9" stroke-dasharray="4 18" stroke-linecap="round"/>'
        + '<text x="24" y="702" class="map-small" style="text-anchor:start">Start!</text>'
        + marks
        + castle_icon(120, 120, 0.6),
    )
    body = f"""
{banner("Map of the Quest", "Color each gem when you win it!")}
{picture}
"""
    return Page("Map", body, "#c97b2b", "#fdf0d5")


def secret_page() -> Page:
    try_it = [(2, 3, rupee_green, "rupees"), (4, 2, key, "keys")]
    try_html = ""
    answers = []
    for groups, per_group, drawer, name in try_it:
        try_html += f"""
<div class="problem">
  {groups_picture(groups, per_group, drawer, "#f4c430")}
  {fill_lines()}
</div>"""
        answers.append(answer_lines(groups, per_group))
    answers.append(f"Draw it: 2 groups of 3 stars, 2 × 3 = {2 * 3}")
    body = f"""
{banner("Twinkle's Secret Magic", "How to multiply")}
<div class="tip">{svg(90, 90, twinkle(45, 45, 1.4))}
<div>"Multiplying is a fast way to count <b>groups that are the same size</b>.
The sign <b class="times">×</b> means <b>groups of</b>."</div></div>
<div class="example">
  {groups_picture(3, 2, heart, "#ef3e4a")}
  <div class="example-text">3 groups of 2 hearts<br>2 + 2 + 2 = 6<br><b>3 × 2 = 6</b></div>
</div>
<h2>Your turn! How many in all?</h2>
{try_html}
<h2>Draw it!</h2>
<div class="draw-box"><div>Draw <b>2 groups</b> of <b>3 stars</b>.</div>
<div class="draw-space"></div><div class="fill">2 × 3 = <span class="blank"></span></div></div>
"""
    return Page("Twinkle's Secret Magic", body, "#e0a500", "#fff6d6", answers)


def story_page(chapter: Chapter) -> Page:
    paragraphs = "".join(f"<p>{paragraph}</p>" for paragraph in chapter.story)
    chant = "".join(f'<span class="bubble">{chapter.table * count}</span>' for count in range(1, 11))
    body = f"""
{banner(f"Chapter {chapter.number}: {chapter.place}", f"The {chapter.table}s")}
{svg(700, 260, chapter.scene())}
<div class="story">{paragraphs}</div>
<div class="tip">{svg(80, 80, twinkle(40, 40, 1.2))}<div>{chapter.tip}</div></div>
<div class="example">{groups_picture(chapter.tip_groups, chapter.table, chapter.item, chapter.main_color)}
<div class="example-text">{chapter.tip_groups} × {chapter.table} = {chapter.tip_groups * chapter.table}</div></div>
<h2>Twinkle's counting chant</h2>
<div class="chant">{chant}</div>
<div class="word">Say the chant out loud. Each time you say it, color one star!
{svg(150, 40, "".join(star(20 + index * 55, 20, 34) for index in range(3)))}</div>
"""
    return Page(f"Chapter {chapter.number} story", body, chapter.main_color, chapter.tint_color)


def practice_page(chapter: Chapter, generator: random.Random) -> Page:
    table = chapter.table
    answers = []

    word_groups = chapter.practice_word_groups
    word_html = f"""
<div class="problem"><div class="word">{chapter.practice_word_problem}</div>
{groups_picture(word_groups, table, chapter.item, chapter.main_color)}
{fill_lines()}</div>"""
    answers.append("Story problem: " + answer_lines(word_groups, table))

    stones, stone_answers = skip_count_stones(table, chapter, generator)
    answers.append("Stones: " + ", ".join(str(value) for value in stone_answers))

    facts_html, fact_answers = facts_grid(table, generator, count=6, chapter=chapter)
    answers.append("Quick spells: " + ", ".join(fact_answers))
    answers.append(f"Draw it: 2 × {table} = {2 * table}")

    body = f"""
{banner(f"Training in {chapter.place}", f"The {table}s")}
<h2>Count the groups</h2>
{word_html}
<h2>Hop across the stones! Count by {table}s.</h2>
{stones}
<h2>Quick spells</h2>
{facts_html}
<div class="draw-box grow"><div>Draw it! Draw <b>2 groups</b> of <b>{table} {chapter.item_plural}</b>. (Dots are fine!)</div>
<div class="fill" style="margin-top:auto">2 × {table} = <span class="blank"></span></div></div>
"""
    return Page(f"Chapter {chapter.number} training", body, chapter.main_color, chapter.tint_color, answers)


def boss_page(chapter: Chapter, generator: random.Random) -> Page:
    table = chapter.table
    hearts = "".join(heart_outline(22 + index * 44, 22, 38) for index in range(8))
    facts_html, fact_answers = facts_grid(table, generator, count=8, chapter=chapter)
    word_groups = chapter.boss_word_groups
    body = f"""
{banner(f"Guardian Battle: {chapter.boss_name}!", f"The {table}s")}
<div class="boss-row">
  {svg(210, 210, chapter.boss(105, 105, 1.0))}
  <div class="boss-text">
    <div>Every right answer is a hit! Color one heart for each spell you get right.</div>
    {svg(360, 44, hearts)}
    <div class="small">{chapter.boss_name}'s hearts</div>
  </div>
</div>
<div class="problem"><div class="word">{chapter.boss_word_problem}</div>
{groups_picture(word_groups, table, chapter.item, chapter.main_color)}
{fill_lines()}</div>
<h2>Battle spells</h2>
{facts_html}
<div class="win">{svg(80, 80, gem_outline(40, 40, 70))}
<div>All 8 hearts colored? <b>{chapter.boss_name}</b> runs away!<br>
You won the <b>{chapter.gem.name} Gem</b>. Color it {chapter.gem.name.lower()}!</div></div>
"""
    answers = ["Story problem: " + answer_lines(word_groups, table), "Battle spells: " + ", ".join(fact_answers)]
    return Page(f"Chapter {chapter.number} guardian battle", body, chapter.main_color, chapter.tint_color, answers)


def ocarina_page(chapter: Chapter, song: Song) -> Page:
    """A song page: the last digit of each answer in the chapter's table picks the ocarina note."""
    table = chapter.table
    products = [table * multiplier for multiplier in range(1, 11)]
    notes = [LAST_DIGIT_NOTES[product % 10] for product in products]
    # The page tells the child the same five notes play twice; make sure that stays true.
    assert notes[:5] == notes[5:], notes
    note_key = "".join(
        f'<div>{svg(50, 50, ocarina_button(25, 25, 46, note))}<br>ends in {digit}</div>'
        for digit, note in LAST_DIGIT_NOTES.items()
    )
    cells = "".join(
        f'<div class="song-cell"><div class="small">note {multiplier}</div>'
        f'<div class="song-fact">{multiplier} × {table} = <span class="box small-box"></span></div>'
        '<div class="note-circle"></div></div>'
        for multiplier in range(1, 11)
    )
    paragraphs = "".join(f"<p>{paragraph}</p>" for paragraph in song.story)
    body = f"""
{banner(song.title, f"The {table}s")}
<div class="story">{paragraphs}</div>
<div class="ocarina-row">{svg(190, 100, ocarina(90, 50, 0.95))}<div class="note-key">{note_key}</div></div>
<h2>Solve each spell. Then draw its note in the circle.</h2>
<div class="song">{cells}</div>
<div class="word">Look at your song! The same 5 notes play <span class="blank"></span> times in a row.</div>
<div class="tip">{svg(80, 80, twinkle(40, 40, 1.2))}<div>Now play the song! Hum one note for each circle,
or clap it. {song.ending}</div></div>
"""
    answers = [
        ", ".join(f"{multiplier} × {table} = {product} {note}" for multiplier, (product, note) in enumerate(zip(products, notes), start=1)),
        "The 5 notes play 2 times",
    ]
    return Page(song.title, body, chapter.main_color, chapter.tint_color, answers)


def finale_page() -> Page:
    gems = "".join(rupee(220 + index * 65, 60 - 18 * math.sin(index * math.pi / 4), 46, gem) for index, gem in enumerate(GEMS))
    scene = svg(
        700,
        300,
        scene_finale() + gems + zelda(400, 180, 0.95) + link(290, 185, 0.95) + twinkle(500, 120, 0.8),
    )
    body = f"""
{banner("The Light Returns!", "The End")}
{scene}
<div class="story">
<p>With the very last spell, Ganon's Gloom let out a tiny squeak and puffed away into nothing!</p>
<p>The five Light Gems flew together and shone like a rainbow. Color rushed back into the trees, the lake,
the mountain, the desert and the castle. The tower door clicked open, and <b>Princess Zelda</b> was free!</p>
<p>"Thank you, heroes," said Zelda, smiling. "Your multiplying magic saved Hyrule!"</p>
<p>Twinkle did three happy loops in the air. "Two groups of three loops," she giggled. "That's six!"</p>
</div>
<div class="tip">{svg(80, 80, twinkle(40, 40, 1.2))}<div>Draw yourself in the picture next to Link and Zelda!
Then turn the page for your hero certificate.</div></div>
"""
    return Page("Finale", body, "#3a9d23", "#e8f8de")


def certificate_page() -> Page:
    gems = "".join(rupee(190 + index * 45, 40, 36, gem) for index, gem in enumerate(GEMS))
    body = f"""
<div class="certificate">
  {svg(560, 80, gems)}
  <div class="cert-title">{rainbow_text("Hero of Hyrule")}</div>
  <div class="cert-line">This certificate says that</div>
  <div class="cert-name"><span class="name-line wide"></span></div>
  <div class="cert-line">beat all five guardians, won all five Light Gems,<br>and is now a
  <b>Times-Table Master</b> of the 2s, 3s, 4s, 5s and 10s!</div>
  {svg(300, 200, link(90, 85, 0.85) + zelda(210, 85, 0.85))}
  <div class="cert-date">Date: <span class="name-line"></span></div>
</div>
"""
    return Page("Certificate", body, "#e0a500", "#fff6d6")


def answer_key_page(pages: list[Page]) -> Page:
    entries = ""
    for page_number, page in enumerate(pages, start=1):
        if not page.answers:
            continue
        lines = "".join(f"<li>{answer}</li>" for answer in page.answers)
        entries += f'<div class="key-entry"><b>Page {page_number}: {page.title}</b><ul>{lines}</ul></div>'
    body = f"""
{banner("Answer Key", "For grown-ups")}
<div class="key">{entries}</div>
"""
    return Page("Answer key", body, "#5c677d", "#eef0f4")


# ---------------------------------------------------------------- page parts


def render_document(pages: list[Page]) -> str:
    sections = "".join(
        f"""<section class="page" style="--main:{page.main_color};--tint:{page.tint_color}">
<div class="frame">{page.body}<div class="footer">{heart_inline()} {page_number}</div></div></section>"""
        for page_number, page in enumerate(pages, start=1)
    )
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Times-Table Quest</title>
<style>{STYLE}</style></head><body>
<svg width="0" height="0" style="position:absolute"><defs>
<radialGradient id="glow"><stop offset="0" stop-color="#fffbe0"/><stop offset=".5" stop-color="#fff3a0" stop-opacity=".8"/>
<stop offset="1" stop-color="#fff3a0" stop-opacity="0"/></radialGradient>
<linearGradient id="dusk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2e2060"/><stop offset="1" stop-color="#8a6cc0"/></linearGradient>
</defs></svg>
{sections}</body></html>"""


def banner(title: str, tag: str) -> str:
    return f'<div class="banner"><span>{title}</span><span class="tag">{tag}</span></div>'


def rainbow_text(text: str) -> str:
    colors = ["#e63946", "#f4a261", "#e0a500", "#3a9d23", "#2a8bd8", "#7b4fc4"]
    letters = []
    for index, letter in enumerate(text.replace(" ", "")):
        letters.append(f'<span style="color:{colors[index % len(colors)]}">{letter}</span>')
    # Put the spaces back between the colored letters.
    words, position = [], 0
    for word in text.split(" "):
        words.append("".join(letters[position : position + len(word)]))
        position += len(word)
    return " ".join(words)


def fill_lines() -> str:
    blank = '<span class="blank"></span>'
    return (
        f'<div class="fill">{blank} groups of {blank} = {blank}</div>'
        f'<div class="fill">{blank} × {blank} = {blank}</div>'
    )


def answer_lines(groups: int, per_group: int) -> str:
    return f"{groups} groups of {per_group} = {groups * per_group}, {groups} × {per_group} = {groups * per_group}"


def facts_grid(table: int, generator: random.Random, count: int, chapter: Chapter) -> tuple[str, list[str]]:
    """Return the HTML for `count` multiplication facts of one table, and their answers as "a × b = c"."""
    multipliers = generator.sample(range(1, 11), count)
    cells = ""
    answers = []
    for multiplier in multipliers:
        # Show the table on either side, so both orders feel familiar.
        left, right = (multiplier, table) if generator.random() < 0.5 else (table, multiplier)
        cells += f'<div class="fact">{left} × {right} = <span class="box"></span></div>'
        answers.append(f"{left} × {right} = {left * right}")
    return f'<div class="facts" style="--main:{chapter.main_color}">{cells}</div>', answers


def skip_count_stones(table: int, chapter: Chapter, generator: random.Random) -> tuple[str, list[int]]:
    """Return ten stepping stones counting by `table`, four left blank, and the blanks' answers in order."""
    blanks = sorted(generator.sample(range(2, 10), 4))
    stones = ""
    for index in range(10):
        x = 36 + index * 64
        y = 50 + 14 * math.sin(index * 1.1)
        stones += f'<ellipse cx="{x}" cy="{y}" rx="30" ry="24" fill="#cfd4dc" stroke="#7d8594" stroke-width="4"/>'
        value = table * (index + 1)
        if index in blanks:
            stones += f'<rect x="{x - 21}" y="{y - 15}" width="42" height="30" rx="6" fill="#fff" stroke="{INK}" stroke-width="2"/>'
        else:
            stones += f'<text x="{x}" y="{y + 9}" class="stone">{value}</text>'
    return svg(CONTENT_WIDTH + 10, 100, stones), [table * (index + 1) for index in blanks]


def groups_picture(groups: int, per_group: int, item: ItemDrawer, color: str) -> str:
    """Draw `groups` dashed boxes, each holding `per_group` items, wrapping onto more rows if needed."""
    cell = 28
    columns = min(per_group, 5)
    item_rows = math.ceil(per_group / 5)
    box_width = columns * cell + 16
    box_height = item_rows * cell + 16
    gap = 14
    boxes_per_row = min(groups, (CONTENT_WIDTH + gap) // (box_width + gap))
    box_rows = math.ceil(groups / boxes_per_row)
    width = boxes_per_row * (box_width + gap) - gap + 8
    height = box_rows * (box_height + gap) - gap + 8
    parts = ""
    for group in range(groups):
        box_x = 4 + (group % boxes_per_row) * (box_width + gap)
        box_y = 4 + (group // boxes_per_row) * (box_height + gap)
        parts += (
            f'<rect x="{box_x}" y="{box_y}" width="{box_width}" height="{box_height}" rx="12" '
            f'fill="#fff" stroke="{color}" stroke-width="3" stroke-dasharray="8 5"/>'
        )
        for index in range(per_group):
            item_x = box_x + 8 + cell / 2 + (index % 5) * cell
            item_y = box_y + 8 + cell / 2 + (index // 5) * cell
            parts += item(item_x, item_y, cell - 4)
    return svg(width, height, parts)


def svg(width: float, height: float, content: str) -> str:
    return f'<svg class="art" width="{width}" height="{height}" viewBox="0 0 {width} {height}" xmlns="http://www.w3.org/2000/svg">{content}</svg>'


def place(x: float, y: float, scale: float, content: str) -> str:
    return f'<g transform="translate({x:.1f} {y:.1f}) scale({scale:.3f})">{content}</g>'


# ---------------------------------------------------------------- items (drawn in a 100-wide box)


def heart(x: float, y: float, size: float) -> str:
    return place(
        x,
        y,
        size / 100,
        '<path d="M0 38 C-52 4 -44 -44 0 -18 C44 -44 52 4 0 38Z" fill="#ef3e4a" stroke="#9b1c27" stroke-width="6"/>'
        '<ellipse cx="-20" cy="-14" rx="9" ry="6" fill="#fff" opacity=".6" transform="rotate(-30 -20 -14)"/>',
    )


def star(x: float, y: float, size: float) -> str:
    """An empty five-pointed star to color in."""
    points = []
    for index in range(10):
        radius = 48 if index % 2 == 0 else 20
        angle = math.radians(-90 + index * 36)
        points.append(f"{radius * math.cos(angle):.1f},{radius * math.sin(angle):.1f}")
    return place(x, y, size / 100, f'<polygon points="{" ".join(points)}" fill="#fff" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>')


def ocarina(x: float, y: float, scale: float) -> str:
    return place(
        x,
        y,
        scale,
        '<path d="M-80 0 Q -80 -42 0 -42 Q 62 -42 72 -8 L 98 -12 L 98 8 L 70 10 Q 56 42 0 42 Q -80 42 -80 0 Z" '
        'fill="#3a8ee6" stroke="#174f8f" stroke-width="5" stroke-linejoin="round"/>'
        '<ellipse cx="-30" cy="-22" rx="26" ry="8" fill="#b5dbff" opacity=".7"/>'
        + "".join(f'<circle cx="{hole_x}" cy="{hole_y}" r="6" fill="#174f8f"/>' for hole_x, hole_y in ((-44, 4), (-20, -6), (4, -8), (28, -2), (-8, 20))),
    )


def ocarina_button(x: float, y: float, size: float, note: str) -> str:
    """One ocarina button: a blue A, or a yellow button with an arrow pointing the note's way."""
    if note == "A":
        content = (
            '<circle r="44" fill="#2a8bd8" stroke="#174f8f" stroke-width="6"/>'
            '<text y="18" text-anchor="middle" font-size="52" font-weight="bold" fill="#fff" font-family="Arial">A</text>'
        )
    else:
        content = (
            '<circle r="44" fill="#f2c014" stroke="#8f6f00" stroke-width="6"/>'
            f'<polygon points="0,-26 -22,14 22,14" fill="#5c4300" transform="rotate({ARROW_ROTATIONS[note]})"/>'
        )
    return place(x, y, size / 100, content)


def heart_outline(x: float, y: float, size: float) -> str:
    return place(
        x,
        y,
        size / 100,
        f'<path d="M0 38 C-52 4 -44 -44 0 -18 C44 -44 52 4 0 38Z" fill="#fff" stroke="{INK}" stroke-width="6"/>',
    )


def heart_inline() -> str:
    return svg(16, 16, heart(8, 8, 16))


def rupee(x: float, y: float, size: float, gem: Gem) -> str:
    return place(
        x,
        y,
        size / 100,
        f'<polygon points="0,-48 24,-26 24,26 0,48 -24,26 -24,-26" fill="{gem.fill}" stroke="{gem.dark}" '
        'stroke-width="6" stroke-linejoin="round"/>'
        f'<polygon points="0,-30 11,-19 11,19 0,30 -11,19 -11,-19" fill="{gem.light}" opacity=".85"/>',
    )


def rupee_green(x: float, y: float, size: float) -> str:
    return rupee(x, y, size, GEMS[0])


def rupee_blue(x: float, y: float, size: float) -> str:
    return rupee(x, y, size, GEMS[1])


def gem_outline(x: float, y: float, size: float) -> str:
    return place(
        x,
        y,
        size / 100,
        f'<polygon points="0,-48 24,-26 24,26 0,48 -24,26 -24,-26" fill="#fff" stroke="{INK}" '
        'stroke-width="5" stroke-linejoin="round"/>'
        f'<polygon points="0,-30 11,-19 11,19 0,30 -11,19 -11,-19" fill="none" stroke="{INK}" stroke-width="3"/>',
    )


def bomb(x: float, y: float, size: float) -> str:
    return place(
        x,
        y,
        size / 100,
        '<circle cx="0" cy="10" r="34" fill="#2f3e75" stroke="#141c3a" stroke-width="6"/>'
        '<rect x="-10" y="-32" width="20" height="12" rx="3" fill="#8c96b8" stroke="#141c3a" stroke-width="4"/>'
        '<path d="M0 -32 Q 8 -46 20 -42" fill="none" stroke="#7a5230" stroke-width="5"/>'
        '<circle cx="22" cy="-43" r="8" fill="#ffb703"/><circle cx="22" cy="-43" r="3" fill="#fff3b0"/>'
        '<ellipse cx="-13" cy="-2" rx="9" ry="6" fill="#fff" opacity=".45"/>',
    )


def arrow(x: float, y: float, size: float) -> str:
    return place(
        x,
        y,
        size / 100,
        '<g transform="rotate(20)">'
        '<line x1="0" y1="44" x2="0" y2="-28" stroke="#8b5a2b" stroke-width="8" stroke-linecap="round"/>'
        '<polygon points="0,-52 -14,-24 14,-24" fill="#b8c2cc" stroke="#55606b" stroke-width="4" stroke-linejoin="round"/>'
        '<polygon points="-3,20 -16,34 -16,50 -3,36" fill="#e63946"/>'
        '<polygon points="3,20 16,34 16,50 3,36" fill="#e63946"/></g>',
    )


def key(x: float, y: float, size: float) -> str:
    gold, dark = "#f2b90f", "#9c7408"
    return place(
        x,
        y,
        size / 100,
        f'<circle cx="0" cy="-24" r="20" fill="none" stroke="{dark}" stroke-width="16"/>'
        f'<circle cx="0" cy="-24" r="20" fill="none" stroke="{gold}" stroke-width="10"/>'
        f'<rect x="-6" y="-6" width="12" height="54" rx="3" fill="{gold}" stroke="{dark}" stroke-width="3"/>'
        f'<rect x="4" y="24" width="16" height="9" fill="{gold}" stroke="{dark}" stroke-width="3"/>'
        f'<rect x="4" y="38" width="11" height="9" fill="{gold}" stroke="{dark}" stroke-width="3"/>',
    )


# ---------------------------------------------------------------- characters (face centre at 0,0)


def link(x: float, y: float, scale: float) -> str:
    green, dark_green, skin = "#3a9d23", "#1f5e12", "#ffdcb8"
    return place(
        x,
        y,
        scale,
        # Sword held up in the right hand.
        '<line x1="40" y1="52" x2="66" y2="-24" stroke="#cfd8e3" stroke-width="7" stroke-linecap="round"/>'
        '<line x1="30" y1="44" x2="52" y2="54" stroke="#6a4bc4" stroke-width="7" stroke-linecap="round"/>'
        # Boots, tunic, belt and shield.
        '<rect x="-22" y="70" width="16" height="16" rx="4" fill="#7a4a22"/>'
        '<rect x="6" y="70" width="16" height="16" rx="4" fill="#7a4a22"/>'
        f'<path d="M-26 22 L26 22 L34 72 L-34 72 Z" fill="{green}" stroke="{dark_green}" stroke-width="4" stroke-linejoin="round"/>'
        '<rect x="-31" y="42" width="62" height="9" fill="#8b5a2b"/>'
        '<rect x="-6" y="41" width="12" height="11" rx="2" fill="#f2b90f"/>'
        '<path d="M-58 26 L-30 26 L-32 60 Q -44 72 -56 60 Z" fill="#2a5db0" stroke="#163a75" stroke-width="4"/>'
        '<path d="M-44 34 L-38 46 L-50 46 Z" fill="#f2b90f"/>'
        # Pointed ears, face, hair and the long green cap.
        f'<polygon points="-26,-6 -50,-18 -27,6" fill="{skin}" stroke="#c99a6b" stroke-width="3"/>'
        f'<polygon points="26,-6 50,-18 27,6" fill="{skin}" stroke="#c99a6b" stroke-width="3"/>'
        f'<circle cx="0" cy="0" r="28" fill="{skin}" stroke="#c99a6b" stroke-width="3"/>'
        '<path d="M-29 -10 Q -18 4 -6 -8 Q 0 2 8 -8 Q 18 4 29 -10 L 26 -18 L -26 -18 Z" fill="#f4c430"/>'
        f'<path d="M-31 -12 Q -28 -46 0 -42 Q 30 -42 74 -4 Q 44 -22 30 -12 Z" fill="{green}" stroke="{dark_green}" '
        'stroke-width="4" stroke-linejoin="round"/>'
        + face(),
    )


def zelda(x: float, y: float, scale: float) -> str:
    skin, hair = "#ffdcb8", "#f4c430"
    return place(
        x,
        y,
        scale,
        f'<path d="M-32 -6 Q -40 40 -30 50 L 30 50 Q 40 40 32 -6 Z" fill="{hair}" stroke="#c99a1d" stroke-width="3"/>'
        '<path d="M-22 22 L22 22 L46 86 L-46 86 Z" fill="#f7a8c8" stroke="#c2588a" stroke-width="4" stroke-linejoin="round"/>'
        '<path d="M-8 30 L8 30 L14 86 L-14 86 Z" fill="#ffffff" opacity=".8"/>'
        '<rect x="-22" y="40" width="44" height="7" fill="#f2b90f"/>'
        f'<circle cx="0" cy="0" r="28" fill="{skin}" stroke="#c99a6b" stroke-width="3"/>'
        f'<path d="M-30 0 Q -30 -34 0 -32 Q 30 -34 30 0 Q 20 -20 0 -18 Q -20 -20 -30 0 Z" fill="{hair}" stroke="#c99a1d" stroke-width="3"/>'
        '<polygon points="-18,-28 -12,-44 -4,-32 0,-48 4,-32 12,-44 18,-28" fill="#f2b90f" stroke="#9c7408" stroke-width="3" stroke-linejoin="round"/>'
        '<circle cx="0" cy="-36" r="3" fill="#2a8bd8"/>'
        + face(),
    )


def face() -> str:
    return (
        '<ellipse cx="-10" cy="2" rx="4.5" ry="6.5" fill="#1d3557"/><ellipse cx="10" cy="2" rx="4.5" ry="6.5" fill="#1d3557"/>'
        '<circle cx="-8.5" cy="0" r="1.8" fill="#fff"/><circle cx="11.5" cy="0" r="1.8" fill="#fff"/>'
        '<circle cx="-17" cy="11" r="5" fill="#ff9aa2" opacity=".7"/><circle cx="17" cy="11" r="5" fill="#ff9aa2" opacity=".7"/>'
        '<path d="M-8 13 Q 0 21 8 13" fill="none" stroke="#8a3b2e" stroke-width="3" stroke-linecap="round"/>'
    )


def twinkle(x: float, y: float, scale: float) -> str:
    return place(
        x,
        y,
        scale,
        '<circle cx="0" cy="0" r="30" fill="url(#glow)"/>'
        '<ellipse cx="-16" cy="-10" rx="15" ry="9" transform="rotate(-30 -16 -10)" fill="#d6f3ff" stroke="#7fc4e6" stroke-width="2"/>'
        '<ellipse cx="16" cy="-10" rx="15" ry="9" transform="rotate(30 16 -10)" fill="#d6f3ff" stroke="#7fc4e6" stroke-width="2"/>'
        '<circle cx="0" cy="0" r="11" fill="#fffbe0" stroke="#f4c430" stroke-width="2"/>'
        '<circle cx="-4" cy="-1" r="1.8" fill="#1d3557"/><circle cx="4" cy="-1" r="1.8" fill="#1d3557"/>'
        '<path d="M-3 4 Q 0 7 3 4" fill="none" stroke="#1d3557" stroke-width="1.5" stroke-linecap="round"/>',
    )


# ---------------------------------------------------------------- guardians (drawn in a 200-wide box)


def thornback(x: float, y: float, scale: float) -> str:
    thorns = ""
    for angle in range(0, 360, 30):
        points = []
        for offset, radius in ((-9, 62), (0, 94), (9, 62)):
            radians = math.radians(angle + offset)
            points.append(f"{radius * math.cos(radians):.1f},{radius * math.sin(radians):.1f}")
        thorns += f'<polygon points="{" ".join(points)}" fill="#2d6a1f"/>'
    return place(
        x,
        y,
        scale,
        thorns
        + '<circle r="70" fill="#4c9a2a" stroke="#2d6a1f" stroke-width="6"/>'
        '<ellipse cx="-38" cy="34" rx="12" ry="7" fill="#7cc35a"/><ellipse cx="40" cy="-44" rx="10" ry="6" fill="#7cc35a"/>'
        + angry_eyes("#1d3b10")
        + '<path d="M-32 22 Q 0 50 32 22 Z" fill="#3b1d1d"/>'
        '<polygon points="-22,25 -16,34 -10,27" fill="#fff"/><polygon points="10,27 16,34 22,25" fill="#fff"/>',
    )


def big_octo(x: float, y: float, scale: float) -> str:
    tentacles = ""
    for index in range(6):
        start = -55 + index * 22
        bend = -18 if index % 2 == 0 else 18
        tentacles += (
            f'<path d="M{start} 10 q {bend} 40 0 82" fill="none" stroke="#7b3fc4" stroke-width="20" stroke-linecap="round"/>'
        )
    return place(
        x,
        y,
        scale,
        tentacles
        + '<ellipse cx="0" cy="-18" rx="64" ry="60" fill="#9b5de5" stroke="#5a2a91" stroke-width="6"/>'
        '<circle cx="-36" cy="-54" r="8" fill="#c39bf2"/><circle cx="34" cy="-58" r="10" fill="#c39bf2"/>'
        '<circle cx="46" cy="-30" r="6" fill="#c39bf2"/>'
        + place(0, -16, 1, angry_eyes("#3d1a66"))
        + '<ellipse cx="0" cy="22" rx="12" ry="9" fill="#5a2a91"/>',
    )


def rumbletop(x: float, y: float, scale: float) -> str:
    return place(
        x,
        y,
        scale,
        '<circle cx="-82" cy="30" r="24" fill="#7b818c" stroke="#4f545c" stroke-width="5"/>'
        '<circle cx="82" cy="30" r="24" fill="#7b818c" stroke="#4f545c" stroke-width="5"/>'
        '<polygon points="-70,84 -80,-10 -50,-72 20,-86 74,-44 80,58 40,86" fill="#8d939e" stroke="#4f545c" '
        'stroke-width="6" stroke-linejoin="round"/>'
        '<path d="M-50 -72 Q -10 -96 20 -86 Q 0 -70 -50 -60 Z" fill="#6bab4a"/>'
        '<path d="M50 20 L62 40 L54 60" fill="none" stroke="#4f545c" stroke-width="4"/>'
        '<path d="M-56 10 L-44 30" fill="none" stroke="#4f545c" stroke-width="4"/>'
        '<rect x="-48" y="-44" width="34" height="10" rx="3" fill="#4f545c" transform="rotate(15 -31 -39)"/>'
        '<rect x="14" y="-44" width="34" height="10" rx="3" fill="#4f545c" transform="rotate(-15 31 -39)"/>'
        '<ellipse cx="-28" cy="-18" rx="14" ry="9" fill="#ff9f1c"/><ellipse cx="28" cy="-18" rx="14" ry="9" fill="#ff9f1c"/>'
        '<ellipse cx="-28" cy="-18" rx="5" ry="4" fill="#fff3b0"/><ellipse cx="28" cy="-18" rx="5" ry="4" fill="#fff3b0"/>'
        '<rect x="-30" y="22" width="60" height="18" rx="6" fill="#4f545c"/>'
        '<line x1="-10" y1="22" x2="-10" y2="40" stroke="#8d939e" stroke-width="3"/>'
        '<line x1="10" y1="22" x2="10" y2="40" stroke="#8d939e" stroke-width="3"/>',
    )


def dune_snapper(x: float, y: float, scale: float) -> str:
    return place(
        x,
        y,
        scale,
        '<ellipse cx="0" cy="82" rx="96" ry="18" fill="#f2c46d" stroke="#c9922f" stroke-width="4"/>'
        '<circle cx="-42" cy="62" r="28" fill="#d9a441" stroke="#8a5a14" stroke-width="5"/>'
        '<circle cx="-14" cy="34" r="32" fill="#e0b050" stroke="#8a5a14" stroke-width="5"/>'
        '<circle cx="18" cy="-18" r="56" fill="#d9a441" stroke="#8a5a14" stroke-width="6"/>'
        '<path d="M-26 4 Q 18 62 62 4 Z" fill="#5c1f1f" stroke="#8a5a14" stroke-width="4"/>'
        '<polygon points="-16,6 -8,20 0,6" fill="#fff"/><polygon points="8,6 16,22 24,6" fill="#fff"/>'
        '<polygon points="32,6 40,20 48,6" fill="#fff"/>'
        '<line x1="-4" y1="-54" x2="-14" y2="-82" stroke="#8a5a14" stroke-width="5"/>'
        '<line x1="40" y1="-54" x2="50" y2="-82" stroke="#8a5a14" stroke-width="5"/>'
        '<circle cx="-14" cy="-84" r="12" fill="#fff" stroke="#8a5a14" stroke-width="3"/><circle cx="-12" cy="-82" r="5" fill="#222"/>'
        '<circle cx="50" cy="-84" r="12" fill="#fff" stroke="#8a5a14" stroke-width="3"/><circle cx="48" cy="-82" r="5" fill="#222"/>',
    )


def gloom(x: float, y: float, scale: float) -> str:
    puffs = [(-50, 0, 45), (0, -25, 55), (50, 0, 45), (-25, 30, 40), (25, 30, 40)]
    outline = "".join(f'<circle cx="{cx}" cy="{cy}" r="{radius}" fill="#22113a" stroke="#22113a" stroke-width="12"/>' for cx, cy, radius in puffs)
    fill = "".join(f'<circle cx="{cx}" cy="{cy}" r="{radius}" fill="#4a2c6e"/>' for cx, cy, radius in puffs)
    return place(
        x,
        y,
        scale,
        '<polygon points="-40,-52 -60,-100 -18,-66" fill="#8c2232"/><polygon points="40,-52 60,-100 18,-66" fill="#8c2232"/>'
        + outline
        + fill
        + '<ellipse cx="-26" cy="-8" rx="17" ry="10" transform="rotate(20 -26 -8)" fill="#ffd60a"/>'
        '<ellipse cx="26" cy="-8" rx="17" ry="10" transform="rotate(-20 26 -8)" fill="#ffd60a"/>'
        '<ellipse cx="-26" cy="-8" rx="3" ry="8" fill="#22113a"/><ellipse cx="26" cy="-8" rx="3" ry="8" fill="#22113a"/>'
        '<path d="M-30 22 Q 0 42 30 22" fill="none" stroke="#ffd60a" stroke-width="5" stroke-linecap="round"/>'
        '<polygon points="-18,27 -13,40 -8,31" fill="#fff"/><polygon points="8,31 13,40 18,27" fill="#fff"/>',
    )


def angry_eyes(brow_color: str) -> str:
    return (
        '<circle cx="-25" cy="-10" r="16" fill="#fff"/><circle cx="25" cy="-10" r="16" fill="#fff"/>'
        '<circle cx="-21" cy="-6" r="7" fill="#222"/><circle cx="21" cy="-6" r="7" fill="#222"/>'
        f'<line x1="-44" y1="-34" x2="-12" y2="-24" stroke="{brow_color}" stroke-width="8" stroke-linecap="round"/>'
        f'<line x1="44" y1="-34" x2="12" y2="-24" stroke="{brow_color}" stroke-width="8" stroke-linecap="round"/>'
    )


# ---------------------------------------------------------------- scenes (700 x 260)


def tree(x: float, ground: float) -> str:
    return (
        f'<rect x="{x - 9}" y="{ground - 70}" width="18" height="70" fill="#8b5a2b"/>'
        f'<circle cx="{x - 26}" cy="{ground - 74}" r="30" fill="#3f9a45"/>'
        f'<circle cx="{x + 26}" cy="{ground - 74}" r="30" fill="#3f9a45"/>'
        f'<circle cx="{x}" cy="{ground - 104}" r="40" fill="#4fb356"/>'
    )


def scene_woods(link_x: float = 330, fairy_x: float = 420) -> str:
    return (
        '<rect width="700" height="260" fill="#d4f1ff"/><circle cx="620" cy="50" r="32" fill="#ffe066"/>'
        '<path d="M0 190 Q 175 130 350 180 T 700 170 V 260 H 0 Z" fill="#a7dd7a"/>'
        '<path d="M0 225 Q 200 195 420 222 T 700 215 V 260 H 0 Z" fill="#7cc35a"/>'
        + "".join(tree(x, 215) for x in (60, 150, 560, 650))
        + "".join(f'<line x1="{x}" y1="236" x2="{x}" y2="214" stroke="#2d6a1f" stroke-width="4"/>' + heart(x - 7, 206, 16) + heart(x + 7, 206, 16) for x in (230, 470, 520))
        + link(link_x, 160, 0.95)
        + twinkle(fairy_x, 90, 0.9)
    )


def scene_lake() -> str:
    waves = "".join(f'<path d="M{x} {y} q 15 -10 30 0 t 30 0" fill="none" stroke="#9ed2f5" stroke-width="4"/>' for x, y in ((40, 190), (420, 175), (580, 230), (150, 240)))
    chest = (
        '<rect x="530" y="170" width="70" height="44" rx="6" fill="#a0612b" stroke="#5e3410" stroke-width="4"/>'
        '<rect x="530" y="184" width="70" height="8" fill="#f2b90f"/><rect x="558" y="184" width="14" height="18" fill="#f2b90f"/>'
    )
    return (
        '<rect width="700" height="260" fill="#cde9ff"/>'
        '<path d="M0 150 Q 120 90 260 140 Q 400 80 520 135 Q 620 100 700 140 V 160 H 0 Z" fill="#9fd5a0"/>'
        '<rect y="150" width="700" height="110" fill="#3f9be0"/>'
        + waves
        + '<ellipse cx="110" cy="210" rx="30" ry="9" fill="#5cb85c"/><ellipse cx="460" cy="240" rx="26" ry="8" fill="#5cb85c"/>'
        + chest
        + rupee_blue(565, 150, 30)
        + '<rect x="250" y="232" width="150" height="16" rx="5" fill="#a0612b" stroke="#5e3410" stroke-width="3"/>'
        + link(325, 150, 0.9)
        + twinkle(420, 80, 0.9)
        + big_octo(640, 236, 0.3)
    )


def scene_mountain() -> str:
    return (
        '<rect width="700" height="260" fill="#e3efff"/>'
        '<polygon points="-20,260 140,60 300,260" fill="#8d939e"/><polygon points="140,60 110,98 128,92 140,104 156,90 170,98" fill="#fff"/>'
        '<polygon points="220,260 430,20 640,260" fill="#a0a6b1"/><polygon points="430,20 394,62 414,56 430,70 448,54 466,62" fill="#fff"/>'
        '<polygon points="500,260 640,90 780,260" fill="#8d939e"/><polygon points="640,90 616,120 640,112 662,120" fill="#fff"/>'
        '<rect y="225" width="700" height="35" fill="#b59f7b"/>'
        '<circle cx="90" cy="226" r="20" fill="#7b818c"/><circle cx="600" cy="228" r="26" fill="#7b818c"/>'
        + bomb(520, 220, 34) + bomb(548, 226, 30)
        + link(320, 160, 0.95)
        + twinkle(410, 90, 0.9)
    )


def scene_desert() -> str:
    def cactus(x: float) -> str:
        return (
            f'<rect x="{x - 12}" y="150" width="24" height="80" rx="12" fill="#5aa55a"/>'
            f'<path d="M{x - 12} 190 h -16 v -24" fill="none" stroke="#5aa55a" stroke-width="14" stroke-linecap="round"/>'
            f'<path d="M{x + 12} 180 h 16 v -22" fill="none" stroke="#5aa55a" stroke-width="14" stroke-linecap="round"/>'
        )

    return (
        '<rect width="700" height="260" fill="#ffe8b8"/><circle cx="590" cy="70" r="48" fill="#ffcc33"/>'
        '<path d="M0 200 Q 160 140 330 190 Q 500 150 700 185 V 260 H 0 Z" fill="#f6c667"/>'
        '<path d="M0 240 Q 220 205 460 235 Q 600 220 700 230 V 260 H 0 Z" fill="#eab04c"/>'
        + cactus(90)
        + cactus(620)
        + arrow(500, 222, 34) + arrow(522, 222, 34) + arrow(544, 222, 34)
        + link(320, 160, 0.95)
        + twinkle(410, 90, 0.9)
    )


def castle_icon(x: float, y: float, scale: float) -> str:
    return place(
        x,
        y,
        scale,
        '<rect x="-80" y="0" width="160" height="100" fill="#6b4fa0" stroke="#3d2a66" stroke-width="5"/>'
        '<rect x="-100" y="-30" width="40" height="130" fill="#7b5fb0" stroke="#3d2a66" stroke-width="5"/>'
        '<rect x="60" y="-30" width="40" height="130" fill="#7b5fb0" stroke="#3d2a66" stroke-width="5"/>'
        '<polygon points="-106,-30 -80,-72 -54,-30" fill="#e63946"/><polygon points="54,-30 80,-72 106,-30" fill="#e63946"/>'
        '<rect x="-20" y="-50" width="40" height="150" fill="#7b5fb0" stroke="#3d2a66" stroke-width="5"/>'
        '<polygon points="-26,-50 0,-100 26,-50" fill="#e63946"/>'
        '<path d="M-18 100 V 66 Q 0 46 18 66 V 100 Z" fill="#3d2a66"/>'
        '<rect x="-8" y="-30" width="16" height="22" rx="8" fill="#ffd166"/>',
    )


def scene_castle() -> str:
    stars = "".join(f'<circle cx="{x}" cy="{y}" r="2.5" fill="#fff"/>' for x, y in ((40, 30), (120, 70), (200, 25), (300, 60), (380, 20), (460, 50), (660, 30), (690, 110)))
    return (
        '<rect width="700" height="260" fill="url(#dusk)"/>'
        + stars
        + '<rect y="225" width="700" height="35" fill="#3e5a3e"/>'
        + castle_icon(560, 140, 0.85)
    )


def scene_castle_chapter() -> str:
    return scene_castle() + key(430, 214, 34) + key(452, 214, 34) + gloom(640, 50, 0.3) + link(260, 160, 0.95) + twinkle(350, 90, 0.9)


def scene_finale() -> str:
    arcs = "".join(
        f'<path d="M60 300 A 290 230 0 0 1 640 300" fill="none" stroke="{color}" stroke-width="16" transform="translate(0 {index * 16})"/>'
        for index, color in enumerate(["#e63946", "#f4a261", "#ffd166", "#7cc35a", "#2a8bd8", "#9b5de5"])
    )
    return (
        '<rect width="700" height="300" fill="#d4f1ff"/>'
        + arcs
        + '<path d="M0 250 Q 200 215 420 245 T 700 240 V 300 H 0 Z" fill="#7cc35a"/>'
        + castle_icon(610, 185, 0.6)
        + tree(70, 260)
    )


# ---------------------------------------------------------------- data

# Which ocarina button each last digit plays. The even tables only end in these digits.
LAST_DIGIT_NOTES = {0: "A", 2: "▲", 4: "◀", 6: "▶", 8: "▼"}
ARROW_ROTATIONS = {"▲": 0, "▶": 90, "▼": 180, "◀": 270}

GEMS = [
    Gem("Green", "#37c45a", "#17702e", "#a6f0b8"),
    Gem("Blue", "#3a8ee6", "#174f8f", "#b5dbff"),
    Gem("Red", "#e63946", "#8d1b25", "#ffb3ba"),
    Gem("Yellow", "#f2c014", "#8f6f00", "#fff1a8"),
    Gem("Purple", "#9b5de5", "#4b2385", "#dcc6fa"),
]

CHAPTERS = [
    Chapter(
        number=1,
        table=2,
        place="Whispering Woods",
        main_color="#3a9d23",
        tint_color="#e8f8de",
        scene=scene_woods,
        item=heart,
        item_plural="hearts",
        gem=GEMS[0],
        boss_name="Thornback",
        boss=thornback,
        story=[
            "Link's quest begins in the <b>Whispering Woods</b>. Here, magic heart flowers grow, and every "
            "flower always has <b>2 hearts</b>. Link needs hearts to stay strong!",
            "But a prickly guardian named <b>Thornback</b> is hiding the first Light Gem, the <b>Green Gem</b>.",
        ],
        tip='"Count by 2s: 2, 4, 6. So <b>3 flowers with 2 hearts</b> is <b>3 × 2 = 6</b>!"',
        tip_groups=3,
        practice_word_problem="Link picks <b>4</b> heart flowers. Each flower has <b>2</b> hearts. How many hearts does Link have?",
        practice_word_groups=4,
        boss_word_problem="Thornback hides <b>5</b> heart flowers behind his thorns. Each flower has <b>2</b> hearts. How many hearts are hiding?",
        boss_word_groups=5,
        song=Song(
            title="The Forest Path Song",
            story=[
                "Deep in the woods, the path ends at a wall of tangled vines. A little tree spirit named "
                "<b>Mossy</b> peeks out of a stump. \"Play me a song,\" she yawns, \"and the vines will let you pass!\"",
                "Twinkle hands Link a little blue <b>ocarina</b>. \"The song is hidden in the 2s,\" she says. "
                "\"Look at the <b>last digit</b> of each answer. It tells you which button to play!\"",
            ],
            ending="When you finish, Mossy claps her leafy hands and the vines curl away...",
        ),
    ),
    Chapter(
        number=2,
        table=5,
        place="Shimmer Lake",
        main_color="#2a8bd8",
        tint_color="#e1f1fd",
        scene=scene_lake,
        item=rupee_blue,
        item_plural="rupees",
        gem=GEMS[1],
        boss_name="Big Octo",
        boss=big_octo,
        story=[
            "Next, Link sails his raft across <b>Shimmer Lake</b>. Treasure chests bob on the water, and each "
            "chest holds <b>5 shiny rupees</b>.",
            "Deep below the waves lives <b>Big Octo</b>, who is sitting on the <b>Blue Gem</b>!",
        ],
        tip='"Count by 5s, like the fingers on one hand: 5, 10, 15, 20. So <b>4 chests of 5 rupees</b> is <b>4 × 5 = 20</b>!"',
        tip_groups=4,
        practice_word_problem="Link opens <b>3</b> chests. Each chest has <b>5</b> rupees. How many rupees does he find?",
        practice_word_groups=3,
        boss_word_problem="Big Octo guards <b>6</b> chests in his cave. Each chest has <b>5</b> rupees. How many rupees is that?",
        boss_word_groups=6,
    ),
    Chapter(
        number=3,
        table=10,
        place="Rumble Mountain",
        main_color="#d9534f",
        tint_color="#fde6e5",
        scene=scene_mountain,
        item=bomb,
        item_plural="bombs",
        gem=GEMS[2],
        boss_name="Rumbletop",
        boss=rumbletop,
        story=[
            "Up, up, up climbs Link, to the top of <b>Rumble Mountain</b>. The rock folk here grow bomb flowers "
            "in bags of <b>10</b>, and Link needs bombs to blast the boulders out of his way.",
            "But <b>Rumbletop</b> the Stone Giant is blocking the path to the <b>Red Gem</b>!",
        ],
        tip='"10s are easy: 10, 20, 30. <b>3 bags of 10</b> is 3 tens, and 3 tens make 30. So <b>3 × 10 = 30</b>!"',
        tip_groups=3,
        practice_word_problem="Link buys <b>2</b> bags of bombs. Each bag has <b>10</b> bombs. How many bombs does he have?",
        practice_word_groups=2,
        boss_word_problem="Rumbletop throws down <b>4</b> bags. Each bag has <b>10</b> bombs. How many bombs fall?",
        boss_word_groups=4,
    ),
    Chapter(
        number=4,
        table=3,
        place="Sunscorch Desert",
        main_color="#e0a500",
        tint_color="#fff6d6",
        scene=scene_desert,
        item=arrow,
        item_plural="arrows",
        gem=GEMS[3],
        boss_name="Dune Snapper",
        boss=dune_snapper,
        story=[
            "Link crosses the hot, sandy <b>Sunscorch Desert</b>. The desert archers tie their arrows in bundles "
            "of <b>3</b>.",
            "Hiding under the sand is the <b>Dune Snapper</b>, guarding the <b>Yellow Gem</b>!",
        ],
        tip='"Count by 3s: 3, 6, 9, 12. So <b>4 bundles of 3 arrows</b> is <b>4 × 3 = 12</b>!"',
        tip_groups=4,
        practice_word_problem="Link finds <b>5</b> bundles of arrows. Each bundle has <b>3</b> arrows. How many arrows is that?",
        practice_word_groups=5,
        boss_word_problem="The Dune Snapper buried <b>6</b> bundles. Each bundle has <b>3</b> arrows. How many arrows are buried?",
        boss_word_groups=6,
    ),
    Chapter(
        number=5,
        table=4,
        place="Hyrule Castle",
        main_color="#7b4fc4",
        tint_color="#efe8fb",
        scene=scene_castle_chapter,
        item=key,
        item_plural="keys",
        gem=GEMS[4],
        boss_name="Ganon's Gloom",
        boss=gloom,
        story=[
            "At last, <b>Hyrule Castle</b>! All its doors are locked, and every key ring holds <b>4 keys</b>.",
            "At the top of the tallest tower, <b>Ganon's Gloom</b> is waiting with the <b>Purple Gem</b>, "
            "and <b>Princess Zelda</b> is waiting to be rescued!",
        ],
        tip='"4s are double 2s! 3 × 2 = 6, and double 6 is 12. So <b>3 × 4 = 12</b>!"',
        tip_groups=3,
        practice_word_problem="Link finds <b>3</b> key rings. Each ring has <b>4</b> keys. How many keys does he have?",
        practice_word_groups=3,
        boss_word_problem="The tower has <b>5</b> locked doors. Each door needs <b>4</b> keys. How many keys does Link need?",
        boss_word_groups=5,
        song=Song(
            title="The Song of Opening",
            story=[
                "Link runs up the winding stairs to the tallest tower. But the door is sealed with a glowing lock! "
                "Words are carved on it: <b>\"Only the right song can open me.\"</b>",
                "Link takes out his ocarina again. \"This song is hidden in the 4s,\" says Twinkle. "
                "\"Remember: the <b>last digit</b> of each answer tells you which button to play!\"",
            ],
            ending="When you finish, the lock clicks and the door creaks open...",
        ),
    ),
]

STYLE = """
@page { size: letter; margin: 0; }
* { box-sizing: border-box; }
body { margin: 0; font-family: "Comic Sans MS", "Segoe Print", cursive; color: #2b2d42;
  -webkit-print-color-adjust: exact; print-color-adjust: exact; background: #888; }
.page { width: 8.5in; height: 11in; padding: 0.4in; background: var(--tint); page-break-after: always;
  overflow: hidden; margin: 0 auto; }
.frame { height: 100%; border: 6px solid var(--main); border-radius: 28px; background: #fff;
  padding: 20px 24px 40px; position: relative; display: flex; flex-direction: column; gap: 12px; align-items: center; }
.frame > * { width: 100%; }
.frame > svg.art { width: auto; max-width: 100%; height: auto; border-radius: 18px; }
.banner { background: var(--main); color: #fff; border-radius: 16px; padding: 8px 18px; font-size: 26px;
  font-weight: bold; display: flex; justify-content: space-between; align-items: center; }
.banner .tag { font-size: 18px; background: rgba(255,255,255,.25); border-radius: 12px; padding: 2px 12px; }
h2 { margin: 4px 0 0; font-size: 22px; color: var(--main); }
.story p { font-size: 19px; line-height: 1.45; margin: 6px 0; }
.story .you { font-weight: bold; color: var(--main); }
.tip { background: #fffbe6; border: 3px dashed #f4c430; border-radius: 18px; padding: 8px 14px;
  display: flex; gap: 12px; align-items: center; font-size: 19px; }
.times { font-size: 26px; color: #e63946; }
.example { display: flex; gap: 22px; align-items: center; justify-content: center; }
.example-text { font-size: 22px; line-height: 1.4; white-space: nowrap; }
.example svg { max-width: 78%; height: auto; }
.chant { display: flex; justify-content: space-between; }
.bubble { width: 56px; height: 56px; border-radius: 50%; background: var(--main); color: #fff; font-size: 22px;
  font-weight: bold; display: flex; align-items: center; justify-content: center; }
.bubble:nth-child(even) { background: var(--tint); color: var(--main); border: 3px solid var(--main); }
.problem { display: flex; flex-direction: column; gap: 6px; align-items: flex-start; }
.word { font-size: 19px; }
.fill { font-size: 22px; }
.blank { display: inline-block; width: 50px; border-bottom: 3px solid #2b2d42; height: 26px; vertical-align: bottom; }
.facts { display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; }
.fact { font-size: 27px; border: 3px solid var(--main); border-radius: 14px; padding: 8px 6px; text-align: center;
  background: var(--tint); white-space: nowrap; }
.box { display: inline-block; width: 62px; height: 42px; border: 3px solid #2b2d42; border-radius: 8px;
  background: #fff; vertical-align: middle; }
.ocarina-row { display: flex; align-items: center; gap: 12px; }
.note-key { display: flex; justify-content: space-around; flex: 1; text-align: center; font-size: 15px; }
.song { display: grid; grid-template-columns: repeat(5, 1fr); gap: 10px; }
.song-cell { text-align: center; border: 3px solid var(--main); border-radius: 14px; padding: 6px 4px; background: var(--tint); }
.song-fact { font-size: 18px; white-space: nowrap; }
.small-box { width: 44px; height: 34px; }
.note-circle { width: 58px; height: 58px; border-radius: 50%; border: 3px dashed #2b2d42; background: #fff; margin: 8px auto 2px; }
.boss-row { display: flex; gap: 20px; align-items: center; }
.boss-text { font-size: 19px; display: flex; flex-direction: column; gap: 6px; }
.small { font-size: 15px; color: #5c677d; }
.win { display: flex; gap: 12px; align-items: center; font-size: 19px; background: var(--tint);
  border-radius: 18px; padding: 6px 14px; margin-top: auto; }
.draw-box { border: 3px solid #f4c430; border-radius: 18px; padding: 10px 14px; font-size: 20px; }
.draw-space { height: 170px; }
.draw-box.grow { flex: 1; display: flex; flex-direction: column; }
.footer { position: absolute; bottom: 8px; left: 0; right: 0; text-align: center; font-size: 15px; width: auto; }
.footer svg { vertical-align: middle; }
.cover-title { text-align: center; margin-top: 10px; }
.cover-small { font-size: 26px; color: #5c677d; }
.cover-big { font-size: 58px; font-weight: bold; line-height: 1.1; -webkit-text-stroke: 1.5px #2b2d42; }
.cover-sub { font-size: 24px; margin-top: 8px; color: #3a9d23; font-weight: bold; }
.owner { font-size: 24px; text-align: center; margin-top: auto; }
.name-line { display: inline-block; width: 300px; border-bottom: 3px solid #2b2d42; height: 30px; }
.name-line.wide { width: 440px; }
.cover-note { font-size: 13px; color: #5c677d; text-align: center; }
.map-label { font: bold 20px "Comic Sans MS", cursive; text-anchor: middle; }
.map-small { font: 16px "Comic Sans MS", cursive; text-anchor: middle; fill: #5c3b1e; }
.stone { font: bold 22px "Comic Sans MS", cursive; text-anchor: middle; fill: #2b2d42; }
.certificate { height: 100%; display: flex; flex-direction: column; align-items: center; justify-content: center;
  gap: 14px; text-align: center; border: 4px double var(--main); border-radius: 22px; }
.cert-title { font-size: 60px; font-weight: bold; -webkit-text-stroke: 1.5px #2b2d42; }
.cert-line { font-size: 22px; line-height: 1.5; }
.cert-date { font-size: 20px; }
.key { columns: 2; column-gap: 26px; font-size: 14px; }
.key-entry { break-inside: avoid; margin-bottom: 8px; }
.key-entry ul { margin: 2px 0 0; padding-left: 16px; }
@media print { body { background: none; } .page { margin: 0; } }
"""


if __name__ == "__main__":
    main()
