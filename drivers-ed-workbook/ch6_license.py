"""Chapter 6: permit, road test, practice log, practice exam, certificate.

Figures are from the Massachusetts Driver's Manual (revised April 2026) and the
mass.gov learner's permit and road test pages.
"""
import art as a
from kit import page, say, box, key, legend, blank, checks, mc


def permit():
    s = ""
    steps = [("Study the", "Driver's Manual"), ("Book a visit", "with the RMV"), ("Pass an", "eye test"), ("Pass the", "25-question test"), ("Get your", "permit!")]
    for i, (t1, t2) in enumerate(steps):
        x, y = 30 + i * 132, 300 - i * 48
        s += a.rect(x, y, 122, 400 - y, 10, 2.6) + a.tag(str(i + 1), x + 61, y + 26, 16)
        s += a.text(x + 61, y + 64, t1, 13) + a.text(x + 61, y + 82, t2, 11.5, weight=400)
    s += a.car_front(578, 38, 0.62, "wow") + a.star(560, 40, 12) + a.star(690, 70, 10) + a.heart(40, 120, 1.6) + a.star(150, 80, 14)
    body = say("Step one is the <b>learner's permit</b>. It lets you practice driving with an experienced driver next to you. Climb the stairs!")
    body += a.svg(720, 404, s, 600)
    rows = [("The test", "25 multiple-choice questions"), ("To pass", "18 right"), ("Time", "25 minutes"),
            ("Fee", "$30"), ("Permit lasts", "2 years")]
    body += '<div class="cols"><div>' + box("Permit facts", '<table class="t">' + "".join(f"<tr><td>{k}</td><td><b>{v}</b></td></tr>" for k, v in rows) + "</table>") + "</div><div>"
    body += box("Driving with a permit", "<ul><li>A licensed driver who is <b>21 or older</b> with at least <b>1 year</b> of experience must sit <b>in the seat beside you</b>.</li>"
                "<li>Keep the permit with you every time you drive.</li></ul>")
    body += "</div></div>"
    body += box("Where the questions come from", "Everything on the test is in the <b>Massachusetts Driver's Manual</b>, free at mass.gov. "
                "This book covers the big ideas. The practice test at the end of this chapter is a warm-up.")
    body += key([("Each stair", "a different color"), ("Each one you finish", "add a star sticker or doodle")])
    return page("The learner's permit", body, 6, ("color", "read"))


def road_test():
    skills = ["Hand signals", "Starting the engine", "Starting and stopping smoothly", "Parallel parking", "Backing up about 50 feet",
              "Left and right turns", "Starting, stopping and turning on a hill", "Three-point turn", "Going into and out of intersections",
              "Obeying signs and signals"]
    body = say("The last big step: the <b>road test</b>! An RMV examiner rides with you and watches you drive. Tick each skill once you feel ready.")
    body += '<div class="cols"><div>' + box("Skills they check", checks(skills)) + "</div><div>"
    body += box("Bring", checks(["A completed application", "Your printed permit",
                                 "A <b>sponsor</b>: 21+, licensed at least 1 year, with their license. They sit behind you.",
                                 "A registered, inspected car, plus its registration card"]))
    body += box("Is the Fiesta OK?", "The examiner must be able to reach the <b>parking brake</b> for an emergency stop. "
                "The Fiesta's hand lever between the front seats is exactly what the RMV wants. "
                "No small “donut” spare tire may be on the car, and the car must be in good shape: lights, horn, signals, wipers.")
    body += "</div></div>"
    body += box("Money and timing", "<p>Road test: <b>$35</b>. License: <b>$50</b>.</p><p>Didn't pass? You can try again after <b>14 days</b> "
                "(up to 6 tries in 12 months). Lots of great drivers needed more than one try!</p>")
    s = a.car_side(40, 20, 1.1, mood="smile") + a.g(a.sign_rect(0, 0, 160, 80, ["ROAD TEST"], 16) , 480, 60)
    s += a.star(340, 40, 14) + a.heart(380, 100, 1.4) + a.star(660, 150, 10)
    body += a.svg(710, 170, s, 600)
    return page("Road test day", body, 6, ("color", "go"))


def log():
    cells = ""
    for i in range(80):
        cells += (f'<div style="border:2px solid #2b2b2b;border-radius:10px;height:44px;display:flex;align-items:center;justify-content:center">'
                  f'{a.svg(170, 140, a.car_front(5, 22, 1, "smile", heart_antenna=False), 38)}</div>')
    body = say("Every car is <b>half an hour</b> of practice. Color one in after each drive. 80 cars = 40 hours of practice, a great goal before test day!")
    body += f'<div class="grid" style="grid-template-columns:repeat(10,1fr);gap:5px">{cells}</div>'
    rows = "".join(f"<tr><td>{blank('short')}</td><td>{blank('short')}</td><td>{blank('long')}</td><td>{blank('short')}</td></tr>" for _ in range(5))
    body += box("Drive notes", f'<table class="t"><tr><th>Date</th><th>Minutes</th><th>What I practiced</th><th>Night?</th></tr>{rows}</table>')
    return page("My practice log", body, 6, ("color", "write"))


QUIZ = [
    ("No sign is posted in a thickly settled area. The speed limit is:", ["20 mph", "30 mph", "40 mph", "50 mph"], "b"),
    ("A flashing red light means:", ["slow down", "go, you have the right of way", "the same as a stop sign", "the light is broken, ignore it"], "c"),
    ("Signal at least how far before a turn?", ["25 feet", "50 feet", "100 feet", "1 mile"], "c"),
    ("Headlights must be on whenever:", ["your wipers are on", "you are on a highway", "it is cloudy", "you have passengers"], "a"),
    ("Dim your high beams within how far of an oncoming car?", ["50 feet", "100 feet", "200 feet", "500 feet"], "d"),
    ("In good weather, stay at least ___ behind the car ahead.", ["1 second", "3 seconds", "1 car length", "10 feet"], "b"),
    ("You may not park within ___ of a fire hydrant.", ["10 feet", "5 feet", "50 feet", "1 foot"], "a"),
    ("You may not park within ___ of an intersection.", ["5 feet", "10 feet", "20 feet", "100 feet"], "c"),
    ("Parking uphill next to a curb, turn your front wheels:", ["toward the curb", "away from the curb", "straight", "it doesn't matter"], "b"),
    ("A school bus ahead has flashing red lights. You should:", ["pass slowly", "honk", "stop until the lights go off", "pass on the left"], "c"),
    ("You must not follow a fire truck closer than:", ["300 feet", "50 feet", "100 feet", "20 feet"], "a"),
    ("At a railroad crossing with flashing lights, stop at least ___ from the gate or light post.", ["1 foot", "5 feet", "15 feet", "100 feet"], "c"),
    ("The blood alcohol limit for drivers under 21 is:", ["0.08", "0.05", "0.02", "0.10"], "c"),
    ("While driving, you may use a phone:", ["in your hand at red lights", "in your hand for maps", "only hands-free, mounted, one tap", "any way under 10 mph"], "c"),
    ("When passing a person on a bike, leave at least:", ["1 foot", "2 feet", "4 feet", "10 feet"], "c"),
    ("Entering a rotary, you must yield to:", ["cars already in the rotary", "cars behind you", "nobody", "trucks only"], "a"),
    ("Two cars reach a four-way stop at the same moment. Who goes first?", ["the faster car", "the car on the right", "the car on the left", "the bigger car"], "b"),
    ("Double solid yellow lines mean:", ["passing is OK", "no passing", "a bike lane", "a bus lane"], "b"),
    ("Broken white lines separate lanes going:", ["the same direction", "opposite directions", "into parking", "nowhere"], "a"),
    ("A traffic light is dark because of a power outage. You should:", ["drive through fast", "treat it as a stop sign", "honk", "turn around"], "b"),
    ("Right on red is allowed:", ["never", "after a full stop, unless a sign says no", "without stopping", "only on highways"], "b"),
    ("Before a highway exit, signal at least:", ["100 feet", "200 feet", "500 feet", "1 mile"], "c"),
    ("Your permit supervisor must be at least:", ["16", "18", "21", "25"], "c"),
    ("Who in the car must wear a seat belt?", ["only the driver", "front seat only", "everyone", "kids only"], "c"),
    ("You missed your highway exit. You should:", ["back up on the shoulder", "stop and wait", "take the next exit", "make a U-turn"], "c"),
]


def quiz_page(start, end, part):
    body = say("This is a warm-up like the real permit test: 25 questions, and you need <b>18 right</b>. Time yourself: the real one gives you 25 minutes."
               if part == 1 else "Keep going! Then flip the book to check your answers and count your score.")
    body += "".join(mc(i + 1, q, opts) for i, (q, opts, _) in enumerate(QUIZ) if start <= i < end)
    ans = " · ".join(f"{i + 1}{QUIZ[i][2]}" for i in range(start, end))
    if part == 2:
        body += box("My score", f"<p class='big'>I got {blank('short')} out of 25. &nbsp; Passed (18+)? &nbsp; <span class='cb'></span> yes &nbsp; <span class='cb'></span> not yet, I'll try again!</p>"
                    + a.svg(710, 60, "".join(a.star(30 + k * 54, 30, 20) for k in range(13)), 640))
    return page(f"Practice permit test, part {part}", body, 6, ("quiz",), answers=ans, small=True)


def certificate():
    s = a.rect(10, 10, 690, 900, 40, 4) + a.rect(28, 28, 654, 864, 30, 2)
    for i in range(10):
        s += a.star(60 + i * 66, 66, 14) + a.star(60 + i * 66, 856, 14)
    s += a.hollow(355, 180, "Certificate", 72, sw=2.4) + a.hollow(355, 250, "of Awesome", 54, sw=2)
    s += a.text(355, 320, "This certifies that", 20, weight=400) + a.line(150, 380, 560, 380, 2.4)
    s += a.text(355, 430, "finished the Driver's Ed Activity Book,", 20, weight=400)
    s += a.text(355, 460, "colored a whole lot, and learned to drive!", 20, weight=400)
    s += a.car_front(270, 500, 1.1, "smile") + a.heart(230, 540, 1.8) + a.heart(480, 540, 1.8)
    s += a.text(200, 760, "permit date", 15, weight=400) + a.line(100, 740, 300, 740, 2)
    s += a.text(510, 760, "license date", 15, weight=400) + a.line(410, 740, 610, 740, 2)
    s += a.text(355, 820, "signed by Fifi the Fiesta", 15, weight=400)
    return page("You did it!", a.svg(710, 920, s, 620), 6, ("color",))


def pages():
    return [permit(), road_test(), log(), quiz_page(0, 13, 1), quiz_page(13, 25, 2), certificate()]
