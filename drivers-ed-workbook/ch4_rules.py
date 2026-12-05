"""Chapter 4: Massachusetts rules of the road.

Numbers come from the Massachusetts Driver's Manual (revised April 2026) and,
where the manual is silent, Massachusetts General Laws chapters 89 and 90.
"""
import art as a
from kit import page, say, box, key, legend, blank, checks, mc


def speed():
    def spd(n, title, lines, pic):
        s = a.rect(4, 4, 330, 250, 24, 3) + pic
        s += a.sign_rect(270, 82, 78, 104, ["SPEED", "LIMIT"], 11, str(n))
        s += a.text(170, 192, title, 16)
        for i, l in enumerate(lines):
            s += a.text(170, 214 + i * 18, l, 12.5, weight=400)
        return a.svg(338, 258, s, 330)
    school = a.g(a.sign_pentagon(0, 0, 40, a.icon_school(0, 0, 1.4)), 70, 70) + a.person(150, 110, 1, True)
    town = a.house(20, 46, 0.75) + a.house(100, 52, 0.7) + a.house(180, 40, 0.75)
    country = a.tree(50, 90, 0.7) + a.tree(110, 96, 0.55) + a.house(150, 60, 0.6) + a.flower(40, 150, 0.7)
    hwy = (a.rect(20, 92, 200, 66, 0, 2.4) + a.lane_dash(20, 125, 200, True, 4, 5) + a.rect(20, 82, 200, 10, 3, 2)
           + a.car_top(90, 108, 90, 0.5) + a.car_top(160, 142, 90, 0.5))
    html = '<div class="grid" style="grid-template-columns:1fr 1fr;gap:6px 10px">'
    html += spd(20, "School zone", ["when signs or flashing", "lights say children are near"], school)
    html += spd(30, "Thickly settled", ["houses or shops less than", "200 feet apart for 1/4 mile"], town)
    html += spd(40, "Outside thickly settled", ["country roads, buildings", "far apart"], country)
    html += spd(50, "Divided highway", ["outside a thickly settled", "area, when no sign says"], hwy)
    html += "</div>"
    body = say("When there's <b>no speed sign</b>, Massachusetts law still has a limit. Learn these four! Color each sign's number a different color.")
    body += html
    body += '<div class="cols"><div>'
    body += box("Speed limit = the MOST", "It's the top speed when everything is perfect. In rain, snow, fog, dark or traffic, the safe speed is <b>lower</b>.")
    body += "</div><div>"
    body += box("Fun fact", "Some towns lowered thickly settled limits to <b>25</b>, so watch for signs. Near an <b>ice cream truck</b> with flashing lights, go slowly and watch for kids!")
    body += "</div></div>"
    body += a.band("road", 150, 5)
    return page("Speed limits without signs", body, 4, ("color", "read"))


def mini(cars, stop=True, signs=False, note=""):
    """A small crossroads with cars. cars: (direction coming from, label, signal)."""
    C, R = 170, 90
    s = a.intersection(C, C, 340, R, stop_lines=stop)
    pos = {"S": (C + R / 4, C + R / 2 + 46, 0), "W": (C - R / 2 - 46, C + R / 4, 90),
           "N": (C - R / 4, C - R / 2 - 46, 180), "E": (C + R / 2 + 46, C - R / 4, -90)}
    for frm, lab, sig in cars:
        x, y, rot = pos[frm]
        s += a.car_top(x, y, rot, 0.95, lab, sig)
    if signs:
        for x, y in [(C + R / 2 + 26, C + R / 2 + 26), (C - R / 2 - 26, C - R / 2 - 26), (C - R / 2 - 26, C + R / 2 + 26), (C + R / 2 + 26, C - R / 2 - 26)]:
            s += a.sign_stop(x, y, 15, "")
    return a.svg(340, 340, s, 220)


def right_of_way():
    rules = [("Four-way stop", "Everyone stops. Whoever stopped <b>first</b> goes first. If two stop at the same time, the car on the <b>left</b> lets the car on its <b>right</b> go."),
             ("No signs or lights", "Let a car that's already in the crossing, or coming from your <b>right</b>, go first."),
             ("Turning left", "Wait for cars coming straight at you, and for people walking and biking, to pass."),
             ("Driveway or parking lot", "Coming out onto a road? <b>Stop</b>, then wait until the road is clear."),
             ("Rotary (traffic circle)", "Cars already <b>in</b> the rotary go first. Go around to the right (counterclockwise)."),
             ("People walking", "Always stop for people in a crosswalk. By law you yield when they're on your half of the road or within 10 feet of it.")]
    html = "".join(f'<tr><td style="width:22px"><span class="dot"></span></td><td style="width:170px"><b>{t}</b></td><td>{d}</td></tr>' for t, d in rules)
    rot = a.circle(150, 150, 120) + a.circle(150, 150, 56, 2.6) + a.tree(150, 140, 0.45)
    rot += a.curve_arrow("M150 60 Q70 70 64 150", (64, 150), 95) + a.curve_arrow("M64 160 Q76 236 150 242", (150, 242), 0)
    rot += a.curve_arrow("M160 242 Q236 232 240 150", (240, 150), -90) + a.curve_arrow("M240 140 Q230 64 160 60", (160, 60), 180)
    body = say("<b>Right of way</b> means who goes first. Nobody “owns” it. The law only says who must <b>let the other go</b>. "
               "When in doubt, let them go. Being polite is always legal!")
    body += f'<table class="t">{html}</table>'
    body += '<div class="cols"><div>' + box("Color the rotary", a.svg(300, 300, rot, 230) + "<p class='tiny center'>Draw a car going around, following the arrows.</p>") + "</div><div>"
    body += box("Remember", checks(["Eye contact helps. Wave them on, or wait for their wave.",
                                    "Never go just because you have the right of way. Check that they're actually stopping!",
                                    "Never block a crossing. If you can't get all the way through, wait before it."]))
    body += "</div></div>"
    body += a.band("city", 190, 7)
    return page("Who goes first?", body, 4, ("color", "read"))


def puzzles():
    p1 = mini([("S", "A", ""), ("W", "B", "")], signs=True)
    p2 = mini([("S", "A", ""), ("E", "B", "")], stop=False)
    p3 = mini([("S", "A", "L"), ("N", "B", "")], stop=False)
    p4 = mini([("S", "A", ""), ("W", "B", ""), ("N", "C", "")], signs=True)
    cells = [(p1, "Four-way stop. A and B stop at the <b>same moment</b>. Who goes first?"),
             (p2, "No signs. A and B arrive at the <b>same moment</b>. Who goes first?"),
             (p3, "A is turning <b>left</b> (see the blinker stars). B is going straight. Who goes first?"),
             (p4, "Four-way stop. C stopped first, then B, then A. Write the order:")]
    html = '<div class="grid" style="grid-template-columns:1fr 1fr;gap:10px">'
    for svgb, q in cells:
        html += f'<div class="card">{svgb}<p>{q}</p><p>{blank()}</p></div>'
    html += "</div>"
    body = say("Puzzle time! Every car's front is the end with the headlights. Imagine sitting in each car: which side is its <b>right</b>?", "wow")
    body += html
    body += key([("Car A", "pink"), ("Car B", "blue"), ("Car C", "yellow"), ("Stop signs", "red")])
    return page("Right-of-way puzzles", body, 4, ("game", "color"), answers="1: A (it's on B's right) · 2: B (it's on A's right) · 3: B · 4: C, B, A")


def sharing():
    s = a.rect(0, 92, 710, 48, 0, 2.6) + a.rect(0, 340, 710, 40, 0, 2.6)
    s += a.rect(0, 140, 710, 200, 0, 3) + a.lane_dash(0, 240, 710, True, 10, 6)
    s += a.car_top(230, 290, 90, 1.5) + a.bike_top(380, 306, 90, 1.5)
    s += a.arrow(270, 330, 270, 316, 2) + a.line(250, 330, 380, 330, 2, "6 5") + a.text(320, 350, "4 feet or more", 13)
    s += a.crosswalk(560, 142, 196, False, 6, 56) + a.person(588, 220, 1.1, wave=True) + a.person(500, 110, 0.9)
    s += a.tree(60, 50, 0.55) + a.tree(680, 50, 0.5) + a.house(380, 20, 0.6)
    body = say("Roads are shared with people walking, biking, scooting and riding motorcycles. They have no metal box around them, so <b>you</b> look out for them.")
    body += a.svg(710, 390, s, 640)
    body += '<div class="cols"><div>'
    body += box("Walkers", "<ul><li>Stop for people in crosswalks.</li><li>Never pass a car that's stopped at a crosswalk: someone may be crossing in front of it.</li>"
                "<li>Watch for kids near schools, parks and parked cars.</li></ul>")
    body += box("Motorcycles", "<ul><li>They're small, so they're easy to miss in mirrors. Look twice.</li><li>Leave at least <b>4 seconds</b> behind one.</li></ul>")
    body += "</div><div>"
    body += box("Bikes", "<ul><li>Massachusetts law: pass bikes and walkers with at least <b>4 feet</b> of space, and slow down.</li>"
                "<li>Bike lanes are for bikes. Don't drive or park in them.</li>"
                "<li>Before opening your door, use the <b>Dutch Reach</b>: open it with your <i>far</i> hand. It turns your body so you see bikes coming.</li></ul>")
    body += "</div></div>"
    body += key([("Bike rider", "green"), ("People walking", "any colors"), ("The 4 feet of space", "yellow")])
    body += a.band("garden", 110, 2)
    return page("Sharing the road", body, 4, ("color", "read"))


def bus_and_sirens():
    s = a.rect(0, 250, 710, 70, 0, 2.6) + a.rect(0, 20, 710, 230, 0, 3) + a.lane_dash(0, 135, 710, True, 10, 6)
    s += a.bus_top(340, 78, 90, 0.85) + a.car_top(130, 80, 90, 1.2) + a.car_top(560, 190, -90, 1.2)
    s += a.person(400, 290, 0.9, True) + a.person(440, 292, 0.8)
    s += a.text(130, 40, "STOP", 14) + a.text(560, 240, "STOP too!", 14)
    body = say("Two times you <b>always</b> make way: for school buses with flashing red lights, and for emergency vehicles with sirens or flashing lights.")
    body += a.svg(710, 330, s, 600)
    body += '<div class="cols"><div>'
    body += box("School buses", "<ul><li>Red lights flashing or stop arm out: <b>stop</b>, whichever direction you're going.</li>"
                "<li>Stay stopped until the lights turn off and the stop arm folds in.</li>"
                "<li>The only exception: you're on the other side of a divided highway with a barrier in the middle.</li>"
                "<li>First time breaking this rule: a <b>$250</b> fine, and you might lose your license.</li></ul>")
    body += "</div><div>"
    body += box("Sirens and flashing lights", "<ul><li>Pull over to the <b>right</b> and stop.</li><li>Never stop <b>inside</b> an intersection: go through first, then pull over.</li>"
                "<li>Don't follow a fire truck closer than <b>300 feet</b>.</li><li><b>Move Over law:</b> passing a stopped emergency or road crew vehicle? Slow down, and change lanes away from it if it's safe.</li></ul>")
    body += "</div></div>"
    body += key([("School bus", "yellow"), ("Bus lights + stop arm", "red"), ("Cars that must stop", "any color"), ("Kids", "any colors")])
    body += a.band("stars", 190, 3)
    return page("Buses and sirens", body, 4, ("color", "read"))


def space():
    s = a.rect(0, 30, 710, 120, 0, 3)
    s += a.car_top(560, 90, 90, 1.3) + a.car_top(170, 90, 90, 1.3)
    s += a.post(460, 10, 70) + a.circle(460, 10, 14, 2.4)
    for i, t in enumerate(["one-", "thousand-", "one, two, three"]):
        pass
    s += a.text(330, 175, "When their back bumper passes the pole, count: one-thousand-one, one-thousand-two, one-thousand-three.", 12, weight=400)
    s += a.text(330, 195, "If you reach the pole before you finish, you're too close!", 12)
    s += a.rect(0, 220, 710, 100, 0, 3)
    for x in range(380, 700, 30):
        s += a.rect(x, 230, 12, 80, 2, 1.6)
    s += a.rect(370, 245, 330, 8, 2, 2) + a.rect(370, 287, 330, 8, 2, 2)
    s += a.car_top(150, 270, 90, 1.2) + a.line(220, 330, 370, 330, 2, "6 5") + a.text(295, 350, "at least 15 feet", 13)
    s += a.post(335, 262, 40) + a.g(a.sign_crossbuck(0, 0, 70), 335, 262)
    body = say("Cars can't stop instantly. Leaving <b>space</b> around you gives you time to react. The Massachusetts manual uses the <b>3-second rule</b>.")
    body += a.svg(710, 365, s, 640)
    body += '<div class="cols"><div>'
    body += box("How many seconds?", '<table class="t"><tr><td>Behind a car, nice weather</td><td><b>3</b> or more</td></tr>'
                '<tr><td>Behind a motorcycle</td><td><b>4</b></td></tr><tr><td>Behind big road machines</td><td><b>10</b></td></tr>'
                '<tr><td>Rain, snow, dark</td><td>more!</td></tr></table>')
    body += "</div><div>"
    body += box("Railroad crossings", "<ul><li>Lights flashing or gate down: stop at least <b>15 feet</b> before the gate or light post.</li>"
                "<li>Never drive around a lowered gate.</li><li>Only cross when there's room for your whole car on the other side.</li></ul>")
    body += "</div></div>"
    body += box("Try it as a passenger", f"Count the seconds behind the car in front. Seconds I counted: {blank('short')} {blank('short')} {blank('short')}")
    body += a.band("road", 190, 8)
    return page("Space around the car", body, 4, ("color", "game"))


def big_three():
    s = ""
    phone = a.rect(0, 0, 70, 120, 14, 3) + a.rect(8, 14, 54, 84, 4, 2) + a.circle(35, 108, 5, 1.6)
    s += a.g(phone, 60, 30) + a.circle(95, 90, 72, 7, "none") + a.line(45, 140, 145, 40, 7)
    s += a.g(a.rect(0, 0, 54, 110, 10, 3) + a.rect(16, -24, 22, 26, 4, 2.6) + a.rect(8, 40, 38, 40, 4, 2), 330, 40)
    s += a.circle(357, 90, 72, 7, "none") + a.line(307, 140, 407, 40, 7)
    s += a.person(600, 90, 1.6, True) + a.line(584, 70, 618, 120, 5) + a.text(600, 200, "buckle up!", 15)
    s += a.text(95, 200, "no phone in your hand", 15) + a.text(357, 200, "no drinking + driving", 15)
    body = say("Three rules that keep you, and everyone else, alive. Color the two red “no” circles and the seat belt.")
    body += a.svg(710, 215, s, 620)
    body += '<div class="cols"><div>'
    body += box("Phones", "<p><b>Hands-free only.</b> The phone must be mounted, and one tap or your voice to start. No holding it, even at a red light.</p>"
                "<p>Set up your map and music <b>before</b> you start driving.</p>"
                "<p>Fines: $100, then $250, then $500.</p>")
    body += "</div><div>"
    body += box("Alcohol and drugs", "<p>Limit for drivers 21+: <b>0.08</b> blood alcohol. Under 21: <b>0.02</b>, which is about one drink.</p>"
                "<p>Only <b>time</b> sobers you up. Coffee and cold showers don't.</p>"
                "<p><b>Implied consent:</b> by driving, you agree to a breath test. Refusing means losing your license right away.</p>"
                "<p>No open alcohol containers anywhere in the car, even if a passenger holds one.</p>")
    body += "</div></div>"
    body += box("Seat belts", "Everyone, every seat, every trip. Drivers can be fined for passengers aged 12 to 15 who aren't buckled.")
    body += box("My pledge", f"I, {blank('long')}, promise to keep my phone away, never drive impaired, and buckle up every time."
                f" &nbsp; Signed: {blank('long')}")
    body += a.band("stars", 190, 12)
    return page("The big three", body, 4, ("color", "write"))


def parking():
    def hill(up, curb, title):
        s = a.rect(4, 4, 220, 200, 20, 2.6)
        if up:
            s += a.line(14, 170, 214, 90, 3) + a.g(a.car_side(0, 0, 0.42, cute=False), 70, 92, 1, -21.8)
        else:
            s += a.line(14, 90, 214, 170, 3) + a.g(a.car_side(0, 0, 0.42, cute=False), 50, 66, 1, 21.8)
        # top view of wheels next to curb at bottom
        s += a.line(30, 190, 200, 190, 4 if curb else 1.6, "" if curb else "6 6")
        s += a.text(115, 202, "curb" if curb else "edge, no curb", 10, weight=400)
        ang = (-30 if up else 30) if curb else 30
        s += a.g(a.rect(-6, -14, 12, 28, 3, 2.2), 90, 160, 1, ang) + a.g(a.rect(-6, -14, 12, 28, 3, 2.2), 140, 160, 1, ang)
        return f'<div class="card">{a.svg(228, 210, s, 200)}<b>{title}</b></div>'
    html = '<div class="grid" style="grid-template-columns:repeat(3,1fr)">'
    html += hill(True, True, "Uphill with a curb: turn wheels AWAY from the curb")
    html += hill(False, True, "Downhill with a curb: turn wheels TOWARD the curb")
    html += hill(True, False, "No curb, up or down: turn wheels toward the road edge")
    html += "</div>"
    s = a.rect(0, 0, 710, 140, 0, 3) + a.rect(0, 140, 710, 40, 0, 2.6)
    s += a.g(a.rect(-10, -26, 20, 34, 6, 2.4) + a.ellipse(0, -28, 12, 6, 2.2) + a.rect(-16, -10, 32, 8, 3, 2), 140, 170)
    s += a.car_top(260, 110, 90, 1.1) + a.line(150, 60, 222, 60, 2, "6 5") + a.text(186, 50, "10 ft", 13)
    s += a.crosswalk(560, 0, 140, False, 4, 50) + a.car_top(460, 110, 90, 1.1) + a.line(500, 60, 556, 60, 2, "6 5") + a.text(528, 50, "20 ft", 13)
    s += a.text(140, 215, "fire hydrant", 12, weight=400) + a.text(585, 215, "intersection / crosswalk", 12, weight=400)
    body = say("Parking has rules too, so fire trucks, buses and walkers can always get through.")
    body += a.svg(710, 225, s, 620)
    body += box("Don't park", '<div class="key">' + "".join(f'<span class="k"><span class="dot"></span>{t}</span>' for t in
                ["within <b>10 ft</b> of a fire hydrant", "within <b>20 ft</b> of an intersection", "in a crosswalk", "in front of a driveway or ramp",
                 "at a bus stop", "in a bike lane", "on a sidewalk", "more than <b>12 inches</b> from the curb"]) + "</div>")
    body += html
    body += box("Why turn the wheels?", "If the brakes ever let go, the tires roll into the curb or off the road instead of into traffic. "
                "Always set the parking brake too.")
    return page("Parking rules", body, 4, ("color", "read"))


def oops():
    body = say("Two moments that feel scary but have simple steps: being pulled over, and a crash. Practice the steps now so they're automatic later.", "sad")
    body += '<div class="cols"><div>'
    body += box("Blue lights behind you", "<ol><li>Signal and pull over to the <b>right</b> safely.</li><li>Engine and radio off.</li>"
                "<li>Stay in the car. At night, turn on the inside light.</li><li>Hands on the steering wheel where they can be seen.</li>"
                "<li>Wait for the officer to ask for your <b>license and registration</b>, then reach for them.</li></ol>")
    body += "</div><div>"
    body += box("After a crash", "<ol><li><b>Stop.</b> Leaving is against the law.</li><li>Check for injuries. Call 911 if anyone is hurt.</li>"
                "<li>Move out of traffic if you can. Hazard lights on.</li><li>Swap names, license, registration and insurance info.</li>"
                "<li>Someone hurt, or more than <b>$1,000</b> damage? File a crash report within <b>5 days</b> with the RMV, the police and the insurance company.</li></ol>")
    body += "</div></div>"
    s = a.car_side(80, 20, 1.2, mood="smile") + a.g(a.rect(0, 0, 50, 22, 6, 2.4) + a.ellipse(25, -2, 16, 6, 2), 170, 18)
    s += a.car_side(400, 20, 1.2, mood="wow") + a.g(a.WARNING_ICONS["signal"](), 520, 20, 1.4)
    s += a.rect(0, 166, 710, 8, 4, 2) + a.text(220, 200, "police car: color the light blue", 13, weight=400) + a.text(540, 200, "hazard lights on", 13, weight=400)
    body += a.svg(710, 210, s, 620)
    body += box("Glovebox kit check", checks(["Registration card", "Insurance information", "Pen and paper", "Phone charger", "Flashlight"]))
    body += a.band("city", 190, 4)
    return page("Pulled over or a crash", body, 4, ("color", "read"))


def maze_page():
    m, W, H = a.maze(14, 12, 40, seed=11)
    s = a.g(m, 30, 40)
    s += a.car_top(30 + 20, 40 + 20, 90, 0.4) + a.text(50, 26, "START", 13)
    s += a.g(a.rect(-34, -20, 68, 40, 8, 2.4) + a.text(0, 6, "RMV", 15), 30 + W + 44, 40 + H - 20)
    body = say("Help me find the way to the RMV for my road test! No crossing walls (that's like crossing a double yellow line).")
    body += a.svg(W + 140, H + 70, s, 600)
    body += a.band("garden", 140, 9)
    return page("Maze to the RMV", body, 4, ("maze", "color"))


def pages():
    return [speed(), right_of_way(), puzzles(), sharing(), bus_and_sirens(), space(), big_three(), parking(), oops(), maze_page()]
