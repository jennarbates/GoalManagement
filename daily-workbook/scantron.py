"""Read the workbook's tick boxes from scans or phone photos, like a scantron.

Printing: every box printed for spaced repetition carries a tiny white label
naming its question and grade (srs.box_html()). After a book's PDF is
made, stamp() finds those labels, draws four black corner squares and a column
of code squares in the margins of each page that has boxes, and saves where
every box sits in scan_layout.json. The code squares say which workbook, book
and page a sheet is, so scans can come in any order and any way up.

Reading: read_picture() finds the corner squares, reads the code, and measures
how much of each box is filled in. A box about half dark or more counts as
filled; one with only a little ink in it is asked about instead of guessed.

    py -3.13 scantron.py scans/page1.jpg scans/page2.jpg scans/all-pages.pdf

reads every page, asks about anything it is unsure of, shows what it read, and
on a yes stores the grades with srs.grade_workbook(), exactly as
"python srs.py grade" would.

Needs PyMuPDF and NumPy.
"""
from __future__ import annotations

import json
import sys
from dataclasses import dataclass
from enum import Enum
from pathlib import Path

import numpy
import pymupdf

import srs

HERE = Path(__file__).resolve().parent
LAYOUT_FILE = HERE / "scan_layout.json"

# Where the marks go on a Letter page, in points. The page's frame runs from
# 42 to 570 across, so the gutters either side of it are free on every page.
PAGE_SIZE = (612.0, 792.0)
MARK_SIZE = 16.0
MARK_CENTERS = [(29.0, 32.0), (583.0, 32.0), (583.0, 760.0), (29.0, 760.0)]  # clockwise from top left
CODE_SQUARE = 7.0
CODE_X = 29.0
CODE_FIRST_Y = 70.0
CODE_PITCH = 11.0

# A sheet's code: a start bit (1), the workbook, book and page numbers, a
# CRC-8 of those, and an end bit (0). The fixed ends and the CRC mean a sheet
# read the wrong way up fails to decode rather than decoding as another sheet.
WORKBOOK_BITS = 10
BOOK_BITS = 3
PAGE_BITS = 7
CRC_BITS = 8
CODE_LENGTH = 1 + WORKBOOK_BITS + BOOK_BITS + PAGE_BITS + CRC_BITS + 1

# Reading. Darkness is 0 for paper and 1 for black, measured against the
# paper around each point so shadows across a phone photo do not count.
DETECT_LONG_SIDE = 1000        # the corner squares are looked for in a copy about this many pixels long
PAPER_WINDOW_FRACTION = 1 / 12  # the paper around a point: a square this fraction of the long side
MARK_MIN_SCORE = 0.45          # a corner square is this much darker than the paper around it, at least
INK_DARKNESS = 0.3             # a point darker than this is ink
FILLED_FROM = 0.45             # a box with at least this fraction of ink inside is filled in
EMPTY_BELOW = 0.15             # and one with less than this is empty; in between is unsure
BOX_INSET = 0.22               # leave this fraction of the box on each side out, to miss its printed border
SAMPLES_ACROSS = 6             # a box's inside is sampled on a grid this many points across
SCAN_RENDER_DPI = 200          # pages of a scanned PDF are read at this resolution

class BoxState(Enum):
    FILLED = "filled"
    EMPTY = "empty"
    UNSURE = "unsure"


@dataclass
class Box:
    item: str
    grade: str
    rect: tuple[float, float, float, float]


@dataclass
class SheetCode:
    workbook: int
    book: int
    page: int


@dataclass
class BoxReading:
    item: str
    grade: str
    state: BoxState
    ink: float


@dataclass
class PageReading:
    source: str
    code: SheetCode
    boxes: list[BoxReading]


class UnreadablePage(Exception):
    """The corner squares or the code of a page could not be found or read."""


def stamp(pdf_path: Path, workbook: int, book: int, items: list[str]) -> int:
    """Draw corner squares and code squares on every page of a book's PDF that
    has tick boxes, and save where its boxes are. `items` are the questions the
    workbook printed (srs.printed()). Returns how many pages were stamped."""
    labels = {srs.box_label(item, grade): (item, grade) for item in items for grade in srs.GRADES}
    assert len(labels) == 3 * len(items), "two questions share a box label"
    pages = {}
    document = pymupdf.open(pdf_path)
    for number, page in enumerate(document, 1):
        boxes = _boxes_on(page, labels)
        if not boxes:
            continue
        assert (page.rect.width, page.rect.height) == PAGE_SIZE, f"page {number} is not Letter size"
        _check_margins_clear(page, number)
        for center in MARK_CENTERS:
            page.draw_rect(_square(center, MARK_SIZE), color=None, fill=(0, 0, 0))
        for index, bit in enumerate(encode(SheetCode(workbook, book, number))):
            if bit:
                page.draw_rect(_square(_code_center(index), CODE_SQUARE), color=None, fill=(0, 0, 0))
        pages[str(_code_number(SheetCode(workbook, book, number)))] = {
            "file": pdf_path.name, "boxes": [{"item": b.item, "grade": b.grade, "rect": list(b.rect)} for b in boxes]}
    partial = pdf_path.with_suffix(".pdf.part")
    document.save(partial, garbage=3, deflate=True)
    document.close()
    partial.replace(pdf_path)
    _save_layout(workbook, book, pages)
    return len(pages)


def _boxes_on(page: pymupdf.Page, labels: dict[str, tuple[str, str]]) -> list[Box]:
    """The tick boxes on a page: each label found, with the printed square around it."""
    # A label can run into the word printed next to its box ("sx1a2b3cmmissed"),
    # so labels are picked out of the words, then located on their own.
    found = {match.group(0) for word in page.get_text("words") for match in srs.BOX_LABEL_PATTERN.finditer(word[4])}
    squares = [drawing["rect"] for drawing in page.get_drawings() if 5 < drawing["rect"].width < 15]
    boxes = []
    for text in sorted(found):
        if text not in labels:
            raise ValueError(f"box label {text} belongs to no question this workbook printed")
        for hit in page.search_for(text):
            around = [square for square in squares if (hit.tl + hit.br) / 2 in square]
            if not around:
                raise ValueError(f"no printed square around box label {text}")
            square = min(around, key=lambda rect: rect.width)
            boxes.append(Box(*labels[text], (square.x0, square.y0, square.x1, square.y1)))
    return boxes


def _check_margins_clear(page: pymupdf.Page, number: int) -> None:
    """Raise if anything dark is printed where the marks go: they could not be found then."""
    zones = [_square(center, MARK_SIZE + 6) for center in MARK_CENTERS]
    zones.append(pymupdf.Rect(CODE_X - CODE_SQUARE, CODE_FIRST_Y - CODE_SQUARE,
                              CODE_X + CODE_SQUARE, _code_center(CODE_LENGTH - 1)[1] + CODE_SQUARE))
    for drawing in page.get_drawings():
        colour = drawing.get("fill") or drawing.get("color")
        if colour and sum(colour) / len(colour) < 0.6 and any(drawing["rect"].intersects(zone) for zone in zones):
            raise ValueError(f"page {number}: something dark is printed where the scan marks go")
    for word in page.get_text("words"):
        if any(pymupdf.Rect(word[:4]).intersects(zone) for zone in zones):
            raise ValueError(f"page {number}: text {word[4]!r} is printed where the scan marks go")


def _save_layout(workbook: int, book: int, pages: dict) -> None:
    """Replace this book's pages of this workbook in scan_layout.json."""
    layout = load_layout()
    layout = {code: page for code, page in layout.items()
              if (_decode_number(int(code)).workbook, _decode_number(int(code)).book) != (workbook, book)}
    layout.update(pages)
    LAYOUT_FILE.write_text(json.dumps(dict(sorted(layout.items(), key=lambda entry: int(entry[0]))), indent=1,
                                      ensure_ascii=False) + "\n", encoding="utf-8")


def load_layout() -> dict[str, dict]:
    """scan_layout.json: {code number: {"file", "boxes": [{"item", "grade", "rect"}]}}."""
    if not LAYOUT_FILE.exists():
        return {}
    return json.loads(LAYOUT_FILE.read_text(encoding="utf-8"))


def _square(center: tuple[float, float], size: float) -> pymupdf.Rect:
    x, y = center
    return pymupdf.Rect(x - size / 2, y - size / 2, x + size / 2, y + size / 2)


def _code_center(index: int) -> tuple[float, float]:
    return CODE_X, CODE_FIRST_Y + index * CODE_PITCH


def _code_number(code: SheetCode) -> int:
    assert 0 < code.workbook < 2 ** WORKBOOK_BITS and 0 <= code.book < 2 ** BOOK_BITS and 0 < code.page < 2 ** PAGE_BITS
    return (code.workbook << (BOOK_BITS + PAGE_BITS)) | (code.book << PAGE_BITS) | code.page


def _decode_number(number: int) -> SheetCode:
    return SheetCode(number >> (BOOK_BITS + PAGE_BITS), (number >> PAGE_BITS) & (2 ** BOOK_BITS - 1),
                     number & (2 ** PAGE_BITS - 1))


def _crc8(value: int, bits: int) -> int:
    """CRC-8 (polynomial 0x07) of the low `bits` bits of value, most significant first."""
    crc = 0
    for shift in range(bits - 1, -1, -1):
        crc ^= ((value >> shift) & 1) << 7
        crc = ((crc << 1) ^ 0x07) & 0xFF if crc & 0x80 else (crc << 1) & 0xFF
    return crc


def encode(code: SheetCode) -> list[int]:
    """The code squares of a sheet, top to bottom: 1 is printed black."""
    data_bits = WORKBOOK_BITS + BOOK_BITS + PAGE_BITS
    number = _code_number(code)
    value = (number << CRC_BITS) | _crc8(number, data_bits)
    return [1] + [(value >> shift) & 1 for shift in range(data_bits + CRC_BITS - 1, -1, -1)] + [0]


def decode(bits: list[int]) -> SheetCode | None:
    """The sheet a column of code squares names, or None if it is not a valid code."""
    if len(bits) != CODE_LENGTH or bits[0] != 1 or bits[-1] != 0:
        return None
    value = int("".join(map(str, bits[1:-1])), 2)
    number = value >> CRC_BITS
    if _crc8(number, WORKBOOK_BITS + BOOK_BITS + PAGE_BITS) != value & (2 ** CRC_BITS - 1):
        return None
    code = _decode_number(number)
    return code if code.workbook and code.page else None


class Picture:
    """A grey photo or scan, with how dark each point is against the paper around it."""

    def __init__(self, grey: numpy.ndarray):
        self.grey = grey.astype(numpy.float64) / 255
        height, width = self.grey.shape
        self.factor = max(1, -(-max(height, width) // DETECT_LONG_SIDE))
        rows, columns = height // self.factor, width // self.factor
        small = self.grey[:rows * self.factor, :columns * self.factor]
        self.small = small.reshape(rows, self.factor, columns, self.factor).mean(axis=(1, 3))
        window = max(3, int(max(rows, columns) * PAPER_WINDOW_FRACTION) | 1)
        # The paper's brightness near each point: the average over a window
        # much wider than any mark, so a mark lowers it only a little. The
        # floor only stops a division by zero on a black background.
        self.paper = numpy.maximum(_window_mean(self.small, window), 1e-3)
        self.small_darkness = numpy.clip(1 - self.small / self.paper, 0, 1)

    def darkness(self, points: numpy.ndarray) -> numpy.ndarray:
        """How dark the picture is at each (x, y) point, in full-size pixels."""
        height, width = self.grey.shape
        x = numpy.clip(numpy.rint(points[:, 0]).astype(int), 0, width - 1)
        y = numpy.clip(numpy.rint(points[:, 1]).astype(int), 0, height - 1)
        paper = self.paper[numpy.minimum(y // self.factor, self.paper.shape[0] - 1),
                           numpy.minimum(x // self.factor, self.paper.shape[1] - 1)]
        return numpy.clip(1 - self.grey[y, x] / paper, 0, 1)


def _window_mean(values: numpy.ndarray, window: int) -> numpy.ndarray:
    """The mean of each point's window x window neighbourhood (cut short at the edges)."""
    padded = numpy.pad(values, window // 2, mode="edge")
    summed = numpy.pad(padded.cumsum(0).cumsum(1), ((1, 0), (1, 0)))
    return (summed[window:, window:] - summed[:-window, window:] - summed[window:, :-window]
            + summed[:-window, :-window]) / window ** 2


def _window_sums(values: numpy.ndarray, size: int) -> numpy.ndarray:
    """The sum of every size x size window, indexed by its top-left corner."""
    summed = numpy.pad(values.cumsum(0).cumsum(1), ((1, 0), (1, 0)))
    return summed[size:, size:] - summed[:-size, size:] - summed[size:, :-size] + summed[:-size, :-size]


def _find_corners(picture: Picture) -> numpy.ndarray:
    """The four corner squares, as full-size (x, y) points clockwise from the
    picture's top left. Raises UnreadablePage if four are not found.

    A corner square is a solid dark square with paper all around it. Every
    window size from a small to a large printed page is tried; the squares are
    the strongest such spots nearest the picture's four corners."""
    darkness = picture.small_darkness
    rows, columns = darkness.shape
    long_side = max(rows, columns)
    best = numpy.full(darkness.shape, -1.0)
    sizes = numpy.zeros(darkness.shape, dtype=int)
    size = max(4, long_side // 130)
    while size <= long_side // 28:
        inner = _window_sums(darkness, size)
        outer = _window_sums(darkness, 2 * size)
        half = size // 2
        inner = inner[half:half + outer.shape[0], half:half + outer.shape[1]]
        score = inner / size ** 2 - (outer - inner) / (3 * size ** 2)
        region = best[size:size + score.shape[0], size:size + score.shape[1]]
        better = score > region
        region[better] = score[better]
        sizes[size:size + score.shape[0], size:size + score.shape[1]][better] = size
        size = max(size + 1, int(size * 1.2))
    candidates = []
    while len(candidates) < 60:
        y, x = numpy.unravel_index(numpy.argmax(best), best.shape)
        if best[y, x] < MARK_MIN_SCORE:
            break
        size = sizes[y, x]
        candidates.append((x, y, size))
        best[max(0, y - 2 * size):y + 2 * size, max(0, x - 2 * size):x + 2 * size] = -1
    if len(candidates) < 4:
        raise UnreadablePage(f"found {len(candidates)} of the 4 black corner squares")
    corners = [min(candidates, key=lambda c: c[0] + c[1]), min(candidates, key=lambda c: c[1] - c[0]),
               max(candidates, key=lambda c: c[0] + c[1]), max(candidates, key=lambda c: c[1] - c[0])]
    if len({(c[0], c[1]) for c in corners}) != 4:
        raise UnreadablePage("the black corner squares are not at four separate corners")
    return numpy.array([_centre_of_mark(picture, x, y, size) for x, y, size in corners])


def _centre_of_mark(picture: Picture, x: int, y: int, size: int) -> tuple[float, float]:
    """The middle of the dark square found at (x, y) in the small copy, in full-size pixels."""
    factor = picture.factor
    top, left = max(0, (y - size) * factor), max(0, (x - size) * factor)
    window = picture.grey[top:(y + size) * factor, left:(x + size) * factor]
    dark = window < (window.min() + window.max()) / 2
    rows, columns = numpy.nonzero(dark)
    return left + columns.mean(), top + rows.mean()


def _homography(page_points: numpy.ndarray, picture_points: numpy.ndarray) -> numpy.ndarray:
    """The 3 x 3 projective map taking four page points (in points) to four picture points."""
    equations, targets = [], []
    for (page_x, page_y), (x, y) in zip(page_points, picture_points):
        equations.append([page_x, page_y, 1, 0, 0, 0, -x * page_x, -x * page_y])
        equations.append([0, 0, 0, page_x, page_y, 1, -y * page_x, -y * page_y])
        targets += [x, y]
    return numpy.append(numpy.linalg.solve(numpy.array(equations), numpy.array(targets)), 1).reshape(3, 3)


def _to_picture(homography: numpy.ndarray, page_points: numpy.ndarray) -> numpy.ndarray:
    mapped = numpy.c_[page_points, numpy.ones(len(page_points))] @ homography.T
    return mapped[:, :2] / mapped[:, 2:]


def _ink(picture: Picture, homography: numpy.ndarray, rect: tuple[float, float, float, float],
         inset: float = BOX_INSET) -> float:
    """The fraction of a page rectangle's inside (less its edges) that is ink."""
    x0, y0, x1, y1 = rect
    across = numpy.linspace(x0 + (x1 - x0) * inset, x1 - (x1 - x0) * inset, SAMPLES_ACROSS)
    down = numpy.linspace(y0 + (y1 - y0) * inset, y1 - (y1 - y0) * inset, SAMPLES_ACROSS)
    points = numpy.array([(x, y) for y in down for x in across])
    return float((picture.darkness(_to_picture(homography, points)) > INK_DARKNESS).mean())


def read_picture(grey: numpy.ndarray, source: str, layout: dict[str, dict]) -> PageReading:
    """Read one scanned or photographed sheet. Raises UnreadablePage when its
    marks cannot be found or read, or it is not a sheet in scan_layout.json."""
    picture = Picture(grey)
    corners = _find_corners(picture)
    page_corners = numpy.array(MARK_CENTERS)
    for turn in range(4):
        homography = _homography(page_corners, numpy.roll(corners, -turn, axis=0))
        bits = [int(_ink(picture, homography, tuple(_square(_code_center(index), CODE_SQUARE))) > 0.5)
                for index in range(CODE_LENGTH)]
        code = decode(bits)
        if code:
            break
    else:
        raise UnreadablePage("found the corner squares but could not read the code squares")
    entry = layout.get(str(_code_number(code)))
    if entry is None:
        raise UnreadablePage(f"workbook {code.workbook} book {code.book} page {code.page} has no saved box layout")
    readings = []
    for box in entry["boxes"]:
        ink = _ink(picture, homography, tuple(box["rect"]))
        state = BoxState.FILLED if ink >= FILLED_FROM else BoxState.EMPTY if ink < EMPTY_BELOW else BoxState.UNSURE
        readings.append(BoxReading(box["item"], box["grade"], state, ink))
    return PageReading(source, code, readings)


def load_pictures(path: Path) -> list[tuple[str, numpy.ndarray]]:
    """Every sheet in a scan file, as (name for messages, grey pixels). A PDF
    gives one per page; a JPEG or PNG is one sheet."""
    if path.suffix.lower() == ".pdf":
        with pymupdf.open(path) as document:
            return [(f"{path.name} page {number}", _grey(page.get_pixmap(dpi=SCAN_RENDER_DPI, colorspace=pymupdf.csGRAY)))
                    for number, page in enumerate(document, 1)]
    pixmap = pymupdf.Pixmap(str(path))
    if pixmap.alpha:
        pixmap = pymupdf.Pixmap(pixmap, 0)
    if pixmap.n != 1:
        pixmap = pymupdf.Pixmap(pymupdf.csGRAY, pixmap)
    return [(path.name, _grey(pixmap))]


def _grey(pixmap: pymupdf.Pixmap) -> numpy.ndarray:
    rows = numpy.frombuffer(pixmap.samples, dtype=numpy.uint8).reshape(pixmap.height, pixmap.stride)
    return rows[:, :pixmap.width]


@dataclass
class ItemResult:
    """What the boxes of one question say: a grade, nothing (no box filled), or unsure."""
    workbook: int
    item: str
    grade: str | None
    unsure: bool
    filled: list[str]
    has_good_box: bool


def combine(readings: list[PageReading]) -> list[ItemResult]:
    """One result per question across all sheets read. Exactly one filled box
    is its grade; an unsure box or more than one filled box makes it unsure.
    A word list has no "got it" box, so there nothing filled means got it."""
    boxes: dict[tuple[int, str], dict[str, list[BoxState]]] = {}
    for reading in readings:
        for box in reading.boxes:
            boxes.setdefault((reading.code.workbook, box.item), {}).setdefault(box.grade, []).append(box.state)
    results = []
    for (workbook, item), by_grade in boxes.items():
        states = {grade: _agreed(found) for grade, found in by_grade.items()}
        filled = [grade for grade in srs.GRADES if states.get(grade) == BoxState.FILLED]
        unsure = BoxState.UNSURE in states.values() or len(filled) > 1
        has_good_box = "good" in by_grade
        grade = None if unsure else filled[0] if filled else None if has_good_box else "good"
        results.append(ItemResult(workbook, item, grade, unsure, filled, has_good_box))
    return results


def _agreed(states: list[BoxState]) -> BoxState:
    """One box read from several scans: what they agree on, or unsure."""
    return states[0] if len(set(states)) == 1 else BoxState.UNSURE


def main(paths: list[str]) -> int:
    if not paths:
        print(__doc__)
        return 1
    layout = load_layout()
    readings, failed = [], []
    for path in map(Path, paths):
        for name, grey in load_pictures(path):
            try:
                reading = read_picture(grey, name, layout)
            except UnreadablePage as error:
                failed.append(name)
                print(f"✗ {name}: {error}. Retake it with the whole sheet in view, flat, on a plain background.")
                continue
            print(f"✓ {name}: workbook {reading.code.workbook}, {layout[str(_code_number(reading.code))]['file']} "
                  f"page {reading.code.page}, {len(reading.boxes)} boxes")
            readings.append(reading)
    results = combine(readings)
    for workbook in sorted({result.workbook for result in results}):
        _grade_workbook(workbook, [result for result in results if result.workbook == workbook])
    return 1 if failed else 0


def _grade_workbook(workbook: int, results: list[ItemResult]) -> None:
    """Ask about what was unclear, show what was read, and store it on a yes."""
    questions = {item["id"]: item for item in srs.workbook_items(workbook)}
    grades: dict[str, str] = {}
    print(f"\nWorkbook {workbook}:")
    for result in results:
        question = questions[result.item]
        if result.unsure:
            seen = " and ".join(result.filled) if result.filled else "a light or partial mark"
            key = _ask(f"  {question['label']}: {question['problem'][:60]}\n"
                       f"  I see {seen}. m = missed, h = hard, g = got it, Enter = skip > ")
            if key:
                grades[result.item] = key
        elif result.grade:
            grades[result.item] = result.grade
    for group in sorted({questions[result.item]["group"] for result in results if not result.has_good_box}):
        members = [result for result in results if questions[result.item].get("group") == group]
        if all(not member.filled and not member.unsure for member in members):
            answer = input(f"  {group}: nothing is filled in. Got them all (g) or didn't do it (Enter)? > ")
            if answer.strip().lower() != "g":
                for member in members:
                    del grades[member.item]
    counts = {grade: sum(1 for given in grades.values() if given == grade) for grade in srs.GRADES}
    print(f"  Read {len(grades)} of {len(questions)} questions: "
          f"{counts['good']} got it, {counts['hard']} hard, {counts['missed']} missed.")
    for item, grade in grades.items():
        if grade != "good":
            print(f"    {grade:>6}: {questions[item]['label']}")
    if input("  Save these grades? y/n > ").strip().lower() == "y":
        srs.grade_workbook(workbook, grades)
        print("  Saved.")
    else:
        print("  Not saved.")


def _ask(prompt: str) -> str | None:
    """One grade typed in answer to a prompt: m, h, g, or None for Enter."""
    while True:
        key = input(prompt).strip().lower()[:1]
        if not key:
            return None
        if key in srs.GRADE_KEYS:
            return srs.GRADE_KEYS[key]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
