"""Chapter 1: what a car is, for someone who has never been in one."""
import art as a
from kit import page, say, box, key, legend, blank, checks


def outside():
    S = 2.55
    X, Y = 45, 120

    def P(x, y):
        return X + x * S, Y + y * S
    s = a.car_side(X, Y, S, mood="smile")
    s += a.rect(0, Y + 92 * S + 20, 700, 10, 5, 2.4)  # ground
    parts = [  # (n, point on car in car units, label position)
        (1, (196, 44), (560, 40)),    # hood
        (2, (150, 35), (470, 30)),    # windshield
        (3, (112, 22), (300, 30)),    # roof
        (4, (164, 46), (650, 110)),   # mirror
        (5, (221, 68), (680, 230)),   # headlight
        (6, (234, 90), (660, 420)),   # bumper
        (7, (182, 95), (520, 470)),   # tyre/wheel
        (8, (120, 70), (300, 470)),   # door
        (9, (12, 68), (20, 250)),     # tail light
        (10, (28, 40), (60, 70)),     # hatch
        (11, (58, 95), (140, 470)),   # rear wheel
        (12, (40, 60), (20, 380)),    # door handle
    ]
    for n, (cx, cy), (tx, ty) in parts:
        px, py = P(cx, cy)
        s += a.callout(str(n), px, py, tx, ty)
    s += a.cloud(170, 0, 0.6) + a.sun(400, 60, 0) if False else ""
    items = [(1, "Hood", "the lid over the engine"), (2, "Windshield", "the big front window"),
             (3, "Roof", ""), (4, "Side mirror", "lets you see behind and beside you"),
             (5, "Headlight", "lights the road at night; helps others see you"),
             (6, "Bumper", "a tough strip that takes small bumps"),
             (7, "Tire on a wheel", "the rubber part touches the road"),
             (8, "Door", "the Fiesta hatchback has 4 doors plus the hatch"),
             (9, "Tail light", "red at the back; brighter when you brake"),
             (10, "Hatch (or trunk)", "where bags go"), (11, "Rear wheel", "the Fiesta's back wheels just roll along"),
             (12, "Door handle", "")]
    body = say("Let's walk all the way around a car. A car is a metal box on <b>four wheels</b> with an engine "
               "that makes it go. The pointy end with the headlights is the <b>front</b>.")
    body += a.svg(710, 520, s, 690)
    body += box("What each part is", legend(items, 2))
    body += key([("Car body", "your favorite color"), ("Windows", "light blue"), ("Tires", "black or gray"),
                 ("Headlight", "yellow"), ("Tail light", "red"), ("Cheeks", "pink")])
    return page("Walk around a car", body, 1, ("color", "read"))


def how_it_moves():
    s = ""
    s += a.rect(230, 30, 300, 540, 80, 3.4)
    s += a.text(380, 20, "FRONT", 15) + a.text(380, 596, "BACK", 15)
    for x, y in [(206, 130), (554, 130), (206, 460), (554, 460)]:
        s += a.rect(x - 22, y - 52, 44, 104, 14, 3)
    s += a.rect(285, 66, 190, 116, 18, 3) + a.text(380, 114, "ENGINE", 19) + a.text(380, 138, "burns gas to make", 12, weight=400) + a.text(380, 155, "spinning power", 12, weight=400)
    s += a.rect(280, 440, 200, 92, 18, 3) + a.text(380, 482, "GAS TANK", 18) + a.text(380, 504, "holds the fuel", 12, weight=400)
    for x, y in [(310, 260), (450, 260), (290, 360), (380, 360), (470, 360)]:
        s += a.rect(x - 32, y - 34, 64, 68, 16, 2.6)
    s += a.text(310, 266, "you", 15)
    s += a.arrow(380, 436, 380, 190, 3, 12, "10 8") + a.text(390, 318, "fuel", 13, "start", 400)
    s += a.arrow(287, 124, 232, 124, 3, 12) + a.arrow(473, 124, 528, 124, 3, 12)
    s += a.text(380, 210, "power goes to the FRONT wheels", 12.5, weight=400)

    def note(x, y, lines, title, tx, ty):
        w = 170
        out = a.line(x + (w if tx > x else 0), y + 40, tx, ty, 1.8)
        out += a.rect(x, y, w, 32 + 18 * len(lines), 14, 2.4) + a.text(x + w / 2, y + 22, title, 15)
        for i, l in enumerate(lines):
            out += a.text(x + w / 2, y + 44 + i * 18, l, 13, weight=400)
        return out
    s += note(590, 200, ["press it and the", "engine works harder:", "the car speeds up"], "GAS PEDAL", 350, 280)
    s += note(590, 350, ["squeezes all four", "wheels so they", "slow down and stop"], "BRAKE PEDAL", 576, 460)
    s += note(0, 200, ["turns the two", "front wheels", "left or right"], "STEERING", 184, 130)
    s += note(0, 350, ["picks forward,", "backward or stay", "put (Park)"], "GEARS", 330, 300)
    body = say("A car only needs to do three things: <b>go</b>, <b>stop</b> and <b>turn</b>. "
               "You control all three with your feet and hands. Here is a car seen from above, like a bird would see it.")
    body += a.svg(760, 610, s, 640)
    body += '<div class="cols">'
    body += box("Go", "The <b>engine</b> burns gasoline in tiny puffs, thousands a minute. That spins a shaft, and gears pass the spin to the wheels. More gas pedal = more speed.")
    body += box("Stop", "Each wheel has a <b>brake</b>. The pedal squeezes pads against a metal disc that spins with the wheel. The rubbing slows the car.")
    body += box("Turn", "The <b>steering wheel</b> is joined to the front wheels. Turn it left and the front tires point left. The back wheels just follow.")
    body += "</div>"
    body += key([("Engine", "orange"), ("Gas tank + fuel arrow", "green"), ("Wheels", "gray"), ("Your seat", "pink"),
                 ("Power arrows", "red"), ("Car body", "any color")])
    return page("How does a car go?", body, 1, ("color", "read"))


def cockpit():
    s = ""
    # windshield and dash
    s += a.path("M20 20 L690 20 L640 190 L70 190 Z", 3)
    s += a.cloud(110, 50, 0.8) + a.cloud(480, 40, 0.6) + a.path("M70 190 Q200 130 330 175 Q470 120 640 190", 2.4)
    s += a.tree(560, 150, 0.5)
    s += a.rect(10, 190, 690, 160, 30, 3)
    s += a.rect(120, 205, 190, 70, 22, 2.6)  # cluster
    s += a.gauge(170, 245, 32, ["0", "", "", "", "120"], needle=0.15) + a.gauge(260, 245, 32, ["0", "", "", "8"], needle=0.1)
    s += a.rect(390, 205, 130, 82, 12, 2.6) + a.text(455, 252, "screen", 13, weight=400)  # center screen
    s += a.rect(390, 296, 130, 40, 12, 2.4) + a.circle(415, 316, 12, 2) + a.circle(455, 316, 12, 2) + a.circle(495, 316, 12, 2)
    s += a.rect(580, 220, 80, 40, 14, 2.4) + a.rect(40, 220, 60, 40, 14, 2.4)  # vents
    # steering wheel
    s += a.steering_wheel(215, 330, 95)
    # console + gear selector
    s += a.path("M380 350 L540 350 L560 560 L360 560 Z", 3)
    s += a.rect(440, 380, 40, 70, 12, 2.6) + a.circle(460, 372, 22, 2.8)
    s += a.rect(425, 470, 70, 70, 12, 2.4) + a.rect(450, 480, 20, 52, 9, 2.2)  # parking brake lever
    # seats
    s += a.path("M80 600 Q70 460 130 450 L300 450 Q350 460 340 600 Z", 3)
    s += a.path("M590 600 Q580 470 620 460 L700 460 L700 600 Z", 3)
    # pedals
    s += a.pedal(140, 470, 64, 52) + a.pedal(236, 462, 34, 66)
    # callouts
    for n, (x, y), (tx, ty) in [(1, (215, 300), (60, 410)), (2, (170, 245), (110, 160)), (3, (460, 372), (600, 390)),
                                (4, (460, 505), (600, 520)), (5, (172, 496), (40, 520)), (6, (253, 495), (330, 480)),
                                (7, (455, 245), (560, 160)), (8, (560, 90), (660, 60)), (9, (200, 560), (110, 585))]:
        s += a.callout(str(n), x, y, tx, ty)
    items = [(1, "Steering wheel", "turns the car"), (2, "Dials (gauges)", "show speed and more"),
             (3, "Gear selector", "Park, Reverse, Neutral, Drive"), (4, "Parking brake", "holds a parked car still"),
             (5, "Brake pedal", "the wide one, slows and stops"), (6, "Gas pedal", "the skinny one on the right"),
             (7, "Screen", "radio, map, backup camera"), (8, "Windshield", "always keep it clear"),
             (9, "Driver's seat", "on the LEFT side in the USA")]
    body = say("Now hop in! This is roughly what you'd see from the driver's seat of most cars. "
               "Next chapter we meet the real Fiesta, button by button.")
    body += a.svg(710, 610, s, 640)
    body += box("Find each number", legend(items, 3))
    body += box("Big rule", "<b>Right foot only</b> for both pedals. It pivots between gas and brake. Your left foot rests on the floor.")
    return page("Climb inside!", body, 1, ("color", "read"))


def directions():
    s = ""
    X, Y, S = 230, 310, 4.6
    s += a.car_top(X, Y, 0, S)
    for lx, ly, lab in [(-7.5, 1.5, "D"), (7.5, 1.5, ""), (-10, 11.5, ""), (0, 11.5, ""), (10, 11.5, "")]:
        cx, cy = X + lx * S, Y + ly * S
        s += a.rect(cx - 15, cy - 17, 30, 34, 9, 2.2) + (a.text(cx, cy + 6, lab, 15) if lab else "")
    s += a.text(X, 32, "FRONT", 22) + a.arrow(X, 112, X, 46, 3)
    s += a.text(X, 600, "BACK (rear)", 22) + a.arrow(X, 510, X, 572, 3)
    s += a.text(60, 300, "LEFT", 22) + a.text(60, 322, "driver's side", 12, weight=400) + a.arrow(132, 310, 104, 310, 3)
    s += a.text(400, 300, "RIGHT", 22) + a.text(400, 322, "passenger side", 12, weight=400) + a.arrow(328, 310, 356, 310, 3)
    s += a.star(60, 120, 14) + a.heart(400, 120, 1.6) + a.star(400, 500, 10) + a.flower(60, 470, 1)
    body = say("Car directions are always from the <b>driver's seat looking forward</b>, even when you stand outside. "
               "In the United States the driver sits on the left and we drive on the right side of the road.")
    body += '<div class="cols"><div>' + a.svg(460, 610, s, 340) + "</div><div>"
    body += box("Color + label", "<p>Color the driver's seat (D) <b>pink</b>.</p><p>Color the front passenger seat <b>purple</b>.</p>"
                "<p>Color the 3 back seats <b>yellow</b>.</p><p>Color the headlights <b>yellow</b> and the windows <b>light blue</b>.</p>")
    body += box("Seat belt basics", "<p>In Massachusetts <b>everyone in the car</b> must wear a seat belt, front and back.</p>"
                "<p>Lap part low across the hips. Shoulder part across the chest, never behind your back or under your arm.</p>"
                "<p>Kids ride in a car seat or booster until they are <b>8 years old</b> or taller than <b>57 inches</b>.</p>")
    body += box("Try it", "<p>Which side is the gas pedal on? <span class='blank'></span></p>"
                "<p>Which side of the road do we drive on? <span class='blank'></span></p>"
                "<p>How many seat belts in the Fiesta? <span class='blank short'></span></p>")
    body += "</div></div>"
    belt = (a.person(80, 90, 2.0) + a.line(58, 66, 98, 140, 5) + a.line(62, 128, 98, 128, 5)
            + a.text(220, 70, "shoulder belt: across", 14, "start", 400) + a.text(220, 92, "the chest", 14, "start", 400)
            + a.text(220, 130, "lap belt: low on the hips", 14, "start", 400)
            + a.person(560, 90, 2.0, wave=True) + a.text(560, 200, "buckled + happy!", 14, weight=400) + a.star(640, 60, 12) + a.heart(480, 60, 1.3))
    body += box("Color the belt red", a.svg(710, 210, belt, 560))
    return page("Front, back, left, right", body, 1, ("color", "write"), answers="right · right · 5")


def wordsearch():
    words = ["HOOD", "TIRE", "BRAKE", "GAS", "MIRROR", "WHEEL", "ENGINE", "SEATBELT", "HORN", "SIGNAL", "TRUNK", "GEAR"]
    grid, W = a.wordsearch(words, 13, 40, seed=5)
    s = grid
    body = say("Find all twelve car words. They go <b>across</b>, <b>down</b> or <b>slanted down-right</b>. Color each one a different color!")
    body += a.svg(W, W, s, 470)
    body += box("Words to find", '<div class="key">' + "".join(f'<span class="k"><span class="cb"></span>{w}</span>' for w in words) + "</div>")
    doodle = a.car_front(20, 20, 0.7, "wow") + a.star(170, 50, 14) + a.heart(220, 70, 1.4) + a.star(270, 40, 10)
    body += box("Bonus doodle", "Draw yourself in the driver's seat, waving!" + a.svg(710, 200, a.rect(10, 10, 690, 180, 20, 2) + a.g(doodle, 480, 10), 640))
    return page("Car word search", body, 1, ("find", "draw"))


def pages():
    return [outside(), how_it_moves(), cockpit(), directions(), wordsearch()]
