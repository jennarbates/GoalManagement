"""Builds videos/scripts/bfs-dfs-graph-facts.json (authoring helper; the JSON is the real artifact)."""
import json
from pathlib import Path

OUT = Path(r"C:\Users\jenna\Documents\Development\GoalManagement\daily-workbook\videos\scripts\bfs-dfs-graph-facts.json")


def L(who, say, **kw):
    d = {"who": who, "say": say}
    d.update(kw)
    return d


def node(n, x, y, r=24, **kw):
    shape = kw.pop("as_", "circle")
    d = {"node": n, "x": x, "y": y, "as": shape, "label": n, "r": r,
         "size": kw.pop("size", 22 if shape == "lilypad" else 17)}
    d.update(kw)
    return d


def edge(a, b, as_="line", **kw):
    d = {"edge": [a, b], "as": as_}
    d.update(kw)
    return d


def guy(g, x, y, size, **kw):
    d = {"guy": g, "x": x, "y": y, "size": size}
    d.update(kw)
    return d


def text(t, x, y, style="tag", size=13, **kw):
    d = {"text": t, "x": x, "y": y, "style": style, "size": size}
    d.update(kw)
    return d


def hl(*edges, labels=None):
    out = {}
    for i, e in enumerate(edges):
        out[e] = {"highlight": True, "hcolor": "#F2B33D"}
        if labels:
            out[e]["label"] = str(labels[i])
    return out


def unhl(*edges):
    return {e: {"highlight": None, "label": None, "hcolor": None} for e in edges}


def row(vals, left, y, cell=26, **kw):
    """A row of boxes whose left edge stays put as it grows."""
    vals = list(vals) or [" "]
    d = {"row": vals, "x": left + len(vals) * cell / 2, "y": y, "cell": cell}
    d.update(kw)
    return d


def rowset(vals, left, cell=26, **kw):
    vals = list(vals) or [" "]
    d = {"row": vals, "x": left + len(vals) * cell / 2, "highlight": None}
    d.update(kw)
    return d


def merge(*ds):
    out = {}
    for d in ds:
        for k, v in d.items():
            out.setdefault(k, {}).update(v)
    return out


NL = chr(10)
FROG_E = ["a-b", "a-c", "b-c", "c-d", "d-e"]

specs = {
    "frog_graph": {"w": 600, "h": 240, "backdrop": "pond", "items": [
        node("a", 150, 142, as_="lilypad"), node("b", 267, 85, as_="lilypad"), node("c", 267, 200, as_="lilypad"),
        node("d", 404, 142, as_="lilypad"), node("e", 540, 142, as_="lilypad"),
        edge("a", "b", "plank"), edge("a", "c", "plank"), edge("b", "c", "plank"), edge("c", "d", "plank"),
        edge("d", "e", "plank")],
        # vertical videos: the same graph top to bottom, one BFS layer per row
        "tall": {"a": [230, 60], "b": [130, 180], "c": [330, 180], "d": [330, 300], "e": [330, 420]}},
    "bee_graph": {"w": 600, "h": 240, "backdrop": "classroom", "items": [
        node("a", 150, 130, 22), node("b", 260, 62, 22), node("c", 260, 198, 22), node("d", 390, 62, 22),
        node("e", 390, 198, 22), node("f", 500, 130, 22),
        edge("a", "b"), edge("a", "c"), edge("b", "d"), edge("c", "d"), edge("c", "e"), edge("d", "f"),
        edge("e", "f")],
        "tall": {"a": [240, 60], "b": [140, 180], "c": [340, 180], "d": [140, 300], "e": [340, 300], "f": [240, 420]}},
}

LAYERS_A = {n: {"color": "teal", "tag": t} for n, t in zip("abcde", ["L0", "L1", "L1", "L2", "L3"])}
BEE_LAYERS = {n: {"color": "teal", "tag": t} for n, t in zip("abcdef", ["L0", "L1", "L1", "L2", "L2", "L3"])}


# Node colours, the same in every video (ANIMATION_GUIDE.md): not seen (white), waiting in the queue or on the
# stack, the node being checked now, and done.
WAIT, NOW, DONE = "yellow", "coral", "teal"
KEY = [["white", "not seen yet"], ["yellow", "waiting (queue or stack)"], ["coral", "being checked now"],
       ["teal", "done"]]


def Q(vals, x, y, **kw):
    """A queue drawn the textbook way (structures.py): front at the left, back at the right."""
    d = {"queue": list(vals), "x": x, "y": y}
    d.update(kw)
    return d


def S(vals, x, y, **kw):
    """A stack drawn the textbook way: a column on a fixed bottom, top pointer, push and pop."""
    d = {"stack": list(vals), "x": x, "y": y}
    d.update(kw)
    return d


def qs(vals, *steps, **kw):
    """Set a queue's contents; steps (if given) are its states one operation at a time, ending at vals."""
    d = {"queue": list(vals), "seq": [list(s) for s in steps] + [list(vals)] if steps else None, "gap": kw.pop("gap", None)}
    d.update(kw)
    return d


def ss(vals, *steps, **kw):
    d = {"stack": list(vals), "seq": [list(s) for s in steps] + [list(vals)] if steps else None}
    d.update(kw)
    return d

beats = []
B = beats.append

# ------------------------------------------------------------------ opening

B({"type": "talk", "backdrop": "park", "ribbon": "Searching a graph, by hand", "behind": {"spec": "frog_graph"},
   "guys": [{"guy": "bunny", "pose": "stand"}, {"guy": "snail", "pose": "stand"},
            {"guy": "frog", "pose": "wave", "face": "excited"},
            {"guy": "bee", "pose": "stand"}, {"guy": "cat", "pose": "stand"}],
   "lines": [
       L("frog", "Hi, everybody! I'm Frog. Today we learn two ways to search a graph, by hand."),
       L("bunny", "I'm going to be super fast at both!", pose="jump", face={"bunny": "excited"}),
       L("snail", "I'm going to be slow at both.", face={"snail": "sleepy", "bunny": "happy"}, pose={"bunny": "stand"}),
       L("frog", "That's fine. One step at a time. So, what even is a graph?", pose="point", face={"snail": "happy"}),
   ]})

# ------------------------------------------------------------------ 1 dots and lines
B({"type": "scene", "section": "A graph is dots and lines", "spec": "frog_graph",
   "vset": {"two1": {"arrow": [[170, 158], [290, 158]]}, "two2": {"arrow": [[290, 204], [170, 204]]},
            "twoway": {"x": 230, "y": 236}, "ntext": {"x": 104, "y": 96}, "mtext": {"x": 360, "y": 96},
            "bunny": {"x": 420, "y": 440}},
   "add": [guy("frog", 68, 224, 84, pose="point", face="excited"),
           guy("bunny", 470, 236, 58, face="happy", facing="left"),
           {"id": "two1", "arrow": [[296, 110], [296, 172]], "color": "coral"},
           {"id": "two2", "arrow": [[312, 172], [312, 110]], "color": "blue"},
           text("two-way!", 352, 104, size=12, id="twoway"),
           text("n = how many nodes", 150, 28, id="ntext"),
           text("m = how many edges", 420, 28, id="mtext")],
   "lines": [
       L("frog", "See these lily pads? In a graph, the dots are called nodes.", show=["a", "b", "c", "d", "e"]),
       L("frog", "The planks joining them are called edges.", show=FROG_E),
       L("frog", "An edge is a two-way street. I can hop from b down to c, or from c back up to b.",
         show=["two1", "two2", "twoway"]),
       L("bunny", "So a graph is just... dots and lines?", show=["bunny"]),
       L("frog", "Yep! Two letters to know. n is how many nodes there are.", show=["ntext"]),
       L("frog", "And m is how many edges.", show=["mtext"]),
   ]})
B({"type": "scene", "spec": "frog_graph", "build": False,
   "add": [guy("frog", 68, 224, 84, pose="think", face="thinking"),
           guy("bunny", 470, 236, 58, face="thinking", facing="left")],
   "card": {"text": "Count them! What are n and m?"},
   "lines": [
       L("frog", "Your turn. Count the pads and the planks. What are n and m?", countdown=4),
       L("frog", "Five pads: a, b, c, d, e. So n is five.",
         card={"kind": "a", "text": "n = 5 nodes\nm = 5 edges"}, face={"frog": "excited"}, pose={"frog": "point"},
         set={k: {"color": "yellow"} for k in "abcde"}),
       L("frog", "Five planks, so m is five too.", set={e: {"label": str(i + 1)} for i, e in enumerate(FROG_E)}),
       L("bunny", "I got six nodes.", face={"bunny": "confused"}),
       L("frog", "You counted me, Bunny. I'm a frog. Not a node.", face={"frog": "laughing", "bunny": "surprised"}),
   ]})

# ------------------------------------------------------------------ 2 neighbours and degree
B({"type": "scene", "section": "Neighbours and degree", "spec": "frog_graph", "backdrop": "town",
   "node_as": "house", "edge_as": "road",
   "add": [guy("bunny", 66, 226, 92, pose="hold_up", hold="signpost", face="excited"),
           guy("cat", 574, 232, 52, face="happy", facing="left")],
   "lines": [
       L("bunny", "Hi! Bunny here. Two nodes joined by an edge are neighbours, like houses on the same street."),
       L("bunny", "Who are a's neighbours? Follow its roads. One goes to b...",
         set=merge({"a": {"color": "yellow"}}, hl("a-b", labels=[1]))),
       L("bunny", "...and two goes to c. So a's neighbours are b and c.", set=hl("a-c", labels=[2])),
       L("bunny", "A node's degree is how many neighbours it has. Count the roads touching it: a has degree two."),
       L("cat", "Okay, speedy. What about c? How many roads touch it?", after=2.5, face={"cat": "thinking"}, pose={"bunny": "point"},
         set=merge(unhl("a-b", "a-c"), {"a": {"color": None}, "c": {"color": "yellow"}})),
       L("bunny", "One to a, two to b, three to d. Neighbours a, b and d. Degree three!",
         set=hl("a-c", "b-c", "c-d", labels=[1, 2, 3]), pose={"bunny": "hold_up"}),
       L("cat", "Correct. I'm a little impressed.", face={"cat": "proud"}),
   ]})

# ------------------------------------------------------------------ 3 paths and distance
B({"type": "scene", "section": "Paths and distance", "spec": "frog_graph", "backdrop": "park",
   "node_as": "stone", "edge_as": "road",
   "add": [guy("snail", 62, 230, 80, pose="hold_up", hold="map", face="happy"),
           guy("bunny", 150, 132, 52, face="excited", id="bun")],
   "lines": [
       L("snail", "Hello. I'm Snail. I'm slow, so I always want the shortest way."),
       L("snail", "A path walks along edges and never visits a node twice. Its length is how many edges you step on."),
       L("snail", "Bunny, go from a to e.", show=["bun"], set={"a": {"color": "yellow"}, "e": {"color": "yellow"}}),
       L("bunny", "Wheee! a, then b, then c, then d, then e! Phew.",
         path={"guy": "bun", "nodes": ["a", "b", "c", "d", "e"], "pose": "run", "at": [0, -10]},
         set={"bun": {"x": 540, "y": 132, "face": "tired", "effects": ["sweat"]}}),
       L("snail", "He stepped on four edges, so that path has length four.",
         set=hl("a-b", "b-c", "c-d", "d-e", labels=[1, 2, 3, 4])),
       L("snail", "But look: a, then c, then d, then e. Only three steps.",
         set=merge(unhl("a-b", "b-c"), hl("a-c", "c-d", "d-e", labels=[1, 2, 3])), face={"snail": "proud"}),
       L("snail", "Nothing is shorter, so the distance from a to e is three. Distance always means the shortest path."),
       L("bunny", "Show-off.", face={"bunny": "angry"}),
       L("snail", "Quick one: what's the distance from b to d?", after=2.5, hide=["bun"],
         set=merge(unhl(*FROG_E), {"a": {"color": None}, "e": {"color": None}, "b": {"color": "pink"},
                                   "d": {"color": "pink"}}), face={"snail": "happy"}),
       L("snail", "Two: b to c, then c to d. There's no road straight from b to d, so it can't be one.",
         set=hl("b-c", "c-d", labels=[1, 2])),
   ]})

# ------------------------------------------------------------------ 4 connected / components
B({"type": "scene", "section": "In one piece, or in pieces?", "spec": {"w": 600, "h": 240, "backdrop": "pond",
   "tall": {"v": [150, 80], "w": [290, 80], "x": [220, 190], "z": [220, 340]}, "items": [
    node("v", 170, 105, as_="lilypad"), node("w", 300, 105, as_="lilypad"), node("x", 235, 195, as_="lilypad"),
    node("z", 440, 170, as_="lilypad", color="lavender"),
    edge("v", "w", "plank"), edge("v", "x", "plank"), edge("w", "x", "plank"),
    guy("cat", 66, 226, 84, pose="think", face="thinking"),
    guy("snail", 520, 192, 56, pose="sit", face="sad", facing="left"),
    text("piece 1", 235, 40, id="p1"), text("piece 2", 440, 120, id="p2")]},
   "lines": [
       L("cat", "Cat here. I love puzzles."),
       L("cat", "A graph is connected when every node can get to every other node.",
         set=hl("v-w", "v-x", "w-x")),
       L("cat", "So, can v get to z?", after=1.5, set=merge(unhl("v-w", "v-x", "w-x"), {"v": {"color": "yellow"}, "z": {"color": "yellow"}})),
       L("snail", "Nobody can get to me. There's no edge to z at all."),
       L("cat", "So it's not connected. It falls into pieces, and each piece is a connected component.",
         face={"cat": "happy"}, pose={"cat": "point"}),
       L("cat", "v, w and x make one piece.", show=["p1"],
         set={"v": {"color": "pink"}, "w": {"color": "pink"}, "x": {"color": "pink"}}),
       L("cat", "And z, all by itself, is a piece too. Two components.", show=["p2"], set={"z": {"color": "lavender"}}),
       L("snail", "I'm a whole component. Nice.", face={"snail": "happy"}),
   ]})
B({"type": "scene", "build": False, "spec": {"w": 600, "h": 240, "backdrop": "park", "items": [
    node("p", 110, 80), node("q", 190, 190), node("r", 270, 80),
    node("s", 370, 80), node("t", 440, 190), node("u", 530, 120),
    edge("p", "q"), edge("q", "r"), edge("s", "t")]},
   "card": {"text": "How many connected components does Cat's graph have?"},
   "lines": [
       L("cat", "Your turn. How many pieces does my graph fall into?", countdown=5),
       L("cat", "Three. p, q and r are one piece.", card={"kind": "a", "text": "p-q-r"},
         set={"p": {"color": "pink"}, "q": {"color": "pink"}, "r": {"color": "pink"}}),
       L("cat", "s and t are another.", set={"s": {"color": "blue"}, "t": {"color": "blue"}},
         card={"kind": "a", "text": "p-q-r\ns-t"}),
       L("cat", "And u, on its own, is the third.", set={"u": {"color": "yellow"}},
         card={"kind": "a", "text": "p-q-r\ns-t\nu on its own\n= 3 components"}),
   ]})
B({"type": "talk", "backdrop": "classroom", "behind": {"spec": "frog_graph", "set": merge(hl("a-c", "c-d", "d-e"), {"a": {"color": "yellow"}, "e": {"color": "yellow"}})},
   "guys": [{"guy": "frog"}, {"guy": "bunny"}, {"guy": "snail"}, {"guy": "cat"}],
   "lines": [
       L("bunny", "Recap! Dots are nodes, lines are edges, and a node's degree is how many edges touch it.",
         pic={"spec": {"w": 300, "h": 170, "items": [node("a", 60, 110, 20), node("b", 150, 50, 20), node("c", 150, 130, 20, color="yellow", tag="3"),
          node("d", 245, 110, 20), edge("a", "b"), edge("a", "c"), edge("b", "c"), edge("c", "d")]}}),
       L("snail", "Distance is the length of the shortest path.",
         pic={"spec": {"w": 300, "h": 170, "items": [node("a", 40, 90, 20, color="yellow"), node("b", 120, 40, 20),
              node("c", 150, 130, 20), node("e", 260, 90, 20, color="yellow"), edge("a", "b"), edge("b", "e"),
              edge("a", "c", highlight=True, hcolor="#F2B33D", label="1"), edge("c", "e", highlight=True, hcolor="#F2B33D", label="2")]}}),
       L("cat", "Connected means one piece. If not, count the components.",
         pic={"spec": {"w": 300, "h": 170, "items": [node("p", 50, 60, 20, color="pink"), node("q", 110, 125, 20, color="pink"),
              node("r", 170, 60, 20, color="pink"), node("s", 250, 95, 20, color="blue"), edge("p", "q"), edge("q", "r")]}}),
       L("frog", "Now the fun part: searching!", pose="cheer", face={"frog": "excited"},
         pic={"spec": {"w": 300, "h": 170, "items": [{"prop": "magnifier", "x": 150, "y": 85, "size": 130}]}}),
   ]})

# ------------------------------------------------------------------ 5 BFS ripples
B({"type": "scene", "section": "BFS: breadth-first search", "spec": "frog_graph",
   "vset": {"r0": {"radii": [42], "squash": 1.0}, "r1": {"radii": [42, 158], "squash": 1.0},
            "r2": {"radii": [42, 158, 262], "squash": 1.0}, "r3": {"radii": [42, 158, 262, 376], "squash": 1.0},
            "bfs": {"x": 230, "y": -10}, "wide": {"x": 230, "y": -10}, "plop": {"x": 300, "y": 40},
            "rl": {"x": 120, "y": 300}},
   "add": [guy("sun", 62, 230, 84, pose="hold_up", hold="megaphone", face="excited"),
           text("BFS = breadth-first search", 330, 24, size=13, id="bfs"),
           text("breadth = width: search wide first", 330, 24, size=13, id="wide"),
           text("plop!", 150, 96, size=13, id="plop"),
           {"id": "r0", "ripple": [150, 142], "radii": [42], "squash": 0.45},
           {"id": "r1", "ripple": [150, 142], "radii": [42, 150], "squash": 0.45},
           {"id": "r2", "ripple": [150, 142], "radii": [42, 150, 275], "squash": 0.45},
           {"id": "r3", "ripple": [150, 142], "radii": [42, 150, 275, 410], "squash": 0.45},
           guy("frog", 324, 104, 44, pose="jump", face="excited"),
           guy("bee", 322, 236, 44, pose="jump", face="excited"),
           guy("ladybug", 448, 206, 44, pose="jump", face="excited"),
           guy("bird", 566, 208, 44, pose="jump", face="excited", facing="left"),
           text("layer = one ring", 470, 24, size=13, id="rl")],
   "hidden": ["bfs", "wide", "plop", "r0", "r1", "r2", "r3", "frog", "bee", "ladybug", "bird", "rl"],
   "lines": [
       L("sun", "Hello! I'm Sun, and I'm loud!", pose={"sun": "cheer"}),
       L("sun", "Our first search is called breadth-first search. Its short name is BFS.", show=["bfs"],
         pose={"sun": "hold_up"}),
       L("sun", "Breadth means width. We search wide first: the whole ring of neighbours, before going any further out.",
         hide=["bfs"], show=["wide", "r1"]),
       L("sun", "It starts at one node. Today, that's a.", hide=["wide", "r1"], show=["bfs"]),
       L("sun", "Drop a pebble on a. Plop!", show=["plop", "r0"], face={"sun": "laughing"}),
       L("sun", "That's ring zero. A layer is all the nodes in one ring, so a is in layer zero.", hide=["plop"],
         show=["rl"], set={"a": {"color": "teal", "tag": "L0"}}, face={"sun": "excited"}),
       L("sun", "Now the ripple spreads.", hide=["r0"], show=["r1"]),
       L("sun", "It reaches b...", set={"b": {"color": "teal", "tag": "L1"}}, show=["frog"]),
       L("sun", "...and c. That's layer one!", set={"c": {"color": "teal", "tag": "L1"}}, show=["bee"]),
       L("frog", "Hop! I'm in layer one!", set={"frog": {"effects": ["sparkles"]}}),
       L("sun", "Next ring. Only new nodes count.", hide=["r1"], show=["r2"], set={"frog": {"effects": []}}),
       L("sun", "From b: nothing new.", set=hl("a-b", "b-c"), face={"sun": "thinking"}),
       L("sun", "From c: d is new. Layer two!", show=["ladybug"],
         set=merge(unhl("a-b", "b-c"), hl("c-d"), {"d": {"color": "teal", "tag": "L2"}}), face={"sun": "excited"}),
       L("sun", "Ring three reaches e. Layer three!", hide=["r2"], show=["r3", "bird"],
         set=merge(unhl("c-d"), hl("d-e"), {"e": {"color": "teal", "tag": "L3"}})),
       L("bird", "Tweet! Last one!", set={"bird": {"effects": ["notes"]}}),
       L("sun", "Rings are layers. One whole ring, then the next.", set=unhl("d-e"), pose={"sun": "point"}),
   ]})
# the queue, before BFS uses one
QX, QY, QW = 112, 80, 72
B({"type": "scene", "section": "A queue: first in, first out", "host": {"guy": "bee", "pose": "point"},
   "spec": {"w": 600, "h": 300, "backdrop": "street", "items": [
    {"text": "SHOP", "x": 52, "y": 170, "style": "sign", "size": 18, "post": 44, "id": "shop"},
    Q([], QX, QY, cw=QW, cell=36, slots=4, size=15, id="q"),
    guy("cat", 392, 262, 58, face="happy", facing="left"),
    guy("bunny", 438, 262, 58, face="happy", facing="left"),
    guy("frog", 484, 262, 58, face="happy", facing="left"),
    guy("snail", 530, 262, 58, face="sleepy", facing="left"),
    text("first in, first out", 300, 160, size=15, id="fifo")]},
   "hidden": ["q", "fifo"],
   "lines": [
       L("bee", "Buzz! I'm Bee. BFS keeps the nodes it still has to check in a queue. A queue is a line, like the line at a shop.",
         show=["q"]),
       L("bee", "Joining the back of the line is called enqueue. Cat enqueues first.",
         set={"cat": {"x": 148}, "q": qs(["Cat"])}),
       L("bee", "Cat is the front of the line, at the counter. Then Bunny enqueues, at the back.",
         set={"bunny": {"x": 206}, "q": qs(["Cat", "Bunny"])}),
       L("bee", "Then Frog enqueues.", set={"frog": {"x": 264}, "q": qs(["Cat", "Bunny", "Frog"])}),
       L("snail", "And I enqueue at the back. As usual.",
         set={"snail": {"x": 322}, "q": qs(["Cat", "Bunny", "Frog", "Snail"])}),
       L("bee", "Leaving from the front is called dequeue. Cat is at the front, so Cat dequeues first.",
         set={"cat": {"x": 70, "face": "excited"}, "q": qs(["Bunny", "Frog", "Snail"], gap=1)}),
       L("bee", "Everyone shuffles forward. Bunny is the new front.", hide=["cat"],
         set={"bunny": {"x": 148}, "frog": {"x": 206}, "snail": {"x": 264}, "q": qs(["Bunny", "Frog", "Snail"])}),
       L("bee", "First in, first out. Cat came in first, so Cat went out first. Snail came in last, so she'll go out last.",
         show=["fifo"], set={"snail": {"face": "sad"}}),
       L("bee", "That's why BFS finishes a whole ring before the next: the nodes found first are checked first.",
         face={"bee": "excited"}),
   ]})

# ------------------------------------------------------------------ 6 BFS by hand
BQX, BQY = 470, 50
TX, TY = 430, 122
B({"type": "scene", "section": "BFS by hand, with a queue", "spec": {"w": 760, "h": 350, "backdrop": "classroom",
   "tall": {"a": [110, 60], "b": [50, 160], "c": [170, 160], "d": [170, 260], "e": [170, 360]}, "items": [
    node("a", 70, 150, 22), node("b", 160, 80, 22), node("c", 160, 220, 22),
    node("d", 260, 150, 22), node("e", 360, 150, 22),
    edge("a", "b"), edge("a", "c"), edge("b", "c"), edge("c", "d"), edge("d", "e"),
    Q([], BQX, BQY, cw=42, cell=34, slots=4, size=16, id="q"),
    {"id": "tab", "table": [], "head": ["step", "queue, front to back", "layer"], "x": TX, "y": TY,
     "colw": [44, 140, 110], "rowh": 22, "size": 13},
    {"id": "key", "key": KEY, "x": 104, "y": 268, "size": 12},
    guy("bee", 46, 342, 74, pose="hold_up", hold="clipboard", face="happy")]},
   "vset": {"q": {"x": 300, "y": 60}, "tab": {"x": 240, "y": 132}, "key": {"x": 250, "y": 300},
            "bee": {"x": 60, "y": 452}},
   "hidden": ["q", "tab", "key"],
   "lines": [
       L("bee", "Now BFS by hand. I keep a queue, a table of the steps, and a colour for every node.",
         show=["q", "tab"]),
       L("bee", "White means not seen yet. Yellow, waiting in the queue. Coral, being checked now. Teal, done.",
         show=["key"]),
       L("bee", "Start at a. Enqueue a, and write it in layer zero.",
         set={"a": {"color": WAIT}, "q": qs(["a"]), "tab": {"table": [["0", "a", "a: 0"]]}}),
       L("bee", "Dequeue the front: a. Now we check its neighbours.",
         set={"a": {"color": NOW}, "q": qs([])}, pose={"bee": "point"}),
       L("bee", "In alphabet order. First, b. b is new, so enqueue it at the back. Layer one.",
         set=merge(hl("a-b"), {"b": {"color": WAIT}, "q": qs(["b"]),
                               "tab": {"table": [["0", "a", "a: 0"], ["1", "b", "b: 1"]]}}), face={"bee": "excited"}),
       L("bee", "Next, c. New too! Enqueue it behind b.",
         set=merge(hl("a-c"), {"c": {"color": WAIT}, "q": qs(["b", "c"]),
                               "tab": {"table": [["0", "a", "a: 0"], ["1", "b, c", "b: 1, c: 1"]]}})),
       L("bee", "a is done. Dequeue the front: b.",
         set=merge(unhl("a-b", "a-c"), {"a": {"color": DONE}, "b": {"color": NOW}, "q": qs(["c"])}), face={"bee": "happy"}),
       L("bee", "b's neighbours are a and c. Both already seen. Nothing to enqueue.",
         set=merge(hl("a-b", "b-c"), {"tab": {"table": [["0", "a", "a: 0"], ["1", "b, c", "b: 1, c: 1"], ["2", "c", "-"]]}}),
         face={"bee": "thinking"}),
       L("bee", "b is done. Dequeue c.",
         set=merge(unhl("a-b", "b-c"), {"b": {"color": DONE}, "c": {"color": NOW}, "q": qs([])}), face={"bee": "happy"}),
       L("bee", "a, seen. b, seen. d is new! Enqueue d. Layer two.",
         set=merge(hl("c-d"), {"d": {"color": WAIT}, "q": qs(["d"]),
                               "tab": {"table": [["0", "a", "a: 0"], ["1", "b, c", "b: 1, c: 1"], ["2", "c", "-"],
                                                 ["3", "d", "d: 2"]]}}), face={"bee": "excited"}),
       L("bee", "c is done. Dequeue d.",
         set=merge(unhl("c-d"), {"c": {"color": DONE}, "d": {"color": NOW}, "q": qs([])}), face={"bee": "happy"}),
       L("bee", "c, seen. e is new! Enqueue e. Layer three.",
         set=merge(hl("d-e"), {"e": {"color": WAIT}, "q": qs(["e"]),
                               "tab": {"table": [["0", "a", "a: 0"], ["1", "b, c", "b: 1, c: 1"], ["2", "c", "-"],
                                                 ["3", "d", "d: 2"], ["4", "e", "e: 3"]]}}), face={"bee": "excited"}),
       L("bee", "d is done. Dequeue e. Its only neighbour, d, is seen.",
         set=merge(unhl("d-e"), {"d": {"color": DONE}, "e": {"color": NOW}, "q": qs([]),
                                 "tab": {"table": [["0", "a", "a: 0"], ["1", "b, c", "b: 1, c: 1"], ["2", "c", "-"],
                                                   ["3", "d", "d: 2"], ["4", "e", "e: 3"], ["5", "empty", "-"]]}}),
         face={"bee": "thinking"}),
       L("bee", "e is done, and the queue is empty, so we're finished! Layers: a, then b and c, then d, then e.",
         set={"e": {"color": DONE}}, face={"bee": "proud"}, pose={"bee": "cheer"}),
   ]})
B({"type": "scene", "spec": "bee_graph", "h": 320,
   "add": [Q([], 200, 266, cw=40, cell=32, slots=4, size=16, id="q")],
   "card": {"text": "This is Bee's graph. Run BFS from a with a queue. Write every layer."},
   "lines": [
       L("bee", "Your turn, on my bigger graph. Run BFS from a with a queue, and write every layer.", countdown=8),
       L("fish", "Fish here, I'll answer! Enqueue a. Dequeue a. b and c are new, so enqueue b, then c.",
         card={"kind": "a", "text": "L0 = [a]" + NL + "L1 = [b, c]"},
         set=merge(hl("a-b", "a-c"), {"a": {"color": DONE, "tag": "L0"}, "b": {"color": WAIT, "tag": "L1"},
                                      "c": {"color": WAIT, "tag": "L1"}, "q": qs(["b", "c"], ["a"], [], ["b"])})),
       L("fish", "Dequeue b. a is seen. d is new: enqueue d.",
         set=merge(unhl("a-b", "a-c"), hl("b-d"), {"b": {"color": DONE}, "d": {"color": WAIT, "tag": "L2"},
                                                   "q": qs(["c", "d"], ["c"])}),
         card={"kind": "a", "text": "L0 = [a]" + NL + "L1 = [b, c]" + NL + "L2 = [d"}),
       L("fish", "Dequeue c. a and d are seen. e is new: enqueue e. Layer two is d and e.",
         set=merge(unhl("b-d"), hl("c-d", "c-e"), {"c": {"color": DONE}, "e": {"color": WAIT, "tag": "L2"},
                                                   "q": qs(["d", "e"], ["d"])}),
         card={"kind": "a", "text": "L0 = [a]" + NL + "L1 = [b, c]" + NL + "L2 = [d, e]"}),
       L("fish", "Dequeue d. f is new: enqueue f. Layer three is f.",
         set=merge(unhl("c-d", "c-e"), hl("d-f"), {"d": {"color": DONE}, "f": {"color": WAIT, "tag": "L3"},
                                                   "q": qs(["e", "f"], ["e"])}),
         card={"kind": "a", "text": "L0 = [a]" + NL + "L1 = [b, c]" + NL + "L2 = [d, e]" + NL + "L3 = [f]"}),
       L("fish", "Dequeue e, then f. Nothing new. The queue is empty. Blub!",
         set=merge(unhl("d-f"), {"e": {"color": DONE}, "f": {"color": DONE}, "q": qs([], ["f"])}),
         face={"fish": "excited"}),
   ]})

# ------------------------------------------------------------------ 7 layer = distance
B({"type": "scene", "section": "The layer number IS the distance", "spec": "bee_graph", "set": BEE_LAYERS,
   "add": [guy("fish", 560, 232, 74, pose="hold_up", hold="ruler", face="excited", facing="left")],
   "lines": [
       L("fish", "Blub! Now, the magic part. The layer number IS the distance from the start."),
       L("fish", "d is in layer two. And look: a, then b, then d. Two hops.", set=hl("a-b", "b-d", labels=[1, 2])),
       L("fish", "BFS finds everything one hop away, then everything two hops away, and so on. It never finds a node late."),
       L("fish", "So f, in layer three, is three hops from a. And e, in layer two, is two.",
         set=hl("a-b", "b-d", "d-f", labels=[1, 2, 3]), face={"fish": "proud"}),
   ]})

# ------------------------------------------------------------------ 8 BFS tree
B({"type": "scene", "section": "The BFS tree, and the extra edges", "spec": "frog_graph", "set": LAYERS_A,
   "add": [guy("bird", 62, 230, 82, pose="point", face="excited"),
           text("loop", 205, 140, size=13, id="loop"),
           text("glowing = BFS tree", 420, 28, id="glow")],
   "hidden": ["loop", "glow"],
   "lines": [
       L("bird", "Tweet! I'm Bird, and I love trees. First, a loop, or cycle, is a path that comes back to where it started.",
         set=hl("a-b", "b-c", "a-c"), show=["loop"]),
       L("bird", "Like a, then b, then c, and back to a. A tree is a connected graph with no loops at all.",
         face={"bird": "happy"}),
       L("bird", "In BFS, every node but the start was first found along one edge. b and c were found from a.",
         hide=["loop"], set=merge(unhl("b-c"), hl("a-b", "a-c")), face={"bird": "excited"}),
       L("bird", "d from c, and e from d.", set=hl("c-d", "d-e")),
       L("bird", "Those glowing edges make the BFS tree. No loops! Tweet tweet!", show=["glow"], face={"bird": "laughing"}),
       L("bird", "Any other edge is a non-tree edge. Here, that's just b to c.",
         set={"b-c": {"as": "rope", "dashed": True, "label": "extra"}}, face={"bird": "excited"}),
       L("bird", "b is in layer one, and so is c. Same layer."),
       L("bird", "That's the BFS rule: a non-tree edge joins the same layer, or next-door layers. It never skips a layer."),
   ]})
B({"type": "scene", "section": "Why can't an extra edge skip a layer?", "spec": {"w": 600, "h": 240, "backdrop": "classroom", "items": [
    text("L0", 180, 30), text("L1", 290, 30), text("L2", 400, 30), text("L3", 510, 30),
    node("s", 180, 110, 22, color=DONE), node("u", 290, 110, 22, color=NOW),
    node("v", 345, 195, 22),
    edge("s", "u"), edge("u", "v"),
    guy("frog", 66, 232, 76, pose="think", face="thinking"),
    {"text": "X", "x": 510, "y": 114, "style": "big", "size": 46, "color": "red", "id": "X"}]},
   "lines": [
       L("frog", "Why can't it skip? Say u is in layer one, and v is u's neighbour. Where can v be?",
         show=["v", "u-v"], after=1.5),
       L("frog", "Scanning layer one looks at all of u's neighbours. So if v is still new, it goes into layer two.",
         set=merge({"v": {"x": 400, "y": 110, "color": WAIT}}, hl("u-v")), face={"frog": "excited"},
         pose={"frog": "point"}),
       L("frog", "If v was found earlier, it's in layer zero or one. So, layer two at the latest.",
         set=merge(unhl("u-v"), {"v": {"x": 290, "y": 195, "color": DONE, "tag": "seen"}})),
       L("frog", "Layer three? Impossible. v was already written down.",
         set={"v": {"x": 510, "y": 110, "color": "white", "tag": None}, "u-v": {"highlight": None, "dashed": True}},
         show=["X"], face={"frog": "determined"}),
   ]})
B({"type": "talk", "backdrop": "pond", "behind": {"spec": "frog_graph", "set": LAYERS_A},
   "guys": [{"guy": "sun"}, {"guy": "bee"}, {"guy": "fish"}, {"guy": "bird"}],
   "lines": [
       L("sun", "Breadth-first search recap! Spread out from the start in rings!", pose="cheer",
         pic={"spec": {"w": 300, "h": 170, "items": [{"ripple": [150, 90], "radii": [30, 75, 125], "squash": 0.5},
              node("a", 150, 90, 18, color=DONE)]}}),
       L("bee", "Use a queue: enqueue new nodes at the back, dequeue from the front.",
         pic={"spec": {"w": 300, "h": 170, "items": [Q(["b", "c", "d"], 80, 82, cw=40, cell=34, slots=3, size=16)]}}),
       L("fish", "The layer number is the distance.",
         pic={"spec": {"w": 300, "h": 170, "items": [node("a", 40, 95, 18, color=DONE, tag="L0"), node("b", 115, 95, 18, color=DONE, tag="L1"),
              node("d", 190, 95, 18, color=DONE, tag="L2"), node("e", 265, 95, 18, color=DONE, tag="L3"),
              edge("a", "b"), edge("b", "d"), edge("d", "e")]}}),
       L("bird", "And extra edges never skip a layer. Tweet!", pose="cheer",
         pic={"spec": {"w": 300, "h": 170, "items": [node("b", 80, 60, 20, color=DONE, tag="L1"), node("c", 220, 60, 20, color=DONE, tag="L1"),
              node("d", 150, 135, 20, color=DONE, tag="L2"), edge("b", "d"), edge("c", "d"), edge("b", "c", dashed=True)]}}),
   ]})

# ------------------------------------------------------------------ 9 DFS cave
CAVE = {"w": 760, "h": 240, "backdrop": "cave",
        "tall": {"s": [220, 50], "q": [220, 190], "p": [90, 310], "r": [350, 310]}, "items": [
    node("p", 120, 190, 20, as_="stone"), node("q", 280, 190, 20, as_="stone"), node("r", 440, 190, 20, as_="stone"),
    node("s", 280, 80, 20, as_="stone"),
    edge("p", "q", "line"), edge("q", "r", "line"), edge("q", "s", "line"),
    guy("ladybug", 160, 214, 62, pose="walk", hold="flashlight", face="worried", id="lb"),
    {"id": "t1", "trail": [[140, 222], [250, 222]], "step": 13},
    {"id": "t2", "trail": [[310, 222], [415, 222]], "step": 13},
    {"id": "t3", "trail": [[296, 165], [296, 105]], "step": 13},
    {"id": "back", "arrow": [[420, 232], [320, 232]], "color": "coral", "width": 4},
    text("dead end", 510, 120, style="sign", size=12, post=34, id="dead"),
    S([], 628, 226, cell=34, cw=62, slots=3, size=17, id="st"),
    text("DFS = depth-first search", 380, 24, size=14, id="dfs"),
    text("depth = how deep: go deep first", 380, 24, size=14, id="deep")]}
B({"type": "scene", "section": "DFS: depth-first search", "spec": CAVE,
   "vset": {"dfs": {"x": 260, "y": -20}, "deep": {"x": 260, "y": -20}},
   "hidden": ["st", "dfs", "deep", "t1", "t2", "t3", "back", "dead"],
   "lines": [
       L("ladybug", "Um... hi. I'm Ladybug. Our second search is called depth-first search. Its short name is DFS.",
         show=["dfs"]),
       L("ladybug", "Depth means how deep. We go as deep as we can down one path, before backing up. Like exploring a dark cave.",
         hide=["dfs"], show=["deep"]),
   ]})
SX, SY = 280, 262
B({"type": "scene", "section": "A stack: last in, first out", "host": {"guy": "ladybug", "pose": "point"},
   "spec": {"w": 560, "h": 300, "backdrop": "kitchen", "items": [
    S([], SX, SY, cell=40, cw=92, slots=4, size=20, id="st", label="stack", **{"as": "plates"}),
    text("last in, first out", 460, 200, size=15, id="lifo")]},
   "hidden": ["lifo"], "vset": {"st": {"x": 360}, "lifo": {"x": 360, "y": 290}},
   "lines": [
       L("ladybug", "To back up the right way, DFS keeps its path in a stack. Um, a stack is like a pile of plates."),
       L("ladybug", "Putting a plate on top is called push. Push a.", set={"st": ss(["a"])}),
       L("ladybug", "Push b. It goes on top of a.", set={"st": ss(["a", "b"])}),
       L("ladybug", "Push c. The top is always the newest plate.", set={"st": ss(["a", "b", "c"])}, face={"ladybug": "excited"}),
       L("ladybug", "Taking the top plate off is called pop. Pop: off comes c.", set={"st": ss(["a", "b"])},
         face={"ladybug": "happy"}),
       L("ladybug", "Pop again: b. Only the top is ever touched.", set={"st": ss(["a"])}),
       L("ladybug", "Last in, first out. c went in last, so c came out first.", show=["lifo"]),
       L("ladybug", "That's how DFS backs up: pop the stack, and you're back one step.", face={"ladybug": "excited"}),
   ]})
B({"type": "scene", "section": "DFS in a cave, with a stack", "spec": CAVE, "build": False,
   "vset": {"back": {"arrow": [[332, 300], [242, 212]]}, "st": {"x": 480, "y": 340}},
   "hidden": ["t1", "t2", "t3", "back", "dead", "dfs", "deep"],
   "lines": [
       L("ladybug", "I start at p. Push p on the stack.",
         set={"p": {"color": NOW}, "st": ss(["p"])}),
       L("ladybug", "p's first unvisited neighbour is q. Go into q, and push it.",
         set={"p": {"color": WAIT}, "q": {"color": NOW}, "lb": {"x": 320, "face": "determined"}, "st": ss(["p", "q"])},
         show=["t1"]),
       L("ladybug", "q's neighbours are p, r, s. p is visited. r is new. Deeper! Push r.",
         set={"q": {"color": WAIT}, "r": {"color": NOW}, "lb": {"x": 480}, "st": ss(["p", "q", "r"])}, show=["t2"]),
       L("ladybug", "Uh oh. r has nothing new. Dead end.", show=["dead"],
         set={"lb": {"pose": "stand", "face": "worried", "effects": ["sweat"]}}),
       L("ladybug", "Stuck? Pop r off the stack. Now q is on top, so we're back at q.", show=["back"],
         set={"r": {"color": DONE}, "q": {"color": NOW}, "st": ss(["p", "q"]),
              "lb": {"x": 330, "facing": "left", "pose": "walk", "face": "happy", "effects": []}}),
       L("ladybug", "q's next way is s. Push s. Ooh, sparkly.", hide=["back"], show=["t3"],
         set={"q": {"color": WAIT}, "s": {"color": NOW}, "st": ss(["p", "q", "s"]),
              "lb": {"x": 318, "y": 96, "facing": "right", "pose": "walk", "face": "excited", "effects": ["sparkles"]}}),
   ]})
# ------------------------------------------------------------------ 10 DFS on Bee's graph
B({"type": "scene", "section": "DFS on Bee's graph", "spec": "bee_graph", "backdrop": "cave", "w": 720,
   "add": [guy("mushroom", 58, 232, 80, pose="hold_up", hold="rope", face="calm"),
           S([], 600, 226, cell=26, cw=54, slots=6, size=15, id="st"),
           text("rope = stack", 470, 214, size=14, id="rs")],
   "hidden": ["rs"],
   "vset": {"st": {"x": 500, "y": 440}, "rs": {"x": 300, "y": 480}, "mushroom": {"x": 60, "y": 470}},
   "lines": [
       L("mushroom", "Hello. I'm Mushroom. Now, depth-first search on Bee's graph. Start at a: push a.",
         set={"a": {"color": NOW}, "st": ss(["a"])}),
       L("mushroom", "My rope is the stack. Each node we go into is a knot on the rope: a push. Climbing back up is a pop.",
         show=["rs"]),
       L("mushroom", "At a, the neighbours are b, c. b is new. Go into b: push b.",
         set={"a": {"color": WAIT}, "b": {"color": NOW}, "a-b": {"as": "rope", "highlight": True}, "st": ss(["a", "b"])}),
       L("mushroom", "At b, the neighbours are a and d. Skip the visited one. Go into d: push d.",
         set={"b": {"color": WAIT}, "d": {"color": NOW}, "b-d": {"as": "rope", "highlight": True}, "st": ss(["a", "b", "d"])}),
       L("mushroom", "And now we're at d, on top of the stack."),
   ]})
B({"type": "scene", "spec": "bee_graph", "backdrop": "cave", "build": False, "w": 720,
   "add": [S(["a", "b", "d"], 600, 226, cell=26, cw=54, slots=6, size=15, id="st")],
   "set": {"a": {"color": WAIT, "tag": "1"}, "b": {"color": WAIT, "tag": "2"}, "d": {"color": NOW, "tag": "3"},
           "a-b": {"as": "rope", "highlight": True}, "b-d": {"as": "rope", "highlight": True}},
   "card": {"text": "Finish the DFS from a. Write the order the nodes are visited in."},
   "lines": [
       L("mushroom", "Your turn. Finish the walk. In what order are the nodes visited?", countdown=8),
       L("mushroom", "At d: b, c, f. b is visited, so go into c. Push c.",
         card={"kind": "a", "text": "a, b, d, c"},
         set={"d": {"color": WAIT}, "c": {"color": NOW, "tag": "4"}, "c-d": {"as": "rope", "highlight": True},
              "st": ss(["a", "b", "d", "c"])}),
       L("mushroom", "At c: a and d are visited. e is new. Push e.",
         card={"kind": "a", "text": "a, b, d, c, e"},
         set={"c": {"color": WAIT}, "e": {"color": NOW, "tag": "5"}, "c-e": {"as": "rope", "highlight": True},
              "st": ss(["a", "b", "d", "c", "e"])}),
       L("mushroom", "At e: c is visited. f is new. Push f.",
         card={"kind": "a", "text": "a, b, d, c, e, f"},
         set={"e": {"color": WAIT}, "f": {"color": NOW, "tag": "6"}, "e-f": {"as": "rope", "highlight": True},
              "st": ss(["a", "b", "d", "c", "e", "f"])}),
       L("mushroom", "At f, nothing is new. Pop f. Back at e, c, d, b, and a, nothing is new either, so we pop each one, climbing back up the rope.",
         set={**{n: {"color": DONE} for n in "abcdef"},
              "st": ss([], ["a", "b", "d", "c", "e"], ["a", "b", "d", "c"], ["a", "b", "d"], ["a", "b"], ["a"])}),
       L("mushroom", "The stack is empty, so we're done. The order is a, b, d, c, e, f."),
   ]})

# ------------------------------------------------------------------ 11 DFS extra edges
B({"type": "scene", "section": "DFS extra edges join family", "spec": {"w": 600, "h": 240, "backdrop": "park", "items": [
    node("a", 300, 32, 17, color="yellow"), node("b", 250, 78, 17), node("c", 300, 124, 17, color="pink"),
    node("d", 250, 170, 17), node("e", 300, 214, 17),
    edge("a", "b", highlight=True), edge("b", "c", highlight=True), edge("c", "d", highlight=True),
    edge("d", "e", highlight=True), edge("a", "c", dashed=True, id="ac"),
    text("grandparent", 400, 32, id="gp"), text("grandchild", 400, 124, id="gc"),
    guy("bird", 120, 230, 84, pose="hold_up", hold="ladder", face="happy")]},
   "lines": [
       L("bird", "Tweet! More trees! The edges DFS stepped along make the DFS tree. Here's Frog's, hanging from a."),
       L("bird", "In a tree hanging from a, the node just above you is your parent. a is b's parent, and b is c's parent.", show=["gp", "gc"]),
       L("bird", "So a is c's grandparent. Parents, grandparents and so on, all the way up, are your ancestors."),
       L("bird", "Frog's graph has one extra edge, a to c. It joins c to its own grandparent.", show=["ac"]),
       L("bird", "That's the DFS rule: a non-tree edge always joins a node to one of its ancestors. A parent, a grandparent, and so on."),
   ]})
B({"type": "scene", "spec": {"w": 600, "h": 240, "backdrop": "park", "items": [
    node("r", 300, 34, 18), node("x", 220, 104, 18), node("y", 380, 104, 18),
    node("p", 160, 180, 18), node("q", 270, 180, 18, color="pink"), node("z", 380, 180, 18, color="pink"),
    edge("r", "x", highlight=True), edge("r", "y", highlight=True), edge("x", "p", highlight=True),
    edge("x", "q", highlight=True), edge("y", "z", highlight=True), edge("q", "z", dashed=True),
    {"text": "X", "x": 325, "y": 196, "style": "big", "size": 40, "color": "red", "id": "X"},
    guy("bird", 520, 230, 84, pose="point", face="determined", facing="left")]},
   "lines": [
       L("bird", "In this DFS tree, q and z hang on different branches. They're cousins."),
       L("bird", "An edge between cousins can never be a DFS non-tree edge. Never!", show=["q-z", "X"]),
   ]})
B({"type": "talk", "backdrop": "cave", "behind": {"spec": "bee_graph", "set": {
       "a": {"color": DONE, "tag": "1"}, "b": {"color": DONE, "tag": "2"}, "d": {"color": DONE, "tag": "3"},
       "c": {"color": DONE, "tag": "4"}, "e": {"color": DONE, "tag": "5"}, "f": {"color": DONE, "tag": "6"},
       "a-b": {"as": "rope", "highlight": True}, "b-d": {"as": "rope", "highlight": True}, "c-d": {"as": "rope", "highlight": True},
       "c-e": {"as": "rope", "highlight": True}, "e-f": {"as": "rope", "highlight": True}}},
   "guys": [{"guy": "ladybug"}, {"guy": "mushroom"}, {"guy": "bird"}],
   "lines": [
       L("ladybug", "Depth-first search recap! Always go deeper, to the first unvisited neighbour, and push it.",
         pic={"spec": {"w": 300, "h": 170, "items": [node("p", 50, 40, 18, color=WAIT, as_="stone"), node("q", 130, 85, 18, color=WAIT, as_="stone"),
              node("r", 210, 130, 18, color=NOW, as_="stone"), edge("p", "q", "rope", highlight=True), edge("q", "r", "rope", highlight=True),
              {"arrow": [[250, 60], [262, 135]], "color": "coral"}]}}),
       L("mushroom", "Stuck? Pop the stack, and you're back one step.",
         pic={"spec": {"w": 300, "h": 170, "items": [S(["p", "q", "r"], 130, 160, cell=26, cw=56, slots=3, size=15, op="pop")]}}),
       L("bird", "And extra edges join a node to its ancestor. Tweet!", pose="cheer",
         pic={"spec": {"w": 300, "h": 170, "items": [node("a", 150, 25, 16, color=DONE), node("b", 115, 80, 16, color=DONE), node("c", 150, 140, 16, color=DONE),
              edge("a", "b", highlight=True, hcolor="#F2B33D"), edge("b", "c", highlight=True, hcolor="#F2B33D"), edge("a", "c", dashed=True)]}}),
   ]})

# ------------------------------------------------------------------ 12 snip to a tree
B({"type": "scene", "section": "Snip it down to a tree", "spec": "frog_graph",
   "add": [guy("flower", 64, 228, 82, pose="hold_up", hold="scissors", face="happy"),
           text("loop!", 205, 140, size=13, id="loop"),
           text("n = 5 nodes, m = 5 edges", 300, 28, size=13, id="nm")],
   "hidden": ["loop", "nm"],
   "lines": [
       L("flower", "Hi, I'm Flower. Snip snip! Frog's graph has a loop: a, then b, then c, and back to a.",
         set=hl("a-b", "b-c", "a-c"), show=["loop"]),
       L("flower", "Remember, a tree has no loops. So this isn't a tree. Not yet!",
         face={"flower": "thinking"}),
       L("flower", "A tree with n nodes has exactly n minus one edges. Here n is five, so a tree keeps four edges.",
         show=["nm"], face={"flower": "happy"}),
       L("flower", "So how many snips? Take m, subtract n, then add one. Five minus five is zero, plus one is one. One snip!",
         set={"nm": {"text": "snips = m - n + 1 = 1"}}),
       L("flower", "Snip! b to c is gone.", hide=["loop"], set=merge(unhl("a-b", "a-c"), {"b-c": {"highlight": None, "cut": True}}),
         face={"flower": "determined"}, pose={"flower": "point"}),
       L("flower", "Five nodes, four edges, no loops. Now it's a tree!", hide=["b-c"], face={"flower": "excited"},
         pose={"flower": "cheer"}),
       L("flower", "The edges you snip are exactly the non-tree edges. b to c was BFS's extra edge, remember?"),
   ]})
B({"type": "scene", "spec": "bee_graph", "build": False,
   "card": {"text": "Bee's graph has n = 6 and m = 7. How many edges must go to make a tree?"},
   "lines": [
       L("flower", "Your turn. Bee's graph has six nodes and seven edges. How many snips make it a tree?", countdown=5),
       L("flower", "Seven minus six is one, plus one makes two. Two snips.", card={"kind": "a", "text": "7 - 6 + 1 = 2"}),
       L("flower", "Like the two BFS extra edges, c to d and e to f.", set={"c-d": {"cut": True}, "e-f": {"cut": True}}),
   ]})

# ------------------------------------------------------------------ 13 weak spots
B({"type": "scene", "section": "Weak spots: bridges and cut vertices", "spec": {"w": 600, "h": 240, "backdrop": "town", "items": [
    node("p", 220, 195, 20), node("q", 420, 195, 20), node("r", 320, 90, 20),
    edge("p", "q", "plank"), edge("p", "r", "plank"), edge("q", "r", "plank"),
    {"id": "via", "arrow": [[405, 165], [320, 125], [235, 165]], "curve": 0.2, "dashed": True, "color": "blue"},
    guy("cloud", 70, 228, 82, pose="hold_up", hold="scissors", face="determined"),
    guy("bunny", 470, 214, 56, face="happy", facing="left")]},
   "lines": [
       L("cloud", "Ooh, drama! I'm Cloud. A bridge is one edge that breaks the graph into pieces when you remove it."),
       L("cloud", "Watch. I cut p to q.", set={"p-q": {"cut": True}}),
       L("bunny", "Not broken! I just go round, through r.", show=["via"], face={"bunny": "excited"}),
       L("cloud", "Right. He went round. p to q is on a loop, so it's not a bridge."),
   ]})
B({"type": "scene", "build": False, "spec": {"w": 600, "h": 240, "backdrop": "town",
   "tall": {"s": [220, 60], "r": [220, 190], "p": [130, 320], "q": [310, 320]}, "items": [
    node("p", 200, 200, 20), node("q", 340, 200, 20), node("r", 270, 105, 20), node("s", 470, 105, 20),
    edge("p", "q", "plank"), edge("p", "r", "plank"), edge("q", "r", "plank"), edge("r", "s", "plank"),
    guy("cloud", 70, 228, 82, pose="hold_up", hold="scissors", face="determined"),
    guy("snail", 520, 112, 50, face="happy", facing="left")]},
   "lines": [
       L("cloud", "Now I cut r to s.", set={"r-s": {"cut": True, "label": "bridge"}}),
       L("snail", "I'm stuck. Again.", face={"snail": "worried"}),
       L("cloud", "r to s is on no loop, so it's a bridge. The test: an edge is a bridge exactly when it's on no cycle."),
   ]})
B({"type": "scene", "build": False, "spec": {"w": 600, "h": 240, "backdrop": "town",
   "tall": {"p": [130, 60], "q": [310, 60], "r": [220, 190], "s": [130, 320], "t": [310, 320]}, "items": [
    node("p", 200, 95, 20), node("q", 200, 200, 20), node("r", 330, 148, 20), node("s", 460, 95, 20),
    node("t", 460, 200, 20),
    edge("p", "q", "plank"), edge("p", "r", "plank"), edge("q", "r", "plank"), edge("r", "s", "plank"),
    edge("r", "t", "plank"), edge("s", "t", "plank"),
    {"text": "X", "x": 330, "y": 154, "style": "big", "size": 44, "color": "red", "id": "X"},
    guy("cloud", 70, 228, 82, pose="point", face="happy")]},
   "lines": [
       L("cloud", "A cut vertex is a node that breaks the graph when you remove it, with all its edges. Remove r!",
         show=["X"], face={"cloud": "determined"},
         set={"r": {"color": "gray"}, "p-r": {"cut": True}, "q-r": {"cut": True}, "r-s": {"cut": True}, "r-t": {"cut": True}}),
       L("cloud", "p and q on one side, s and t on the other. Two pieces. So r is a cut vertex.",
         set={"p": {"color": "pink"}, "q": {"color": "pink"}, "s": {"color": "blue"}, "t": {"color": "blue"}}),
   ]})
B({"type": "scene", "spec": "frog_graph", "build": False,
   "card": {"text": "In Frog's graph, which nodes are cut vertices? Which edges are bridges?"},
   "lines": [
       L("cloud", "Your turn. In Frog's graph, find the cut vertices and the bridges.", countdown=8),
       L("cloud", "Remove c, and a and b lose d and e. Remove d, and e is cut off. So c and d are cut vertices.",
         card={"kind": "a", "text": "cut vertices: c, d"},
         set={"c": {"color": "pink", "tag": "cut"}, "d": {"color": "pink", "tag": "cut"}}),
       L("cloud", "The bridges are c to d, and d to e. The other three edges are on the loop a, b, c.",
         set=hl("c-d", "d-e"), card={"kind": "a", "text": "cut vertices: c, d\nbridges: c-d, d-e"}),
   ]})

# ------------------------------------------------------------------ 14 edge connectivity
B({"type": "scene", "section": "How many snips to break it?", "spec": {"w": 600, "h": 240, "backdrop": "park", "items": [
    node("p", 220, 70, 20), node("q", 380, 70, 20), node("r", 380, 190, 20), node("s", 220, 190, 20),
    edge("p", "q", "rope"), edge("q", "r", "rope"), edge("r", "s", "rope"), edge("s", "p", "rope"),
    guy("cat", 520, 230, 80, pose="hold_up", hold="scissors", face="happy", facing="left")]},
   "lines": [
       L("cat", "Puzzle! The fewest edges you must cut to split a graph is called its edge connectivity."),
       L("cat", "In this ring, every node has degree two. One snip... still one piece.", set={"p-q": {"cut": True}}),
       L("cat", "Snip both of q's edges, and q is all alone. Two snips.",
         set={"q-r": {"cut": True}, "q": {"color": "pink", "tag": "alone"}}, face={"cat": "excited"}, pose={"cat": "cheer"}),
   ]})
B({"type": "scene", "spec": {"w": 600, "h": 260, "backdrop": "park",
   "tall": {"t": [130, 60], "w": [310, 60], "u": [130, 220], "v": [310, 220], "x": [220, 350]}, "items": [
    node("t", 170, 80, 20), node("u", 330, 80, 20), node("v", 330, 200, 20), node("w", 170, 200, 20),
    node("x", 470, 140, 20),
    edge("t", "u", "rope"), edge("u", "v", "rope"), edge("v", "w", "rope"), edge("w", "t", "rope"),
    edge("t", "v", "rope"), edge("u", "w", "rope"), edge("u", "x", "rope"), edge("v", "x", "rope"),
    text("snips: 1", 470, 236, size=14, id="count"),
    text("edge connectivity ≤ smallest degree", 300, 26, size=13, id="rule"),
    guy("cat", 64, 246, 80, pose="hold_up", hold="scissors", face="happy")]},
   "hidden": ["count", "rule"], "vset": {"count": {"x": 350, "y": 350}, "rule": {"x": 220, "y": 440}},
   "lines": [
       L("cat", "Here's a trick that always works. Find the node with the fewest edges.",
         set={"t": {"tag": "3"}, "u": {"tag": "4"}, "v": {"tag": "4"}, "w": {"tag": "3"}, "x": {"tag": "2"}},
         face={"cat": "thinking"}, pose={"cat": "think"}),
       L("cat", "That's x. Its degree is two, the smallest.", set={"x": {"color": "pink"}},
         face={"cat": "excited"}, pose={"cat": "point"}),
       L("cat", "Snip its first edge. One.", set={"u-x": {"cut": True}}, show=["count"], pose={"cat": "hold_up"}),
       L("cat", "Snip its second edge. Two.", set={"v-x": {"cut": True}, "count": {"text": "snips: 2"}}),
       L("cat", "Now x is cut off. Two pieces!", set={"x": {"tag": "alone"}}, face={"cat": "proud"}, pose={"cat": "cheer"}),
       L("cat", "So edge connectivity is never more than the smallest degree.", show=["rule"],
         face={"cat": "happy"}, pose={"cat": "point"}),
   ]})
B({"type": "scene", "spec": "frog_graph", "build": False,
   "add": [guy("cat", 64, 228, 78, pose="hold_up", hold="scissors", face="thinking"),
           guy("fish", 548, 226, 56, face="thinking", facing="left")],
   "lines": [
       L("cat", "And a graph with a bridge? What's Frog's edge connectivity?", after=2),
       L("fish", "Two? Like the ring?", face={"fish": "confused"}),
       L("cat", "Good guess, but no. One! d to e is a bridge, so one snip does it.",
         set={"d-e": {"cut": True, "label": "bridge"}}, face={"cat": "proud", "fish": "surprised"}),
   ]})
# ------------------------------------------------------------------ 15 speed
B({"type": "scene", "section": "How fast are BFS and DFS?",
   "vset": {"l1": {"arrow": [[88, 92], [88, 168]]}, "l2": {"arrow": [[152, 168], [152, 92]]},
            "l3": {"arrow": [[88, 232], [88, 308]]}, "l4": {"arrow": [[152, 308], [152, 232]]},
            "sum": {"x": 120, "y": 400}, "bigo": {"x": 160, "y": 440}, "sun": {"x": 320, "y": 400, "facing": "left"}},
   "spec": {"w": 600, "h": 240, "backdrop": "lab", "tall": {"p": [120, 60], "q": [120, 200], "r": [120, 340]}, "items": [
    node("p", 220, 150, 22), node("q", 360, 150, 22), node("r", 500, 150, 22),
    edge("p", "q"), edge("q", "r"),
    {"id": "l1", "arrow": [[236, 118], [344, 118]], "curve": 0.3, "color": "coral"},
    {"id": "l2", "arrow": [[344, 182], [236, 182]], "curve": 0.3, "color": "blue"},
    {"id": "l3", "arrow": [[376, 118], [484, 118]], "curve": 0.3, "color": "coral"},
    {"id": "l4", "arrow": [[484, 182], [376, 182]], "curve": 0.3, "color": "blue"},
    text("3 + 4 = 7", 360, 222, size=15, id="sum"),
    text("n + 2m grows like O(m + n)", 360, 222, size=15, id="bigo"),
    guy("sun", 76, 230, 84, pose="hold_up", hold="stopwatch", face="excited")]},
   "hidden": ["bigo"],
   "lines": [
       L("sun", "Speed check! Each node keeps a list of its neighbours. BFS and DFS visit each node once: three visits.",
         set={"p": {"color": "yellow", "tag": "1"}, "q": {"color": "yellow", "tag": "2"}, "r": {"color": "yellow", "tag": "3"}}),
       L("sun", "Plus two edges, so two more steps? Five?", face={"sun": "confused"}, set={k: {"tag": None} for k in "pqr"}),
       L("sun", "No, wait! Each edge is looked at twice, once from each end. Two edges, four looks.",
         show=["l1", "l2", "l3", "l4"], face={"sun": "surprised"}),
       L("sun", "Seven steps. In general, n plus two m.", show=["sum"], face={"sun": "excited"}),
       L("sun", "Big O says how the work grows as the graph gets bigger, ignoring fixed numbers like that two. So we write big O of m plus n.",
         hide=["sum"], show=["bigo"], pose={"sun": "cheer"}),
   ]})
# ------------------------------------------------------------------ 16 memory trick
B({"type": "scene", "section": "Memory trick: BFS = queue, DFS = stack", "host": {"guy": "bee", "pose": "point"},
   "spec": {"w": 600, "h": 320, "backdrop": "classroom", "items": [
    Q(["b", "c", "d"], 150, 110, cw=46, cell=38, slots=4, size=18, id="q", label="BFS: queue"),
    S(["a", "b", "c"], 480, 270, cell=34, cw=72, slots=4, size=18, id="st", label="DFS: stack"),
    text("first in, first out", 236, 186, size=15, id="fifo"),
    text("last in, first out", 480, 300, size=15, id="lifo"),
    text("BFS = queue, DFS = stack", 250, 262, style="big", size=20, id="big")]},
   "vset": {"q": {"x": 215, "y": 72}, "fifo": {"x": 290, "y": 146}, "st": {"x": 470, "y": 300},
            "lifo": {"x": 250, "y": 220}, "big": {"x": 250, "y": 286}},
   "hidden": ["q", "st", "fifo", "lifo", "big"],
   "lines": [
       L("bee", "Memory trick! Breadth-first search uses a queue.", show=["q"]),
       L("bee", "First in, first out: the nodes found first are checked first, so it finishes a whole ring before the next.",
         show=["fifo"], set={"q": qs(["c", "d"])}),
       L("bee", "Depth-first search uses a stack.", show=["st"]),
       L("bee", "Last in, first out: the newest node is checked first, so it dives deep.", show=["lifo"],
         set={"st": ss(["a", "b"])}),
       L("bee", "So: BFS, queue. DFS, stack!", show=["big"], face="excited", pose="cheer"),
   ]})

# ------------------------------------------------------------------ 17 finish
B({"type": "board", "section": "You did it!", "guy": "frog", "pose": "point",
   "text": ["BFS, breadth-first: rings, layer = distance", "BFS extra edges: same or next-door layers",
            "DFS, depth-first: go deep, back up when stuck", "DFS extra edges: ancestor-descendant",
            "remove m - n + 1 edges to get a tree", "bridge = edge on no cycle", "BFS, DFS take O(m + n)"],
   "lines": [
       L("frog", "Look at everything you know now! Breadth-first search, BFS, spreads in rings, and the ring tells you the distance.", write=1),
       L("bird", "Its extra edges never skip a layer.", write=2),
       L("ladybug", "Depth-first search, DFS, dives deep, and backs up when it's stuck.", write=3),
       L("mushroom", "Its extra edges join family.", write=4),
       L("flower", "To get a tree, take m, subtract n, add one, and snip that many edges.", write=5),
       L("cloud", "A bridge sits on no loop.", write=6),
       L("sun", "And both searches are big O of m plus n.", write=7),
   ]})
B({"type": "scene", "panel": 17,
   "add": [guy("snail", 228, 222, 58, face="happy")],
   "lines": [
       L("frog", "You did it! The worked examples on the next pages use exactly these steps."),
       L("snail", "And I even finished on time."),
       L("bird", "Tweet!"),
       L("frog", "Bye! See you next class!"),
   ]})



def light_ops(beats):
    """Light the enqueue / dequeue / push / pop arrow for the whole line in which that operation happens, and put
    it out again on the next line (ANIMATION_GUIDE.md: the operation is named on screen while it is said)."""
    for b in beats:
        items = []
        if isinstance(b.get("spec"), dict):
            items += b["spec"].get("items", [])
        items += b.get("add", [])
        now = {it["id"]: list(it.get("queue", it.get("stack", []))) for it in items
               if it.get("id") and ("queue" in it or "stack" in it)}
        kind = {it["id"]: ("queue" if "queue" in it else "stack") for it in items if it.get("id") in now}
        lit = set()
        for ln in b["lines"]:
            st = ln.get("set") or {}
            for key in list(now):
                ch = st.get(key)
                if ch and kind[key] in ch:
                    vals = ch[kind[key]]
                    before = (ch.get("seq") or [None, None])[-2] if ch.get("seq") and len(ch["seq"]) > 1 else now[key]
                    grew = any(v not in before for v in vals)
                    op = {"queue": ("enqueue", "dequeue"), "stack": ("push", "pop")}[kind[key]][0 if grew else 1]
                    ch["op"] = op
                    now[key] = list(vals)
                    lit.add(key)
                elif key in lit:
                    st = ln.setdefault("set", {})
                    st.setdefault(key, {})["op"] = None
                    lit.discard(key)


light_ops(beats)
script = {"key": "bfs-dfs-graph-facts", "title": "BFS and DFS by hand, and reading facts off a graph",
          "specs": specs, "beats": beats}
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(script, indent=1, ensure_ascii=False), encoding="utf-8")
print(len(beats), "beats", sum(len(b["lines"]) for b in beats), "lines",
      sum(len(l["say"].split()) for b in beats for l in b["lines"]), "words")
