"""Turn SVG frames into pixels with the real comic font.

PyMuPDF can draw SVG but has no Comic Sans, so frames go through headless Chrome instead: many SVGs
are laid out as the pages of one HTML file (page size = frame size, no margins), Chrome prints that
to PDF once, and PyMuPDF rasterises each PDF page. Every frame is cached as a PNG named by the hash
of its SVG, so a frame that repeats (or a rerun) is never drawn twice.

    r = Rasterizer(work_dir)
    key = r.add(svg, 1280, 600)      # queue a frame, get its cache key
    r.flush()                        # draw everything queued (in parallel batches)
    pixels = r.load(key)             # numpy uint8 array (h, w, 3)
"""
import hashlib
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pymupdf

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
for p in (str(REPO), str(REPO / "workbooks")):
    if p not in sys.path:
        sys.path.insert(0, p)
os.environ.setdefault("PYTHONIOENCODING", "utf-8")

BATCH = 250
WORKERS = max(6, min(8, (os.cpu_count() or 8) // 2))


def find_chrome():
    import dailyWorkbookLocal
    return dailyWorkbookLocal.find_browser_binary()


def _page_html(frames, w, h):
    pages = "".join(f'<div class="p">{svg}</div>' for svg in frames)
    return ("<!DOCTYPE html><html><head><meta charset=\"utf-8\"><style>"
            f"@page {{ size: {w}px {h}px; margin: 0 }} html, body {{ margin: 0; padding: 0 }} "
            f".p {{ width: {w}px; height: {h}px; overflow: hidden; page-break-after: always; break-after: page }} "
            ".p:last-child { page-break-after: auto; break-after: auto } .p > svg { display: block } "
            "* { -webkit-print-color-adjust: exact; print-color-adjust: exact }"
            f"</style></head><body>{pages}</body></html>")


def _print_pdf(chrome, html_path, pdf_path, profile):
    pdf_path.unlink(missing_ok=True)
    cmd = [chrome, "--headless=new", "--disable-gpu", "--no-sandbox", f"--user-data-dir={profile}",
           f"--print-to-pdf={pdf_path}", "--print-to-pdf-no-header", "--no-pdf-header-footer",
           "--virtual-time-budget=10000", str(html_path.resolve())]
    subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=1200)
    if not pdf_path.exists() or pdf_path.stat().st_size == 0:
        raise RuntimeError(f"Chrome made no PDF for {html_path}")


def _raster_pdf(pdf_path, keys, w, h, out_dir):
    doc = pymupdf.open(pdf_path)
    if doc.page_count != len(keys):
        raise RuntimeError(f"{pdf_path.name}: {doc.page_count} pages for {len(keys)} frames")
    for page, key in zip(doc, keys):
        zoom = w / page.rect.width
        pix = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), alpha=False)
        if (pix.width, pix.height) != (w, h):
            pix = page.get_pixmap(matrix=pymupdf.Matrix(w / page.rect.width, h / page.rect.height), alpha=False)
        pix.save(str(out_dir / f"{key}.png"))
    doc.close()
    return len(keys)


def load_png(path):
    """(h, w, rgb bytes) of a cached frame; top-level so worker processes can decode ahead of the encoder."""
    pix = pymupdf.Pixmap(str(path))
    a = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)[:, :, :3]
    return pix.height, pix.width, np.ascontiguousarray(a).tobytes()


def pdf_fonts(pdf_path):
    """Names of the fonts embedded in a PDF (to check the comic font really made it)."""
    doc = pymupdf.open(pdf_path)
    names = {f[3] for i in range(min(doc.page_count, 5)) for f in doc.get_page_fonts(i)}
    doc.close()
    return names


class Rasterizer:
    def __init__(self, work):
        self.work = Path(work)
        self.png = self.work / "frames"
        self.tmp = self.work / "batches"
        self.png.mkdir(parents=True, exist_ok=True)
        self.tmp.mkdir(parents=True, exist_ok=True)
        self.queue = {}
        self.chrome = None
        self.fonts = set()

    @staticmethod
    def key(svg, w, h):
        return hashlib.sha1(f"{w}x{h}|{svg}".encode("utf-8")).hexdigest()[:20]

    def add(self, svg, w, h):
        k = self.key(svg, w, h)
        if k not in self.queue and not (self.png / f"{k}.png").exists():
            self.queue[k] = (svg, w, h)
        return k

    def path(self, key):
        return self.png / f"{key}.png"

    def flush(self, log=print):
        if not self.queue:
            return
        self.chrome = self.chrome or find_chrome()
        if not self.chrome:
            raise RuntimeError("No Chrome or Edge found to draw the frames")
        groups = {}
        for k, (svg, w, h) in self.queue.items():
            groups.setdefault((w, h), []).append((k, svg))
        jobs = []
        for (w, h), items in groups.items():
            for i in range(0, len(items), BATCH):
                chunk = items[i:i + BATCH]
                name = hashlib.sha1("".join(k for k, _ in chunk).encode()).hexdigest()[:12]
                jobs.append((name, w, h, chunk))
        total = sum(len(j[3]) for j in jobs)
        log(f"  drawing {total} new frames in {len(jobs)} Chrome batches")

        def run(job):
            name, w, h, chunk = job
            html_path = self.tmp / f"{name}.html"
            pdf_path = self.tmp / f"{name}.pdf"
            html_path.write_text(_page_html([s for _, s in chunk], w, h), encoding="utf-8")
            _print_pdf(self.chrome, html_path, pdf_path, self.tmp / f"profile_{name}")
            return name, w, h, [k for k, _ in chunk], pdf_path

        printed = []
        with ThreadPoolExecutor(WORKERS) as ex:
            for res in ex.map(run, jobs):
                printed.append(res)
        self.fonts |= pdf_fonts(printed[0][4])
        with ProcessPoolExecutor(min(WORKERS * 2, os.cpu_count() or 4)) as ex:
            futs = [ex.submit(_raster_pdf, pdf, keys, w, h, self.png) for _, w, h, keys, pdf in printed]
            done = sum(f.result() for f in futs)
        for name, *_ in printed:
            for f in (self.tmp / f"{name}.html", self.tmp / f"{name}.pdf"):
                f.unlink(missing_ok=True)
            _rmtree(self.tmp / f"profile_{name}")
        self.queue.clear()
        log(f"  drew {done} frames; fonts seen: {', '.join(sorted(self.fonts)) or 'none'}")

    def load(self, key):
        pix = pymupdf.Pixmap(str(self.path(key)))
        a = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)
        return a[:, :, :3].copy()


def _rmtree(p):
    import shutil
    shutil.rmtree(p, ignore_errors=True)
