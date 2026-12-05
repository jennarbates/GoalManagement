"""Chapter 3: sign shapes and colors, traffic lights, lines on the road."""
import art as a
from kit import page, say, box, key, legend, blank


def shapes():
    cells = [
        (a.sign_stop(80, 80, 62), "OCTAGON (8 sides)", "STOP. Only stop signs use it.", "red"),
        (a.sign_yield(80, 66, 66), "UPSIDE-DOWN TRIANGLE", "YIELD: let others go first.", "red + white"),
        (a.sign_diamond(80, 80, 64, a.icon_curve(80, 80, 1.6)), "DIAMOND", "WARNING: something ahead.", "yellow"),
        (a.sign_pentagon(80, 86, 64, a.icon_school(80, 86, 1.6)), "PENTAGON (5 sides)", "SCHOOL zone or crossing.", "yellow-green"),
        (a.sign_round_rr(80, 80, 62), "CIRCLE", "RAILROAD crossing ahead.", "yellow"),
        (a.sign_crossbuck(80, 80, 150), "CROSSBUCK (X)", "At the railroad tracks.", "white"),
        (a.sign_pennant(80, 80, 150, 92), "PENNANT (sideways)", "NO PASSING zone starts.", "yellow"),
        (a.sign_rect(80, 80, 104, 136, ["SPEED", "LIMIT"], 17, "30"), "TALL RECTANGLE", "A RULE you must follow.", "white"),
    ]
    html = '<div class="grid" style="grid-template-columns:repeat(4,1fr);">'
    for svg_body, name, means, col in cells:
        html += (f'<div class="card">{a.svg(160, 160, svg_body, 126)}<b>{name}</b><br>{means}'
                 f'<br><span class="dot" style="vertical-align:-3px"></span> color it <b>{col}</b></div>')
    html += "</div>"
    body = say("Here's a secret: you can tell what a sign means from its <b>shape</b> before you can even read it. "
               "That's handy in fog, at night, or when snow is stuck to the sign!")
    body += html
    body += box("Shape detective", f"<p>A sign shaped like a stop sign but you can't see the word. What do you do? {blank('long')}</p>"
                f"<p>You see a yellow diamond. Is it a rule or a warning? {blank()}</p>"
                f"<p>Which shape tells you a school is near? {blank()}</p>")
    body += box("Invent a sign", "Pick a shape from above and design a sign for your bedroom door. What does it mean?"
                + a.svg(710, 180, a.rect(10, 10, 690, 160, 20, 2) + a.post(600, 90, 60) + a.sign_diamond(600, 66, 46) + a.text(600, 76, "?", 28)
                + a.heart(80, 140, 1.4) + a.star(130, 60, 12), 600))
    return page("Sign shapes", body, 3, ("color", "write"), answers="stop · a warning · pentagon")


def colors():
    rows = [("Red", "STOP, YIELD, DO NOT ENTER, WRONG WAY: stop or don't go", a.sign_stop(40, 40, 30)),
            ("Yellow", "General warning: curve, slippery, deer, signal ahead", a.sign_diamond(40, 40, 32, a.icon_deer(40, 40, 0.9))),
            ("White (black letters)", "Regulation: speed limits and other rules", a.sign_rect(40, 40, 46, 62, ["SPEED"], 8, "40")),
            ("Orange", "Construction and road work: slow down, workers near", a.sign_diamond(40, 40, 32, a.icon_worker(40, 40, 0.9))),
            ("Green", "Directions: exits, town names, miles to go", a.rect(4, 18, 72, 44, 6) + a.text(40, 37, "BOSTON", 10) + a.text(40, 53, "12 mi", 10, weight=400)),
            ("Blue", "Services: gas, food, hospital, rest area", a.rect(10, 10, 60, 60, 6) + a.text(40, 50, "H", 30)),
            ("Brown", "Parks and fun places", a.rect(4, 18, 72, 44, 6) + a.tree(40, 38, 0.35)),
            ("Fluorescent yellow-green", "School, bicycle and pedestrian crossings", a.sign_diamond(40, 40, 32, a.icon_person_walk(40, 40, 1))),
            ("Fluorescent pink", "Incident ahead: a crash or emergency scene", a.sign_diamond(40, 40, 32, a.text(40, 46, "!", 24)))]
    html = '<table class="t">'
    for c, means, svg_body in rows:
        html += (f'<tr><td style="width:96px">{a.svg(80, 80, svg_body, 62)}</td><td style="width:44px"><span class="dot" style="width:26px;height:26px"></span></td>'
                 f'<td style="width:170px"><b>{c}</b></td><td>{means}</td></tr>')
    html += "</table>"
    body = say("Colors are the second clue. Color each little circle and each sign with the color in its row. "
               "Massachusetts lists these colors in its Driver's Manual.")
    body += html
    return page("Sign colors", body, 3, ("color",))


def lights():
    def lamp(on, cap, sub=""):
        letters = ["", "", ""]
        svgb = a.traffic_light(40, 6, 0.85, letters=("R", "Y", "G"), pole=False)
        mark = a.star(84, 6 + 0.85 * (24 + on * 42), 10) if on is not None else ""
        return (f'<div class="card">{a.svg(110, 130, svgb + mark, 112)}<b>{cap}</b><br><span class="tiny">{sub}</span></div>')
    html = '<div class="grid" style="grid-template-columns:repeat(4,1fr);">'
    html += lamp(0, "Steady RED", "Stop behind the line and wait.")
    html += lamp(1, "Steady YELLOW", "Red is coming. Stop if you safely can.")
    html += lamp(2, "Steady GREEN", "Go if the way is clear. Still look!")
    html += (f'<div class="card">{a.svg(110, 130, a.traffic_light(40, 6, 0.85, letters=None, arrows={2: 0}, pole=False), 112)}'
             '<b>GREEN ARROW</b><br><span class="tiny">Protected turn: oncoming cars have red.</span></div>')
    html += lamp(0, "FLASHING RED", "Same as a STOP sign: full stop, then go when clear.")
    html += lamp(1, "FLASHING YELLOW", "Slow down and go carefully.")
    html += (f'<div class="card">{a.svg(110, 130, a.traffic_light(40, 6, 0.85, letters=None, pole=False) + a.face(40, 160, 0) , 112)}'
             '<b>DARK (power out)</b><br><span class="tiny">Treat it as a STOP sign in every direction.</span></div>')
    html += (f'<div class="card">{a.svg(110, 130, a.traffic_light(40, 6, 0.85, letters=None, arrows={0: 0}, pole=False), 112)}'
             '<b>RED ARROW</b><br><span class="tiny">No turning that way yet.</span></div>')
    html += "</div>"
    body = say("Color the lamp with the star next to it. Leave the others white so the picture shows which one is lit.")
    body += html
    body += box("Turning on red in Massachusetts",
                "<p><b>Right on red:</b> allowed after a <b>full stop</b>, and after you yield to people walking and to traffic, "
                "<i>unless</i> a sign says NO TURN ON RED.</p>"
                "<p><b>Left on red:</b> only from a one-way street onto another one-way street, after a full stop.</p>")
    body += box("Quick check", f"<p>The light ahead is dark because the power is out. What do you do? {blank('long')}</p>"
                f"<p>Can you turn right on red without stopping first? {blank()}</p>")
    return page("Traffic lights", body, 3, ("color", "write"), answers="stop as if it were a stop sign · no, stop first")


def lines():
    s = ""
    W = 700
    # two-lane road with passing allowed then not
    s += a.rect(0, 20, W, 150, 0, 3)
    s += a.lane_dash(0, 95, 330, True, 6, 7) + a.rect(340, 86, 360, 7, 1, 1.5) + a.rect(340, 98, 360, 7, 1, 1.5)
    s += a.car_top(120, 60, 90, 0.9) + a.car_top(540, 130, -90, 0.9)
    s += a.text(165, 190, "Broken yellow: you may pass when it's safe", 13, weight=400)
    s += a.text(520, 190, "Double solid yellow: never pass", 13, weight=400)
    # multi-lane one direction
    s += a.rect(0, 220, W, 190, 0, 3)
    s += a.lane_solid(0, 232, W, True, 7)
    s += a.lane_dash(0, 300, W, True, 12, 7)
    s += a.lane_solid(0, 398, W, True, 7)
    s += a.car_top(200, 266, 90, 0.9) + a.car_top(480, 352, 90, 0.9)
    s += a.fat_arrow(330, 266, 70) + a.fat_arrow(600, 352, 70)
    s += a.text(350, 430, "Broken white: lanes going the SAME way; you may change lanes", 13, weight=400)
    s += a.text(350, 450, "Solid white edge line: the side of the road", 13, weight=400)
    # center turn lane + crosswalk
    s += a.rect(0, 480, W, 200, 0, 3)
    for y in (548, 612):
        s += a.lane_solid(0, y - 8, 300, True, 6) + a.lane_dash(0, y + 2, 300, True, 6, 6)
    s += a.fat_arrow(80, 580, 60, 180) + a.fat_arrow(170, 580, 60, 0)
    s += a.text(150, 700, "Shared center turn lane: only for turning left", 13, weight=400)
    s += a.crosswalk(420, 484, 192, False, 6, 60) + a.rect(400, 484, 8, 192, 1, 1.5)
    s += a.person(560, 560, 1.1, wave=True)
    s += a.text(520, 700, "Crosswalk + stop line", 13, weight=400)
    body = say("Lines are painted messages. The two big ideas: <b>yellow</b> lines split traffic going <b>opposite</b> ways. "
               "<b>White</b> lines split traffic going the <b>same</b> way. Broken lines you may cross; solid ones you shouldn't.")
    body += a.svg(W, 720, s, 620)
    body += key([("Lines that separate opposite directions", "yellow"), ("Same-direction and edge lines", "leave white or gray"),
                 ("Road", "light gray"), ("Cars", "any colors")])
    return page("Lines on the road", body, 3, ("color", "read"))


def match():
    left = [("STOP", a.sign_stop(40, 40, 32)), ("YIELD", a.sign_yield(40, 34, 34, "")),
            ("Railroad ahead", a.sign_round_rr(40, 40, 32)), ("Do not enter", a.sign_do_not_enter(40, 40, 32)),
            ("No U-turn", a.sign_no(40, 40, 32, '<path d="M28 58 L28 34 Q28 22 40 22 Q52 22 52 34 L52 44" fill="none" stroke-width="4"/>' + a.poly([(45, 42), (52, 54), (59, 42)], 1, a.K))),
            ("Slippery when wet", a.sign_diamond(40, 40, 34, a.icon_slippery(40, 40, 0.9))),
            ("Two-way traffic", a.sign_diamond(40, 40, 34, a.icon_twoway(40, 40, 1))),
            ("Merge", a.sign_diamond(40, 40, 34, a.icon_merge(40, 40, 1)))]
    meanings = ["Let others go first; stop if you must", "Cars may come up beside you from the right lane",
                "Stop all the way, then go when it's safe", "The road gets slick when it rains",
                "Wrong way! You cannot drive in here", "Trains cross the road ahead",
                "Don't turn around here", "Cars come toward you on this road"]
    rows = ""
    for i, (name, svgb) in enumerate(left):
        rows += (f'<tr><td style="width:70px">{a.svg(80, 80, svgb, 62)}</td><td style="width:40px"><span class="dot"></span></td>'
                 f'<td style="width:130px"></td><td style="width:40px"><span class="dot"></span></td>'
                 f'<td><span class="num">{"ABCDEFGH"[i]}</span> {meanings[i]}</td></tr>')
    body = say("Draw a line from each sign to what it means. Then color all the signs!")
    body += f'<table class="t" style="border-spacing:0 2px">{rows}</table>'
    body += box("Sign spotting", "Next time you ride in a car, tick each sign you see:" + '<div class="key" style="margin-top:4px">'
                + "".join(f'<span class="k"><span class="cb"></span>{w}</span>' for w in ["STOP", "YIELD", "speed limit", "school", "railroad", "merge", "do not enter", "deer", "construction", "hospital"]) + "</div>")
    ans = "1-C · 2-A · 3-F · 4-E · 5-G · 6-D · 7-H · 8-B"
    body = body.replace('<td style="width:70px">', '<td style="width:70px">', 1)
    # number the signs
    for i in range(8):
        body = body.replace('<td style="width:70px">', f'<td style="width:70px"><span class="num">{i+1}</span>', 1) if False else body
    return page("Sign match-up", body, 3, ("match", "color"), answers="STOP-C · YIELD-A · Railroad-F · Do not enter-E · No U-turn-G · Slippery-D · Two-way-H · Merge-B")


def pages():
    return [shapes(), colors(), lights(), lines(), match()]
