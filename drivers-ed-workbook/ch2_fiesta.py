"""Chapter 2: the 2019 Ford Fiesta SE, part by part.

Facts come from the 2019 Fiesta Owner's Manual (US, KE8J 19A321 AA) and Ford's
2019 Fiesta brochure. Where the manual only shows a part's location in a
picture, the page asks the reader to find it in the car rather than saying where.
"""
import art as a
from kit import page, say, box, key, legend, blank, checks


def meet():
    s = a.sun(620, 60, 30) + a.cloud(40, 30, 0.9) + a.cloud(300, 10, 0.6)
    s += a.car_side(60, 70, 2.45, mood="smile")
    s += a.rect(0, 360, 710, 10, 5, 2.4)
    s += a.heart(40, 200, 1.4) + a.star(660, 200, 14) + a.flower(30, 300, 1) + a.flower(680, 300, 1)
    s += a.rect(220, 385, 270, 46, 22, 2.6) + a.hollow(355, 420, "Fifi the Fiesta", 30)
    body = say("Hi again! I'm a <b>2019 Ford Fiesta SE</b>. “SE” is my trim level, which is the list of features I came with. "
               "Some Fiestas are <b>hatchbacks</b> (the back lifts up) and some are <b>sedans</b> (a separate trunk). Which am I?")
    body += a.svg(710, 440, s, 640)
    facts = [("Engine", "1.6 liter, 4 cylinders, 120 horsepower"), ("Wheels that drive", "the front two (front-wheel drive)"),
             ("Gas tank", "12.4 gallons"), ("Gas to buy", "Regular unleaded, 87 octane"),
             ("Length", "hatchback 159.7 in · sedan 173.5 in"), ("Width with mirrors", "77.8 in"),
             ("Airbags", "7"), ("Seats", "5")]
    rows = "".join(f"<tr><td><b>{k}</b></td><td>{v}</td></tr>" for k, v in facts)
    body += '<div class="cols"><div>' + box("Fact card", f'<table class="t">{rows}</table>') + "</div><div>"
    body += box("About MY Fiesta", f"<p>Circle one: &nbsp; <b>hatchback</b> &nbsp; / &nbsp; <b>sedan</b></p>"
                f"<p>Color: {blank()}</p><p>License plate: {blank()}</p><p>Miles on it today: {blank()}</p>"
                f"<p>Find the miles on the dashboard. It's called the <b>odometer</b>.</p>")
    body += "</div></div>"
    body += key([("Fifi", "the real car's color"), ("Windows", "light blue"), ("Name tag", "rainbow")])
    return page("Meet your Fiesta", body, 2, ("color", "go", "write"))


def pedals():
    s = a.rect(20, 10, 670, 250, 28, 3) + a.text(355, 40, "the floor of YOUR Fiesta: it's an automatic!", 16)
    s += a.pedal(170, 80, 130, 130) + a.pedal(430, 66, 70, 150)
    s += a.text(235, 240, "BRAKE: wide", 14) + a.text(465, 240, "GAS: tall and thin", 14)
    s += a.rect(50, 120, 70, 90, 12, 2.4) + a.text(85, 240, "left foot rests", 12, weight=400)
    s += a.star(620, 110, 14) + a.heart(610, 180, 1.2) + a.star(110, 80, 10)
    body = say("Your Fiesta is an <b>automatic</b>: it changes gears all by itself. That means only <b>two pedals</b> on the floor. "
               "Sit in the driver's seat and look down. Found them?", "wow")
    body += a.svg(710, 270, s, 640)
    body += '<div class="cols"><div>'
    body += box("One foot does it all", "<p>Your <b>right foot</b> works <b>both</b> pedals. It moves back and forth between them.</p>"
                "<p>Your <b>left foot</b> takes a nap on the floor. Never use two feet: you could press both pedals at once.</p>"
                "<p>Keep your <b>heel</b> on the floor and pivot between the pedals.</p>")
    body += "</div><div>"
    body += box("Fiesta helpers", "<p><b>Hill Start Assist:</b> on a slope the car holds the brakes for a few seconds after you lift "
                "your foot, so you can move to the gas without rolling back.</p>"
                "<p>Lifting off the gas feels like gentle braking. That's normal.</p>"
                "<p>Take your foot off the brake in <b>D</b> and the car <b>creeps</b> forward slowly, even without gas.</p>")
    body += "</div></div>"
    body += box("Go to the car (engine OFF)", checks(["Right heel on the floor in front of the brake. Swing your toes to the gas, then back. Do it 10 times!",
                                                    "Press the brake a few times. With the engine off it gets <b>hard</b> to push. That's normal.",
                                                    "Where does my left foot rest? " + blank("long")]))
    body += key([("Brake", "red"), ("Gas", "green"), ("Resting left foot", "your favorite color")])
    body += a.band("road", 180, 7)
    return page("Gas and brake", body, 2, ("go", "color"))


def key_start():
    # key
    s = a.g(a.circle(0, 0, 40) + a.circle(0, -18, 7, 2) + a.rect(-14, 6, 28, 20, 6, 2)
            + a.rect(34, -11, 130, 22, 4) + a.path("M60 11 L68 20 L80 11 L92 20 L104 11 L116 20 L128 11", 2.4, "none"), 70, 110)
    s += a.text(150, 190, "the Fiesta SE uses a key that you turn", 13, weight=400)
    # ignition dial
    cx, cy = 520, 110
    s += a.circle(cx, cy, 78) + a.circle(cx, cy, 30, 2.6) + a.rect(cx - 6, cy - 22, 12, 44, 3, 2)
    for lab, ang, name in [("A", -160, "off"), ("B", -115, "accessory"), ("C", -70, "on"), ("D", -15, "START")]:
        import math
        r = math.radians(ang)
        x, y = cx + 56 * math.cos(r), cy + 56 * math.sin(r)
        s += a.circle(x, y, 14, 2.2) + a.text(x, y + 5, lab, 14)
        s += a.text(cx + 112 * math.cos(r), cy + 112 * math.sin(r) + 5, name, 13, weight=400)
    s += a.curve_arrow(f"M{cx - 50} {cy + 60} Q{cx} {cy + 96} {cx + 50} {cy + 60}", (cx + 50, cy + 60), -40)
    body = say("Turning the key clicks through four positions. The owner's manual calls them <b>A, B, C and D</b>.")
    body += a.svg(710, 220, s, 660)
    body += legend([("A", "Off", "engine off; the key comes out here"), ("B", "Accessory", "radio works, engine off"),
                    ("C", "On", "dashboard lights come on: the key sits here while you drive"),
                    ("D", "Start", "hold just until the engine starts, then let go; it springs back to C")], 2)
    body += '<div class="cols"><div>'
    body += box("Start an automatic", "<ol><li>Seat belt on.</li><li>Gear selector in <b>P</b> (Park).</li><li>Right foot <b>on the brake</b>.</li>"
                "<li>Turn the key to <b>D</b>, let go when the engine runs.</li><li>Look at the dashboard: lights should go out after a moment.</li></ol>")
    body += "</div><div>"
    body += box("Turn it off", "<ol><li>Come to a full stop, foot <b>on the brake</b>.</li><li>Shift to <b>P</b>.</li>"
                "<li>Pull up the <b>parking brake</b>.</li><li>Turn the key back to <b>A</b> and take it out.</li><li>Lights off, then unbuckle.</li></ol>")
    body += "</div></div>"
    body += box("Go to the car (engine stays OFF)", checks(["Put the key in and turn it to <b>B</b>. What turns on? " + blank("long"),
                "Turn it to <b>C</b>. Count the little dashboard lights that glow: " + blank("short"),
                "Turn it back to <b>A</b> and take the key out."]))
    body += key([("Key", "silver or gray"), ("Letter A", "red"), ("Letter C", "green"), ("Letter D", "yellow")])
    body += a.band("parking", 170, 8)
    return page("The key and starting up", body, 2, ("color", "go", "read"))


def gears():
    # automatic shifter
    s = a.path("M40 400 L40 120 Q40 90 70 90 L250 90 Q280 90 280 120 L280 400 Z", 3)
    s += a.rect(120, 110, 30, 260, 14, 2.4)
    for i, L in enumerate("PRNDS"):
        y = 140 + i * 50
        s += a.circle(205, y, 19, 2.4) + a.hollow(205, y + 10, L, 28, sw=1.2)
    s += a.rect(100, 40, 70, 120, 26, 3) + a.rect(120, 30, 30, 20, 8, 2.4)
    s += a.text(135, 26, "button", 12, weight=400) + a.rect(176, 64, 20, 30, 6, 2) + a.text(186, 76, "+", 12) + a.text(186, 92, "–", 12)
    s += a.text(160, 425, "AUTOMATIC", 15)
    # match-up: situations on the right, draw a line to the letter
    jobs = ["Parked at the store", "Backing out of a driveway", "Being pushed in a car wash", "Driving down the street", "Picking gears myself"]
    for i, job in enumerate(jobs):
        y = 118 + i * 50
        s += a.rect(380, y, 280, 40, 14, 2.4) + a.text(520, y + 26, job, 13.5, weight=400) + a.circle(372, y + 20, 6, 2, a.K)
    s += a.text(520, 90, "draw a line to the right letter", 14)
    s += a.star(640, 50, 12) + a.heart(400, 400, 1.2) + a.star(640, 400, 10)
    body = say("The <b>gear selector</b> sits between the front seats. It tells the car what to do: stay parked, back up or go forward.")
    body += a.svg(710, 440, s, 560)
    body += '<div class="cols"><div>'
    body += box("Automatic letters", legend([("P", "Park", "locks the wheels. Start and finish here."), ("R", "Reverse", "backs up. The camera turns on."),
                ("N", "Neutral", "wheels roll free, no power"), ("D", "Drive", "forward. Most of your driving."),
                ("S", "Sport", "you pick gears with the + and – buttons")], 1)
                + "<p class='tiny'>Press the <b>button on the front of the lever</b> to move between positions. Always come to a full stop before changing between D and R.</p>")
    body += "</div><div>"
    body += box("Shifting rules", "<ul><li>Foot <b>on the brake</b> before you move the lever out of P.</li>"
                "<li><b>Full stop</b> before going from D to R or R to D.</li><li>Finish every drive in <b>P</b>, then the parking brake.</li>"
                "<li>The car is a 6-speed automatic. In D it picks all 6 gears for you!</li></ul>")
    body += "</div></div>"
    body += key([("P", "red"), ("R", "orange"), ("N", "yellow"), ("D", "green"), ("S", "blue")])
    body += a.band("garden", 170, 9)
    return page("Gears", body, 2, ("color", "go", "match"), answers="store P · driveway R · car wash N · street D · picking gears S")


def stalks():
    s = a.steering_wheel(355, 200, 120)
    # left stalk
    s += a.path("M232 210 L80 196 Q66 196 66 210 Q66 224 80 224 L232 220 Z", 3)
    s += a.fat_arrow(95, 182, 60, -90) + a.fat_arrow(95, 238, 60, 90)
    s += a.text(125, 150, "UP = right turn", 14, "start", 400) + a.text(125, 280, "DOWN = left turn", 14, "start", 400)
    s += a.text(30, 340, "pull toward you = high beams", 13, "start", 400)
    # right stalk
    s += a.path("M478 210 L630 196 Q644 196 644 210 Q644 224 630 224 L478 220 Z", 3)
    s += a.rect(560, 199, 24, 22, 4, 2)
    s += a.text(590, 140, "WIPERS", 15) + a.text(590, 300, "pull = wash", 13, weight=400)
    s += a.text(355, 380, "Turn-signal lever on the left · wiper lever on the right", 13, weight=400)
    body = say("Two <b>stalks</b> (levers) stick out from behind the steering wheel. You can work them without letting go of the wheel.")
    body += a.svg(710, 400, s, 600)
    body += '<div class="cols"><div>'
    body += box("Left lever: signals + high beams", "<ul><li>Push <b>up</b> to signal right, <b>down</b> to signal left. "
                "It's the same way the top of the steering wheel turns.</li><li>A quick <b>tap</b> flashes 3 times: perfect for changing lanes.</li>"
                "<li>Pull it <b>all the way toward you</b>: high beams on. Again: off.</li><li>Pull <b>slightly</b> and let go to flash them.</li></ul>")
    body += "</div><div>"
    body += box("Right lever: wipers", "<ul><li>Positions: <b>single wipe</b>, <b>intermittent</b> (a twist control sets how often), "
                "<b>normal</b>, <b>high</b>.</li><li><b>Pull toward you</b> to squirt washer fluid (10 seconds max).</li>"
                "<li>Hatchbacks have a <b>rear wiper</b> too. It wipes by itself in reverse when the front wipers are on.</li></ul>")
    body += "</div></div>"
    body += box("Go to the car", checks(["Signal left, then right. Listen for the tick-tock!", "Tap for a 3-flash lane change signal.",
                                         "With the key at C, do one single wipe."]))
    body += box("Up or down?", f"<p>Turning left at the corner: {blank()} &nbsp;&nbsp; Moving into the lane on your right: {blank()} &nbsp;&nbsp; Pulling over to the right curb: {blank()}</p>")
    return page("The two stalks", body, 2, ("color", "go"), answers="down · up · up")


def lights_dial():
    import math
    s = a.circle(180, 170, 120) + a.circle(180, 170, 44, 2.6) + a.rect(174, 130, 12, 80, 4, 2.4)
    for i, (lab, name) in enumerate([("O", "Off"), ("P", "parking lamps"), ("H", "headlamps"), ("A", "AUTO")]):
        ang = math.radians(-150 + i * 40)
        x, y = 180 + 84 * math.cos(ang), 170 + 84 * math.sin(ang)
        s += a.circle(x, y, 17, 2.2) + a.text(x, y + 5, lab, 15)
    s += a.text(180, 320, "the lighting control dial", 14, weight=400)
    s += a.g(a.rect(0, 0, 280, 220, 22, 3) + a.text(140, 30, "AUTO lamps", 17)
             + a.text(140, 58, "turn on by themselves when", 13, weight=400) + a.text(140, 78, "it gets dark, and when", 13, weight=400)
             + a.text(140, 98, "the wipers run", 13, weight=400) + a.sun(70, 160, 20) + a.arrow(110, 160, 170, 160, 3)
             + a.path("M210 140 Q190 160 210 180 Q230 182 240 170 Q222 166 222 150 Q222 140 230 132 Q218 128 210 140 Z", 2.4), 400, 60)
    body = say("Lights help <b>you see</b> and help <b>others see you</b>. The Fiesta has a <b>dial</b> for them, which you turn. "
               "Find it in the car and color its spot on your own sketch below.")
    body += a.svg(710, 340, s, 600)
    body += legend([("O", "Off", ""), ("P", "Parking lamps", "small lights only, for parked cars, not for driving"),
                    ("H", "Headlamps", "real driving lights"), ("A", "Autolamps", "the car decides. Easiest setting!")], 2)
    body += box("Massachusetts says: headlights ON", "<ul><li>from <b>half an hour after sunset</b> to half an hour before sunrise</li>"
                "<li>any time your <b>wipers</b> are on</li><li>when you can't see <b>500 feet</b> ahead (fog, snow, heavy rain)</li>"
                "<li>in tunnels</li></ul><p>Switch high beams <b>off</b> within <b>500 feet</b> of an oncoming car and <b>200 feet</b> when following one.</p>")
    body += box("Where is the dial in my Fiesta?", "Draw the steering wheel and put a star where the dial is."
                + a.svg(710, 260, a.rect(10, 10, 690, 240, 18, 2) + a.star(670, 40, 12) + a.heart(40, 220, 1.2), 640))
    return page("Lights", body, 2, ("color", "go", "draw"))


def dashboard():
    s = a.rect(10, 10, 690, 260, 60, 3)
    s += a.gauge(165, 140, 105, ["0", "1", "2", "3", "4", "5", "6", "7"], needle=0.12, title="RPM x1000")
    s += a.gauge(545, 140, 105, ["0", "20", "40", "60", "80", "100", "120"], needle=0.3, title="MPH")
    s += a.rect(290, 60, 130, 160, 18, 2.6) + a.text(355, 90, "info display", 12, weight=400)
    s += a.text(312, 130, "E", 13) + a.text(398, 130, "F", 13) + a.rect(322, 120, 66, 10, 3, 1.6)
    s += a.g(a.WARNING_ICONS["fuel"](), 355, 160, 0.8) + a.poly([(374, 152), (384, 160), (374, 168)], 1.4)
    s += a.text(312, 200, "C", 13) + a.text(398, 200, "H", 13) + a.rect(322, 190, 66, 10, 3, 1.6)
    body = say("The dashboard is the car talking to you. The Fiesta has a <b>tachometer</b>, a <b>speedometer</b>, and an "
               "<b>information display</b> in the middle with the fuel and engine-temperature gauges.")
    body += a.svg(710, 280, s, 640)
    body += legend([(1, "Tachometer", "how fast the engine spins (RPM). Your automatic shifts by itself, so just glance at it."),
                    (2, "Speedometer", "how fast you are going in miles per hour. The one to watch!"),
                    (3, "Fuel gauge", "E is empty, F is full."), (4, "Fuel arrow", "the little arrow next to the pump picture points to the side your gas door is on")], 2)
    body += box("Go to the car", f"<p>My gas door is on the <span class='blank'></span> side (check the arrow!).</p>"
                f"<p>Which side is the speedometer on? <span class='blank'></span> &nbsp; The tachometer? <span class='blank'></span></p>")
    body += box("Fun fact", "Lifting off the gas in an automatic Fiesta feels like light braking. That's the gearbox, not a problem.")
    body += key([("Speedometer", "blue"), ("Tachometer", "purple"), ("Needles", "red"), ("Fuel arrow", "green")])
    body += a.band("road", 200, 4)
    return page("The dashboard", body, 2, ("color", "go"))


def warning_lights():
    groups = [("red", "Stop safely and get help soon", [("seatbelt", "Fasten seat belt"), ("oil", "Oil pressure low"),
                                                         ("battery", "Charging problem"), ("temp", "Engine too hot"),
                                                         ("brake", "Brake system"), ("airbag", "Airbag problem"), ("door", "Door open")]),
              ("yellow/amber", "Check soon", [("engine", "Check engine"), ("tire", "Low tire pressure"), ("abs", "ABS problem"),
                                             ("stability", "Stability control"), ("fuel", "Low fuel")]),
              ("green or blue", "Just letting you know", [("signal", "Turn signals (green)"), ("highbeam", "High beams (blue)")])]
    html = ""
    for col, what, icons in groups:
        cells = "".join(f'<div class="card">{a.svg(60, 52, a.warning_icon(n, 30, 26, 1, True), 70)}<span class="tiny">{lab}</span></div>' for n, lab in icons)
        html += box(f"Color these {col}: {what}", f'<div class="grid" style="grid-template-columns:repeat(7,1fr);gap:5px">{cells}</div>')
    body = say("When you turn the key to <b>C</b>, lots of little pictures light up for a second. That's the car checking its bulbs. "
               "If one stays on while you drive, it means something. Their color tells you how urgent.")
    body += html
    body += box("What to do", "<p><b>Red light while driving:</b> pull over somewhere safe, stop, and call a grown-up or roadside help.</p>"
                "<p><b>Yellow light:</b> you can usually keep going carefully. Tell the car's owner and check the owner's manual.</p>"
                "<p><b>Tire pressure light</b> in cold weather is very common: the air shrinks when it's cold. Get the tires filled.</p>")
    body += box("Quiz", f"<p>A red thermometer light comes on. What should you do? {blank('long')}</p>")
    body += a.band("stars", 150, 6)
    return page("Warning lights", body, 2, ("color", "read"), answers="pull over safely, stop, get help (engine too hot)")


def hunt():
    items = ["Hazard flasher button (red triangle). It's on the instrument panel.", "Lighting control dial",
             "Hood release lever (usually low, near the driver's knees)", "Power mirror controls (pick L or R, then push the arrows)",
             "Door lock switch (near the radio)", "Parking brake: a hand lever. Pull up = on.",
             "Seat levers (find all of them!)", "Steering wheel lever (unlocks tilt and in/out)",
             "Horn (press the middle of the steering wheel)", "Rear window defrost button", "Air recirculation button",
             "A/C button", "Interior mirror night tab (pull toward you)", "Fuel door: on the side the arrow says",
             "Backup camera screen", "Tire pressure label on the driver's door edge or door frame"]
    rows = "".join(f'<tr><td style="width:26px"><span class="cb"></span></td><td>{t}</td><td style="width:60px"><span class="dot"></span> <span class="dot"></span></td></tr>' for t in items)
    body = say("Scavenger hunt! Sit in the parked car with the <b>engine off</b>. Tick each thing when you find it. "
               "Then color the two circles: <b>first circle</b> when you can find it, <b>second</b> when you can find it with your eyes closed.", "wow")
    body += f'<table class="t">{rows}</table>'
    body += box("Parking brake how-to", "To <b>set</b> it: pull the lever up. To <b>release</b> it: pull up a little, press the button on the end, "
                "and push it all the way down. Massachusetts road testers need a parking brake they can reach from the passenger seat. "
                "A hand lever between the front seats is just right.")
    body += a.band("parking", 190)
    return page("Fiesta scavenger hunt", body, 2, ("go", "find"))


def fit():
    s = ""
    # seat side view
    s += a.path("M60 280 L60 250 Q60 230 80 230 L200 230 Q220 230 220 250 L220 280 Z")
    s += a.path("M70 232 L40 70 Q36 50 56 46 L80 44 Q98 44 100 62 L120 230 Z")
    s += a.rect(40, 10, 60, 40, 14, 2.6)
    s += a.rect(80, 280, 120, 14, 4, 2.4) + a.line(90, 294, 70, 330, 3) + a.line(190, 294, 210, 330, 3)
    s += a.callout("1", 140, 298, 140, 350) + a.callout("2", 208, 260, 270, 300) + a.callout("3", 110, 222, 270, 200) + a.callout("4", 70, 30, 150, 20)
    # mirrors / blind spots top view
    s += a.car_top(520, 190, 0, 1.9)
    s += a.path("M484 150 L380 320 L440 330 Z", 2, "none", 'stroke-dasharray="7 6"') + a.path("M556 150 L660 320 L600 330 Z", 2, "none", 'stroke-dasharray="7 6"')
    s += a.ellipse(400, 230, 30, 46, 2.6) + a.text(400, 236, "blind", 11) + a.ellipse(640, 230, 30, 46, 2.6) + a.text(640, 236, "blind", 11)
    s += a.text(520, 350, "what mirrors show (dashed) and the blind spots", 12, weight=400)
    body = say("Before you ever drive, the car has to <b>fit you</b>. Do these in order, every single time, before you start the engine.")
    body += a.svg(710, 360, s, 640)
    body += '<div class="cols"><div>'
    body += box("Seat", legend([(1, "Bar under the front", "lift it and slide the seat. Then rock to be sure it locked."),
                                (2, "Side lever", "raises or lowers the driver's seat"),
                                (3, "Back lever", "tilts the seatback"), (4, "Headrest", "middle of it level with your ears")], 1)
                + "<p class='tiny'>Fit check: with your back against the seat, you can press the brake all the way with a bent knee, and your wrists rest on top of the steering wheel.</p>")
    body += "</div><div>"
    body += box("Mirrors", "<p><b>Inside mirror</b>: see the whole back window.</p><p><b>Side mirrors</b>: use the power control. Pick L or R, then push the arrows. "
                "You should just barely see the side of your own car.</p><p>The Fiesta's side mirrors have a little <b>blind spot mirror</b> in the top outer corner.</p>"
                "<p>Blind spots are places no mirror shows. <b>Turn your head</b> to check them before changing lanes.</p>")
    body += "</div></div>"
    body += box("My settings", f"Seat notches from the front: {blank('short')} &nbsp; Seat height: {blank('short')} &nbsp; "
                f"Steering wheel: {blank()} &nbsp; Things I always check: {blank('long')}")
    body += key([("Blind spots", "red"), ("Mirror views", "light green"), ("Seat", "your favorite color")])
    return page("Make the car fit you", body, 2, ("color", "go", "write"))


def outside_care():
    s = ""
    # tire
    s += a.circle(120, 130, 100) + a.circle(120, 130, 62, 2.6) + a.circle(120, 130, 14, 2.2)
    for i in range(5):
        import math
        an = i * 2 * math.pi / 5
        s += a.line(120 + 18 * math.cos(an), 130 + 18 * math.sin(an), 120 + 56 * math.cos(an), 130 + 56 * math.sin(an), 2.6)
    s += "".join(a.rect(108 + 92 * math.cos(t) - 4, 130 + 92 * math.sin(t) - 4, 8, 8, 2, 1.4) for t in [i * math.pi / 8 for i in range(16)])
    s += a.text(120, 256, "tire", 14, weight=400)
    # gas pump
    s += a.rect(300, 50, 110, 180, 14) + a.rect(318, 70, 74, 44, 6, 2.4) + a.text(355, 100, "87", 24)
    s += a.path("M410 90 Q450 90 450 130 L450 190", 3, "none") + a.rect(438, 186, 24, 40, 6, 2.4) + a.rect(290, 228, 130, 14, 4, 2.4)
    s += a.text(355, 268, "Regular 87", 14, weight=400)
    # under the hood
    s += a.rect(500, 40, 200, 200, 30) + a.rect(520, 60, 70, 50, 8, 2.4) + a.text(555, 90, "+ –", 13)
    s += a.circle(640, 85, 22, 2.4) + a.text(640, 90, "oil", 11) + a.circle(555, 175, 22, 2.4) + a.text(555, 180, "water", 10)
    s += a.circle(645, 180, 20, 2.4) + a.text(645, 185, "!", 13) + a.path("M610 130 Q620 112 632 126 Q622 140 610 130 Z", 2.2)
    s += a.text(600, 268, "under the hood", 14, weight=400)
    body = say("Looking after the car is part of driving. You don't need to fix anything, but you should know <b>what to check</b>.")
    body += a.svg(710, 280, s, 640)
    body += '<div class="cols"><div>'
    body += box("Gas", "<ul><li>Buy <b>regular unleaded, 87 octane</b>.</li><li>The tank holds <b>12.4 gallons</b>.</li>"
                "<li>The Fiesta has <b>Easy Fuel</b>: no gas cap to twist off. Open the little door and put the nozzle in.</li>"
                "<li>Engine <b>off</b> while you pump. No phone games at the pump.</li></ul>")
    body += box("Tires", "<ul><li>The right air pressure is printed on a <b>label on the driver's door edge</b> or frame. "
                f"Mine says {blank('short')} psi front, {blank('short')} psi rear.</li><li>There's a small <b>spare tire</b> under the floor in the back.</li>"
                "<li>Low tire pressure light? Get air soon.</li></ul>")
    body += "</div><div>"
    body += box("Opening the hood (with a grown-up)", "<ol><li>Pull the <b>hood release lever</b> inside.</li>"
                "<li>Go to the front, lift the hood a little, find the safety catch under the front edge and release it.</li>"
                "<li>Hold the hood up with the <b>prop rod</b>.</li></ol><p>The caps and the oil dipstick are <b>brightly colored</b> so you can spot them.</p>")
    body += box("Things under there", "<p><b>Oil</b>: 5W-20, about 4.3 quarts. <b>Washer fluid</b>: one tank for front and back. "
                "<b>Coolant</b>, <b>brake fluid</b>, <b>battery</b>.</p><p>Never open the coolant cap when the engine is hot!</p>")
    body += "</div></div>"
    body += a.band("city", 190, 3)
    return page("Gas, tires and the hood", body, 2, ("color", "go", "write"))


def safety():
    X, Y, S = 250, 215, 4.6
    s = a.car_top(X, Y, 0, S)
    for lx, ly, sc in [(-8, -8, 0.6), (8, -8, 0.6), (-8, 0, 0.45), (-21, 0, 0.45), (21, 0, 0.45), (-22, 13, 0.45), (22, 13, 0.45)]:
        s += a.cloud(X + lx * S - 40 * sc, Y + ly * S - 20 * sc, sc)
    s += a.text(X, 412, "7 airbags: 2 front, driver's knee, 2 side, 2 curtain", 13, weight=400)
    s += a.star(60, 80, 14) + a.heart(440, 90, 1.6) + a.star(440, 330, 10) + a.flower(60, 320, 1)
    feats = [("ABS", "anti-lock brakes", "In a hard stop, press the brake firmly and keep pressing. Don't pump it. You may feel buzzing: that's ABS working."),
             ("AdvanceTrac", "stability control", "Helps keep the car from sliding sideways in a turn."),
             ("Rear camera", "", "Shows what's behind you in reverse. Still turn and look!"),
             ("TPMS", "tire pressure monitor", "Lights up when a tire is low."),
             ("MyKey", "", "Owners can set a key with limits, like a top speed or a louder seat belt reminder."),
             ("Autolock", "", "Doors lock by themselves above about 12 mph."),
             ("Child locks", "", "Rear doors can be set so they only open from outside.")]
    rows = "".join(f'<tr><td style="width:24px"><span class="dot"></span></td><td style="width:150px"><b>{n}</b><br><span class="tiny">{w}</span></td><td>{d}</td></tr>' for n, w, d in feats)
    body = say("I come with a lot of safety gear, all standard on the SE. Color each airbag puff on the picture, and a dot for each feature you understand.")
    body += a.svg(500, 425, s, 400)
    body += f'<table class="t">{rows}</table>'
    body += box("Remember", "Airbags only work with a seat belt. Sit at least 10 inches back from the steering wheel.")
    return page("Fifi's safety gear", body, 2, ("color", "read"))


def pages():
    return [meet(), pedals(), key_start(), gears(), stalks(), lights_dial(), dashboard(), warning_lights(), hunt(), fit(), outside_care(), safety()]
