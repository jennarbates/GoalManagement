"""Build the driver's ed activity book: HTML, then a PDF through headless Edge or Chrome.

    py -3.13 build.py            whole book
    py -3.13 build.py ch2        one chapter, for checking drawings
"""
import importlib
import os
import subprocess
import sys
from pathlib import Path

import kit

HERE = Path(__file__).parent
CHAPTER_MODULES = ["ch0_start", "ch1_car", "ch2_fiesta", "ch3_signs", "ch4_rules", "ch5_moves", "ch6_license"]


def find_browser():
    roots = [os.environ.get(k) for k in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA")]
    names = ["Google/Chrome/Application/chrome.exe", "Microsoft/Edge/Application/msedge.exe"]
    for name in names:
        for root in roots:
            if root and (Path(root) / name).exists():
                return str(Path(root) / name)
    return None


CHECK = """<script>
const bad = [];
document.querySelectorAll('.page').forEach((pg, i) => {
  if (!pg.querySelector('.foot')) return;
  const limit = pg.getBoundingClientRect().bottom - 38;
  let low = 0;
  pg.querySelectorAll(':scope > *:not(.foot)').forEach(el => { low = Math.max(low, el.getBoundingClientRect().bottom); });
  if (low > limit) bad.push(i + 1);
});
document.body.setAttribute('data-overflow', bad.join(','));
</script>"""


def check_overflow(browser, html_path):
    r = subprocess.run([browser, "--headless=new", "--disable-gpu", "--dump-dom", html_path.resolve().as_uri()],
                       capture_output=True, text=True, encoding="utf-8", timeout=300)
    import re
    m = re.search(r'data-overflow="([^"]*)"', r.stdout)
    if m is None:
        print("Could not check for overflowing pages.")
    elif m.group(1):
        print(f"OVERFLOW on pages: {m.group(1)}")
    else:
        print("No page overflows.")


def build(only=None):
    pages = []
    for name in CHAPTER_MODULES:
        if only and not name.startswith(only):
            continue
        try:
            mod = importlib.import_module(name)
        except ModuleNotFoundError:
            continue
        pages += mod.pages()
    html = "".join(p.replace("@@PG@@", str(i + 1)) for i, p in enumerate(pages))
    doc = (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>My Driver\'s Ed Activity Book</title>'
           f'<style>{kit.CSS}</style></head><body>{html}{CHECK}</body></html>')
    stem = "drivers-ed-activity-book" + (f"-{only}" if only else "")
    out = HERE / f"{stem}.html"
    out.write_text(doc, encoding="utf-8")
    print(f"{len(pages)} pages -> {out.name}")
    browser = find_browser()
    if not browser:
        print("No Chrome or Edge found, so no PDF was made.")
        return
    check_overflow(browser, out)
    pdf = out.with_suffix(".pdf")
    pdf.unlink(missing_ok=True)
    subprocess.run([browser, "--headless=new", "--disable-gpu", f"--print-to-pdf={pdf}", "--no-pdf-header-footer",
                    out.resolve().as_uri()], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=600)
    print(f"PDF -> {pdf.name}" if pdf.exists() else "The browser ran but made no PDF.")


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else None)
