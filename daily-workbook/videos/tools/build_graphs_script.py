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

LAYERS_A = {"a": {"color": "yellow", "tag": "L0"}, "b": {"color": "pink", "tag": "L1"}, "c": {"color": "pink", "tag": "L1"},
            "d": {"color": "blue", "tag": "L2"}, "e": {"color": "teal", "tag": "L3"}}
BEE_LAYERS = {"a": {"color": "yellow", "tag": "L0"}, "b": {"color": "pink", "tag": "L1"}, "c": {"color": "pink", "tag": "L1"},
              "d": {"color": "blue", "tag": "L2"}, "e": {"color": "blue", "tag": "L2"}, "f": {"color": "teal", "tag": "L3"}}

beats = []
B = beats.append

# ------------------------------------------------------------------ opening
B({"type": "talk", "backdrop": "park", "ribbon": "BFS and DFS, by hand", "behind": {"spec": "frog_graph"},
   "guys": [{"guy": "bunny", "pose": "stand"}, {"guy": "snail", "pose": "stand"},
            {"guy": "frog", "pose": "wave", "face": "excited"},
            {"guy": "bee", "pose": "stand"}, {"guy": "cat", "pose": "stand"}],
   "lines": [
       L("frog", "Hi, everybody! I'm Frog. Today we learn two ways to walk all over a graph: BFS and DFS."),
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
B({"type": "scene", "section": "BFS: ripples in a pond", "spec": "frog_graph",
   "vset": {"r0": {"radii": [42], "squash": 1.0}, "r1": {"radii": [42, 158], "squash": 1.0},
            "r2": {"radii": [42, 158, 262], "squash": 1.0}, "r3": {"radii": [42, 158, 262, 376], "squash": 1.0},
            "bfs": {"x": 230, "y": -10}, "plop": {"x": 300, "y": 40}, "rl": {"x": 120, "y": 300}},
   "add": [guy("sun", 62, 230, 84, pose="hold_up", hold="megaphone", face="excited"),
           text("BFS = breadth-first search", 330, 24, size=13, id="bfs"),
           text("plop!", 150, 96, size=13, id="plop"),
           {"id": "r0", "ripple": [150, 142], "radii": [42], "squash": 0.45},
           {"id": "r1", "ripple": [150, 142], "radii": [42, 150], "squash": 0.45},
           {"id": "r2", "ripple": [150, 142], "radii": [42, 150, 275], "squash": 0.45},
           {"id": "r3", "ripple": [150, 142], "radii": [42, 150, 275, 410], "squash": 0.45},
           guy("frog", 324, 104, 44, pose="jump", face="excited"),
           guy("bee", 322, 236, 44, pose="jump", face="excited"),
           guy("ladybug", 448, 206, 44, pose="jump", face="excited"),
           guy("bird", 566, 208, 44, pose="jump", face="excited", facing="left"),
           text("ring = layer", 470, 24, size=13, id="rl")],
   "hidden": ["bfs", "plop", "r0", "r1", "r2", "r3", "frog", "bee", "ladybug", "bird", "rl"],
   "lines": [
       L("sun", "Hello! I'm Sun, and I'm loud!", pose={"sun": "cheer"}),
       L("sun", "This is BFS: breadth-first search.", show=["bfs"], pose={"sun": "hold_up"}),
       L("sun", "It starts at one node. Today, that's a.", set={"a": {"color": "yellow"}}),
       L("sun", "Drop a pebble on a. Plop!", show=["plop", "r0"], face={"sun": "laughing"}),
       L("sun", "That's ring zero. Layer zero.", hide=["plop"], set={"a": {"tag": "L0"}}, face={"sun": "excited"}),
       L("sun", "Now the ripple spreads.", hide=["r0"], show=["r1"]),
       L("sun", "It reaches b...", set={"b": {"color": "pink", "tag": "L1"}}, show=["frog"]),
       L("sun", "...and c. That's layer one!", set={"c": {"color": "pink", "tag": "L1"}}, show=["bee"]),
       L("frog", "Hop! I'm in layer one!", set={"frog": {"effects": ["sparkles"]}}),
       L("sun", "Next ring. Only new nodes count.", hide=["r1"], show=["r2"], set={"frog": {"effects": []}}),
       L("sun", "From b: nothing new.", set=hl("a-b", "b-c"), face={"sun": "thinking"}),
       L("sun", "From c: d is new. Layer two!", show=["ladybug"],
         set=merge(unhl("a-b", "b-c"), hl("c-d"), {"d": {"color": "blue", "tag": "L2"}}), face={"sun": "excited"}),
       L("sun", "Ring three reaches e. Layer three!", hide=["r2"], show=["r3", "bird"],
         set=merge(unhl("c-d"), hl("d-e"), {"e": {"color": "teal", "tag": "L3"}})),
       L("bird", "Tweet! Last one!", set={"bird": {"effects": ["notes"]}}),
       L("sun", "Rings are layers. One whole ring, then the next.", show=["rl"], set=unhl("d-e"), pose={"sun": "point"}),
   ]})
# ------------------------------------------------------------------ 6 BFS by hand
QL, LL = 470, 470
B({"type": "scene", "section": "BFS by hand, the careful way", "spec": {"w": 600, "h": 240, "backdrop": "classroom",
   "tall": {"a": [200, 50], "b": [110, 150], "c": [290, 150], "d": [290, 250], "e": [290, 350]}, "items": [
    node("a", 110, 125, 22), node("b", 190, 62, 22), node("c", 190, 188, 22),
    node("d", 290, 125, 22), node("e", 390, 125, 22),
    edge("a", "b"), edge("a", "c"), edge("b", "c"), edge("c", "d"), edge("d", "e"),
    row([], QL, 36, label="queue", id="q", color="yellow"),
    row([], LL, 88, label="L0", id="L0"), row([], LL, 126, label="L1", id="L1"),
    row([], LL, 164, label="L2", id="L2"), row([], LL, 202, label="L3", id="L3"),
    guy("bee", 40, 232, 64, pose="hold_up", hold="clipboard", face="happy")]},
   "hidden": ["q", "L0", "L1", "L2", "L3"],
   "lines": [
       L("bee", "Buzz! I'm Bee. BFS by hand needs two lists."),
       L("bee", "A queue of nodes waiting their turn...", show=["q"], pose={"bee": "point"}),
       L("bee", "...and the layers.", show=["L0", "L1", "L2", "L3"]),
       L("bee", "Start at a. Put it in the queue, and in layer zero.",
         set={"a": {"color": "yellow"}, "q": rowset(["a"], QL), "L0": rowset(["a"], LL)}),
       L("bee", "Now, take a out of the queue.", set={"a": {"tag": "scan"}, "q": rowset([], QL)}),
       L("bee", "Check its neighbours in alphabet order, one at a time. First, b.", set=hl("a-b")),
       L("bee", "b is new! Into the queue, and into layer one.",
         set={"b": {"color": "pink"}, "q": rowset(["b"], QL, highlight=[0]), "L1": rowset(["b"], LL, highlight=[0])},
         face={"bee": "excited"}),
       L("bee", "Next, c. New too!",
         set=merge(hl("a-c"), {"c": {"color": "pink"}, "q": rowset(["b", "c"], QL, highlight=[1]),
                               "L1": rowset(["b", "c"], LL, highlight=[1])})),
       L("bee", "a is done. Take out the next one: b.",
         set=merge(unhl("a-b", "a-c"), {"a": {"tag": None}, "b": {"tag": "scan"}, "q": rowset(["c"], QL),
                                        "L1": rowset(["b", "c"], LL)}), face={"bee": "happy"}),
       L("bee", "b's first neighbour is a. Already seen.", set=hl("a-b"), face={"bee": "thinking"}),
       L("bee", "Then c. Seen too. Nothing new from b.", set=merge(unhl("a-b"), hl("b-c"))),
       L("bee", "Take out c.", set=merge(unhl("b-c"), {"b": {"tag": None}, "c": {"tag": "scan"}, "q": rowset([], QL)})),
       L("bee", "a, seen. b, seen.", set=hl("a-c", "b-c")),
       L("bee", "d... is new! Queue, and layer two.",
         set=merge(unhl("a-c", "b-c"), hl("c-d"), {"d": {"color": "blue"}, "q": rowset(["d"], QL, highlight=[0]),
                                                   "L2": rowset(["d"], LL, highlight=[0])}), face={"bee": "excited"}),
       L("bee", "Take out d.", set=merge(unhl("c-d"), {"c": {"tag": None}, "d": {"tag": "scan"}, "q": rowset([], QL),
                                                    "L2": rowset(["d"], LL)}), face={"bee": "happy"}),
       L("bee", "c, seen.", set=hl("c-d")),
       L("bee", "e... is new! Layer three.",
         set=merge(unhl("c-d"), hl("d-e"), {"e": {"color": "teal"}, "q": rowset(["e"], QL, highlight=[0]),
                                           "L3": rowset(["e"], LL, highlight=[0])}), face={"bee": "excited"}),
       L("bee", "Take out e.", set=merge(unhl("d-e"), {"d": {"tag": None}, "e": {"tag": "scan"}, "q": rowset([], QL),
                                                    "L3": rowset(["e"], LL)}), face={"bee": "happy"}),
       L("bee", "Its only neighbour, d, is seen.", set=hl("d-e"), face={"bee": "thinking"}),
       L("bee", "The queue is empty, so we're done!", set=merge(unhl("d-e"), {"e": {"tag": None}}),
         face={"bee": "proud"}, pose={"bee": "cheer"}),
   ]})
B({"type": "scene", "spec": "bee_graph", "set": {"a": {"color": "yellow"}},
   "card": {"text": "This is Bee's graph. Run BFS from a with a queue. Write every layer."},
   "lines": [
       L("bee", "Your turn, on my bigger graph. Run BFS from a.", countdown=8),
       L("fish", "Fish here, I'll answer! Take out a. b is new, and c is new. Layer one is b and c.",
         card={"kind": "a", "text": "L0 = [a]" + NL + "L1 = [b, c]"},
         set=merge(hl("a-b", "a-c"), {"a": {"tag": "L0"}, "b": {"color": "pink", "tag": "L1"}, "c": {"color": "pink", "tag": "L1"}})),
       L("fish", "Take out b. a is seen. d is new.",
         set=merge(unhl("a-b", "a-c"), hl("b-d"), {"d": {"color": "blue", "tag": "L2"}}),
         card={"kind": "a", "text": "L0 = [a]" + NL + "L1 = [b, c]" + NL + "L2 = [d"}),
       L("fish", "Take out c. a and d are seen. e is new. Layer two is d and e.",
         set=merge(unhl("b-d"), hl("c-d", "c-e"), {"e": {"color": "blue", "tag": "L2"}}),
         card={"kind": "a", "text": "L0 = [a]" + NL + "L1 = [b, c]" + NL + "L2 = [d, e]"}),
       L("fish", "Take out d. f is new. Layer three is f.",
         set=merge(unhl("c-d", "c-e"), hl("d-f"), {"f": {"color": "teal", "tag": "L3"}}),
         card={"kind": "a", "text": "L0 = [a]" + NL + "L1 = [b, c]" + NL + "L2 = [d, e]" + NL + "L3 = [f]"}),
       L("fish", "e and f add nothing new. The queue is empty. Blub!", set=unhl("d-f"), face={"fish": "excited"}),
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
           text("glowing = BFS tree", 420, 28, id="glow")],
   "lines": [
       L("bird", "Tweet! I'm Bird, and I love trees. In BFS, every node but the start was first found along one edge."),
       L("bird", "b and c were found from a.", set=hl("a-b", "a-c")),
       L("bird", "d from c, and e from d.", set=hl("c-d", "d-e")),
       L("bird", "Those glowing edges make the BFS tree. Tweet tweet!", show=["glow"], face={"bird": "laughing"}),
       L("bird", "Any other edge is a non-tree edge. Here, that's just b to c.",
         set={"b-c": {"as": "rope", "dashed": True, "label": "extra"}}, face={"bird": "excited"}),
       L("bird", "b is in layer one, and so is c. Same layer."),
       L("bird", "That's the BFS rule: a non-tree edge joins the same layer, or next-door layers. It never skips a layer."),
   ]})
B({"type": "scene", "section": "Why can't an extra edge skip a layer?", "spec": {"w": 600, "h": 240, "backdrop": "classroom", "items": [
    text("L0", 180, 30), text("L1", 290, 30), text("L2", 400, 30), text("L3", 510, 30),
    node("s", 180, 110, 22, color="yellow"), node("u", 290, 110, 22, color="pink"),
    node("v", 345, 195, 22, color="gray"),
    edge("s", "u"), edge("u", "v"),
    guy("frog", 66, 232, 76, pose="think", face="thinking"),
    {"text": "X", "x": 510, "y": 114, "style": "big", "size": 46, "color": "red", "id": "X"}]},
   "lines": [
       L("frog", "Why can't it skip? Say u is in layer one, and v is u's neighbour. Where can v be?",
         show=["v", "u-v"], after=1.5),
       L("frog", "Scanning layer one looks at all of u's neighbours. So if v is still new, it goes into layer two.",
         set=merge({"v": {"x": 400, "y": 110, "color": "blue"}}, hl("u-v")), face={"frog": "excited"},
         pose={"frog": "point"}),
       L("frog", "If v was found earlier, it's in layer zero or one. So, layer two at the latest.",
         set=merge(unhl("u-v"), {"v": {"x": 290, "y": 195, "color": "pink", "tag": "seen"}})),
       L("frog", "Layer three? Impossible. v was already written down.",
         set={"v": {"x": 510, "y": 110, "color": "gray", "tag": None}, "u-v": {"highlight": None, "dashed": True}},
         show=["X"], face={"frog": "determined"}),
   ]})
B({"type": "talk", "backdrop": "pond", "behind": {"spec": "frog_graph", "set": LAYERS_A},
   "guys": [{"guy": "sun"}, {"guy": "bee"}, {"guy": "fish"}, {"guy": "bird"}],
   "lines": [
       L("sun", "BFS recap! Spread out from s in rings!", pose="cheer",
         pic={"spec": {"w": 300, "h": 170, "items": [{"ripple": [150, 90], "radii": [30, 75, 125], "squash": 0.5},
              node("s", 150, 90, 18, color="yellow")]}}),
       L("bee", "Use a queue, and write down only new nodes.",
         pic={"spec": {"w": 300, "h": 170, "items": [row(["b", "c", "d"], 90, 60, cell=40, label="queue"),
              text("new only!", 150, 130, size=18)]}}),
       L("fish", "The layer number is the distance.",
         pic={"spec": {"w": 300, "h": 170, "items": [node("a", 40, 95, 18, color="yellow", tag="L0"), node("b", 115, 95, 18, color="pink", tag="L1"),
              node("d", 190, 95, 18, color="blue", tag="L2"), node("e", 265, 95, 18, color="teal", tag="L3"),
              edge("a", "b"), edge("b", "d"), edge("d", "e")]}}),
       L("bird", "And extra edges never skip a layer. Tweet!", pose="cheer",
         pic={"spec": {"w": 300, "h": 170, "items": [node("b", 80, 60, 20, color="pink", tag="L1"), node("c", 220, 60, 20, color="pink", tag="L1"),
              node("d", 150, 135, 20, color="blue", tag="L2"), edge("b", "d"), edge("c", "d"), edge("b", "c", dashed=True)]}}),
   ]})

# ------------------------------------------------------------------ 9 DFS cave
CAVE = {"w": 600, "h": 240, "backdrop": "cave",
        "tall": {"s": [220, 50], "q": [220, 190], "p": [90, 310], "r": [350, 310]}, "items": [
    node("p", 120, 190, 20, as_="stone"), node("q", 280, 190, 20, as_="stone"), node("r", 440, 190, 20, as_="stone"),
    node("s", 280, 80, 20, as_="stone"),
    edge("p", "q", "line"), edge("q", "r", "line"), edge("q", "s", "line"),
    guy("ladybug", 160, 214, 62, pose="walk", hold="flashlight", face="worried", id="lb"),
    {"id": "t1", "trail": [[140, 222], [250, 222]], "step": 13},
    {"id": "t2", "trail": [[310, 222], [415, 222]], "step": 13},
    {"id": "t3", "trail": [[296, 165], [296, 105]], "step": 13},
    {"id": "back", "arrow": [[420, 232], [320, 232]], "color": "coral", "width": 4},
    text("dead end", 520, 120, style="sign", size=12, post=34, id="dead")]}
B({"type": "scene", "section": "DFS: exploring a cave", "spec": CAVE,
   "vset": {"back": {"arrow": [[332, 300], [242, 212]]}},
   "lines": [
       L("ladybug", "Um... hi. I'm Ladybug. DFS, depth-first search, is like exploring a dark cave. Always go deeper."),
       L("ladybug", "I start at p. Its first unvisited neighbour is q. So, to q.",
         set={"p": {"color": "yellow"}, "q": {"color": "yellow"}, "lb": {"x": 320, "face": "determined"}},
         show=["t1"]),
       L("ladybug", "q's neighbours are p, r, s. p is visited. r is new. Deeper!",
         set={"r": {"color": "yellow"}, "lb": {"x": 480}}, show=["t2"]),
       L("ladybug", "Uh oh. r has nothing new. Dead end.", show=["dead"],
         set={"lb": {"pose": "stand", "face": "worried", "effects": ["sweat"]}}),
       L("ladybug", "Stuck? Back up one step, to q, and try q's next way.", show=["back"],
         set={"lb": {"x": 330, "facing": "left", "pose": "walk", "face": "happy", "effects": []}}),
       L("ladybug", "That's s. Ooh, sparkly.", hide=["back"], show=["t3"],
         set={"s": {"color": "yellow"}, "lb": {"x": 318, "y": 96, "facing": "right", "pose": "walk", "face": "excited", "effects": ["sparkles"]}}),
   ]})
# ------------------------------------------------------------------ 10 DFS on Bee's graph
B({"type": "scene", "section": "DFS on Bee's graph", "spec": "bee_graph", "backdrop": "cave",
   "add": [guy("mushroom", 58, 232, 80, pose="hold_up", hold="rope", face="calm"),
           text("a: b, c", 560, 40, style="board", size=14, width=120, id="nb")],
   "lines": [
       L("mushroom", "Hello. I'm Mushroom. I hold the rope, so we can always climb back. Now, DFS on Bee's graph."),
       L("mushroom", "At a, the neighbours are b, c. Go to b.", show=["nb"],
         set={"a": {"color": "yellow"}, "b": {"color": "yellow"}, "a-b": {"as": "rope", "highlight": True}}),
       L("mushroom", "At b, the neighbours are a and d. Skip the visited one. Go to d.",
         set={"nb": {"text": "b: a, d"}, "d": {"color": "yellow"}, "b-d": {"as": "rope", "highlight": True}}),
       L("mushroom", "And now we're at d.", set={"nb": {"text": "d: ?"}}),
   ]})
B({"type": "scene", "spec": "bee_graph", "backdrop": "cave", "build": False,
   "set": {"a": {"color": "yellow", "tag": "1"}, "b": {"color": "yellow", "tag": "2"}, "d": {"color": "yellow", "tag": "3"},
           "a-b": {"as": "rope", "highlight": True}, "b-d": {"as": "rope", "highlight": True}},
   "card": {"text": "Finish the DFS from a. Write the order the nodes are visited in."},
   "lines": [
       L("mushroom", "Your turn. Finish the walk. In what order are the nodes visited?", countdown=8),
       L("mushroom", "At d: b, c, f. b is visited, so go to c.",
         card={"kind": "a", "text": "a, b, d, c"},
         set={"c": {"color": "yellow", "tag": "4"}, "c-d": {"as": "rope", "highlight": True}}),
       L("mushroom", "At c: a and d are visited. e is new. Go to e.",
         card={"kind": "a", "text": "a, b, d, c, e"},
         set={"e": {"color": "yellow", "tag": "5"}, "c-e": {"as": "rope", "highlight": True}}),
       L("mushroom", "At e: c is visited. f is new. Go to f.",
         card={"kind": "a", "text": "a, b, d, c, e, f"},
         set={"f": {"color": "yellow", "tag": "6"}, "e-f": {"as": "rope", "highlight": True}}),
       L("mushroom", "At f, nothing is new, so we climb back up the rope to a. The order is a, b, d, c, e, f."),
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
       L("bird", "a is b's parent, and b is c's parent. So a is c's grandparent.", show=["gp", "gc"]),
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
       "a": {"color": "yellow", "tag": "1"}, "b": {"color": "yellow", "tag": "2"}, "d": {"color": "yellow", "tag": "3"},
       "c": {"color": "yellow", "tag": "4"}, "e": {"color": "yellow", "tag": "5"}, "f": {"color": "yellow", "tag": "6"},
       "a-b": {"as": "rope", "highlight": True}, "b-d": {"as": "rope", "highlight": True}, "c-d": {"as": "rope", "highlight": True},
       "c-e": {"as": "rope", "highlight": True}, "e-f": {"as": "rope", "highlight": True}}},
   "guys": [{"guy": "ladybug"}, {"guy": "mushroom"}, {"guy": "bird"}],
   "lines": [
       L("ladybug", "DFS recap! Always go deeper, to the first unvisited neighbour.",
         pic={"spec": {"w": 300, "h": 170, "items": [node("p", 50, 40, 18, color="yellow", as_="stone"), node("q", 130, 85, 18, color="yellow", as_="stone"),
              node("r", 210, 130, 18, color="yellow", as_="stone"), edge("p", "q", "rope", highlight=True), edge("q", "r", "rope", highlight=True),
              {"arrow": [[250, 60], [262, 135]], "color": "coral"}]}}),
       L("mushroom", "Stuck? Back up one step, and use a stack to remember the way.",
         pic={"spec": {"w": 300, "h": 170, "items": [{"row": ["r", "q", "p"], "x": 90, "y": 85, "cell": 44, "as": "plates"},
              {"arrow": [[200, 120], [200, 45]], "color": "blue"}, text("back up", 250, 90, size=16)]}}),
       L("bird", "And extra edges join a node to its ancestor. Tweet!", pose="cheer",
         pic={"spec": {"w": 300, "h": 170, "items": [node("a", 150, 25, 16, color="yellow"), node("b", 115, 80, 16), node("c", 150, 140, 16, color="pink"),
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
       L("flower", "A tree is a connected graph with no loops at all. So this isn't a tree. Not yet!",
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
            "sum": {"x": 120, "y": 400}, "sun": {"x": 320, "y": 400, "facing": "left"}},
   "spec": {"w": 600, "h": 240, "backdrop": "lab", "tall": {"p": [120, 60], "q": [120, 200], "r": [120, 340]}, "items": [
    node("p", 220, 150, 22), node("q", 360, 150, 22), node("r", 500, 150, 22),
    edge("p", "q"), edge("q", "r"),
    {"id": "l1", "arrow": [[236, 118], [344, 118]], "curve": 0.3, "color": "coral"},
    {"id": "l2", "arrow": [[344, 182], [236, 182]], "curve": 0.3, "color": "blue"},
    {"id": "l3", "arrow": [[376, 118], [484, 118]], "curve": 0.3, "color": "coral"},
    {"id": "l4", "arrow": [[484, 182], [376, 182]], "curve": 0.3, "color": "blue"},
    text("3 + 4 = 7", 360, 222, size=15, id="sum"),
    guy("sun", 76, 230, 84, pose="hold_up", hold="stopwatch", face="excited")]},
   "lines": [
       L("sun", "Speed check! Each node keeps a list of its neighbours. BFS and DFS visit each node once: three visits.",
         set={"p": {"color": "yellow", "tag": "1"}, "q": {"color": "yellow", "tag": "2"}, "r": {"color": "yellow", "tag": "3"}}),
       L("sun", "Plus two edges, so two more steps? Five?", face={"sun": "confused"}, set={k: {"tag": None} for k in "pqr"}),
       L("sun", "No, wait! Each edge is looked at twice, once from each end. Two edges, four looks.",
         show=["l1", "l2", "l3", "l4"], face={"sun": "surprised"}),
       L("sun", "Seven steps. In general, n plus two m. That grows like m plus n, so we write big O of m plus n.",
         show=["sum"], face={"sun": "excited"}, pose={"sun": "cheer"}),
   ]})
# ------------------------------------------------------------------ 16 memory trick
B({"type": "scene", "section": "Memory trick: BFS = Queue, DFS = Stack", "host": {"guy": "bee", "pose": "point"},
   "spec": {"w": 560, "h": 300, "backdrop": "street", "items": [
    {"text": "SHOP", "x": 62, "y": 86, "style": "sign", "size": 18, "post": 60, "id": "shop"},
    text("queue: a line at a shop", 260, 34, size=15, id="qtag"),
    guy("cat", 392, 238, 62, face="happy", facing="left"),
    guy("bunny", 438, 238, 62, face="happy", facing="left"),
    guy("frog", 484, 238, 62, face="happy", facing="left"),
    guy("snail", 530, 238, 62, face="sleepy", facing="left"),
    {"id": "outarrow", "arrow": [[118, 150], [70, 150]], "color": "coral", "label": "out first"},
    {"id": "inarrow", "arrow": [[392, 186], [350, 186]], "color": "blue", "label": "in"},
    text("served first!", 92, 140, size=14, id="served"),
    text("last in, last out", 260, 150, size=14, id="lastout"),
    text("BFS: a whole ring, then the next", 300, 266, size=15, id="ring")]},
   "hidden": ["qtag", "outarrow", "inarrow", "served", "lastout", "ring"],
   "lines": [
       L("bee", "Buzz! Memory trick. BFS keeps its to-visit list in a queue, like a line at a shop.", show=["qtag"]),
       L("bee", "Cat gets here first, and stands at the front.", set={"cat": {"x": 140}}, show=["inarrow"]),
       L("bee", "Then Bunny. Then Frog.", set={"bunny": {"x": 196}, "frog": {"x": 252}}),
       L("snail", "And me. At the back. As usual.", set={"snail": {"x": 308}}),
       L("bee", "First in, first out. Cat came first, so Cat is served first.",
         set={"cat": {"x": 76, "face": "excited"}}, show=["outarrow", "served"], hide=["inarrow"]),
       L("bee", "Everyone steps forward.", hide=["cat", "served"],
         set={"bunny": {"x": 140}, "frog": {"x": 196}, "snail": {"x": 252}}),
       L("bee", "Snail came last, so she'll leave last. Sorry, Snail!", show=["lastout"],
         set={"snail": {"face": "sad"}}),
       L("bee", "That's why BFS finishes a whole ring before the next one.", show=["ring"], hide=["lastout"],
         face={"bee": "excited"}),
   ]})
PLATE = 96
def plate(v, x, y, pid, **kw):
    return dict(row([v], x - PLATE / 2, y, cell=PLATE, **{"as": "plates"}, size=22, id=pid), **kw)
B({"type": "scene", "host": {"guy": "bee", "pose": "point"},
   "spec": {"w": 560, "h": 300, "backdrop": "kitchen", "items": [
    text("stack: a pile of plates", 460, 30, size=15, id="stag"),
    plate("a", 200, 186, "pa"), plate("b", 200, 144, "pb"), plate("c", 200, 102, "pc"), plate("d", 200, 60, "pd"),
    {"id": "inarrow", "arrow": [[330, 40], [262, 52]], "curve": 0.2, "color": "blue", "label": "in"},
    {"id": "outarrow", "arrow": [[262, 92], [360, 92]], "color": "coral", "label": "out first"},
    text("DFS: newest node first", 280, 276, size=15, id="newest"),
    text("BFS = queue, DFS = stack", 280, 276, style="big", size=22, id="big")]},
   "hidden": ["stag", "pc", "pd", "inarrow", "outarrow", "newest", "big"],
   "lines": [
       L("bee", "DFS uses a stack, like my pile of plates.", show=["stag"]),
       L("bee", "A new plate goes on top: c.", show=["pc", "inarrow"]),
       L("bee", "Then d, on top of c.", show=["pd"], set={"inarrow": {"arrow": [[330, 20], [262, 32]]}}),
       L("bee", "Last in, first out. d came last, so d comes off first.", hide=["inarrow"], show=["outarrow"],
         set={"pd": {"x": 430, "y": 186, "highlight": [0], "color": "yellow"}}),
       L("bee", "Then c. The newest plate always comes off first.",
         set={"pc": {"x": 430, "y": 144, "highlight": [0], "color": "yellow"},
              "outarrow": {"arrow": [[262, 134], [360, 134]]}}),
       L("bee", "That's why DFS always dives into the newest node.", hide=["outarrow"], show=["newest"]),
       L("bee", "So: BFS, queue. DFS, stack!", hide=["newest"], show=["big"], face="excited", pose="cheer"),
   ]})

# ------------------------------------------------------------------ 17 finish
B({"type": "board", "section": "You did it!", "guy": "frog", "pose": "point",
   "text": ["BFS = rings, layer = distance", "BFS extra edges: same or next-door layers",
            "DFS = go deep, back up when stuck", "DFS extra edges: ancestor-descendant",
            "remove m - n + 1 edges to get a tree", "bridge = edge on no cycle", "BFS, DFS take O(m + n)"],
   "lines": [
       L("frog", "Look at everything you know now! BFS spreads in rings, and the ring tells you the distance.", write=1),
       L("bird", "Its extra edges never skip a layer.", write=2),
       L("ladybug", "DFS dives deep, and backs up when it's stuck.", write=3),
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

script = {"key": "bfs-dfs-graph-facts", "title": "BFS and DFS by hand, and reading facts off a graph",
          "specs": specs, "beats": beats}
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(script, indent=1, ensure_ascii=False), encoding="utf-8")
print(len(beats), "beats", sum(len(b["lines"]) for b in beats), "lines",
      sum(len(l["say"].split()) for b in beats for l in b["lines"]), "words")
