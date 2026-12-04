"""Page furniture shared by every chapter: the page frame, speech bubbles, boxes, colour keys."""
import art

CHAPTERS = {
    0: "Start here",
    1: "What is a car?",
    2: "Meet your Fiesta",
    3: "Signs, lights and lines",
    4: "Rules of the road",
    5: "Driving moves",
    6: "Getting your license",
}

CSS = """
@page { size: Letter; margin: 0.3in; }
* { box-sizing: border-box; }
body { margin:0; font-family:'Comic Sans MS','Segoe Print',sans-serif; color:#2b2b2b; font-size:14px; line-height:1.4; background:#fff; }
.page { width:7.9in; height:10.3in; position:relative; overflow:hidden; page-break-after:always; break-after:page;
        border:3px solid #2b2b2b; border-radius:26px; padding:16px 22px 40px; }
.page:last-child { page-break-after:auto; break-after:auto; }
.top { display:flex; align-items:center; gap:8px; font-size:11px; letter-spacing:0.06em; text-transform:uppercase; }
.pill { border:2px solid #2b2b2b; border-radius:12px; padding:1px 10px; background:#fff; white-space:nowrap; }
.pill.dark { background:#2b2b2b; color:#fff; }
.top .grow { flex:1; }
h1 { font-size:35px; line-height:1.1; margin:6px 0 2px; color:#fff; -webkit-text-stroke:1.7px #2b2b2b; letter-spacing:0.02em; }
h1.small { font-size:29px; }
.sub { font-size:14.5px; margin:0 0 8px; }
h2 { font-size:17px; margin:8px 0 3px; }
p { margin:4px 0; }
.say { display:flex; align-items:flex-end; gap:6px; margin:6px 0; }
.say.right { flex-direction:row-reverse; }
.say .who { flex:0 0 78px; }
.say .talk { flex:1; border:2.5px solid #2b2b2b; border-radius:18px; padding:7px 13px; background:#fff; font-size:14px; }
.box { border:2.5px solid #2b2b2b; border-radius:16px; padding:9px 13px 8px; margin:12px 0 6px; position:relative; }
.box > .lab { position:absolute; top:-11px; left:14px; background:#fff; border:2px solid #2b2b2b; border-radius:10px;
              padding:0 9px; font-size:11px; text-transform:uppercase; letter-spacing:0.07em; font-weight:700; }
.cols { display:flex; gap:12px; }
.cols > * { flex:1; min-width:0; }
.key { display:flex; flex-wrap:wrap; gap:3px 14px; font-size:13px; }
.key span.k { display:inline-flex; align-items:center; gap:5px; white-space:nowrap; }
.dot { display:inline-block; width:15px; height:15px; border:2px solid #2b2b2b; border-radius:50%; background:#fff; flex:0 0 15px; }
.num { display:inline-block; min-width:21px; height:21px; line-height:17px; text-align:center; border:2px solid #2b2b2b;
       border-radius:50%; font-size:12px; font-weight:700; background:#fff; }
.blank { display:inline-block; min-width:70px; border-bottom:2px solid #2b2b2b; height:17px; vertical-align:bottom; }
.blank.long { min-width:170px; } .blank.short { min-width:36px; }
.cb { display:inline-block; width:15px; height:15px; border:2px solid #2b2b2b; border-radius:4px; vertical-align:-2px; margin-right:6px; background:#fff; }
ul, ol { margin:3px 0; padding-left:21px; } li { margin:2px 0; }
ul.checks { list-style:none; padding-left:2px; }
.grid { display:grid; gap:8px; }
.card { border:2.5px solid #2b2b2b; border-radius:14px; padding:6px 8px; text-align:center; font-size:12.5px; background:#fff; }
.card b { font-size:13.5px; }
table.t { border-collapse:separate; border-spacing:0; width:100%; font-size:13px; }
table.t td, table.t th { border-bottom:1.5px solid #2b2b2b; padding:4px 7px; text-align:left; vertical-align:middle; }
table.t tr:last-child td { border-bottom:none; }
.foot { position:absolute; left:22px; right:22px; bottom:9px; display:flex; align-items:center; font-size:11px; gap:8px; }
.foot .pg { border:2px solid #2b2b2b; border-radius:50%; width:27px; height:27px; line-height:23px; text-align:center; font-weight:700; font-size:12px; }
.foot .grow { flex:1; }
.ans { font-size:10px; transform:rotate(179.99deg); border:1.5px solid #2b2b2b; border-radius:8px; padding:2px 8px; flex:1; text-align:left; }
.big { font-size:16px; } .tiny { font-size:11.5px; } .center { text-align:center; }
.q { margin:7px 0; } .q .opts { display:flex; flex-wrap:wrap; gap:2px 16px; margin-left:22px; }
.tf { white-space:nowrap; font-weight:700; letter-spacing:0.05em; }
"""

BADGES = {"color": "color me", "match": "match up", "write": "fill in", "maze": "maze", "find": "seek and find",
          "quiz": "quiz time", "go": "go to the car", "draw": "draw it", "game": "game", "read": "read me"}


def page(title, body, ch=0, badges=("color",), answers="", sub="", small=False):
    """One sheet. `answers` is printed upside down in the footer."""
    pills = "".join(f'<span class="pill">{BADGES[b]}</span>' for b in badges)
    foot = f'<div class="ans">Answers: {answers}</div>' if answers else '<div class="grow"></div>'
    return (f'<section class="page"><div class="top"><span class="pill dark">{ch} · {CHAPTERS[ch]}</span>'
            f'<span class="grow"></span>{pills}</div>'
            f'<h1{" class=small" if small else ""}>{title}</h1>'
            + (f'<p class="sub">{sub}</p>' if sub else "")
            + body
            + f'<div class="foot">{foot}<span class="pg">@@PG@@</span></div></section>')


def say(html, mood="smile", side="left"):
    who = art.svg(170, 140, art.car_front(5, 22, 1, mood), 78)
    return f'<div class="say {"right" if side == "right" else ""}"><div class="who">{who}</div><div class="talk">{html}</div></div>'


def box(label, html, style=""):
    return f'<div class="box" style="{style}"><span class="lab">{label}</span>{html}</div>'


def key(pairs, label="Color key"):
    """pairs: (what to colour, which colour)."""
    items = "".join(f'<span class="k"><span class="dot"></span>{what} = <b>{col}</b></span>' for what, col in pairs)
    return box(label, f'<div class="key">{items}</div>')


def legend(items, cols=2):
    """Numbered parts list: (number, name, what it does)."""
    cells = "".join(f'<div><span class="num">{n}</span> <b>{name}</b>{" — " + what if what else ""}</div>' for n, name, what in items)
    return f'<div class="grid tiny" style="grid-template-columns:repeat({cols},1fr);gap:3px 14px;">{cells}</div>'


def blank(kind=""):
    return f'<span class="blank {kind}"></span>'


def checks(items):
    return '<ul class="checks">' + "".join(f'<li><span class="cb"></span>{i}</li>' for i in items) + "</ul>"


def tf():
    return '<span class="tf">T &nbsp; F</span>'


def mc(n, question, options):
    opts = "".join(f"<span><b>{'abcd'[i]}</b>&nbsp; {o}</span>" for i, o in enumerate(options))
    return f'<div class="q"><span class="num">{n}</span> {question}<div class="opts">{opts}</div></div>'
