"""Check the scantron reader (scantron.py): sheet codes, stamping a PDF, and
reading filled-in boxes back from a flatbed scan and from a turned photo.

    py -3.13 test_scantron.py

Builds its own small PDF and uses a throwaway layout file, never the real one.
Exits non-zero and lists every check that fails.
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

import numpy
import pymupdf

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scantron  # noqa: E402
import srs  # noqa: E402

FAILED: list[str] = []
ITEMS = ["maths:vectors#0", "maths:vectors#1", "hsk:人#0"]
RENDER_DPI = 150
PEN = 40   # grey level of pen ink


def expect(what: str, got, want) -> None:
    if got != want:
        FAILED.append(f"{what}: got {got!r}, want {want!r}")


def make_sheet(folder: Path) -> Path:
    """A one-page Letter PDF with a missed/hard/got-it row of boxes for each
    maths item and a missed/hard row for the word, labelled as srs.box_html() does."""
    path = folder / "sheet.pdf"
    document = pymupdf.open()
    page = document.new_page(width=scantron.PAGE_SIZE[0], height=scantron.PAGE_SIZE[1])
    for row, item in enumerate(ITEMS):
        grades = ["missed", "hard"] if item.startswith("hsk:") else srs.GRADES
        for column, grade in enumerate(grades):
            square = pymupdf.Rect(100 + 60 * column, 150 + 40 * row, 110 + 60 * column, 160 + 40 * row)
            page.draw_rect(square, color=(0, 0, 0), width=0.8)
            page.insert_text((square.x0 + 0.5, square.y0 + 5.5), srs.box_label(item, grade),
                             fontsize=1.5, color=(1, 1, 1))
    page.insert_text((100, 100), "Questions", fontsize=14)
    document.save(path)
    return path


def render(path: Path) -> numpy.ndarray:
    with pymupdf.open(path) as document:
        pixmap = document[0].get_pixmap(dpi=RENDER_DPI, colorspace=pymupdf.csGRAY)
        return scantron._grey(pixmap).astype(float)


def fill(picture: numpy.ndarray, rect: list[float]) -> None:
    """Scribble over most of a box with a pen."""
    scale = RENDER_DPI / 72
    x0, y0, x1, y1 = (round(value * scale) for value in rect)
    inset = (x1 - x0) // 6
    picture[y0 + inset:y1 - inset, x0 + inset:x1 - inset] = PEN


def turn_and_tilt(picture: numpy.ndarray) -> numpy.ndarray:
    """The page turned a quarter turn, put in perspective on a dark table and
    lit unevenly, as a phone photo of it might be."""
    turned = numpy.rot90(picture)
    height, width = turned.shape
    out_width, out_height = width + 200, height + 200
    corners = numpy.array([(120, 60), (out_width - 60, 130), (out_width - 110, out_height - 40), (70, out_height - 120)],
                          dtype=float)
    page = numpy.array([(0, 0), (width, 0), (width, height), (0, height)], dtype=float)
    to_page = scantron._homography(corners, page)
    rows, columns = numpy.mgrid[0:out_height, 0:out_width]
    source = numpy.rint(scantron._to_picture(to_page, numpy.c_[columns.ravel(), rows.ravel()])).astype(int)
    inside = (source[:, 0] >= 0) & (source[:, 0] < width) & (source[:, 1] >= 0) & (source[:, 1] < height)
    photo = numpy.full(source.shape[0], 70.0)
    photo[inside] = turned[source[inside, 1], source[inside, 0]]
    light = 0.6 + 0.4 * columns / out_width
    return photo.reshape(out_height, out_width) * light


def read(picture: numpy.ndarray, layout: dict[str, dict]) -> scantron.PageReading:
    return scantron.read_picture(numpy.clip(picture, 0, 255).astype(numpy.uint8), "test", layout)


def test_codes() -> None:
    code = scantron.SheetCode(workbook=12, book=3, page=41)
    bits = scantron.encode(code)
    expect("code length", len(bits), scantron.CODE_LENGTH)
    expect("code round trip", scantron.decode(bits), code)
    expect("code read backwards", scantron.decode(bits[::-1]), None)
    flipped = [bits[:index] + [1 - bits[index]] + bits[index + 1:] for index in range(len(bits))]
    expect("codes with one bit wrong that still decode", [bad for bad in flipped if scantron.decode(bad)], [])


def test_stamp_and_read() -> None:
    folder = Path(tempfile.mkdtemp(prefix="scantron-test-"))
    scantron.LAYOUT_FILE = folder / "scan_layout.json"
    sheet = make_sheet(folder)
    expect("pages stamped", scantron.stamp(sheet, 7, 2, ITEMS), 1)
    layout = scantron.load_layout()
    expect("layout pages", list(layout), [str(scantron._code_number(scantron.SheetCode(7, 2, 1)))])
    boxes = next(iter(layout.values()))["boxes"]
    expect("boxes found", len(boxes), 8)

    picture = render(sheet)
    chosen = {("maths:vectors#0", "hard"), ("maths:vectors#1", "good")}
    for box in boxes:
        if (box["item"], box["grade"]) in chosen:
            fill(picture, box["rect"])
    want = {"maths:vectors#0": "hard", "maths:vectors#1": "good", "hsk:人#0": "good"}
    for name, sheet_picture in [("scan", picture), ("photo", turn_and_tilt(picture))]:
        reading = read(sheet_picture, layout)
        expect(f"{name} sheet code", reading.code, scantron.SheetCode(7, 2, 1))
        results = scantron.combine([reading])
        expect(f"{name} grades", {result.item: result.grade for result in results}, want)
        expect(f"{name} unsure", [result.item for result in results if result.unsure], [])


def test_stamp_refuses_crowded_margin() -> None:
    folder = Path(tempfile.mkdtemp(prefix="scantron-test-"))
    scantron.LAYOUT_FILE = folder / "scan_layout.json"
    sheet = make_sheet(folder)
    with pymupdf.open(sheet) as document:
        document[0].insert_text((20, 36), "X", fontsize=12)
        document.save(folder / "crowded.pdf")
    try:
        scantron.stamp(folder / "crowded.pdf", 7, 2, ITEMS)
        FAILED.append("stamp drew marks over text in the margin")
    except ValueError:
        pass


def test_blank_page_unreadable() -> None:
    try:
        read(numpy.full((1100, 850), 250.0), {})
        FAILED.append("a blank page was read")
    except scantron.UnreadablePage:
        pass


test_codes()
test_stamp_and_read()
test_stamp_refuses_crowded_margin()
test_blank_page_unreadable()
print("\n".join(FAILED))
print(f"4 tests, {len(FAILED)} failures")
sys.exit(1 if FAILED else 0)
