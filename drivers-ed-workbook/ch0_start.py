"""Cover, how the book works, and the progress road."""
import art as a
from kit import page, say, box, blank, checks, CHAPTERS


def cover():
    s = ""
    s += a.sun(610, 250, 34) + a.cloud(60, 220, 1.2) + a.cloud(330, 250, 0.9) + a.cloud(470, 330, 0.7)
    # hills
    s += a.path("M-10 560 Q120 430 300 520 Q420 440 560 500 Q650 460 720 520 L720 900 L-10 900 Z")
    s += a.path("M-10 640 Q200 540 420 630 Q580 580 720 640 L720 900 L-10 900 Z")
    # road
    s += a.path("M-10 760 Q250 690 720 730 L720 850 Q260 810 -10 880 Z")
    s += "".join(a.g(a.rect(-22, -4, 44, 8, 2, 1.6), x, y, 1, r) for x, y, r in
                 [(40, 812, -9), (150, 792, -7), (265, 778, -4), (385, 772, -1), (505, 774, 2), (625, 782, 3)])
    s += a.tree(70, 590, 1.1) + a.tree(640, 560, 0.9) + a.tree(560, 600, 0.6) + a.house(250, 520, 0.9)
    s += a.flower(40, 690, 1) + a.flower(330, 660, 0.9) + a.flower(660, 680, 1) + a.flower(480, 690, 0.8)
    s += a.post(140, 640, 70) + a.sign_stop(140, 610, 38, with_face=True)
    s += a.car_side(250, 620, 1.55)
    s += a.heart(238, 640, 1.2) + a.heart(214, 618, 0.8) + a.star(520, 420, 14) + a.star(120, 400, 10) + a.star(420, 180, 9)
    # title
    s += a.hollow(355, 78, "My Driver's Ed", 70, sw=2.4)
    s += a.hollow(355, 150, "Activity Book", 70, sw=2.4)
    s += a.rect(165, 172, 380, 34, 17, 2.4) + a.text(355, 195, "color it · solve it · learn to drive", 15, weight=400)
    s += a.rect(120, 905, 470, 58, 18, 2.6) + a.text(140, 940, "This book belongs to", 15, "start", 400) + a.line(300, 944, 570, 944, 2)
    s += a.text(355, 985, "Massachusetts edition · starring a 2019 Ford Fiesta SE", 12.5, weight=400)
    return f'<section class="page" style="padding:10px 14px;">{a.svg(710, 995, s, 670)}</section>'


def hello():
    body = say("Hi! I'm <b>Fifi</b>, a little Ford Fiesta. I'll ride along on every page. This book starts from zero: "
               "you don't need to know <i>anything</i> about cars yet. Promise.")
    body += box("How the pages work", """
      <div class="grid" style="grid-template-columns:1fr 1fr;gap:4px 16px;">
        <div><span class="pill">color me</span> Color while you read. The color key tells you what each color <i>means</i>.</div>
        <div><span class="pill">go to the car</span> Sit in the parked car and find the real thing.</div>
        <div><span class="pill">match up</span> Draw a line from each thing to its partner.</div>
        <div><span class="pill">fill in</span> Write on the lines. Pencil is your friend.</div>
        <div><span class="pill">quiz time</span> Answers hide upside down at the bottom of the page.</div>
        <div><span class="pill">maze</span> <span class="pill">game</span> Just for fun. (You still learn. Sneaky.)</div>
      </div>""")
    body += box("Three promises before we start", checks([
        "<b>Engine off.</b> Every “go to the car” page is done with the car parked and the engine OFF, unless a licensed grown-up is in the seat next to me.",
        "<b>Slow is fine.</b> One or two pages a day is plenty. Coloring counts as studying.",
        "<b>The real rule book wins.</b> Laws change. Before my test I will read the official Massachusetts Driver's Manual (free at mass.gov/rmv).",
    ]))
    form = (f'<p>My name: {blank("long")} &nbsp; Today: {blank()}</p>'
            f'<p>The person who will ride with me while I learn: {blank("long")}</p>'
            f'<p>The car I will learn in: a {blank()} colored 2019 Ford Fiesta SE named {blank()}</p>'
            f'<p>Right now, driving makes me feel (circle): &nbsp; excited &nbsp;·&nbsp; nervous &nbsp;·&nbsp; curious &nbsp;·&nbsp; all of them</p>')
    body += box("All about me", form)
    kit_ = ""
    kit_ += a.g(a.rect(0, 0, 26, 110, 6) + a.poly([(0, 0), (26, 0), (13, -30)]) + a.line(0, 22, 26, 22, 2), 60, 50, 1, 20)
    kit_ += a.g(a.rect(0, 0, 26, 110, 6) + a.poly([(0, 0), (26, 0), (13, -30)]) + a.line(0, 22, 26, 22, 2), 120, 50, 1, 5)
    kit_ += a.g(a.rect(0, 0, 26, 110, 6) + a.poly([(0, 0), (26, 0), (13, -30)]) + a.line(0, 22, 26, 22, 2), 180, 50, 1, -12)
    kit_ += a.text(120, 190, "crayons or pencils", 14, weight=400)
    kit_ += a.g(a.rect(0, 0, 150, 22, 4) + a.poly([(150, 0), (150, 22), (185, 11)]) + a.rect(-22, 0, 22, 22, 6), 300, 90, 1, -8)
    kit_ += a.text(380, 190, "a pencil", 14, weight=400)
    kit_ += a.car_front(520, 40, 1.1) + a.text(608, 190, "the car, parked", 14, weight=400)
    body += box("What you need", a.svg(710, 200, kit_, 620))
    return page("Hello, new driver!", body, 0, ("read", "write"))


def road_map():
    s = ""
    pts = [(90, 90), (560, 90), (620, 220), (150, 250), (90, 380), (560, 410), (620, 540), (150, 570), (355, 690)]
    d = "M90 90 L520 90 Q640 90 640 160 Q640 250 520 250 L190 250 Q70 250 70 330 Q70 410 190 410 L520 410 Q640 410 640 490 Q640 570 520 570 L190 570 Q90 570 90 640 Q90 700 300 700"
    s += f'<path d="{d}" fill="none" stroke="#2b2b2b" stroke-width="56"/>'
    s += f'<path d="{d}" fill="none" stroke="#fff" stroke-width="50"/>'
    s += f'<path d="{d}" fill="none" stroke="#2b2b2b" stroke-width="2.2" stroke-dasharray="16 14"/>'
    stops = [(150, 90), (430, 90), (560, 250), (260, 250), (190, 410), (480, 410), (520, 570)]
    notes = ["1 or 2 pages a day", "color = study", "ask questions", "sit in the car", "quiz yourself", "practice drives", "test day!"]
    for i, (x, y) in enumerate(stops):
        s += a.circle(x, y, 34, 3) + a.star(x, y - 4, 20, 2.2) + a.text(x, y + 2, str(i), 13)
        s += a.rect(x - 78, y + 40, 156, 38, 10, 2.2) + a.text(x, y + 56, CHAPTERS[i], 11.5) + a.text(x, y + 71, notes[i], 10, weight=400)
    s += a.car_side(16, 0, 0.5) + a.rect(140, 8, 70, 26, 13, 2.2) + a.text(175, 26, "START", 13)
    s += a.g(a.rect(0, 0, 250, 110, 16) + a.hollow(125, 44, "LICENSED!", 30) + a.text(125, 72, "date: ___________", 13, weight=400)
             + a.star(30, 88, 11) + a.star(220, 88, 11) + a.heart(125, 94, 1), 320, 645)
    s += a.tree(660, 330, 0.7) + a.tree(40, 480, 0.7) + a.house(310, 300, 0.7) + a.flower(350, 480, 0.9) + a.flower(400, 500, 0.7)
    s += a.cloud(250, 140, 0.7) + a.sun(350, 180, 18) + a.flower(610, 660, 0.9) + a.tree(40, 230, 0.6)
    body = say("This is our trip. Each time you finish a chapter, <b>color its star</b>. Seven stars and you are ready for the road test.")
    body += a.svg(710, 770, s, 690)
    return page("My road to a license", body, 0, ("color",))


def pages():
    return [cover(), hello(), road_map()]
