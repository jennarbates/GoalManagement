"""Chapter 5: the actual driving moves, from getting in to parallel parking."""
import art as a
from kit import page, say, box, key, legend, blank, checks


def routine():
    steps = ["Walk around the car: kids, pets, toys or flat tires?", "Unlock, get in, lock the doors", "Move the seat to fit you",
             "Fix the inside and side mirrors", "Seat belt on (and everyone else's)", "Foot on the brake",
             "Start the engine", "Check the dashboard lights", "Look all around, signal, then go"]
    order = [4, 0, 7, 2, 5, 1, 8, 3, 6]
    cards = "".join(f'<div class="card" style="text-align:left;min-height:62px"><span class="blank short"></span>&nbsp; {steps[i]}</div>' for i in order)
    body = say("Pilots use a checklist before every flight. Drivers have one too! These cards got <b>shuffled</b>. "
               "Number them 1 to 9 in the right order.", "wow")
    body += f'<div class="grid" style="grid-template-columns:repeat(3,1fr)">{cards}</div>'
    s = a.car_side(150, 30, 1.25) + a.person(90, 120, 1.6, True)
    s += a.curve_arrow("M60 210 Q200 260 400 220 Q520 190 560 120", (560, 120), -60) + a.star(620, 60, 16) + a.heart(40, 40, 1.4)
    body += box("Walk-around", "Before you get in, walk all the way around. A small child or pet behind a car is invisible from the driver's seat."
                + a.svg(710, 260, s, 560))
    body += box("Why this order?", "Seat first, then mirrors: if you move the seat afterwards, the mirrors are wrong again. "
                "Belt on before the engine starts, every time, so it becomes a habit.")
    body += a.band("stars", 190, 8)
    return page("Before you drive", body, 5, ("game", "color"), answers="walk-around 1 · lock 2 · seat 3 · mirrors 4 · belt 5 · brake 6 · start 7 · lights 8 · go 9")


def hand_signals():
    def sig(kind):
        s = a.rect(10, 70, 200, 120, 20, 3) + a.rect(40, 30, 140, 60, 14, 3) + a.rect(52, 40, 52, 44, 6, 2)
        s += a.circle(78, 60, 13, 2.4)
        if kind == "left":
            s += a.rect(18, 60, 60, 14, 7, 2.4)
        elif kind == "right":
            s += a.rect(30, 60, 48, 14, 7, 2.4) + a.rect(18, 4, 14, 70, 7, 2.4)
        else:
            s += a.rect(30, 60, 48, 14, 7, 2.4) + a.rect(18, 60, 14, 70, 7, 2.4)
        s += a.circle(60, 196, 22) + a.circle(170, 196, 22)
        return a.svg(220, 220, s, 170)
    html = '<div class="grid" style="grid-template-columns:repeat(3,1fr)">'
    for kind, title, how in [("left", "LEFT turn", "arm straight out"), ("right", "RIGHT turn", "arm out, hand pointing UP"),
                             ("stop", "SLOW or STOP", "arm out, hand pointing DOWN")]:
        html += f'<div class="card">{sig(kind)}<b>{title}</b><br>{how}</div>'
    html += "</div>"
    body = say("If your blinkers ever stop working, you signal with your <b>left arm</b> out the driver's window. "
               "These are on the Massachusetts road test, so practice them!")
    body += html
    body += box("Practice", checks(["Sit in a chair and do all three, ten times.", "Have someone call out “left!”, “right!”, “stop!” and do it fast.",
                                    "Do them in the parked car with the window down."]))
    body += key([("Your arm (sleeve)", "your favorite color"), ("The car", "Fiesta color"), ("Window", "light blue")])
    body += a.band("road", 200, 14)
    return page("Hand signals", body, 5, ("color", "game"))


def steering():
    s = a.steering_wheel(200, 190, 150)
    import math
    for h in range(1, 13):
        an = math.radians(h * 30 - 90)
        s += a.text(200 + 172 * math.cos(an), 190 + 172 * math.sin(an) + 6, str(h), 16)
    s += a.ellipse(200 - 140, 190, 18, 26, 2.6) + a.ellipse(200 + 140, 190, 18, 26, 2.6)
    s += a.text(470, 120, "hands at 9 and 3", 18, "start") + a.text(470, 146, "(or a little lower,", 14, "start", 400)
    s += a.text(470, 166, "at 8 and 4)", 14, "start", 400)
    s += a.text(470, 230, "thumbs rest along", 14, "start", 400) + a.text(470, 250, "the rim, not hooked", 14, "start", 400)
    s += a.text(470, 270, "inside", 14, "start", 400)
    body = say("Pretend the steering wheel is a <b>clock</b>. Your hands go at <b>9 and 3</b>. Color your gloves on the wheel!")
    body += a.svg(710, 380, s, 600)
    body += '<div class="cols"><div>'
    body += box("Push-pull steering", "<p>For turns, one hand <b>pushes</b> the wheel up while the other slides to meet it and <b>pulls</b> down. "
                "Your hands never cross over each other.</p><p>Hands stay outside the airbag's path. Never steer with one finger or with your palm on the middle.</p>")
    body += "</div><div>"
    body += box("Eyes lead", "<p>The car goes where you <b>look</b>. Look far ahead, to where you want to end up, not at the hood.</p>"
                "<p>In a turn, look through the turn to the lane you're going into.</p>")
    body += "</div></div>"
    body += box("Smooth feet", "Press the gas and brake like there's an <b>egg</b> under the pedal. Slow and gentle = a smooth ride. "
                "Start braking early, and ease off just before you stop so the car doesn't jerk.")
    body += key([("Gloves", "two different colors"), ("Clock numbers 9 and 3", "yellow"), ("The rest of the wheel", "gray")])
    body += a.band("garden", 140, 21)
    return page("Steering like a pro", body, 5, ("color", "read"))


def turns():
    C, R = 300, 150
    s = a.intersection(C, C, 600, R, stop_lines=True)
    s += a.car_top(C + R / 4, C + R / 2 + 60, 0, 1.2, "", "R")
    s += a.curve_arrow(f"M{C + R / 4} {C + R / 2 + 10} Q{C + R / 4 + 6} {C + R / 4} {C + R / 2 + 40} {C + R / 4}", (C + R / 2 + 40, C + R / 4), 0, 4)
    s += a.car_top(C - R / 2 - 60, C + R / 4, 90, 1.2, "", "L")
    s += a.curve_arrow(f"M{C - R / 2 - 10} {C + R / 4} Q{C + R / 4} {C + R / 4} {C + R / 4} {C - R / 2 - 40}", (C + R / 4, C - R / 2 - 40), -90, 4)
    s += a.text(C + 160, C + 200, "RIGHT turn: stay", 15, weight=400) + a.text(C + 160, C + 220, "close to the curb", 15, weight=400)
    s += a.text(C - 155, C - 150, "LEFT turn: go to", 15, weight=400) + a.text(C - 155, C - 130, "the middle, then turn", 15, weight=400)
    s += a.house(470, 40, 0.8) + a.flower(60, 520, 1.1)
    body = say("Every turn is the same recipe: <b>signal, slow, look, turn, straighten</b>. Follow the arrows with your crayon.")
    body += '<div class="cols"><div style="flex:1.2">' + a.svg(600, 600, s, 380) + "</div><div>"
    body += box("Recipe", "<ol><li><b>Signal</b> at least <b>100 feet</b> before the turn (500 feet on a highway).</li><li>Slow down <b>before</b> the turn, not in it.</li>"
                "<li>Look left, right, left again, and check for people walking.</li><li>Turn into the <b>closest</b> lane going your way.</li>"
                "<li>Let the wheel slide back as you straighten. Then gently speed up.</li></ol>")
    body += box("Left turns", "Wait in the middle with your wheels pointing <b>straight</b>. If someone hits you from behind, you won't be pushed into oncoming cars.")
    body += "</div></div>"
    body += key([("Right turn arrow", "green"), ("Left turn arrow", "blue"), ("Blinker stars", "yellow"), ("Stop lines", "white"), ("Road", "gray")])
    body += a.band("city", 220, 9)
    return page("Turning corners", body, 5, ("color", "read"))


def lanes():
    s = a.rect(0, 30, 710, 200, 0, 3) + a.lane_dash(0, 130, 710, True, 10, 6)
    s += a.car_top(250, 180, 90, 1.3, "", "L") + a.car_top(120, 80, 90, 1.3)
    s += a.path("M210 70 L80 30 L80 120 Z", 2, "none", 'stroke-dasharray="6 5"')
    s += a.ellipse(170, 130, 46, 26, 2.6) + a.text(170, 136, "blind spot", 11)
    s += a.curve_arrow("M300 180 Q380 180 430 90", (430, 90), -60, 4)
    steps = [("1", "MIRROR", "inside, then side mirror"), ("2", "SIGNAL", "let people know"), ("3", "SHOULDER", "quick look over your shoulder"), ("4", "MOVE", "glide over smoothly")]
    for i, (n, t, d) in enumerate(steps):
        x = 30 + i * 172
        s += a.rect(x, 260, 160, 100, 18, 2.6) + a.tag(n, x + 22, 284) + a.text(x + 90, 290, t, 17) + a.text(x + 80, 330, d, 11.5, weight=400)
    body = say("Changing lanes is four steps. Say them out loud each time: <b>Mirror, Signal, Shoulder, Move</b>.")
    body += a.svg(710, 370, s, 640)
    body += box("Highways", "<ul><li>Entering: use the on-ramp to <b>speed up</b> to match traffic, then merge into a gap. Highway cars have the right of way.</li>"
                "<li><b>Keep right</b>. The left lane is for passing.</li><li>Signal <b>500 feet</b> before your exit.</li>"
                "<li>Missed your exit? Just take the next one. <b>Never</b> stop or back up on a highway.</li>"
                "<li>The breakdown lane is only for emergencies, unless signs say you can drive in it at certain hours.</li></ul>")
    body += box("Passing", "Only pass where the line on your side is broken, and only if you can see far ahead (about 400 feet clear). "
                "Never pass using the shoulder or breakdown lane.")
    body += key([("Blind spot", "red"), ("Mirror view", "light green"), ("Step 1-4 boxes", "rainbow order")])
    body += a.band("stars", 150, 5)
    return page("Changing lanes", body, 5, ("color", "read"))


def three_point():
    s = a.rect(0, 40, 710, 260, 0, 3) + a.lane_dash(0, 170, 710, True, 12, 6)
    s += a.rect(0, 0, 710, 40, 0, 2.4) + a.rect(0, 300, 710, 40, 0, 2.4)
    s += a.car_top(160, 255, 90, 1.25, "1")
    s += a.car_top(330, 100, -15, 1.25, "2") + a.curve_arrow("M205 255 Q310 250 325 150", (325, 150), -85, 3)
    s += a.car_top(440, 225, -60, 1.25, "3") + a.curve_arrow("M352 112 Q420 140 428 192", (428, 192), 80, 3)
    s += a.car_top(170, 100, -90, 1.25, "4") + a.curve_arrow("M405 205 Q330 110 220 102", (220, 102), 180, 3)
    body = say("A <b>three-point turn</b> turns the car around on a narrow street, in three moves. It's on the Massachusetts road test!")
    body += a.svg(710, 340, s, 640)
    body += box("The steps", "<ol><li>Pull over to the <b>right</b> curb and stop. Check all around.</li>"
                "<li>Signal <b>left</b>. Turn the wheel all the way left and creep <b>forward</b> across the road. Stop before the far curb.</li>"
                "<li>Turn the wheel all the way <b>right</b>. Look behind you and creep <b>backward</b>. Stop before the curb.</li>"
                "<li>Turn the wheel <b>left</b> and drive forward in the right lane. Ta-da!</li></ol>"
                "<p>Go slowly: turn the wheel while the car is moving a little, and look all around at every stop.</p>")
    body += key([("Car 1", "red"), ("Car 2", "orange"), ("Car 3", "yellow"), ("Car 4", "green"), ("Arrows", "follow with your finger first")])
    body += a.band("parking", 170)
    return page("The three-point turn", body, 5, ("color", "read"))


def parallel():
    s = a.rect(0, 20, 710, 180, 0, 3) + a.rect(0, 200, 710, 50, 0, 2.6)
    s += a.car_top(150, 165, 90, 1.25) + a.car_top(560, 165, 90, 1.25)
    s += a.car_top(530, 100, 90, 1.25, "1")
    s += a.car_top(445, 122, 55, 1.25, "2")
    s += a.car_top(325, 165, 80, 1.25, "3")
    s += a.curve_arrow("M480 100 Q440 100 420 116", (420, 116), 160, 2.4)
    s += a.curve_arrow("M380 148 Q352 158 340 158", (340, 158), 180, 2.4)
    s += a.text(350, 238, "curb", 13, weight=400)
    body = say("<b>Parallel parking</b> means fitting in between two parked cars at the curb. It takes practice, so use cones or empty boxes in a parking lot first.")
    body += a.svg(710, 255, s, 640)
    body += box("The steps", "<ol><li><b>Signal right.</b> Stop next to the car in front of the space, about 2 to 3 feet away, back bumpers lined up.</li>"
                "<li>Look behind you. Back up slowly. When your back bumper passes theirs, turn the wheel <b>all the way right</b>.</li>"
                "<li>When the car is at a slant, about halfway in, straighten the wheel and keep backing slowly.</li>"
                "<li>When your front bumper clears their back bumper, turn the wheel <b>all the way left</b> to swing the front in.</li>"
                "<li>Straighten up and pull forward a little to center yourself. Be within <b>12 inches</b> of the curb.</li></ol>")
    body += box("Backing up", "The road test also asks you to back up in a straight line for about <b>50 feet</b>. "
                "Turn and look over your <b>right shoulder</b> out the back window, one hand at the top of the wheel, and go slowly. "
                "The Fiesta's camera helps, but you must still turn and look.")
    body += key([("Your car", "pink"), ("Parked cars", "two other colors"), ("Curb", "gray")])
    body += a.band("road", 200, 3)
    return page("Parallel parking", body, 5, ("color", "read"))


def hills_weather():
    s = a.path("M0 230 L260 90 L360 90 L360 230 Z", 3) + a.g(a.car_side(0, 0, 0.5, mood="smile"), 110, 120, 1, -28.3)
    s += a.cloud(420, 10, 0.8) + a.cloud(560, 30, 0.6)
    for x, y in [(430, 80), (470, 120), (520, 70), (600, 110), (650, 80), (560, 150), (420, 150), (680, 160)]:
        s += a.star(x, y, 7, 1.6)
    s += a.car_side(430, 150, 0.9, mood="wow") + a.path("M455 162 Q520 130 600 150 Q560 158 455 166 Z", 2.4)
    s += a.text(560, 270, "brush ALL the snow off, roof too!", 13, weight=400)
    body = say("Hills and weather make driving trickier. Here's what to do, step by step.")
    body += a.svg(710, 280, s, 600)
    body += '<div class="cols"><div>'
    body += box("Hills", "<p><b>Hill Start Assist</b> holds the car for a few seconds while you move your foot from brake to gas.</p>"
                "<p>Parked on a hill? Shift to <b>P</b>, then pull up the <b>parking brake</b>, then turn the wheels.</p>"
                "<p>Starting, stopping and turning on a hill are road test skills.</p>")
    body += box("Skids", "<p>If the back of the car slides: take your foot <b>off the gas</b>, don't slam the brake, and steer gently "
                "toward where you want the front of the car to go.</p><p><b>ABS:</b> in a panic stop, press hard and keep pressing. Don't pump.</p>")
    body += "</div><div>"
    body += box("Rain", "<p>Wipers on = headlights on.</p><p><b>Hydroplaning</b> is when the tires float on water. Ease off the gas, no braking, no sudden turns, until they grip again.</p>")
    body += box("Snow and ice", "<ul><li>Clear <b>all</b> snow and ice before driving, including the roof. Flying snow can hurt people, and you can be fined.</li>"
                "<li><b>Bridges</b> freeze first.</li><li>Go slower, and leave much more space.</li><li>Keep the gas tank at least <b>half full</b> in winter.</li></ul>")
    body += "</div></div>"
    body += key([("Snow on the roof", "leave white, then cross it out!"), ("Snowflakes", "light blue"), ("Hill", "green")])
    return page("Hills, rain and snow", body, 5, ("color", "read"))


def practice_plan():
    stages = [("Empty parking lot", "start, stop, steering, gentle feet"), ("Parking lot with lines", "turns, parking in spaces, backing up"),
              ("Quiet streets", "signals, stop signs, right turns"), ("Busier streets", "left turns, traffic lights, lane changes"),
              ("Hills", "starting, stopping, parking on a slope"), ("Three-point turns + parallel parking", "cones first, then real curbs"),
              ("Highway (with an expert)", "merging, keeping right, exits"), ("Night, rain and snow", "with your grown-up, when ready")]
    html = ""
    for i, (t, d) in enumerate(stages):
        html += (f'<tr><td style="width:34px"><span class="num">{i + 1}</span></td><td><b>{t}</b><br><span class="tiny">{d}</span></td>'
                 f'<td style="width:110px">{a.svg(150, 34, "".join(a.star(18 + k * 38, 17, 13) for k in range(4)), 110)}</td></tr>')
    body = say("You'll practice in order, from easy to hard. Color one star each time you practice a stage. "
               "When all four stars are colored, you're ready for the next one!")
    body += f'<table class="t">{html}</table>'
    body += box("Rules for practice drives", checks(["My supervising driver sits in the front seat beside me.", "Phone in the glovebox, on silent.",
                                                      "We plan the route before we leave.", "I can say “I need to stop” any time and we pull over."]))
    body += a.band("road", 250, 11)
    return page("My practice plan", body, 5, ("color", "game"))


def pages():
    return [routine(), hand_signals(), steering(), turns(), lanes(), three_point(), parallel(), hills_weather(), practice_plan()]
